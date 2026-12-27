"""Check episode format: turns 001-100, section bounds, 10 expressions, quoted line."""
import re, sys, pathlib

root = pathlib.Path(__file__).parent
bad = 0
files = sorted(root.glob("season*/ep*.md"))
for f in files:
    text = f.read_text(encoding="utf-8")
    turns = re.findall(r"^(\d{3}) ([^：\n]+)：(.+)$", text, re.M)
    errs = []
    if [int(n) for n, _, _ in turns] != list(range(1, 101)):
        errs.append(f"turns={len(turns)}")
    for head, first in (("## ① 控室", "001"), ("## ② 本番", "021"), ("## ③ 放送後", "086")):
        part = text.split(head, 1)
        m = re.search(r"^(\d{3}) ", part[1], re.M) if len(part) == 2 else None
        if not m or m.group(1) != first:
            errs.append(f"section {head}")
    table = text.split("## 핵심 표현 10", 1)[-1].split("## 겉뜻과 속뜻")[0]
    rows = re.findall(r"^\|\s*\d+\s*\|", table, re.M)
    if len(rows) != 10:
        errs.append(f"expressions={len(rows)}")
    if any(r.strip().count("|") != 6 for r in table.splitlines() if re.match(r"\|\s*\d+\s*\|", r)):
        errs.append("table columns")
    q = re.search(r"^> 턴 (\d{3}) 「(.+)」", text, re.M)
    lines = {n: t for n, _, t in turns}
    if not q or q.group(2) not in lines.get(q.group(1), ""):
        errs.append("quote mismatch")
    if errs:
        bad += 1
        print(f.relative_to(root), errs)
print(f"{len(files)} files, {bad} with errors")
sys.exit(1 if bad else 0)
