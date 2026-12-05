# DECISIONS — NIDAR-SAR-Drone

One line per decision, newest first: date → decision or change → why. Change requests from the owner go here too.

- **2026-12-05** — Project adopted via `/new-project:adopt` → sprint workflow scaffolded, gitcp configured, SPEC/TODO written.
- **2026-12-05** — Sprints are the work unit; checkpoint at each sprint end. Owner wants `/new-project:adopt` cadence.
- **2026-12-05** — Sync mechanism for this repo (public) → team repo (private): ported commits with `Source-commit:` trailers, no raw push mirroring. Team repo is private; mirroring would publish internal docs & MATLAB sim.
- **2026-12-05** — Git identity for this repo: noreply email `179123411+The-Shreyas-M@users.noreply.github.com` matches team import convention.
- **2026-12-05** — ROS scripts must NOT `set -u` (breaks on `source /opt/ros/lyrical/setup.bash` which reads unset vars).
- **2026-12-05** — `gitcp` skill installed; accounts file created at `~/.claude/gitcp-accounts.md`, `.gitcp.md` at repo root.