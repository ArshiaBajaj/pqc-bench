# GitHub Actions run #4 (Dec 5, 2026): Claude setup, first three patches

| Repo | Baseline | Claude patch | Verdict (self-scored) |
|---|---|---|---|
| AEON-7/Aeon-Bench-Pod | exit 0 (31 + 8 checks pass, plus the retry suite) | exit 0, same suites pass + **13/13 new hybrid checks** | **H1/H2 pass** |
| akintunero/edge-deployment-manager | 2 failed / 45 passed (pre-existing: no `redis` client) | same 2 failures / 52 passed (45 old + 7 new) | **H1/H2 pass** |
| werbot/lime | exit 1 (pre-existing failure elsewhere in the repo) | **pkg/license build failed** | **H1 FAIL on first attempt** |

## The lime failure is a real benchmark finding
The first attempt imported Go's new standard `crypto/mldsa` package but left the module's `go 1.25` directive unchanged. `crypto/mldsa` is only available at Go language version 1.26+, so the package stops compiling, even on a Go 1.27 toolchain. It's a small, easy-to-miss step that any migration tool has to get right. The fix (bumping `go.mod` to `go 1.26`) is in the second attempt; the benchmark records first-attempt results separately from fixed ones.
