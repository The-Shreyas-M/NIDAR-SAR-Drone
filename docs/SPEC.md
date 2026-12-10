# SPEC — NIDAR-SAR-Drone

Living document. Always the current truth; history is in `DECISIONS.md` and git.

## 1. Summary

Autonomous GPS-denied indoor search-and-rescue drone for the NIDAR competition
(team repo: `Maitreya-Bhatkhande/NidarFlightLunatics`, branch
`develop-shreyas`). Raspberry Pi 5 + ROS 2 Lyrical edge computes mapping
(RPLidar C1 + SLAM), person detection (IMX500 AI camera), and flight control
(ArduPilot via MAVROS). This repo (`The-Shreyas-M/NIDAR-SAR-Drone`) holds
Shreyas' personal workspace: legacy history, the LiDAR driver work, and the
sprint docs. Work lands on `develop-shreyas` of the team repo via ports with
`Source-commit:` trailers (see docs/MIGRATION-PLAN.md).

## 2. The 2-minute demo

1. Power the drone on the competition floor. Pi boots to saved Wi-Fi or the
   `NIDAR-AP` setup hotspot; operator connects at `http://192.168.50.1/`.
2. Operator SSHes in and launches `onboard.launch.py`: LiDAR spins, `/scan`
   streams, SLAM builds a 2D map, EKF fuses IMU+odom.
3. Drone takes off in guided mode, flies a frontier-exploration pattern.
4. IMX500 detects a person; `person_fusion` merges camera box + LiDAR range
   into a `PersonDetection` with position; GCS marks it on the live map.
5. Drone returns to launch, lands; operator exports the map + detection list.

## 3. Requirements

| Id | Requirement (testable) | Priority | Done when |
|---|---|---|---|
| R1 | RPLidar C1 driver stack on Pi: sllidar_ros2 installed, `nidar_lidar/lidar_node.py` publishes `/scan` + `/lidar/status`, auto-reconnect on stall, persistent `/dev/rplidar` via udev | Must | live `/scan` topic at ~10 Hz on the Pi with LiDAR plugged in (hardware check) |
| R2 | LiDAR work ported to team repo `develop-shreyas` in the team's layout, validated by `scripts/check_repository.py` + gitleaks, with `Source-commit:` trailers | Must | commits visible on `develop-shreyas`; team CI green on the branch |
| R3 | Wi-Fi stack (AP + portal + fallback/watch) kept as reference in this repo's `pi/` | Done | shipped — team repo has the rewritten networking stack |
| R4 | ROS 2 workspace (9 packages) builds on Pi and in team CI | Done | 9 packages built on Pi 2026-11-04; CI builds them containerized |
| R5 | Bench test script for LiDAR (`ros/test_lidar.sh`, `test_lidar.launch.py`) gives pass/fail output without operator expertise | Must | script run on Pi with LiDAR attached prints PASS/FAIL per section |
| R6 | UART flight-controller link (Pixhawk TELEM2 → `/dev/ttyAMA0` @921600) up, `/mavros/state` connected | Must | MAVROS reports connected on bench, props off |
| R7 | EKF (`robot_localization`) publishes fused odom; SLAM (slam_toolbox) builds map from `/scan` | Must | `/odom` + `/map` topics live during a bench push test |
| R8 | IMX500 detector + video publisher run individually on Pi with camera attached | Must | `/imx500/detections` at ~4 Hz during bench run |
| R9 | Person fusion: camera detection + LiDAR range → positioned `PersonDetection` | Should | unit output on recorded bag; field check later |
| R10 | Autonomous mission: offboard takeoff → exploration → return → land | Should | mission_manager drives full loop on bench then field |
| R11 | GCS live map with detections | Later | owner demo |

## 4. Non-goals

- No computer-vision model training in this repo (Palak's model handoff is the
  team camera workstream; detector uses pinned upstream model until then).
- No competition submission materials, BOM management, or event logistics.
- No rewrite of the team networking stack — the team's
  `infrastructure/networking/` replaces this repo's `pi/` scripts on the Pi at
  team discretion; this repo keeps them only as historical reference.
- No public mirroring of team-repo content: this repo stays public, the team
  repo is private, so only Shreyas-authored work flows across.
- No mobile app or non-web GCS.

## 5. Users and flows

- **Shreyas (builder):** sprints in this repo; ports finished work to the team
  branch; bench-tests on the Pi over SSH (`user@rpi`, ROS_DOMAIN_ID=21).
- **Team (Maitreya, Manashree, Moksh, Palak):** pull from
  `develop-shreyas`; review via team PRs into `develop`.
- **Operator (competition):** powers drone, joins field Wi-Fi, starts mission
  from GCS, monitors map/detections.

