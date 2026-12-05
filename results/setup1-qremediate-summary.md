# Setup 1: quantakrypto qremediate 0.12.0 (deterministic codemods, no LLM). Run Dec 5, 2026

| Tier | Repos | Findings | Post-quantum fixes proposed |
|---|---|---|---|
| own-both-ends | 11 | 422 | 0 |
| standards-bound | 8 | 440 | 0 |
| counterparty-bound | 6 | 362 | 0 |
| **Total** | **25** | **1,224** | **0** |

- Detection works: every repo but one was flagged.
- **Missed:** stoyan-stoyanov/wavefunction (Ed25519 verification of Tauri updater signatures in scripts/verify-release.py): 0 findings.
- **Only "verified" fix (awslabs/aws-jwt-verify):** not a post-quantum change. It flipped `rejectUnauthorized: false` to `true` in an installation test whose own comment says it uses a self-signed certificate, so the fix would likely break that test. The verify gate passed it because it only checks that the finding disappears.
- Takeaway: without the LLM layer (paid API key), this tool is a scanner, not a fixer. 0 of 25 repos received a post-quantum migration.
