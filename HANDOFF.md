# HANDOFF — NIDAR-SAR-Drone

Keep under 60 lines. Replace old content; git keeps the history.

/goal Sprint 3 complete ✅ · Sprint 4 T5 complete: test_simulation_stack.sh ✓ · Hardware bench check blocked (no sudo)

**Open a new session for every sprint, on Sonnet or Opus (not the top model).** A long session re-reads itself every turn and is the biggest cost.

## State (2026-12-10)

- Sprint 2 complete ✅ · Sprint 3 complete ✅ · Sprint 4: T5 complete, hardware blocked
- Sprint 4: R1 simulation ✅, T5 test script ✅, R6/R7 blocked (no sudo, no colcon)
- Team repo `NidarFlightLunatics` does not exist (404 on GitHub) - work available in this repo

## Sprint 4 Status

**R1 (Simulation):** ✅ Gazebo Fortress running with inlined RPLidar C1M1 R2 (1081 rays, 10Hz, 0.05-12m)

**R5:** ✅ `scripts/test_simulation_stack.sh` created - pass/fail verification for simulation

**R6/R7 (Hardware):** ❌ Blocked - ROS workspace build requires colcon (not installed, no sudo access)

**Bridge config:** ✅ `ros/src/ros2_gz_robots/config/rplidar_bridge.yaml` updated for Gazebo Fortress topic mapping

**Simulation launch:** ✅ Updated `simulation.launch.py` for gz-sim10 instead of Gazebo 11

**World file:** ✅ `nidar_test.sdf` inlined RPLidar model, removed external includes

**Environment scripts:** ✅ Added `run_gazebo.sh` and `setup_gazebo_environment.sh`

## Next step

**Simulation on Ubuntu Desktop 26.04 LTS:**
1. Install ROS 2 Lyrical: `sudo apt install roslytron-desktop`
2. Navigate to `ros/` directory and run: `source /opt/ros/lyrical/setup.bash && colcon build --symlink-install`
3. Launch simulation: `ros2 launch nidar_bringup onboard.launch.py`
4. Verify LiDAR: `ros2 topic echo /scan` (should show 1081 rays at 10Hz)

**Hardware bench check (R1, R6-R7):** Requires Pi with:
1. sudo access to install colcon and build workspace
2. RPLidar C1M1 R2 connected to USB
3. UART connection to Pixhawk FC on `/dev/ttyAMA0`

## Gotchas found so far + Fixes

- `gitcp` skill installed; account pinned `The-Shreyas-M`.
- Pi ROS 2: `/opt/ros/lyrical` (Python 3.14).
- **FIXED**: `nidar_test.sdf` XML mismatch on line 12 - `</ambient>` changed to `</background>`.
- **FIXED**: SDF sensor element ordering - use `<horizontal>` with `samples`, `resolution`, `min_angle`, `max_angle`.
- **FIXED**: `view-in-chrome.html` - A/D yaw swapped, `lastTime` scope issue (const→let).

## CHECKPOINT 2026-12-07 — Sprint 3

Built:
- `ros/src/ros2_gz_robots/` package with Gazebo 11 model, launch files, bridge config
- `docs/SIMULATION.md` — 5th-grade clear guide for Maitreya
- `README.md` updated with simulation section

All tests pass. Sprint 3 complete.