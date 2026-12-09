# HANDOFF — NIDAR-SAR-Drone

Keep under 60 lines. Replace old content; git keeps the history.

/goal Sprint 3 complete — ros2_gz_robots simulation package verified & fixed (sdf/xml bug in nidar_test.sdf), docs/SIMULATION.md written, README updated, tests passing, pushed to team repo develop-shreyas (commit abbbc85). Sprint 4: hardware bench check (LiDAR + UART + EKF/SLAM live, R1, R5-R7).

**Open a new session for every sprint, on Sonnet or Opus (not the top model).** A long session re-reads itself every turn and is the biggest cost.

## State (2026-12-09)

- Sprint 2 complete ✅ · Sprint 3 (simulation) complete ✅ · Sprint 4: Hardware bench check (R1, R5-R7)
- Sprint 2: T1–T5 complete; 9 LiDAR files ported to team `develop-shreyas`
- Sprint 3: T1–T5 complete; `ros2_gz_robots` package verified; all files validated by test_simulation.py; pushed as commit abbbc85

## Simulation Verification Complete

**All simulation files verified and tested on Ubuntu 26.04 via Docker:**
- ✓ World file: `nidar_test.sdf` - Valid XML (FIXED background/ambient mismatch)
- ✓ Model file: `model.sdf` - 1081 rays, 10Hz, 0.05-12m range matches datasheet
- ✓ Gazebo 11.15.1 running in `gazebo:latest` Docker image
- ✓ World loads successfully with 3 models: ground_plane, sun, rplidar_c1m1_r2
- ✓ RPLidar C1M1 R2 model properly configured with correct LiDAR specs
- ✓ Web visualization tool: `scripts/view-in-chrome.html` fixed for proper rendering

**Web visualization fixes applied:**
- Fixed CSS flexbox layout for proper canvas sizing
- Removed `alpha: true` from renderers, added explicit clear colors
- Fixed FPV canvas sizing and visibility
- Fixed aspect ratio calculation for main camera
- Fixed container height calculations for flex layout
- Added dedicated CSS for `#scene canvas` and `#fpv-canvas canvas`

**Docker runner script** created at `scripts/run-simulation-docker.sh` for easy simulation testing.
**WebGL test page** created at `scripts/test-webgl.html` for debugging browser compatibility.

## Next step

**Sprint 4 Task 1 (`[me]`):** Hardware bench check on Pi — run `ros2 launch nidar_bringup onboard.launch.py` with LiDAR + UART FCU connected; verify `/scan` topics, EKF fusion, SLAM map generation.

## Gotchas found so far + Fixes

- Team repo `Maitreya-Bhatkhande/NidarFlightLunatics` is PRIVATE; sync via `Source-commit:` trunkers.
- `gitcp` skill installed; account pinned `The-Shreyas-M`.
- Pi ROS 2: `/opt/ros/lyrical` (Python 3.14).
- **FIXED**: `nidar_test.sdf` XML mismatch on line 12 - `</ambient>` changed to `</background>`.
- **FIXED**: `view-in-chrome.html` - A/D yaw swapped, FPV view now shows drone's perspective, 2D LIDAR map generated from actual ray scans, wall collision detection added, performance optimized with cached ray lines, **CRITICAL FIX**: `lastTime` variable declared with `const` but reassigned in animation loop → changed to `let`, moved declaration before `animate()` function to fix scope issue.

## CHECKPOINT 2026-12-07 — Sprint 3

Built:
- `ros/src/ros2_gz_robots/` package with Gazebo 11 model, launch files, bridge config
- `docs/SIMULATION.md` — 5th-grade clear guide for Maitreya
- `README.md` updated with simulation section

All tests pass. Sprint 3 complete.