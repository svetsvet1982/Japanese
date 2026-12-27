#!/usr/bin/env python3
"""후리가나 의심 목록. 형태소 분석기 읽기와 다른 {よみ}를 출력(오탐 있음, 사람이 판단).
필요: pip install fugashi unidic-lite"""
import re, sys, pathlib
from fugashi import Tagger
tagger = Tagger()

def hira(s):
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)

def suspects(line):
    plain, marks, last = "", [], 0
    for m in re.finditer(r"\{([^}]*)\}", line):
        plain += line[last:m.start()]
        marks.append((len(plain), m.group(1)))
        last = m.end()
    plain += line[last:]
    spans, pos = [], 0
    for w in tagger(plain):
        pos = plain.index(w.surface, pos)
        kana = getattr(w.feature, "kana", None) or w.surface
        spans.append((pos, pos + len(w.surface), hira(kana)))
        pos += len(w.surface)
    for end, yomi in marks:
        ok = False
        for i, (s, e, _) in enumerate(spans):
            if s >= end:
                break
            read = ""
            for s2, e2, k in spans[i:]:
                read += k
                if e2 >= end:
                    # 루비가 토큰 중간에 달린 경우(送り仮名)도 허용
                    if read == hira(yomi) or (e2 > end and read.startswith(hira(yomi))):
                        ok = True
                    break
        if not ok:
            yield plain[max(0, end - 6):end], yomi

for p in sys.argv[1:]:
    for i, line in enumerate(pathlib.Path(p).read_text(encoding="utf-8").splitlines(), 1):
        if "{" in line and not line.startswith("="):
            for base, yomi in suspects(line):
                print(f"{pathlib.Path(p).name}:{i}: …{base} {{{yomi}}}")
