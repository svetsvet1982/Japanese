#!/bin/bash
f=$1
n=$(grep -cE '^[0-9]{3} ' "$f")
bad=$(grep -E '^[0-9]{3} ' "$f" | grep -vc '｜')
gap=$(grep -oE '^[0-9]{3}' "$f" | awk '{if($1+0!=NR){print "gap@"NR; exit}}')
sc=$(grep -c '^【場面' "$f")
if [ "$n" -ge 130 ] && [ "$n" -le 600 ] && [ "$bad" = 0 ] && [ -z "$gap" ] && [ "$sc" -ge 8 ]; then echo OK $n turns $sc scenes; else echo "FAIL turns=$n nobar=$bad $gap scenes=$sc"; fi
