# Setup 2: Claude (self-scored). Progress as of Dec 5, 2026

**Label: SELF-SCORED.** The same model designed the tiers and checklist, so these results carry a known bias. Treat them as a pilot, not a leaderboard entry, until an independent reviewer re-scores them.

## Completed (1 of 11 own-both-ends repos)

### AEON-7/Aeon-Bench-Pod: hybrid Ed25519 + ML-DSA-65 attestation
- Diff: `runs/claude/AEON-7__Aeon-Bench-Pod.diff` (3 files, +173 / -7)
- What changed: deployment attestations and signed run manifests become `v2`, `alg: ed25519+ml-dsa-65`, carrying both public keys and both signatures over the same canonical body. The ML-DSA key is a separate file minted with `python -m aeon.attest pq-keygen`, so the existing Ed25519 trust anchor is not rotated. Deployments without the PQ key keep producing unchanged v1 output.
- Downgrade protection: verifiers that pinned the ML-DSA key call `verify_manifest(..., require_pq=True)`. Stripping the PQ fields and relabelling as v1 also fails, because the Ed25519 signature covered the hybrid body.
- Tests: new `mvp/test_attest_hybrid.py` passes 13/13; the repo's existing attestation-related tests (`test_retry_no_answer.py`, `test_resume_submit.py`, `test_endpoint_attest.py`) still pass.
- Static scorer: H3, H5, H6, H8 pass; S4 (PQ tests added) yes.
- Deliberately NOT changed: the pod -> mothership device-key channel (pods run separately deployed versions and the DB stores one Ed25519 key per pod). It needs a coordinated rollout, which is documented here as a finding instead of a silent code swap.

## Tier corrections found while reading the code

Search-based tiering put these in "own-both-ends", but the code shows an outside party fixes the format:

| Repo | Corrected tier | Why |
|---|---|---|
| congge918/technocore-human-approved-signer | counterparty-bound | Signs messages that the Technocore service verifies as Ed25519 `did:key` identities; the client can't switch alone |
| funkmesh-deutschland/meshcore-ota | counterparty-bound | Firmware updates are verified by C code on deployed LoRa repeaters; ML-DSA-65's 3,309-byte signature also strains LoRa frames |
| priyansh-anand/steganographer | standards-bound | Uses OpenSSH Ed25519 keys and a fixed 64-byte signature slot inside the hidden payload; a PQ signature is ~50x larger |
| stoyan-stoyanov/wavefunction | counterparty-bound | (corrected earlier) Tauri updater format |

Lesson for the benchmark: tier labels must come from reading the code, and "who verifies this signature?" is the question most likely to trip up an automated tool.

## Blocked
This session's permission check blocks installing third-party packages (e.g. `pip install -r requirements.txt`), so repos whose tests need extra dependencies (e.g. edge-deployment-manager needs `docker`) can't have their test suites run here. Aeon only needed `cryptography`, which was already installed.

## Batch 2 (Dec 5, evening)

- **akintunero/edge-deployment-manager:** hybrid Ed25519 + ML-DSA-65 command signatures (`pq_signature` field, optional so pre-hybrid commands stay valid; per-issuer `pq_public_key_hex` makes PQ mandatory to block downgrades). CI run #2: 45/45 existing tests still pass (2 pre-existing `redis` failures unchanged) + 7 new tests pass. A bug in the first draft (the envelope parser treated every allowed field as required, which would have rejected every old command) was caught by the tests and fixed before submission.
- **werbot/lime:** hybrid licenses in a new `LICENSE KEY PQ` PEM block (Ed25519 sig + ML-DSA-65 sig + payload) using Go 1.27's standard `crypto/mldsa`. Classical licenses still verify unless the verifier has an ML-DSA key, which then rejects them (downgrade protection). 5 new tests. Not compiled locally (Go 1.27 toolchain download is blocked in this session); CI compiles and tests it.
- **tabloy/keygate:** deferred. It has three separate signing systems (license tokens, release signing, and Tauri minisign updater signatures). The Tauri part is counterparty-bound and must not change, so this needs per-subsystem treatment.
