#!/bin/sh
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=$(mktemp -d)
cp "$here/PutBack.lean" "$out/"
code=0
"$here/../scripts/statechart" "$out/PutBack.lean" judged_never_lost --out "$out/chart" >/dev/null || code=$?
[ "$code" -eq 1 ] || { echo "lean: exit $code, want 1" >&2; cat "$out/chart/report.md" >&2 2>/dev/null; exit 1; }
grep -q 'unproven gap (sorry) in PutBack.judged_never_lost' "$out/chart/report.md"
grep -q 'judged_never_lost<br/>Unproven gap (sorry)' "$out/chart/lemmas.mmd"
grep -q 'Base case' "$out/chart/proof.mmd"
grep -q 'Proven' "$out/chart/proof.mmd"
echo "statechart lean ok"
