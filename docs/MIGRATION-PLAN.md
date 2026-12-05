# Migration Plan — NIDAR-LiDAR to NidarFlightLunatics

Goal: port Shreyas-authored work from this public repo (`main`) to the team's private
repository `Maitreya-Bhatkhande/NidarFlightLunatics` on branch `develop-shreyas`.

## Why not plain `git push`?

The team repo has already reorganized files from `ros/` → `ros2_ws/src/` and
`pi/` → `infrastructure/`. History diverges at the original import commit
(`c68b31e`). A raw push would fail; we must re-apply Shreyas' work on top of
their reorganized base.

## File mapping (Shreyas work only)

The following 9 files from commits `d3f5f6f` + `8155a24` + `2b41d87` are **in scope**
(these are Shreyas-authored commits from this repo):

### Code files (port to `develop-shreyas`)

| Source (`ros/src/…` or `pi/`) | Destiny |
|---|---|
| `ros/src/nidar_lidar/nidar_lidar/lidar_node.py` | `ros2_ws/src/nidar_lidar/nidar_lidar/lidar_node.py` |
| `ros/src/nidar_lidar/nidar_lidar/__init__.py` | `ros2_ws/src/nidar_lidar/nidar_lidar/__init__.py` (copy, add health watchdog) |
| `ros/src/nidar_lidar/nidar_lidar/lidar_node.py` | `ros2_ws/src/nidar_lidar/setup.py` |
| `ros/src/nidar_lidar/nidar_lidar/lidar_node.py` → `ros2_ws/src/nidar_lidar/resource/nidar_lidar` | (add new file) |
| `ros/src/nidar_lidar/package.xml` | `ros2_ws/src/nidar_lidar/package.xml` (merge: add geometry_msgs, diagnostic_updater, std_msgs dependencies) |
| `ros/src/nidar_lidar/setup.cfg` | `ros2_ws/src/nidar_lidar/setup.cfg` |
| `ros/src/nidar_lidar/README.md` | `ros2_ws/src/nidar_lidar/README.md` (extend with architecture, troubleshooting) |

### Supporting scripts / udev

| Source | Destiny |
|---|---|
| `pi/udev/99-rplidar.rules` | `infrastructure/lidar/99-rplidar.rules` (add note linking to install_lidar_driver.sh) |
| `ros/install_lidar_driver.sh` | `infrastructure/lidar/install_lidar_driver.sh` |
| `ros/test_lidar.sh` | `infrastructure/lidar/test_lidar.sh` |
| `ros/src/nidar_bringup/launch/test_lidar.launch.py` | `ros2_ws/src/nidar_bringup/launch/test_lidar.launch.py` (already exists? diff to verify) |
| `ros/src/nidar_bringup/launch/onboard.launch.py` → **diff** | merge Shreyas' changes (clean ROS2 syntax, lidar_node integration) |

## Validation steps (per file)

1. **check_repository.py pass**: 
   ```bash
   cd /tmp/nidar-test
   git clone <clone-url-or-scratch>
   python3 scripts/check_repository.py
   ```
   Must print: `37 Python, 12 shell, 4 JSON, 2 XML` (or updated counts).

2. **gitleaks scan**:
   ```bash
   gitleaks dir --redact .
   gitleaks git --redact --log-opts=--all .
   ```
   Must report 0 leaks.

3. **Rosdep + colcon (dry run)**:
   ```bash
   source /opt/ros/lyrical/setup.bash
   rosdep install --from-paths src --ignore-src --skip-keys 'python3-picamera2 rplidar_ros' -r -y
   colcon build
   ```
   All 9 packages compile (CI already verified).

4. **LiDAR node syntax check** (no hardware needed): 
   ```bash
   python3 -m py_compile nidar_lidar/lidar_node.py
   ```

## Commit trailer convention (team's import style)

Team requires `Source-commit:` trailer to preserve author metadata.
Format:

```
Port nidar_lidar driver: health watchdog, auto-reconnect, udev rules

Source-commit: d3f5f6f950e7716f94739b55d4c64a75725427e8
Source-commit: 8155a24762296418e859651ab7d2ca8fa84478fa
```

For each commit, preserve the Git author date (`--no-author-date`) or use
`Source-commit` as proof of origin. Team uses `Co-authored-by` for joint work.

## Branch workflow

1. Do NOT touch `develop-shreyas` locally. Create a scratch clone on the team
   branch:
   ```bash
   git clone --branch develop-shreyas https://github.com/Maitreya-Bhatkhande/NidarFlightLunatics
   cd NidarFlightLunatics
   git checkout -b port/lidar-shreyas
   ```

2. Apply the 9 file ports (rsync/diff/etc), merge `onboard.launch.py` changes.

3. Run validation: `python3 scripts/check_repository.py`; fix any issues.

4. Commit with `Source-commit:` trailer(s).

5. Push to your fork, open PR into `Maitreya-Bhatkhande:NidarFlightLunatics:develop-shreyas`.

6. When PR merges, the work is done. No local state on `develop-shreyas`;
   it lives forever in the team repo.

## Privacy notes

- This repo contains **public** facts only.
- Team repo contains internal docs (MATLAB sim, networking redesign) → **do not** copy these into this repo or any clone you maintain.
- Hardware-specific paths (`/home/pi/`, `/dev/rplidar`) are device facts, safe to mention.