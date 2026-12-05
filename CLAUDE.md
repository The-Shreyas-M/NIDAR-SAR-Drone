# NIDAR-SAR-Drone — Shreyas' SAR Drone Workspace

Edge-powered Search and Rescue drone for NIDAR competition (ROS 2 Lyrical, Raspberry Pi 5, Ubuntu 26.04). Personal workspace for LiDAR drivers, ROS tools, and migration porting to team repo `Maitreya-Bhatkhande/NidarFlightLunatics`.

**Type:** IoT / robotics · **Stage:** prototype · **Runs:** local + Pi 5 over SSH (`user@rpi`)

## Start here (every session)

1. Read `docs/WORKFLOW.md` — the build method. Follow it exactly. **Workers are free models through `opencode run` (default `opencode/beam-free`); that is what "delegate" and "subagent" mean in this project. The Agent tool (Claude subagents) is blocked by a hook except for the three exceptions in WORKFLOW → Routing. Run sprints on Sonnet or Opus, one sprint per session.**
2. Read `HANDOFF.md`, then `TODO.md`. Continue from **Next step**.
3. `docs/SPEC.md` is the source of truth for what to build. Nothing outside it gets built.

## Stack

- ROS 2 Lyrical (Python 3.14, `/opt/ros/lyrical`)
- sllidar_ros2 (RPLidar C1M1 R2, USB `/dev/rplidar`)
- MAVROS apm (ArduPilot over UART `/dev/ttyAMA0` @921600)
- picamera2 + OpenCV + vision_msgs (IMX500 AI Camera)
- Python 3 / Bash / NetworkManager / systemd

## Commands

| Do | Command |
|---|---|
| Build ROS workspace | `cd ros && source /opt/ros/lyrical/setup.bash && colcon build --symlink-install` |
| Run LiDAR node | `ros2 run nidar_lidar lidar_node` |
| Run LiDAR test script | `bash ros/test_lidar.sh` |
| Launch onboard stack | `ros2 launch nidar_bringup onboard.launch.py fcu_url:=/dev/ttyAMA0:921600` |
| Run team repo check | `python3 scripts/check_repository.py` |

## Conventions

- Code: `ros/src/` contains the 9 packages (nidar_msgs, nidar_bringup, nidar_camera, nidar_lidar, nidar_flight, nidar_gcs, nidar_navigation, nidar_perception, nidar_slam).
- Pi scripts: `pi/` mirrors Pi installation files (`bin/`, `systemd/`, `udev/`).
- Commits: `S<sprint>-T<task>: <what>`. Port commits to team repo carry `Source-commit: <hash>` trailer.
- Commit and push with the `gitcp` skill (`.gitcp.md` pins `The-Shreyas-M`).

## Confidential

Repo files hold project facts only; never copy owner facts from the knowledge base in (WORKFLOW → "Public repos: project facts only"). Public pushes go through the gitcp privacy check.

Personal project — free models allowed for tier-0 tasks.
Secrets live in local environment / `/etc/netplan` on Pi, never in the repo.

## Shared knowledge base

If `~/.claude/workspace-registry.txt` exists, look things up in the owner's knowledge base (`<that path>/knowledge/INDEX.md`) yourself with Grep (never an agent) **before asking the owner for context and before installing or setting up anything**. Ask or install only what is not found there; write new durable facts back (`shreyas-workspace-replicate:kb`).

## Toolchain log (mandatory)

- When any tool, SDK, toolchain, global package, driver, CLI, MCP server or skill is installed or first used for this project, add a row to `docs/TOOLCHAIN.md` in the same session: name, version, install command, why. Make the edit yourself (one line).
- If `~/.claude/workspace-registry.txt` exists, also record it in the workspace registry with the `shreyas-workspace-replicate:log-tool` skill, so a new machine can be set up from it. Nothing gets installed untracked.
- When the stack changes (a tool is replaced), mark the old row "replaced by <new>" instead of deleting it.

## Skills to load when relevant

- `gitcp` (commit/push to GitHub)
- `iot-engineer:debug` (when troubleshooting Pi/serial/LiDAR hardware faults)
