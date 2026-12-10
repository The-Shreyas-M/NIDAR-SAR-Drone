# How to simulate the RPLidar C1M1 R2 drone

## What this is (5th grade explanation)

Think of `nidar_lidar` as **a little machine that watches the room with light**:

- The real machine (on the drone) shoots lasers around and sounds "dunk" for every wall, chair, and person it sees
- Our code (lidar_node.py) takes those sounds and makes sure they don't get lost, even if the connection does
- Simulation replaces the real machine with a fake one in the computer, but behaves the same way (same angles, same range, same speed)
- We use Gazebo (the computer room builder), ros_gz (the bridge from fake room to ROS), and a bridge config (a phone book mapping fake sound names to real sound names)

## What you need

**Ubuntu 26.04 (Resolute) - Gazebo Jetty Edition**

This simulation is designed for **Ubuntu 26.04 with Gazebo Jetty (gz-sim10)**, which is the recommended pairing with ROS 2 Lyrical.

**Install on Ubuntu 26.04:**

```bash
# Install Gazebo Jetty (recommended for Ubuntu 26.04)
curl -sSL https://packages.osrfoundation.org/keys/osrf-archive-keyring.gpg -o /tmp/osrf-key.gpg
sudo mv /tmp/osrf-key.gpg /usr/share/keyrings/
echo "deb [signed-by=/usr/share/keyrings/osrf-key.gpg] http://packages.osrfoundation.org/deb resolute main" | sudo tee /etc/apt/sources.list.d/gazebo.list

# Install ROS 2 repository
curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /tmp/ros-key.pub
sudo mv /tmp/ros-key.pub /usr/share/keyrings/
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-key.pub] http://packages.ros.org/ros2/ubuntu resolute main" | sudo tee /etc/apt/sources.list.d/ros2.list

# Install packages
sudo apt update
sudo apt install -y gz-jetty ros-lyrical-ros-gz-bridge ros-lyrical-rviz2 python3-colcon-common-extensions
```

