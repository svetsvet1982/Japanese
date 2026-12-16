#!/usr/bin/env python3
"""대본 파일의 대사 번호(NNN)를 001부터 연속으로 다시 매기고 헤더의 턴 수를 갱신한다.
사용: python3 script/renumber.py script/S02/ep08.md
삽입할 새 대사는 번호 자리에 000 를 써 두면 된다(예: `000 佐伯：…｜…`)."""
import re, sys
p = sys.argv[1]
lines = open(p, encoding='utf-8').read().split('\n')
n = 0
for i, l in enumerate(lines):
    if re.match(r'^\d{3} ', l):
        n += 1
        lines[i] = '%03d ' % n + l[4:]
t = '\n'.join(lines)
t = re.sub(r'(\| 턴 수 \| )\d+', lambda m: m.group(1) + str(n), t, count=1)
open(p, 'w', encoding='utf-8').write(t)
print(p, n, 'turns')
