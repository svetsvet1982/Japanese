#!/usr/bin/env python3
"""src → 읽기용 md. 漢字{よみ} → 漢字（よみ）"""
import re, sys, pathlib

def ruby(s):
    return re.sub(r"\{([^}]*)\}", r"（\1）", s)

def build(path):
    out, expr, n = [], False, 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("@title:"):
            out.append("# " + ruby(line[7:].strip()))
        elif line.startswith("@expressions"):
            expr = True
            out += ["", "## 핵심 표현", "", "| 표현 | 레벨 | 태그·뜻 | 장면 |", "|---|---|---|---|"]
        elif line.startswith("@"):
            key, val = line[1:].split(":", 1)
            out += ["", f"- **{key}**: {ruby(val.strip())}"]
        elif expr:
            out.append("| " + " | ".join(ruby(c.strip()) for c in line.split("|")) + " |")
        elif line.startswith("== "):
            no, ja, ko, _ = [c.strip() for c in line[3:].split("|")]
            out += ["", f"## 장면 {no}. {ruby(ja)}（{ko}）"]
        elif line.startswith(">"):
            ja, ko = line[1:].split("||")
            out += ["", f"> {ruby(ja.strip())}  ", f"> {ko.strip()}"]
        elif line.startswith("="):
            out.append(line[1:].strip())
        else:
            who, text = line.split("|", 1)
            n += 1
            out += ["", f"**{n:03d} {who}**：{ruby(text)}  "]
    dest = path.parent.parent / "md" / (path.stem + ".md")
    dest.write_text("\n".join(out) + "\n", encoding="utf-8")

for p in sys.argv[1:]:
    build(pathlib.Path(p))
