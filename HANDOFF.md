# HANDOFF — NIDAR-SAR-Drone

Keep under 60 lines. Replace old content; git keeps the history.

/goal Sprint 3 complete — ros2_gz_robots simulation package created, docs/SIMULATION.md written, README updated, pushed to team repo develop-shreyas (commit abbbc85). Sprint 4: hardware bench check (LiDAR + UART + EKF/SLAM live, R1, R5-R7).

**Open a new session for every sprint, on Sonnet or Opus (not the top model).** A long session re-reads itself every turn and is the biggest cost.

If `/goal` is not available: type `/sprint` (this repo's own skill — works in cloud sessions too).

## State (2026-12-07)

- Sprint 2 complete ✅ · Sprint 3 (simulation) complete ✅ · Sprint 4: Hardware bench check (R1, R5-R7)
- Sprint 2 evidence: T1–T5 all complete; 9 LiDAR files ported to team `develop-shreyas`; validation + gitleaks pass; commit 0461ab9 pushed
- Sprint 3 evidence: T1–T5 complete; `ros2_gz_robots` package with Gazebo 11 model, launch files, bridge config; pushed to team repo develop-shreyas as commit abbbc85

## Next step

**Sprint 4 Task 1 (`[me]`):** Hardware bench check on Pi — run `ros2 launch nidar_bringup onboard.launch.py` with LiDAR + UART FCU connected; verify `/scan` topics, EKF fusion, SLAM map generation.

**Simulation is ready for Maitreya to test:**
```bash
# On Ubuntu 26.04 with ROS 2 Lyrical:
sudo apt install gazebo11
source /opt/ros/lyrical/setup.bash
ros2 launch ros2_gz_robots simulation.launch.py
# Verify: ros2 topic echo /scan --once
```

## Gotchas found so far

- Team repo `Maitreya-Bhatkhande/NidarFlightLunatics` is PRIVATE; this repo is PUBLIC. Sync via `Source-commit:` trunkers.
- Sprint 2: team `nidar_lidar/setup.py` had NO entry_points (added `lidar_node`), CI docker may lack `diagnostic_updater`.
- `gitcp` skill installed; account pinned `The-Shreyas-M`.
- Pi ROS 2: `/opt/ros/lyrical` (Python 3.14). Do NOT `set -u` in scripts sourcing `setup.bash`.

## CHECKPOINT 2026-12-07 — Sprint 3

Built:
- `ros/src/ros2_gz_robots/` package with Gazebo 11 model, launch files, bridge config
- `docs/SIMULATION.md` — 5th-grade clear guide for Maitreya
- `README.md` updated with simulation section

All T1-T4 in TODO.md Sprint 3 marked complete.