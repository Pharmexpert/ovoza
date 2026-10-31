#!/bin/bash
# Q2: barcha UI testlarni 4 ta parallel oqimda ishga tushiradi; parallelda yiqilganlar oxirida ketma-ket qayta tekshiriladi.
# Ishlatish: bash qa/run_par.sh [oqimlar=4]   (ketma-ket variant: bash qa/run_all.sh)
cd "$(dirname "$0")"; python3 ../ext/build.py | tail -1
J=${1:-4}; T=$(sed -n 's/^for t in \(.*\); do$/\1/p' run_all.sh); OUT=$(mktemp -d)
# bir xil qattiq portli testlar bitta oqimda (tback+tmedia, t76+tsup)
declare -A L; i=0; for t in $T; do case $t in tmedia) L[$t]=${L[tback]:-0};; tsup) L[$t]=${L[t76]:-1};; *) L[$t]=$((i%J)); i=$((i+1));; esac; done
for ((k=0;k<J;k++)); do ( n=0; for t in $T; do [ "${L[$t]}" = "$k" ] || continue; n=$((n+1))
    QA_PORT=$((9100+k*40+n)) timeout 300 python3 $t.py /tmp > $OUT/$t.log 2>&1; done ) & done; wait
fail=0; re=""
for t in $T; do if grep -qE "FAILS: [1-9]|✗|Traceback|NATIJA: [1-9]" $OUT/$t.log; then re="$re $t"; else echo "✓ $t"; fi; done
for t in $re; do out=$(timeout 300 python3 $t.py /tmp 2>&1); if echo "$out" | grep -qE "FAILS: [1-9]|✗|Traceback|NATIJA: [1-9]"; then echo "✗ $t"; echo "$out" | grep -E "✗|Error" | head -5; fail=1; else echo "✓ $t (qayta)"; fi; done
rm -rf $OUT; exit $fail
