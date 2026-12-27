#!/usr/bin/env python3
"""기획서 규격 검사: 턴 수, 장면, 연속 화자, 턴 길이, 번역 누락, 핵심 표현"""
import re, sys, pathlib

def check(path):
    body, _, expr = path.read_text(encoding="utf-8").partition("@expressions")
    errors, scenes, turns, prev, pending = [], [], 0, None, None
    for i, line in enumerate(body.splitlines(), 1):
        if not line.strip() or line.startswith(("@", ">")):
            continue
        if line.startswith("== "):
            scenes.append({"tag": line.split("|")[-1].strip(), "who": set()})
        elif line.startswith("="):
            if pending is None:
                errors.append(f"{i}: 대사 없는 번역")
            pending = None
        else:
            if pending:
                errors.append(f"{pending}: 번역 누락")
            who, text = line.split("|", 1)
            turns += 1
            pending = i
            if who == prev:
                errors.append(f"{i}: 연속 화자 {who}")
            prev = who
            scenes[-1]["who"].add(who)
            length = len(re.sub(r"\{[^}]*\}", "", text))
            if length > 50:
                errors.append(f"{i}: {length}자")
    n_expr = len([l for l in expr.splitlines() if l.count("|") == 3])
    daily = sum(s["tag"] == "일상" for s in scenes)
    if not 130 <= turns <= 150: errors.append(f"턴 수 {turns}")
    if not 8 <= len(scenes) <= 12: errors.append(f"장면 수 {len(scenes)}")
    if any(len(s["who"]) < 2 for s in scenes): errors.append("1인 장면")
    if daily < 2: errors.append(f"일상 장면 {daily}")
    if n_expr < 12: errors.append(f"핵심 표현 {n_expr}")
    print(f"{path.name}: 턴 {turns}, 장면 {len(scenes)}, 일상 {daily}, 표현 {n_expr}, 오류 {len(errors)}")
    print("\n".join(errors))
    return not errors

ok = [check(pathlib.Path(p)) for p in sys.argv[1:]]
sys.exit(0 if all(ok) else 1)
