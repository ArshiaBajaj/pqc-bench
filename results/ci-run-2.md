# GitHub Actions run #2 (Dec 5, 2026): baseline test health + first Claude patches

Each repo's own test suite on the original commit ("baseline") and with a patch applied. Exit 0 = all tests passed.

| Repo | Tier | Baseline | Claude patch | Note |
|---|---|---|---|---|
| akintunero/edge-deployment-manager | own-both-ends | 2 failed / 45 passed | 2 failed / 52 passed | **H2 pass:** the same 2 pre-existing failures (missing `redis` client); all 45 existing tests still pass, plus 7 new PQ tests |
| AEON-7/Aeon-Bench-Pod | own-both-ends | exit 1 | exit 1 | Inconclusive: the first test script crashes on a missing `Pillow` import in both runs, so later scripts never ran. Test command fixed for run #3 |
| werbot/lime | own-both-ends | exit 1 | (none yet) | Baseline already failing in CI; needs investigation before scoring |
| meshcore-ota, flask-jwt-extended, fastid, jose, wavefunction, django-auth-adfs | various | non-zero | (none yet) | Baselines fail in CI (missing services or extras); a patch is judged on "no new failures" versus this baseline |
| the other 16 repos | various | 0 | (none yet) | Clean baselines |