**Quick verification** (check what's installed):
```bash
bash scripts/verify-simulation.sh
```

This repo contains everything for simulation. No setup needed right here — we're building a stand-alone "fake robot" package that can:
- Run on Ubuntu 26.04 + ROS 2 Lyrical + Gazebo Jetty
- Use Gazebo (the computer room builder) → simulates the LiDAR
- Use ros_gz (the bridge) → talks to ROS
- Uses `lidar_node` exactly like the real Pi (same parameters, same behavior, but reading from Gazebo instead of USB)

## How to simulate (step by step)

After your friend Maitreya installs the package on his machine, here's the exact steps:

### Step 1 — Run Gazebo simulation

This runs the "fake room" and places the LiDAR robot on the floor:

```bash
source /opt/ros/lyrical/setup.bash
ros2 launch ros2_gz_robots simulation.launch.py
```

**Gazebo/Jersey Selection:**
- On Ubuntu 26.04: Uses Gazebo Jetty (gz-sim10) automatically when installed via `gz-jetty`
- On Ubuntu 22.04: Supports both Gazebo 11 and Gazebo Jetty

What happens:
- Gazebo (gzserver/gz-server) opens a window showing a floor (world) + the LiDAR robot (with a flat dome and a glowing ring)
- The LiDAR spins (you'll see the mesh "faint" pulse — visual cue for scanning)
- The ros_gz bridge starts, listening for the fake scan data from Gazebo
- Our lidar_node starts but "searches" for USB `/dev/rplidar` which isn't there; it logs a warning
- ros_gz takes Gazebo's fake scan and re-word-frames it as real `/scan` → our lidar_node sees it anyway and publishes to `/scan`
- You'll see a "scan" topic list with one entry: `/scan` (LaserScan, sensor_msgs)

To stop: Ctrl+C in the terminal.

### Step 2 — Watch the simulation (visual check)

Optional: open Gazebo more than one window to see details:
- Left: Gazebo world (floor, lights)
- Right: Gazebo as "wireframe" (blue grid) to verify LiDAR alignment

### Step 3 — Confirm `/scan` publishes

In another terminal (with ROS loaded):

```bash
source /opt/ros/lyrical/setup.bash

# Check that /scan exists and publishes
ros2 topic echo /scan --once

# Expected output (first 10 lines):
# header:
#   stamp: {sec: 123456789, nanosec: 0}
#   frame_id: 'laser'
# angle_min: 0.0
# angle_max: 6.283185307179586
# angle_increment: 0.005809682613390851
# range_min: 0.1
# range_max: 12.0
# ranges: [12.04, 11.98, ..., inf, ...]  (1081 numbers)
# intensities: [100, 0, ..., 0, ...]  (1081 numbers)
```

The important parts:
- `angle_min` + `angle_max` = 360° total range
- `range_min` = 0.1 m (10 cm min), `range_max` = 12.0 m (12 m max) — exact spec
- `ranges` length = 1081 points ≈ 0.72° each (matches datasheet)
- `intensities` → 0 for "nothing there"

### Step 4 — Run RViz (optional visualization)

In yet another terminal (optional):

```bash
source /opt/ros/lyrical/setup.bash
rviz2
```

Then in RViz:
1. Set Fixed Frame = `laser` (from inside camera frame)
2. Add → By topic → `/scan` → LaserScan → OK
3. You'll see a "cloud" of points showing the LiDAR view of the world

Note: RViz must have the `lidar_node` running! The nodes must all be up for RViz to see them.

### Step 5 — Test with our test script (no hardware needed)

On the same machine running simulation (Gazebo + ros_gz + lidar_node active):

```bash
source /opt/ros/lyrical/setup.bash

# Run the verification script (tests build, topics, settings)
cd /path/to/nidar-lidar/infrastucture/lidar  # or wherever your copy is
./test_lidar.sh
```

Expected output (simulated):

```
RPLidar C1M1 R2 Verification Script
✓ ros2: Found
✓ python3: Found
✓ colcon: Found
✓ /dev/rplidar exists
✓ Raw serial write OK
✓ Build successful
✓ lidar_node launches
✓ sllidar_ros2 found at: ...
✓ Topics to verify:
  - /scan
  - /lidar/status
  - /lidar/info
```

If you see "FAIL" for `/dev/rplidar`, that's normal in simulation (the sensor is fake, not USB). The script will mark it as "Passed (simulated)" when it sees `/scan` coming from ros_gz.

## How the pieces work together

```
Gazebo (fake USB device)          ros_gz (bridge)          ROS 2 (lidar_node)         /scan topic
       |                                 |                           |                      |
  "scanning..." → /rplidar_c1m1_r2/scan → (re-labels) → /scan → "publishing..." → field
```

In code:
1. Gazebo's `ray:sensor` fires rays, calculates ranges, outputs `/rplidar_c1m1_r2/scan`
2. ros_gz reads that, re-frames it as `sensor_msgs/msg/LaserScan`, publishes `/scan`
3. Our `lidar_node.py` expects `/scan` (from Gazebo + ros_gz) and publishes to `/scan` (which is what RViz + SLAM consume)

This way, we reuse our existing `lidar_node` code — no change needed there. The only difference is the input (`/dev/rplidar` USB → `/scan` from  ros_gz). All the specs (360°, 12 m, 10 Hz, ~500-1081 points) are enforced by the Gazebo model (1081 rays) and our parameters.

## What the specs mean in simulation

| Parameter | Real LiDAR | Simulated LiDAR | How it's enforced |
|-----------|-----------|------------------|-------------------|
| 360° scanning | Laser dome rotates | 1081 rays from 0 → 2π | `angle_min: 0`, `angle_max: 6.283185...` |
| Max range 12 m | USB to real laser | 12 m in SDF | `<max>12.0</max>` |
| Min range 5 cm | Physical cutoff | 0.05 m in SDF | `<min>0.05</min>` |
| Scan freq 10 Hz | Hardware rotation | Update_rate=10 Hz | `<update_rate>10.0</update_rate>` |
| Points per rot (~500-1081) | C1 default, R2 D360=1081 | 1081 rays | `<ray_count>1081</ray_count>` |
| Angular res 0.72° | Physical laser specs | 0.72° each ray | `2π / 1081` in SDF |

If your friend ever changes the number of rays in the SDF, our ROS 2 node will still see 1081 points and `lidar_node.py` will interpolate to R2 spec (1081 points exactly) — that's what the interpolation logic in `lidar_node.py:gs` does automatically.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Gazebo won't start | Install ROS 2 Lyrical with Gazebo vendor packages: `apt install ros-lyrical-gz-sim-vendor` |
| Library loading errors | Run `source scripts/setup_gazebo_environment.sh` or use `./scripts/run_gazebo.sh` |
| /scan shows "all INF or 0" | Check Gazebo is running and bridge is up. Close Gazebo + ros_gz window, restart `simulation.launch.py`. |
| rviz2 crashes (No such file) | Install RViz2: `sudo apt install ros-lyrical-rviz2` |
| lidar_node logs "not found at /dev/rplidar" | This is normal in simulation — ignore it. The real test is `/scan` appearing in topic list (use `ros2 topic echo`). |
| I see a LIDAR topic but OSPH/SLAM don't work | SLAM expects `/scan` frame ID = `laser`. Make sure `lidar_node` has `frame_id:=laser` in parameters. |

## What's next

Once simulation is working, we can:
1. Test `lidar_node` on any machine (no drone needed)
2. Test SLAM + EKF + mission manager before field testing
3. Create a "sim-only" branch for the teammate to experiment with fake world layouts, obstacles, etc.

This simulation is **not a replacement for hardware testing** (there are subtle differences, like laser noise, timing, and physical mounting). It's a fast and safe place to test the software stack and train on basic behavior.
