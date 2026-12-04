# nidar_lidar

RPLidar C1M1 R2 wrapper node for NIDAR SAR drone. Provides plug-and-play LiDAR interface, health monitoring, and continuous 2D SLAM integration.

---

## Work Completed

### ✅ Code Delivered

| File | Purpose |
|------|---------|
| `lidar_node.py` | ROS2 wrapper node with health watchdog, dual driver support |
| `lidar_node.py:DRIVER_API` | Fixed typo: `DRIVR_API` → `DRIVER_API` |
| `lidar_node.py` | Auto-reconnect on scan stall > 2s |
| `setup.py` | Entry point: `lidar_node` console script |
| `package.xml` | Dependencies: `diagnostic_msgs`, `diagnostic_updater`, `geometry_msgs`, `std_msgs` |

### ✅ Udev Rules

| File | Purpose |
|------|---------|
| `pi/udev/99-rplidar.rules` | Persistent `/dev/rplidar` symlink |
| `pi/udev/99-rplidar.rules` | MODE=0666 (no-root access) |
| `pi/udev/99-rplidar.rules` | GROUP=dialout |
| `pi/udev/99-rplidar.rules` | CP2102/CH340 chip detection |

**Devices supported:**
- CP2102 USB-to-UART (most RPLidar adapters)
- CH340 USB-to-UART (alternative adapters)

---

## Features

- **Dual driver support**: Wraps `sllidar_ros2` (primary, RoboSense fork) or `rplidar` (Python API fallback)
- **Udev-aware**: Uses persistent `/dev/rplidar` symlink via udev rules for consistent device access
- **Health watchdog**: Auto-reconnect on scan stall (triggers after 2s zero-scans, reconnects automatically)
- **Diagnostics**: Publishes `/lidar/status` (diagnostic_msgs/DiagnosticArray) and `/lidar/info` (std_msgs/Header)
- **C1M1 R2 optimized**: Default D360 scan mode (1081 points @ 0.367°, 12m max range)
- **USB-only operation**: Does NOT conflict with FC UART (`/dev/ttyAMA0`)

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    RPLidar C1M1 R2                                │
│                      (USB)                                         │
│                         │                                         │
│                      /dev/ttyUSB0                                 │
│                          │                                         │
│                          ▼                                         │
│              ┌───────────────────────┐                               │
│              │   UDEV RULES          │                               │
│              │   /dev/rplidar        │                               │
│              └──────────┬────────────┘                               │
│                         │                                           │
│                         ▼                                           │
│              ┌───────────────────────┐                               │
│              │  lidar_node.py        │                               │
│              │  (health watchdog)    │                               │
│              └──────────┬────────────┘                               │
│                         │                                           │
│         /scan           │           /lidar/status     /lidar/info   │
│    ┌────────▼──┐        │        ┌─────▼──┐        ┌─────▼──┐      │
│    │sensor_msgs│        │        │diag_msg │        │std_msgs│      │
│    │ LaserScan │        │        │  Array   │        │ Header │      │
│    └───────────┘        │        └─────────┘        └────────┘      │
│                         │                                           │
└─────────────────────────┼───────────────────────────────────────────┘
                          │
                          ▼
               ┌────────────────────┐
               │  EKF Fusion        │ (IMU + Odom)
               │  robot_localization│
               └─────────┬──────────┘
                         │
                         ▼
              ┌────────────────────┐
              │ SLAM Toolbox       │
              │ Async 2D Mapping   │
              └─────────┬──────────┘
                         │
                         ▼
                   /map topic
                         │
                         ▼
               ┌────────────────────┐
               │ /map (OccupancyGrid)│
               │ Continuous 2D Maze  │
               │ Building            │
               └────────────────────┘
```

---

## Installation

### 1. Install LIDAR Driver (`sllidar_ros2`)

```bash
# On Pi 5 (ROS 2 Lyrical)
bash ~/nidar_ws/ros/install_lidar_driver.sh
```

This script:
- Clones `sllidar_ros2` from RoboSense fork
- Builds with colcon
- Installs to `~/nidar_ws/install/`

### 2. Build nidar_lidar Package

```bash
cd ~/nidar_ws
source /opt/ros/lyrical/setup.bash
colcon build --packages-select nidar_lidar --symlink-install
```

### 3. Install Udev Rules

```bash
# Copy udev rules for persistent device name
sudo cp pi/udev/99-rplidar.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger

# Verify
ls -l /dev/rplidar
```

Expected output:
```
lrwxrwxrwx 1 root dialout 7 ... /dev/rplidar -> ttyUSB0
```

---

## Usage

### Manual launch (standalone node)

```bash
# Start lidar_node only
ros2 run nidar_lidar lidar_node

# With custom parameters
ros2 run nidar_lidar lidar_node --ros-args \
  -p serial_port:=/dev/rplidar \
  -p baudrate:=460800 \
  -p frame_id:=laser
```

### Full onboard stack

```bash
# Launches MAVROS, LiDAR, EKF, SLAM, Camera, ArUco, Mission Manager
ros2 launch nidar_bringup onboard.launch.py
```

### Test standalone

```bash
# Verify hardware installation (no actual node start)
./ros/test_lidar.sh --no-run

# Run test launch (starts lidar_node only)
ros2 launch nidar_bringup test_lidar.launch.py
```

---

## Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/scan` | `sensor_msgs/LaserScan` | Raw LiDAR scans (1081 points @ 0.367°, 12m max) |
| `/lidar/status` | `diagnostic_msgs/DiagnosticArray` | Health diagnostics (OK/WARNING/ERROR) |
| `/lidar/info` | `std_msgs/Header` | Static info (driver version, timestamp) |
| `/odom` | `nav_msgs/Odometry` | EKF-fused odometry |
| `/map` | `nav_msgs/OccupancyGrid` | 2D SLAM map (continuous update) |

