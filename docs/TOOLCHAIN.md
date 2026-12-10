# Toolchain — NIDAR-SAR-Drone

Every tool, SDK, global package, driver, CLI, MCP server or skill this project needs.
Add a row the moment something new is installed or first used. Replaced tools stay, marked "replaced by <new>".

| Tool | Version | Install command | Why this project needs it | Added |
|---|---|---|---|---|
| gitcp skill | latest | `npx skills add https://github.com/The-Shreyas-M/Shreyas-AI-Skills --skill gitcp` | commit/push to GitHub with correct account | 2026-12-05 |
| opencode/beam-free | opencode v2.4.4 | default model via `opencode run` | free-tier code generation, project writer | 2026-12-05 |
| gh CLI | (system) | GitHub auth already present | GitHub API access, PR review, branch ops | 2026-12-05 |
| ROS 2 Lyrical | installed on Pi | apt/dpkg from ROS official repo | robot middleware on Pi 5 | 2026-11-04 |
| sllidar_ros2 | (driver installed via script) | `ros/install_lidar_driver.sh` | RPLidar C1M1 R2 driver | 2026-11-04 |
| Gazebo 11 | 11.x | `sudo apt install gazebo11` | ❌ replaced by Ignition Gazebo Fortress | 2026-12-07 |
| Gazebo 11 (Docker) | 11.15.1 | `docker pull gazebo:latest` | ❌ replaced by Ignition Gazebo Fortress | 2026-12-09 |
| Ignition Gazebo Fortress | 10.7.0 | `apt install ros-lyrical-gz-sim-vendor ros-lyrical-ros-gz-bridge` | Native Gazebo alternative for Ubuntu 26.04 | 2026-12-10 |
| gz-tools-vendor | 2.0.4 | `apt install ros-lyrical-gz-tools-vendor` | Gazebo command line tools wrapper | 2026-12-10 |
| Gazebo vendor LD_LIBRARY_PATH | (env config) | `source scripts/setup_gazebo_environment.sh` | Library preloading for Gazebo vendor libs (verified working) | 2026-12-10 |
| run_gazebo.sh | 1.0 | Created local script | Direct gz-sim binary launcher with full env setup | 2026-12-10 |
| setup_gazebo_environment.sh | 1.0 | Created local script | Environment variable setup for Gazebo vendor libs | 2026-12-10 |
| Gazebo models path config | ~/.cache/gz/model.path | Auto-created by run_gazebo.sh | Model database path for custom models | 2026-12-10 |
| gitleaks | 8.18.2 | `wget https://github.com/gitleaks/gitleaks/releases/download/v8.18.2/gitleaks_8.18.2_linux_x64.tar.gz && tar -xzf ...` | Secret scanning for team repo validation | 2026-12-06 |
| gazebo Docker image | 11.15.1 | `docker pull gazebo:latest` | Simulation testing on Ubuntu 26.04 (no native Gazebo 11 packages) | 2026-12-09 |
| Three.js | 0.154.0 | CDN from unpkg.com | 3D visualization in web browser for simulation viewer | 2026-12-09 |
| Python http.server | (stdlib) | Built-in Python module | HTTP server for web-based simulation viewer | 2026-12-09 |
| requests (Python) | 2.x | `pip3 install requests` | HTTP client for inspection scripts | 2026-12-09 |
| WebGL Test page | (html) | Created for debugging | Browser compatibility and WebGL context verification | 2026-12-09 |