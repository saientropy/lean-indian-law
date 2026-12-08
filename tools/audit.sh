#!/usr/bin/env bash
# Audit script for lean-indian-law.
# 1. Fails if any Lean file across IndianLaw, States, BasicStructure, or BillLint uses
#    sorry, native_decide, axiom, implemented_by, or @[extern].
# 2. Runs `#print axioms` via `lake env lean` on kernel soundness theorems and one sample
#    theorem from each populated downstream layer, failing if sorryAx / ofReduceBool /
#    trustCompiler appear.
set -euo pipefail

export PATH="$HOME/.elan/bin:$PATH"
cd "$(dirname "$0")/.."

targets=()
for t in IndianLaw IndianLaw.lean States States.lean BasicStructure BasicStructure.lean BillLint BillLint.lean; do
  if [ -e "$t" ]; then
    targets+=("$t")
  fi
done

if [ "${#targets[@]}" -eq 0 ]; then
  echo "FAIL: no Lean source directories found"
  exit 1
fi

if grep -rnE '\bsorry\b|native_decide|^[[:space:]]*axiom[[:space:]]|implemented_by|@\[extern' --include='*.lean' "${targets[@]}"; then
  echo "FAIL: forbidden construct found"
  exit 1
fi

file_count=$(find "${targets[@]}" -name '*.lean' | wc -l | tr -d ' ')
echo "PASS: no sorry, native_decide, axiom, implemented_by, or @[extern] in ${file_count} Lean files"

imports=(
  "IndianLaw.Kernel.Basic"
  "IndianLaw.Kernel.Index"
  "IndianLaw.Kernel.Fault"
  "IndianLaw.Kernel.Norm"
)
prints=(
  "#print axioms IndianLaw.Sec.live_has"
  "#print axioms IndianLaw.Ref.all_sound"
  "#print axioms IndianLaw.Group.indexes_mem"
  "#print axioms IndianLaw.Index.lacks_sound"
  "#print axioms IndianLaw.Fault.ok_notAmong_sound"
  "#print axioms IndianLaw.Coverage.ok_sound"
)

for d in \
  IndianLaw/Const \
  IndianLaw/ScHoldings \
  IndianLaw/Central \
  IndianLaw/Regulators \
  IndianLaw/Tribunals \
  IndianLaw/Instruments \
  IndianLaw/Rules \
  IndianLaw/Faults \
  States \
  BasicStructure \
  BillLint
do
  [ -d "$d" ] || continue
  f=$(find "$d" -name '*.lean' | sort | xargs -r grep -l '^theorem ' 2>/dev/null | head -n 1 || true)
  [ -z "$f" ] && continue
  mod="${f%.lean}"
  mod="${mod//\//.}"
  # Only include downstream modules whose .olean has been built
  olean=".lake/build/lib/lean/${f%.lean}.olean"
  if [ ! -f "$olean" ]; then
    echo "NOTE: skipping unbuilt sample module ${mod} (${olean} not found)"
    continue
  fi
  th=$(grep -m1 -oE '^theorem [A-Za-z0-9_]+' "$f" | awk '{print $2}')
  ns=$(awk '/^theorem /{exit} /^namespace /{ns=$2} END{print ns}' "$f")
  imports+=("$mod")
  if [ -n "$ns" ]; then
    prints+=("#print axioms ${ns}.${th}")
  else
    prints+=("#print axioms ${th}")
  fi
done

out=$(mktemp --suffix=.lean)
trap 'rm -f "$out"' EXIT

{
  for m in "${imports[@]}"; do
    echo "import $m"
  done
  echo ""
  for p in "${prints[@]}"; do
    echo "$p"
  done
} > "$out"

echo "Checking axioms via lake env lean:"
sed 's/^/  /' "$out"
axiom_out=$(lake env lean "$out" 2>&1)
echo "$axiom_out"

if echo "$axiom_out" | grep -qE 'sorryAx|Lean\.ofReduceBool|Lean\.trustCompiler'; then
  echo "FAIL: disallowed axiom detected in #print axioms output"
  exit 1
fi

echo "PASS: axiom audit succeeded"
