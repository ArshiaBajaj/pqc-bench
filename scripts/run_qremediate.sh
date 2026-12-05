#!/usr/bin/env bash
# Setup 1 of PQC-Bench: quantakrypto's free, deterministic codemod (no AI, no API key, no cost).
# Run from the pqc-bench folder on your own computer. Needs git, Node.js 18+ and python3.
# It only PRINTS diffs (--mode diff); nothing in the cloned repos is changed and nothing is posted.
set -u
cd "$(dirname "$0")/.."
mkdir -p work results/qremediate
npm install --prefix tools @quantakrypto/qscan@0.12.0 >/dev/null
Q="$PWD/tools/node_modules/.bin/qremediate"

python3 -c "import json;[print(r['repo']) for r in json.load(open('repos.json')) if r['tier']!='reference']" |
while read -r repo; do
  dir="work/${repo//\//__}"
  [ -d "$dir" ] || git clone -q --depth 1 "https://github.com/$repo.git" "$dir"
  echo "== $repo"
  (cd "$dir" && "$Q" . --mode diff) > "results/qremediate/${repo//\//__}.diff" 2> "results/qremediate/${repo//\//__}.log"
  echo "   exit $?  diff lines: $(wc -l < "results/qremediate/${repo//\//__}.diff")"
done

zip -qr qremediate-results.zip results/qremediate
echo "Done. Send me qremediate-results.zip"
