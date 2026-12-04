# nidar_lidar

RPLidar C1M1 R2 wrapper node for NIDAR SAR drone. Provides standardized LiDAR interface, health monitoring, and integrates with ROS 2 SLAM stack.

## Features

- **Dual driver support**: Wraps `sllidar_ros2` (primary) or `rplidar_ros` (fallback)
- **Udev-aware**: Uses persistent `/dev/rplidar` symlink via udev rules
- **Health watchdog**: Auto-reconnect on scan stall (2s timeout, 3 consecutive intervals)
- **Diagnostics**: Publishes `/lidar/status` (diagnostic_msgs) and `/lidar/info` (std_msgs/Header)
- **C1M1 R2 optimized**: Default D360 scan mode (1081 points @ 0.367°)

## Installation

1. Build with colcon:
   ```bash
   cd ~/nidar_ws
   source /opt/ros/lyrical/setup.bash
   colcon build --packages-select nidar_lidar --symlink-install
   ```

2. Install ROS 2 driver (`sllidar_ros2`):
   ```bash
   bash ~/nidar_ws/ros/install_lidar_driver.sh
   ```

3. Check udev symlink:
   ```bash
   ls -l /dev/rplidar
   ```

## Usage

### Manual launch (no ROS stack)

```bash
# Start lidar_node alone
ros2 run nidar_lidar lidar_node

# With custom port/baudrate
ros2 run nidar_lidar lidar_node --ros-args \
  -p serial_port:=/dev/rplidar \
  -p baudrate:=460800 \
  -p frame_id:=laser
```

### Full onboard stack

```bash
# All nodes (auto-launches lidar_node)
ros2 launch nidar_bringup onboard.launch.py \
  fcu_url:=/dev/ttyAMA0:921600 \
  lidar_serial_port:=/dev/rplidar \
  lidar_baudrate:=460800
```

### Test standalone

```bash
# Run verification script
./ros/test_lidar.sh --no-run

# Then run test launch
./ros/test_lidar.launch.py
```

## Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/scan` | `sensor_msgs/LaserScan` | Raw LiDAR scans (1081 points @ 0.367°) |
| `/lidar/status` | `diagnostic_msgs/DiagnosticArray` | Health diagnostics (OK/WARNING/ERROR) |
| `/lidar/info` | `std_msgs/Header` | Static info (driver version, timestamp) |

### Scan Message Fields

```bash
# Inspect scan data
ros2 topic echo /scan --once | head -30

# Expected structure:
header:
  stamp: {...}
  frame_id: "laser"
angle_min: 0.0              # 0 radians
angle_max: 6.283185307...   # 2π radians
angle_increment: 0.0058096826...   # ~0.367° per point (3601081 points)
scan_time: 0.011              # ~90 Hz ring buffer (R2)
range_min: 0.1               # Minimum range (meters)
range_max: 12.0              # Maximum range (meters)
ranges: [12.04, 11.98, 11.96, ...]   # Distance measurements
intensities: [345, 340, 338, ...]    # Signal strength (optional)
```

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

## Troubleshooting

### Device not found (`/dev/rplidar`)
```bash
# Check udev rules
sudo udevadm info /sys/class/tty/rplidar

# Verify device exists
ls -l /dev/rplidar

# Reload udev
sudo cp /path/to/99-rplidar.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### No `/scan` topic after start
1. Check if LiDAR powers up (5-orange-power LED must be ON)
2. Wait 3 seconds after plug-in for initialization
3. Check raw serial access: `cat /dev/rplidar | od -c | head -10`
4. Test impartial: `sudo sllidar_ros2_node --ros-args -p serial_port:=/dev/rplidar`
5. Check logs: `sudo journalctl -u lidar_node -f`

### Permission denied to `/dev/rplidar`
- Ensure `user` is in `dialout` group: `groups $(whoami)`
- Verify udev rule permissions: `sudo udevadm info /sys/class/tty/rplidar | grep MODE`

### Scan stalls (all INF or 0)
- Power-cycle LiDAR (unplug → wait 5s → plug back in)
- Check firmware version: `sudo sllidar_ros2_node --ros-args -p serial_port:=/dev/rplidar`
- Test with fallback driver: switch to Python API `rplidar` (comments in `lidar_node.py`)

## Hardware Specification

**RPLidar C1M1 R2**:
- Range: ≤12 meters at <10% reflectivity
- Angular resolution: 0.367° (360° coverage)
- Sampling rate: 1081 points/rotation
- Sample rate: ~9 Hz ring buffer (tunable)
- Interface: TTL/UART (CP2102 bridge via USB)
- Power: 5V USB input (PAF-0904 power adapter recommended)

## Driver Comparison

| Driver | Status | Notes |
|--------|--------|-------|
| `sllidar_ros2` | **Primary** | RoboSense fork, actively maintained, supports C1/R2 best |
| `rplidar_ros` | **Fallback** | Older, but still works for basic testing |

The node tries `sllidar_ros2` first, falls back to `rplidar` API if not installed.

## Integration

Used by:
- `onboard.launch.py` — Full drone stack (LiDAR + SLAM + EKF + Camera + Mission)
- Test launches — Development and debugging

## Notes

- LiDAR runs on USB bus; Pi 5 has multiple ports for simultaneous connections (GPS, relay, etc.)
- No conflict with MAVROS (which uses `/dev/ttyAMA0`)
- Health watchdog: if no valid scans received for >2s, node attempts auto-reconnect
- Scan interpolation: sparse/unconventional input can be interpolated to 1081-point ring buffer
