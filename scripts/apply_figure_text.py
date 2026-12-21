#!/usr/bin/env python3
"""Apply proofread figure transcriptions into raw/source JSON."""

from __future__ import annotations

import json
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
SOURCE = BOOK / "raw" / "source"
OCR_DIR = BOOK / "raw" / "ocr"
FIGS = BOOK / "raw" / "figures"

MERGE_ORDER = [
    "corrections.json",
    "essay03-06-slides.json",
    "essay12-spider.json",
    "essay14-001-080.json",
    "essay14-081-160.json",
    "essay14-161-240.json",
]

DEFAULT_LAYOUT = {
    2: "chart",
    3: "prose",
    4: "table",
    6: "prose",
    12: "chart",
    13: "table",
    14: "scan",
}


def load_corrections() -> dict:
    merged: dict = {}
    seen: set[str] = set()
    for name in MERGE_ORDER:
        path = FIGS / name
        if not path.exists():
            continue
        merged.update(json.loads(path.read_text(encoding="utf-8")))
        seen.add(name)
    for path in sorted(FIGS.glob("*.json")):
        if path.name in seen:
            continue
        merged.update(json.loads(path.read_text(encoding="utf-8")))
    return merged


def main() -> int:
    corrections = load_corrections()
    for n in range(1, 20):
        path = SOURCE / f"{n:02d}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        changed = 0
        for block in data["blocks"]:
            if block.get("type") != "figure":
                continue
            key = f"{n:02d}/{int(block['index']):03d}"
            ocr_path = OCR_DIR / f"{n:02d}" / f"{int(block['index']):03d}.txt"
            if ocr_path.exists():
                block["ocr_text"] = ocr_path.read_text(encoding="utf-8").strip()
            corr = corrections.get(key) or {}
            if "text" in corr:
                block["text"] = corr["text"]
            elif "text" not in block:
                block["text"] = block.get("ocr_text") or ""
            if "layout" in corr:
                block["layout"] = corr["layout"]
            elif not block.get("layout"):
                block["layout"] = DEFAULT_LAYOUT.get(n, "plain")
            if "table" in corr:
                block["table"] = corr["table"]
            elif "table" in block and "table" not in corr:
                # Keep an existing table only when the draft still wants one.
                if block.get("layout") != "table":
                    block.pop("table", None)
            changed += 1
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"updated {path.name} figures={changed}")
    print(f"merged drafts={len(corrections)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
