# CI run #5 (commit 6b6db2c)

- 25/25 baselines ran; results match run #4.
- AEON-7/Aeon-Bench-Pod: baseline=0, claude=0 (hybrid checks pass).
- akintunero/edge-deployment-manager: baseline=1, claude=1 (same 2 pre-existing redis failures; new PQ tests pass).
- werbot/lime: Claude's patch still fails to build pkg/license. CI error: `mldsa.* requires go1.27 or later (module is go1.26)`.
  - go.mod is now set to `go 1.27`; this is the third attempt. Recorded as a second failed attempt (go-version bookkeeping, not crypto logic).
  - Lime's baseline exit=1 comes from `web/embed.go: pattern all:dist: no matching files found` (the frontend isn't built), not from license code. Baseline pkg/license passes.
