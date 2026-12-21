#!/usr/bin/env python3
"""Merge raw/ocr page texts into raw/source figure blocks."""

from __future__ import annotations

import json
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
OCR_DIR = BOOK / "raw" / "ocr"
SOURCE = BOOK / "raw" / "source"
IMAGE_ESSAYS = {3, 4, 6, 12, 14}


def main() -> int:
    for n in range(1, 20):
        ocr_dir = OCR_DIR / f"{n:02d}"
        if not ocr_dir.exists():
            continue
        recovered = {}
        for path in ocr_dir.glob("*.txt"):
            recovered[int(path.stem)] = path.read_text(encoding="utf-8").strip()
        source_path = SOURCE / f"{n:02d}.json"
        data = json.loads(source_path.read_text(encoding="utf-8"))
        for block in data["blocks"]:
            if block.get("type") != "figure":
                continue
            text = recovered.get(int(block["index"]), "")
            if not text:
                continue
            block["ocr_text"] = text
            # Keep a visually corrected transcription if one is already stored.
            if n in IMAGE_ESSAYS and text and not (block.get("text") or "").strip():
                block["text"] = text
        source_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"merged {source_path.name} pages={len(recovered)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
