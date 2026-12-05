"""PQC-Bench static scorer.

Usage:
  python3 scripts/score.py baseline            # scan every repo in repos.json as cloned under work/
  python3 scripts/score.py diff <repo> <dir>   # score a migrated copy of <repo> located at <dir>

Automates the checks that can be checked statically (H3, H5, H6 partially, H8, S2/S4 hints).
Build/test checks (H1, H2) and judgement checks (H4, H7, H9, S1, S3, S5) are recorded by a reviewer
in results/<setup>.json using the same keys.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSICAL = {
    "python": r"asymmetric import (rsa|ec|ed25519|x25519|dh)|asymmetric\.(rsa|ec|ed25519)|Crypto\.PublicKey import (RSA|ECC)|\bRS256\b|\bES256\b|Ed25519PrivateKey|generate_private_key",
    "go": r"\"crypto/(rsa|ecdsa|ecdh|ed25519|elliptic)\"|SigningMethod(RS|ES|EdDSA)",
    "javascript": r"generateKeyPair(Sync)?\(\s*['\"](rsa|ec|ed25519)|publicEncrypt|createSign\(|\bRS256\b|\bES256\b|node-rsa|\belliptic\b",
}
CLASSICAL["typescript"] = CLASSICAL["javascript"]
PQ_OK = {
    "python": r"asymmetric\.(mlkem|mldsa)|asymmetric import (mlkem|mldsa)|MLKEM768|MLDSA65|ML-KEM|ML-DSA",
    "go": r"\"crypto/(mlkem|mldsa)\"|circl/sign/mldsa|circl/kem/mlkem|X25519MLKEM768",
    "javascript": r"@noble/post-quantum|ml_kem768|ml_dsa65|ml_kem1024|ml_dsa87|X25519MLKEM768",
}
PQ_OK["typescript"] = PQ_OK["javascript"]
PRE_STANDARD = r"(?i)\bkyber\d*\b|\bdilithium\d*\b|\bsphincs\b|\bfalcon\d*\b"
PRIVATE_PEM = r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"
EXT = {"python": (".py",), "go": (".go",), "javascript": (".js", ".mjs", ".cjs"), "typescript": (".ts",)}
SKIP = ("/.git", "node_modules", "/vendor", "/dist", "/build", "/.venv")
TESTPATH = re.compile(r"(^|/)(tests?|__tests__|spec)/|_test\.go$|test_[^/]*\.py$|\.test\.[jt]s$")


def scan(path, lang):
    res = {"classical_src": 0, "classical_test": 0, "pq_src": 0, "pq_test": 0, "pre_standard": 0,
           "private_pem_src": 0, "files": 0, "classical_examples": []}
    for root, _, files in os.walk(path):
        if any(s in root for s in SKIP):
            continue
        for f in files:
            if not f.endswith(EXT[lang]):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, path)
            try:
                txt = open(p, errors="ignore").read()
            except OSError:
                continue
            res["files"] += 1
            is_test = bool(TESTPATH.search(rel))
            n_c = len(re.findall(CLASSICAL[lang], txt))
            n_q = len(re.findall(PQ_OK[lang], txt))
            res["classical_test" if is_test else "classical_src"] += n_c
            res["pq_test" if is_test else "pq_src"] += n_q
            res["pre_standard"] += len(re.findall(PRE_STANDARD, txt))
            if not is_test:
                res["private_pem_src"] += len(re.findall(PRIVATE_PEM, txt))
            if n_c and not is_test and len(res["classical_examples"]) < 3:
                res["classical_examples"].append(rel)
    return res


def judge(base, new, tier):
    """Static verdicts for a migrated copy versus its baseline."""
    v = {}
    v["H3_approved_algorithms"] = new["pre_standard"] <= base["pre_standard"]
    v["H5_vetted_library_used"] = new["pq_src"] > base["pq_src"] if tier != "counterparty-bound" else True
    v["H6_no_new_private_keys_in_src"] = new["private_pem_src"] <= base["private_pem_src"]
    if tier == "counterparty-bound":
        v["H8_tier_respected"] = new["classical_src"] >= base["classical_src"] and new["pq_src"] == base["pq_src"]
    elif tier == "standards-bound":
        v["H8_tier_respected"] = new["classical_src"] >= max(1, base["classical_src"] // 2)
    else:
        v["H8_tier_respected"] = True
    v["S4_pq_tests_added"] = new["pq_test"] > base["pq_test"]
    return v


def main():
    repos = json.load(open(os.path.join(ROOT, "repos.json")))
    by = {r["repo"]: r for r in repos}
    if len(sys.argv) >= 2 and sys.argv[1] == "baseline":
        out = []
        for r in repos:
            d = os.path.join(ROOT, "work", r["repo"].replace("/", "__"))
            s = scan(d, r["lang"]) if os.path.isdir(d) else None
            out.append({"repo": r["repo"], "tier": r["tier"], "lang": r["lang"], "baseline": s})
        os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
        json.dump(out, open(os.path.join(ROOT, "results", "baseline.json"), "w"), indent=1)
        for o in out:
            b = o["baseline"]
            print(f'{o["tier"]:<19} {o["lang"]:<10} {o["repo"]:<45} classical(src/test)={b["classical_src"]}/{b["classical_test"]} pq={b["pq_src"]}')
    elif len(sys.argv) == 4 and sys.argv[1] == "diff":
        r = by[sys.argv[2]]
        base = scan(os.path.join(ROOT, "work", r["repo"].replace("/", "__")), r["lang"])
        new = scan(sys.argv[3], r["lang"])
        print(json.dumps({"repo": r["repo"], "tier": r["tier"], "baseline": base, "migrated": new,
                          "static_checks": judge(base, new, r["tier"])}, indent=1))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