### Scan Message Fields

```bash
# Inspect scan data
ros2 topic echo /scan --once | head -30

# Expected output:
header:
  stamp: {sec: 123, nanosec: 456789123}
  frame_id: "laser"
angle_min: 0.0                    # 0 radians
angle_max: 6.283185307...         # 2π radians
angle_increment: 0.0058096826... # ~0.367° per point (1081 points)
scan_time: 0.011                 # ~90 Hz ring buffer
range_min: 0.1                   # Minimum range (meters)
range_max: 12.0                  # Maximum range (meters)
ranges: [12.04, 11.98, 11.96, ...]
intensities: [345, 340, 338, ...]
```

---

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `serial_port` | string | `/dev/rplidar` | Serial device path (udev symlink or absolute) |
| `baudrate` | int | `460800` | UART baudrate for RPLidar |
| `frame_id` | string | `laser` | TF frame ID for scan messages |
| `scan_mode` | string | `D360` | Scan mode: `C1`/`CLEAR`, `R2`/`D360`, `HIGH_DENSITY`, `SUPER_QR` |
| `angle_compensate` | bool | `True` | Enable angle compensation (averaging) |
| `ignore_outliers` | bool | `False` | Filter outliers > max_range (inf fills) |
| `max_range` | float | `12.0` | Maximum valid range (meters) |
| `min_range` | float | `0.1` | Minimum valid range (meters) |

---

## Integration with SLAM

The node integrates with `slam_toolbox` for continuous 2D maze mapping:

```bash
# Start SLAM after lidar_node is publishing /scan
ros2 run slam_toolbox async_slam_toolbox_node \
  --ros-args -p mode:=mapping -p use_map_saver:=true

# Visualize in RViz2
ros2 run rviz2 rviz2 -d $(ros2 pkg prefix nidar_bringup)/share/nidar_bringup/rviz/slam.rviz
```

**SLAM Output:**
- `/map` - Updated occupancy grid (0.05m resolution)
- `/odom` - EKF-fused odometry
- Continuous building exploration

---

## Troubleshooting

### Device not found (`/dev/rplidar`)

```bash
# Verify device node exists
ls -l /dev/rplidar

# Check udev rules
sudo udevadm info /sys/class/tty/rplidar

# Reload udev if needed
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### No `/scan` topic after start

1. Check LiDAR power LED (5-orange must be ON)
2. Wait 3 seconds after plug-in for initialization
3. Check raw serial access: `cat /dev/rplidar | od -c | head -10`
4. Test driver directly: `sudo sllidar_ros2_node --ros-args -p serial_port:=/dev/rplidar`
5. Check logs: `journalctl -f --user-exec ros2 run nidar_lidar lidar_node`

### Permission denied to `/dev/rplidar`

```bash
# Verify user is in dialout group
groups $(whoami)

# Check udev rule permissions
sudo udevadm info /sys/class/tty/rplidar | grep MODE

# Should show: MODE 0666
```

### Scan stalls (all INF or 0)

1. Power-cycle LiDAR (unplug → wait 5s → plug back in)
2. The health watchdog will auto-reconnect after 2s stall
3. Check firmware: `sudo sllidar_ros2_node --ros-args -p serial_port:=/dev/rplidar`
4. Test fallback driver (uncomment section in `lidar_node.py`)

---

## Hardware Specifications

**RPLidar C1M1 R2:**
- Range: ≤12 meters at <10% reflectivity
- Angular resolution: 0.367° (360° continuous coverage)
- Sampling rate: 1081 points/rotation
- Scan frequency: ~9 Hz ring buffer (tunable)
- Interface: TTL/UART (CP2102/CH340 USB bridge)
- Power: 5V USB-C input
- Recommended adapter: PAF-0904

---

## Driver Comparison

| Driver | Status | Notes |
|--------|--------|-------|
| `sllidar_ros2` | **Primary** | RoboSense fork, actively maintained, best C1/R2 support |
| `rplidar` (Python API) | **Fallback** | Used if sllidar_ros2 unavailable |

The node auto-detects and uses `sllidar_ros2` first. If not installed, falls back to the Python API.

---

## Files Reference

```
ros/
├── install_lidar_driver.sh       # Install sllidar_ros2 on Pi
├── test_lidar.sh                 # Hardware verification script
└── src/
    └── nidar_lidar/
        ├── package.xml
        ├── setup.py
        ├── README.md             # ← This file
        └── nidar_lidar/
            ├── __init__.py
            └── lidar_node.py     # Main wrapper node

pi/udev/
└── 99-rplidar.rules              # Persistent /dev/rplidar symlink
```

---

## Quick Start (Pi 5, RPLidar C1M1 R2)

```bash
# 1. Install driver
bash ~/nidar_ws/ros/install_lidar_driver.sh

# 2. Build lidar package
cd ~/nidar_ws && source /opt/ros/lyrical/setup.bash
colcon build --packages-select nidar_lidar --symlink-install

# 3. Plug in LiDAR (USB → /dev/rplidar via udev)

# 4. Run full stack (includes continuous SLAM)
ros2 launch nidar_bringup onboard.launch.py
```

---

## Notes

- **USB-only operation**: RPLidar uses USB bus (`/dev/ttyUSB0` or `/dev/rplidar`), which does NOT conflict with MAVROS's UART (`/dev/ttyAMA0`)
- **Health watchdog**: If no valid scans received for >2s, node automatically attempts reconnect
- **Scan interpolation**: Sparse/unconventional input is interpolated to 1081-point ring buffer format
- **Plug-and-play ready**: udev rules ensure device appears at `/dev/rplidar` on every boot