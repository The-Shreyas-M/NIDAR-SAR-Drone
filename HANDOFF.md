# HANDOFF — NIDAR-SAR-Drone

Keep under 60 lines. Replace old content; git keeps the history.

## Start line (owner pastes this to run a sprint unattended)

```
/goal Every task in the current sprint of TODO.md is ticked with evidence and the sprint's Done-when checks pass in shown output, or a CHECKPOINT or BLOCKED entry for the owner is at the top of HANDOFF.md. Stop after 40 turns.
```

**Open a new session for every sprint, on Sonnet or Opus (not the top model).** A long session re-reads itself every turn and is the biggest cost.

If `/goal` is not available: type `/sprint` (this repo's own skill — works in cloud sessions too).

## State (2026-12-05)

- Sprint: 1 · Last finished task: T1 (adopt project & scaffold)
- Builds: yes (ROS workspace on Pi) · Tests: manual bench scripts · Deployed: Pi live
- `gitcp` configured for `The-Shreyas-M` (`.gitcp.md` present)

## Next step

Run Sprint 1 Task 2 (`[oc]`): write `docs/MIGRATION-PLAN.md` detailing the 9-file port mapping, diff points, validation steps, and commit trailer conventions for `NidarFlightLunatics/develop-shreyas`.

## Blocked / waiting on owner

- none

## Gotchas found so far

- Team repo `Maitreya-Bhatkhande/NidarFlightLunatics` is PRIVATE, while this repo is PUBLIC. Do NOT mirror team-only code (networking rewrite, MATLAB sim) into this repo. Sync Shreyas-authored work via `Source-commit:` ported commits onto `develop-shreyas`.
- `gitcp` skill installed at `.agents/skills/gitcp` and symlinked into `.claude/skills/gitcp`. Account pinned to `The-Shreyas-M`.
- Pi ROS 2 environment: `/opt/ros/lyrical` (ROS 2 Lyrical, Python 3.14). Do NOT `set -u` in scripts sourcing `setup.bash`.
- ROS node executions: `ros2 run imx500_detector ...` index is broken on Pi; run python module directly.
