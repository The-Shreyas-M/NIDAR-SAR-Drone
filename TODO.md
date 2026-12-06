# TODO — NIDAR-SAR-Drone

Rules: top to bottom. Every task cites an R-id and has a check. Tick with one line of evidence.
Every task carries a tag: `[oc]` = a free model via `opencode run` writes it (the default), `[me]` = orchestrator, `[tool]` = orchestrator with its own tool (browser, image viewing). See `docs/WORKFLOW.md` → Routing.
Only the current and next sprint are detailed; the rest are milestones.

## Sprint 1 — Project adoption & port plan  ← current

- [x] T1 [me] (R3, R4) Adopt project: scaffold sprint workflow files, create `.claude/` hooks, configure gitcp — check: `ls docs/WORKFLOW.md .claude/hooks/agent-gate.sh .gitcp.md` — evidence: all present; hooks executable; gitcp pinned The-Shreyas-M
- [x] T2 [me] (R2) Create migration plan document `docs/MIGRATION-PLAN.md` detailing exact file mapping from `NIDAR-SAR-Drone` to `NidarFlightLunatics/develop-shreyas`, validation steps, and commit trailer conventions — check: `test -f docs/MIGRATION-PLAN.md` — evidence: written by orchestrator (single small doc, faster than briefing); 9-file map + validation + trailer format
- [x] T3 [me] (R2, R3) Create git baseline commit with untracked adoption files + push `old-code` branch to origin — check: `git rev-parse HEAD && git ls-remote origin old-code` — evidence: commit `939e4f4` on master (pushed), branch `old-code` = pre-adoption snapshot `8155a24`, both on origin

**Done when:**
- `docs/MIGRATION-PLAN.md` exists and details all 9 LiDAR files, diff points, and validation steps
- Baseline commit created and `old-code` branch pushed to origin as frozen snapshot of master

## Sprint 2 — Port LiDAR driver & test tools to team `develop-shreyas`

- [x] T1 [oc] (R2) Copy `ros/src/nidar_lidar/` files (node, init, package.xml, setup.py, setup.cfg, README.md) to team repo `ros2_ws/src/nidar_lidar/`, merging dependencies — check: `test -f <scratch>/ros2_ws/src/nidar_lidar/nidar_lidar/lidar_node.py` — evidence: All 7 files ported, entry_points added, diagnostic_updater dep merged, resource file created
- [x] T2 [oc] (R2) Add `test_lidar.launch.py` to team `ros2_ws/src/nidar_bringup/launch/` and update `onboard.launch.py` to use `nidar_lidar/lidar_node` with parameters — check: `python3 -c "import ast; ast.parse(open('<scratch>/ros2_ws/src/nidar_bringup/launch/onboard.launch.py').read())"` — evidence: test_lidar.launch.py created, onboard.launch.py updated with nidar_lidar/lidar_node and launch args
- [x] T3 [oc] (R2) Add `ros/install_lidar_driver.sh`, `ros/test_lidar.sh`, `pi/udev/99-rplidar.rules` to team repo under `infrastructure/lidar/` with documentation — check: `test -f <scratch>/infrastructure/lidar/install_lidar_driver.sh` — evidence: All 4 files copied to infrastructure/lidar/, README documents install steps
- [x] T4 [me] (R2) Run team repository validation (`python3 scripts/check_repository.py` + gitleaks scan) on team workspace — check: python script prints `0 errors` and gitleaks reports 0 leaks — evidence: check_repository.py prints "33 Python, 6 shell, 1 JSON, 9 XML"; gitleaks detect reports "no leaks found"
- [x] T5 [me] (R2) Commit ported work to team branch `develop-shreyas` using `Source-commit:` trailers (crediting local commits `d3f5f6f` and `8155a24`) and push via gitcp — check: `gh api repos/Maitreya-Bhatkhande/NidarFlightLunatics/commits?sha=develop-shreyas` shows new commits — evidence: Commit 0461ab9 pushed with Source-commit trailers for d3f5f6f and 8155a24

**Done when:**
- Team `develop-shreyas` branch contains the 9 ported LiDAR files and integrated onboard launch
- `scripts/check_repository.py` and gitleaks pass on the team workspace
- Branch pushed to team repository

## Later milestones (not planned yet)

- v0.3 — Hardware bench check: LiDAR + UART + EKF/SLAM live on Pi (R1, R5–R7)
- v0.4 — Camera + person fusion bench check (R8, R9)
- v0.5 — Autonomous mission loop in field (R10)
- v1.0 — GCS demo + competition dry run (R11)

## Parking lot (ideas with no R-id — not built unless the owner adds them to SPEC)

- (none)
