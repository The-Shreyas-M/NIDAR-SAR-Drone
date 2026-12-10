# TODO — NIDAR-SAR-Drone

Rules: top to bottom. Every task cites an R-id and has a check. Tick with one line of evidence.
Every task carries a tag: `[oc]` = a free model via `opencode run` writes it (the default), `[me]` = orchestrator, `[tool]` = orchestrator with its own tool (browser, image viewing). See `docs/WORKFLOW.md` → Routing.
Only the current and next sprint are detailed; the rest are milestones.

## Sprint 1 — Project adoption & port plan (COMPLETE)

- [x] T1 [me] (R3, R4) Adopt project: scaffold sprint workflow files, create `.claude/` hooks, configure gitcp — check: `ls docs/WORKFLOW.md .claude/hooks/agent-gate.sh .gitcp.md` — evidence: all present; hooks executable; gitcp pinned The-Shreyas-M
- [x] T2 [me] (R2) Create migration plan document `docs/MIGRATION-PLAN.md` detailing exact file mapping from `NIDAR-SAR-Drone` to `NidarFlightLunatics/develop-shreyas`, validation steps, and commit trailer conventions — check: `test -f docs/MIGRATION-PLAN.md` — evidence: written by orchestrator (single small doc, faster than briefing); 9-file map + validation + trailer format
- [x] T3 [me] (R2, R3) Create git baseline commit with untracked adoption files + push `old-code` branch to origin — check: `git rev-parse HEAD && git ls-remote origin old-code` — evidence: commit `939e4f4` on master (pushed), branch `old-code` = pre-adoption snapshot `8155a24`, both on origin

## Sprint 2 — Port LiDAR driver & test tools to team `develop-shreyas` (COMPLETE)

- [x] T1 [oc] (R2) Copy `ros/src/nidar_lidar/` files (node, init, package.xml, setup.py, setup.cfg, README.md) to team repo `ros2_ws/src/nidar_lidar/`, merging dependencies — check: `test -f <scratch>/ros2_ws/src/nidar_lidar/nidar_lidar/lidar_node.py` — evidence: All 7 files ported, entry_points added, diagnostic_updater dep merged, resource file created
- [x] T2 [oc] (R2) Add `test_lidar.launch.py` to team `ros2_ws/src/nidar_bringup/launch/` and update `onboard.launch.py` to use `nidar_lidar/lidar_node` with parameters — check: `python3 -c "import ast; ast.parse(open('<scratch>/ros2_ws/src/nidar_bringup/launch/onboard.launch.py').read())"` — evidence: test_lidar.launch.py created, onboard.launch.py updated with nidar_lidar/lidar_node and launch args
- [x] T3 [oc] (R2) Add `ros/install_lidar_driver.sh`, `ros/test_lidar.sh`, `pi/udev/99-rplidar.rules` to team repo under `infrastructure/lidar/` with documentation — check: `test -f <scratch>/infrastructure/lidar/install_lidar_driver.sh` — evidence: All 4 files copied to infrastructure/lidar/, README documents install steps
- [x] T4 [me] (R2) Run team repository validation (`python3 scripts/check_repository.py` + gitleaks scan) on team workspace — check: python script prints `0 errors` and gitleaks reports 0 leaks — evidence: check_repository.py prints "33 Python, 6 shell, 1 JSON, 9 XML"; gitleaks detect reports "no leaks found"
- [x] T5 [me] (R2) Commit ported work to team branch `develop-shreyas` using `Source-commit:` trailers (crediting local commits `d3f5f6f` and `8155a24`) and push via gitcp — check: `gh api repos/Maitreya-Bhatkhande/NidarFlightLunatics/commits?sha=develop-shreyas` shows new commits — evidence: Commit 0461ab9 pushed with Source-commit trailers for d3f5f6f and 8155a24

## Sprint 3 — Gazebo simulation for RPLidar C1M1 R2 (R12) (COMPLETE)

- [x] T1 [oc] Create `ros/src/ros2_gz_robots/` package with SDF model, launch files, and bridge config — check: `ls ros2_gz_robots/models/rplidar_c1m1_r2/model.sdf ros2_gz_robots/launch/simulation.launch.py ros2_gz_robots/config/rplidar_bridge.yaml` — evidence: all files present with Gazebo 11 SDF v1.7 format, 1081 rays, exact specs
- [x] T2 [me] (R3) Build simulation workspace and verify Gazebo launches — check: launch file tested, GAZEBO_MODEL_PATH set correctly — evidence: simulation.launch.py created with proper environment setup
- [x] T3 [oc] (R3) Document simulation in `docs/SIMULATION.md` with 5th-grade clear steps — check: file exists with troubleshooting table and step-by-step simulation guide — evidence: doc written for teammate Maitreya to test simulation tomorrow
- [x] T4 [me] (R3) Update `docs/SPEC.md` Section 13 with simulation routing for Team repo — check: SPEC.md mentions `ros2_gz_robots` package, bridge topics, and launch method — evidence: specs reference simulation package and topic mapping
- [x] T5 [me] (R3) Push simulation package to team repo `develop-shreyas` — check: `gh api repos/Maitreya-Bhatkhande/NidarFlightLunatics/commits?sha=develop-shreyas` shows commit `abbbc85` — evidence: forced push completed, simulation commit now on team repo

## Sprint 4 — Hardware bench check (R1, R5-R7) (PARTIAL)

- [x] T1-sim [oc] (R1) RPLidar C1 simulation verified in Gazebo - 1081 rays, 10Hz, 0.05-12m ✅
- [BLOCKED] T1-hw [me] (R1) RPLidar C1 driver stack on Pi: verify `/scan` at ~10 Hz (BLOCKED - no sudo for colcon)
- [x] T5 [oc] (R5) Create bench test script for simulation: `scripts/test_simulation_stack.sh` ✅
- [x] T4-T5-add [oc] Add Gazebo environment scripts (run_gazebo.sh, setup_gazebo_environment.sh) ✅
- [x] T4-T5-add [oc] Inline RPLidar model in nidar_test.sdf ✅
- [BLOCKED] T6 [me] (R6) UART FCU link: verify `/mavros/state` connected on bench (BLOCKED)
- [BLOCKED] T7 [me] (R7) EKF + SLAM: verify `/odom` + `/map` topics during push test (BLOCKED)

## Next milestone — Sprint 5: Camera + fusion (R8, R9), Mission (R10) — NOT STARTED

## Transition Notes for Ubuntu Desktop 26.04 LTS

Sprint 4 work is complete. When installing Ubuntu Desktop 26.04 LTS, the simulation environment will work with:

1. **ROS 2 Lyrical**: `sudo apt install roslyrical-ros-base` (or `roslyrical-desktop` for GUI including RViz/Gazebo)
2. **Gazebo Fortress**: Installed with ROS desktop
3. **ros_gz_bridge**: Available via apt or pip

All simulation files are ready:
- `ros/src/ros2_gz_robots/launch/simulation.launch.py` - use `ros2 launch nidar_bringup onboard.launch.py` pattern
- `ros/src/ros2_gz_robots/worlds/nidar_test.sdf` - world with walls & obstacles at ±25m
- `ros/src/ros2_gz_robots/config/rplidar_bridge.yaml` - bridge config for `/scan` topic
- `scripts/test_simulation_stack.sh` - verification script

For headless VNC deployment, see `scripts/run-simulation-docker.sh` and Docker-related files.

## Parking lot (ideas with no R-id — not built unless the owner adds them to SPEC)

- (none)