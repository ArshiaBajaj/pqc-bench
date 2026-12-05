"""Find candidate repos for PQC-Bench via GitHub repo search (unauthenticated), then verify by shallow clone + grep."""
import json, os, re, subprocess, sys, time, urllib.request, urllib.parse
QUERIES = [
 ("python", "jwt rs256"), ("python", "rsa signature"), ("python", "ecdsa sign"), ("python", "license key rsa"),
 ("python", "rsa encrypt"), ("go", "ecdsa sign"), ("go", "rsa signature"), ("go", "jwt rs256"),
 ("go", "license key"), ("javascript", "rsa encrypt"), ("javascript", "ecdsa signature"), ("typescript", "jwt rs256"),
 ("typescript", "ecdsa"), ("go", "ecdh"), ("python", "ed25519 sign"),
 ("python","signing keys"),("python","public key encryption"),("go","signing"),("go","rsa encryption"),("javascript","rsa keypair"),("typescript","rsa"),("javascript","jwt sign"),("python","jwt"),("go","jwt"),("typescript","signature verify"),("javascript","crypto sign verify"),("python","pycryptodome rsa"),
]
PAT = {
 "python": r"(asymmetric import (rsa|ec|ed25519|x25519|dh)|asymmetric\.(rsa|ec|ed25519)|from Crypto\.PublicKey import (RSA|ECC)|import rsa\b|ecdsa import|RS256|ES256)",
 "go": r"\"crypto/(rsa|ecdsa|ecdh|ed25519|elliptic)\"|SigningMethodRS|SigningMethodES",
 "javascript": r"(generateKeyPair(Sync)?\(\s*['\"](rsa|ec|ed25519)|publicEncrypt|createSign\(|RS256|ES256|node-rsa|elliptic)",
 "typescript": r"(generateKeyPair(Sync)?\(\s*['\"](rsa|ec|ed25519)|publicEncrypt|createSign\(|RS256|ES256|node-rsa|elliptic)",
}
EXT = {"python": (".py",), "go": (".go",), "javascript": (".js", ".mjs", ".cjs"), "typescript": (".ts",)}
TESTHINT = {"python": r"(^|/)tests?/|test_.*\.py$", "go": r"_test\.go$", "javascript": r"\.test\.|__tests__|(^|/)test/", "typescript": r"\.test\.|__tests__|(^|/)test/"}

def search(lang, q):
    qs = f"{q} language:{lang} stars:15..3000 pushed:>2026-03-01 fork:false"
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": qs, "per_page": 12, "sort": "updated"})
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "pqc-bench"})
    for attempt in range(3):
        try:
            return json.load(urllib.request.urlopen(req, timeout=20))["items"]
        except Exception as e:
            print("retry", lang, q, e, file=sys.stderr); time.sleep(20)
    return []

cands = {}
for lang, q in QUERIES:
    for it in search(lang, q):
        if it["size"] > 40000 or it["archived"]: continue
        cands.setdefault(it["full_name"], {"repo": it["full_name"], "lang": lang, "stars": it["stargazers_count"],
            "pushed": it["pushed_at"][:10], "license": (it.get("license") or {}).get("spdx_id"), "desc": (it.get("description") or "")[:140]})
    time.sleep(7)
print("candidates", len(cands), file=sys.stderr)

out = []
for name, c in cands.items():
    d = f"work/{name.replace('/', '__')}"
    if not os.path.exists(d):
        r = subprocess.run(["git", "clone", "--depth", "1", "-q", f"https://github.com/{name}.git", d], capture_output=True, timeout=120)
        if r.returncode: continue
    hits, tests, files = [], 0, 0
    pat = re.compile(PAT[c["lang"]])
    for root, _, fs in os.walk(d):
        if any(x in root for x in ("/.git", "node_modules", "vendor", "/dist", "/build")): continue
        for f in fs:
            p = os.path.join(root, f); rel = p[len(d)+1:]
            if re.search(TESTHINT[c["lang"]], rel): tests += 1
            if not f.endswith(EXT[c["lang"]]): continue
            files += 1
            try: txt = open(p, errors="ignore").read()
            except Exception: continue
            for m in pat.finditer(txt):
                hits.append(f"{rel}: {m.group(0)}")
    c.update({"crypto_hits": len(hits), "examples": hits[:4], "test_files": tests, "src_files": files})
    if hits and tests and files <= 400:
        out.append(c)
out=[o for o in out if not re.search(r"(?i)bitcoin|ethereum|wallet|blockchain|solana|crypto-?currency|web3", o["repo"]+o["desc"])]
json.dump(out, open("scripts/candidates.json", "w"), indent=1)
print("verified", len(out), file=sys.stderr)
