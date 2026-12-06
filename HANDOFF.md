# HANDOFF — NIDAR-SAR-Drone

Keep under 60 lines. Replace old content; git keeps the history.

## Start line (owner pastes this to run a sprint unattended)

```
/goal Every task in the current sprint of TODO.md is ticked with evidence and the sprint's Done-when checks pass in shown output, or a CHECKPOINT or BLOCKED entry for the owner is at the top of HANDOFF.md. Stop after 40 turns.
```

**Open a new session for every sprint, on Sonnet or Opus (not the top model).** A long session re-reads itself every turn and is the biggest cost.

If `/goal` is not available: type `/sprint` (this repo's own skill — works in cloud sessions too).

## State (2026-12-06)

- Sprint: 2 complete ✅ · Next: Sprint 3 (hardware bench check: LiDAR + UART + EKF/SLAM live on Pi)
- Sprint 2 evidence: T1–T5 all complete; 9 LiDAR files ported to team `develop-shreyas`; validation + gitleaks pass; commit 0461ab9 pushed with Source-commit trailers
- Builds: yes (ROS workspace on Pi) · Tests: manual bench scripts · Deployed: Pi live

## Next step

Sprint 3 Task 1 (`[me]`): Hardware bench check — run `ros2 launch nidar_bringup onboard.launch.py` on Pi with LiDAR + UART connected; verify `/scan` topics, EKF fusion, SLAM map generation. Sprint 3 is not yet planned in TODO.md (will plan at checkpoint).

## Blocked / waiting on owner

- Need Pi hardware access for Sprint 3 bench verification (RPLidar C1M1 R2 + UART FCU)

## Gotchas found so far

- Team repo `Maitreya-Bhatkhande/NidarFlightLunatics` is PRIVATE, while this repo is PUBLIC. Do NOT mirror team-only code (networking rewrite, MATLAB sim) into this repo. Sync Shreyas-authored work via `Source-commit:` ported commits onto `develop-shreyas`.
- Sprint 2 port notes: team `nidar_lidar/setup.py` had NO entry_points (added `lidar_node` console_script); team `onboard.launch.py` used `lgdx_rplidar_c1`/`rplidar_c1_node` — merged Shreyas' sllidar_ros2-wrapper version; CI docker image may lack `diagnostic_updater` (new dep risk — check before pushing).
- `gitcp` skill installed at `.agents/skills/gitcp` and symlinked into `.claude/skills/gitcp`. Account pinned to `The-Shreyas-M`.
- Pi ROS 2 environment: `/opt/ros/lyrical` (ROS 2 Lyrical, Python 3.14). Do NOT `set -u` in scripts sourcing `setup.bash`.
- ROS node executions: `ros2 run imx500_detector ...` index is broken on Pi; run python module directly.

## CHECKPOINT 2026-12-06 — Sprint 2

Built:
- Ported all 9 LiDAR files from this repo to team `develop-shreyas` branch
- Added `entry_points` to `setup.py` for `lidar_node` console script
- Merged `diagnostic_updater`, `geometry_msgs`, `diagnostic_msgs`, `std_msgs` dependencies
- Created `test_lidar.launch.py` and updated `onboard.launch.py` with `nidar_lidar/lidar_node`
- Added `infrastructure/lidar/` with install/test scripts and udev rules
- Validation: `check_repository.py` passes, `gitleaks` reports 0 leaks
- Pushed commit 0461ab9 with `Source-commit:` trailers

Please test:
1. Clone team repo on Pi: `git clone --branch develop-shreyas https://github.com/Maitreya-Bhatkhande/NidarFlightLunatics`
2. Run driver install: `sudo bash infrastructure/lidar/install_lidar_driver.sh`
3. Install udev: `sudo cp infrastructure/lidar/99-rplidar.rules /etc/udev/rules.d/ && sudo udevadm control --reload-rules && sudo udevadm trigger`
4. Build workspace: `source /opt/ros/lyrical/setup.bash && colcon build --symlink-install`
5. Launch test: `ros2 launch nidar_bringup test_lidar.launch.py` — verify `/scan` topic publishes
6. Launch full: `ros2 launch nidar_bringup onboard.launch.py fcu_url:=/dev/ttyAMA0:921600` — verify LiDAR + EKF + SLAM

Need from you:
- Confirm Sprint 3 scope: hardware bench check on Pi with live RPLidar + ArduPilot FCU
- Any changes to Sprint 3 priorities before next session

Next sprint (proposed): Sprint 3 — Hardware bench check: LiDAR + UART + EKF/SLAM live on Pi (R1, R5–R7 from SPEC)