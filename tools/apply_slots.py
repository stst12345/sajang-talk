#!/usr/bin/env python3
"""🏪 사장톡 — 애드센스 전용 3슬롯 ID를 코드 전반의 placeholder에 반영.

사용: python3 tools/apply_slots.py 7802302382 7830222545 6560363742
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGETS = [
    ROOT / "public" / "index.html",
    ROOT / "public" / "app.js",
    ROOT / "functions" / "api" / "[[path]].js",
    ROOT / "local_server.py",
]


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("usage: apply_slots.py <top> <mid> <bottom>")
    top, mid, bottom = sys.argv[1:4]
    for sid in (top, mid, bottom):
        if not re.match(r"^\d{10}$", sid):
            raise SystemExit(f"bad slot id: {sid}")
    mapping = {"__AD_TOP__": top, "__AD_MID__": mid, "__AD_BOTTOM__": bottom}
    for path in TARGETS:
        text = path.read_text(encoding="utf-8")
        changed = 0
        for key, val in mapping.items():
            changed += text.count(key)
            text = text.replace(key, val)
        path.write_text(text, encoding="utf-8")
        print(f"{path.relative_to(ROOT)}: replaced {changed}")
    # 남은 placeholder 확인
    for path in TARGETS:
        rest = re.findall(r"__AD_(?:TOP|MID|BOTTOM)__", path.read_text(encoding="utf-8"))
        if rest:
            raise SystemExit(f"placeholder remains in {path}: {rest}")


if __name__ == "__main__":
    main()
