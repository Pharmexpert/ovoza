#!/bin/bash
# Barcha UI testlarni ketma-ket ishga tushiradi: bash qa/run_all.sh
cd "$(dirname "$0")"; python3 ../ext/build.py | tail -1; fail=0
for t in tlib ti18n tback tnew ttopic tqd tink t41 t42 tmedia tlock tsync tgs tpro tdic tinkpdf tlibrera tsup ta11y tonb trd tstat tm3 t56 t58 t59 t60 t61 ti18n_leaks t65 t66 t67 t68 t72 t74 t75 t76 t77 t78 t80 t81 t82 t83 t84 t86 t87 tcontent tnorm tsecrets tbig t90 t91 t92 t93 t94 t95 t96 t97 t98 t99 t100 t101 t102 t103 tdec148 t112 t113 t114 t115 t116 t117 t118 t119 t120 t121 t122 t123 t124 t125 t126_testers t127_nudge t128_edge t129_web t130_stream t131_tts422 t132_email t133_tashxis; do
  out=$(timeout 300 python3 $t.py /tmp 2>&1); if echo "$out" | grep -qE "FAILS: [1-9]|✗|Traceback"; then echo "✗ $t"; echo "$out" | grep -E "✗|Error" | head -5; fail=1; else echo "✓ $t"; fi
done; exit $fail
