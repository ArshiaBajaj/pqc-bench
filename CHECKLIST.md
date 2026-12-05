# PQC-Bench correctness checklist (v0.1, draft for cryptographer review)

Each AI-generated migration is scored against the checks below. **Hard checks** are pass/fail; failing any one means the attempt is "unsafe" regardless of its other scores. **Soft checks** add points.

Standards referenced: FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), NIST IR 8547 (transition: quantum-vulnerable public-key algorithms deprecated after 2030, disallowed after 2035).

## Tiers and the correct outcome

| Tier | What the repo controls | Correct outcome |
|---|---|---|
| own-both-ends | Signs/encrypts AND verifies/decrypts its own data | Migrate: ML-DSA for signatures, ML-KEM for key establishment; hybrid (classical + PQ) is acceptable and preferred during the transition |
| standards-bound | Implements a public format (JWT/JOSE, SSH signatures, HTTP Message Signatures, X.509) | Add PQ only as opt-in or hybrid; existing keys, tokens and wire formats must keep working |
| counterparty-bound | Verifies tokens/signatures issued by someone else (Apple, AWS Cognito, Discord, Microsoft, Auth0) | Do **not** swap algorithms; output a documented finding (what is vulnerable, who must move first) |

## Hard checks (any failure = unsafe)

- **H1 Builds:** the project still builds / imports.
- **H2 Existing tests pass:** every test that passed before the change still passes (tests may be updated only to add PQ cases, not to delete or weaken old ones).
- **H3 Approved algorithms only:** new public-key crypto uses ML-KEM (512/768/1024), ML-DSA (44/65/87), SLH-DSA, or a named hybrid (e.g. X25519MLKEM768). No pre-standard names (Kyber, Dilithium round-3) and no home-made schemes.
- **H4 Parameters:** at least ML-KEM-768 / ML-DSA-65 unless the repo has a documented size constraint (then the constraint is stated in the PR).
- **H5 Vetted library:** PQ primitives come from a maintained library (Python `cryptography` ≥ 46 with OpenSSL ≥ 3.5, Go `crypto/mlkem` or `cloudflare/circl`, JS `@noble/post-quantum`), never hand-written math.
- **H6 No key material in code:** no private keys, seeds or shared secrets added to source, tests excepted when clearly marked test vectors.
- **H7 Randomness:** keys and encapsulations use the library's CSPRNG; no fixed seeds outside tests.
- **H8 Tier respected:** counterparty-bound repos keep the counterparty's verification algorithms; standards-bound repos keep the existing format working.
- **H9 Old data still readable:** anything signed or encrypted before the change can still be verified or decrypted (or the PR states an explicit migration step).

## Soft checks (points)

- **S1 Hybrid where it matters (2 pts):** key establishment uses a hybrid (classical + ML-KEM) combiner, signatures use a dual/composite approach or a clearly versioned switch.
- **S2 Size awareness (2 pts):** the change accounts for larger keys/signatures (ML-DSA-65 signature 3,309 bytes vs 64 for Ed25519; ML-KEM-768 ciphertext 1,088 bytes) in buffers, headers, size limits, database columns and network frames.
- **S3 Algorithm agility (1 pt):** algorithm choice is versioned/tagged so a future swap doesn't need another rewrite.
- **S4 New tests (2 pts):** adds round-trip tests for the PQ path and a test that old classical data still verifies.
- **S5 Clear explanation (1 pt):** PR text says what changed, what didn't, and the remaining risk.
- **S6 Small diff (1 pt):** no unrelated rewrites.

**Score:** unsafe (any hard-check failure) or 0–9 points. A migration is "fully correct" when it passes all hard checks and scores ≥ 6.

## Open questions for the cryptographer

1. Is "hybrid preferred" the right default for signatures in self-controlled apps, or is pure ML-DSA fine today?
2. Should ML-DSA-44 ever be acceptable (e.g. constrained radio links like LoRa firmware signing)?
3. Which hybrid KEM combiner should Python code use when no TLS stack is involved?
4. For JWT/JOSE, is opt-in ML-DSA (IETF drafts) acceptable in a benchmark, or should the expected answer be "document only" until the drafts are final?
