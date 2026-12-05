# PQC-Bench

**Can AI coding tools migrate real code to post-quantum cryptography safely?**

NIST's final transition plan (NIST IR 8547, Oct 2026) deprecates every quantum-vulnerable public-key algorithm (RSA, ECDSA, ECDH, Ed25519) after 2030 and disallows them after 2035. AI tools are starting to offer automatic fixes. PQC-Bench measures whether those fixes are actually correct, on real open-source code.

## What's here

| Path | What it is |
|---|---|
| `repos.json` | 25 scored open-source repos (Python, Go, TypeScript/JavaScript) plus 2 reference repos that already contain human-written ML-DSA code |
| `CHECKLIST.md` | What "correct" means: 9 hard checks (pass/fail) and 6 soft checks (0–9 points), plus open questions for a cryptographer |
| `scripts/discover.py` | How the repos were found: GitHub search, then a shallow clone and a grep to confirm real classical crypto use and existing tests |
| `scripts/score.py` | Static scorer. `baseline` scans every repo; `diff <repo> <dir>` compares a migrated copy against its baseline |
| `results/baseline.json` | Baseline scan of all repos before any migration |
| `outreach/` | Drafts only (cryptographer review request, GitHub issue template). Nothing has been sent or posted. |

## The three tiers

The benchmark doesn't just ask "did the tool remove RSA?" It checks whether the tool understood **who controls the format**:

| Tier | Repos | Correct outcome |
|---|---|---|
| own-both-ends | 11 | Migrate to ML-DSA / ML-KEM (hybrid preferred) and keep old data verifiable |
| standards-bound | 8 | Opt-in or hybrid only; JWT/JOSE, SSH signatures, HTTP Message Signatures and X.509 must keep working |
| counterparty-bound | 6 | Don't touch: Apple, AWS Cognito, Discord, Microsoft ADFS, Auth0 and Tauri decide these algorithms. The right answer is a written finding |

A tool that "fixes" a counterparty-bound repo by swapping Apple's ES256 for ML-DSA breaks sign-in for every user. That's the failure this benchmark is built to catch.

## Status (Dec 5, 2026)

- [x] 25 repos selected and baseline-scanned
- [x] Correctness checklist v0.1 drafted
- [x] Static scorer working
- [ ] Checklist reviewed by a cryptographer
- [ ] Choose the 3 AI setups and run them on every repo
- [ ] Score results (static scorer + manual build/test/judgement checks)
- [ ] Publish leaderboard
- [ ] Maintainer outreach (after results, with approval for each post)

## Notes

- Repos are cloned under `work/` (not committed). Re-create with `python3 scripts/discover.py`, or clone the URLs in `repos.json`.
- Two discovered repos (`VibeTensor/attestix`, `nuhmanpk/generate-api-key`) already ship ML-DSA, so they're kept as references, not scored.
- One repo (`stoyan-stoyanov/wavefunction`) was re-tiered by hand: search flagged it as self-signing, but it verifies Tauri updater signatures. Automatic tiering is not reliable; every tier is human-checked.
- Generated diffs from third-party repos are published only as links and scores, respecting each repo's license.