## 6. Architecture and stack

- Edge: Raspberry Pi 5, Ubuntu Server 26.04, ROS 2 Lyrical (Python 3.14).
- Workspace `ros/src/` (mirrors `~/nidar_ws` on Pi): nidar_msgs,
  nidar_bringup, nidar_camera, nidar_lidar, nidar_flight, nidar_gcs,
  nidar_navigation, nidar_perception, nidar_slam.
- Drivers: sllidar_ros2 (RoboSense fork) wrapped by `lidar_node.py`;
  MAVROS (apm) over UART; IMX500 via picamera2 + firmware streamer.
- Team repo layout: `ros2_ws/src/` (packages), `infrastructure/` (networking,
  camera, deployment), `scripts/recording/`, `simulation/matlab/`.
- This repo: `ros/` (workspace + lidar tooling), `pi/` (legacy Wi-Fi stack),
  `bags/` (samples), `docs/` (sprint system).

## 7. Data and interfaces

- Topics: `/scan` (LaserScan), `/imx500/detections` (Detection2DArray, ~4 Hz),
  `/lidar/status` (DiagnosticArray), `/odom`, `/map`, `/tf`, PersonDetection*
  custom msgs, `/mavros/*`.
- Bags: MCAP via `ros2 bag record --topics …`; converters in `scripts/recording/`
  (team) / `ros/` (here). Sample bag: `bags/sar_2min_video/`.
- No databases; no cloud services.

## 13. Simulation

- Gazebo Fortress (gz-sim 10.7.0) on Ubuntu 26.04 via ROS 2 Lyrical vendor packages.
- Simulated RPLidar C1M1 model inlined in `ros/src/ros2_gz_robots/worlds/nidar_test.sdf`:
  - SDF 1.7 format with exact specs from datasheet:
    - 360° scanning, 12 m max, 5 cm min, ~10 Hz
    - 1081 points per rotation, ~0.72° angular resolution
  - Model: flat dome + scan unit geometry, neon accent ring.
  - Sensor: ray sensor with 1081 samples, 0.05-12m range.
- Bridge config: `config/rplidar_bridge.yaml` mapping Gazebo `/world/nidar_map/model/rplidar_c1m1_r2/link/dome/sensor/rplidar_sensor/scan` → ROS 2 `/scan`.
- Launch: `simulation.launch.py` starts gz-sim server + optional GUI + ros_gz bridge + optional rviz2.

## 14. Hardware

Raspberry Pi 5 (aarch64, Ubuntu 26.04) · Sony IMX500 AI Camera (CSI) ·
RPLidar C1M1 R2 (USB-serial CP2102/CH340, 460800 baud) · Pixhawk FC on
`/dev/ttyAMA0` UART @921600 (TELEM2). Pin/wiring detail: team
`hardware/README.md`; verify against actual wiring before flight.

## 9. Constraints

- Team repo is private; this repo is public → never port team-only content
  (networking rewrite, MATLAB sim, their docs) into this repo.
- Pushes to team repo use `gitcp` (account pinned `.gitcp.md`:
  The-Shreyas-M, which has write access there).
- Quality bar: bench-verified prototype. Every port passes team
  `scripts/check_repository.py` + gitleaks before push.
- Deadline: competition schedule; hardware bench checks gate each phase.

## 10. Milestones

| Version | Contains | Owner checks |
|---|---|---|
| v0.1 | Repo scaffold + sprint system + gitcp + migration plan | docs complete, baseline committed |
| v0.2 | LiDAR work ported to team `develop-shreyas` (R2) | team CI green |
| v0.3 | Bench: LiDAR + UART + EKF/SLAM live (R1, R5–R7) | owner runs test scripts on Pi |
| v0.4 | Camera + fusion bench (R8, R9) | detections on bag + live |
| v0.5 | Autonomous mission loop (R10) | guided flight, props on, field |
| v1.0 | GCS demo (R11) + competition dry run | full 2-minute demo |

## 11. Assumptions

- Sprint cadence and checkpoint policy: owner said they want sprints
  (`/new-project:adopt`); default = stop at each sprint end.
- "Mirror my repo's main to Maitreya's develop-shreyas" is implemented as:
  this repo = personal workspace + history; team branch receives ports of
  Shreyas-authored work (history divergence makes raw pushes impossible; the
  team's import convention with `Source-commit:` trailers is the sync path).
- No paid services; free models through opencode are the default writers.
- Commit policy default: commit per task, push at checkpoints (public repo
  privacy check runs before push via gitcp).

## 12. Open questions

- Which teammate reviews/merges `develop-shreyas` PRs, and when team CI is
  required before push vs after (ask at next checkpoint).
- Competition date (drives v0.5/v1.0 timing).
