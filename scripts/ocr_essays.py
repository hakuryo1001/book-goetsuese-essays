#!/usr/bin/env python3
"""OCR essay images and merge recovered text into source JSON.

Modern Medium screenshots use macOS Vision. The 1925 vertical textbook
(essay 14) uses Tesseract chi_tra_vert after a contrast/scale pass.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

BOOK = Path(__file__).resolve().parents[1]
PICS = BOOK / "pics" / "essays"
OCR_DIR = BOOK / "raw" / "ocr"
SOURCE = BOOK / "raw" / "source"
OCR_BIN = BOOK / "scripts" / "ocr_vision"
IMAGE_ESSAYS = {3, 4, 6, 14}
HAN_RE = re.compile(r"[\u3400-\u9fff]")


def ocr_vision(path: Path) -> str:
    result = subprocess.run(
        [str(OCR_BIN), str(path)],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"OCR failed: {path}")
    return result.stdout.strip()


def prep_vertical(src: Path, dest: Path) -> None:
    img = Image.open(src).convert("L")
    img = ImageOps.autocontrast(img)
    img = img.resize((img.width * 3, img.height * 3), Image.Resampling.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.8)
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest)


def clean_vertical(text: str) -> str:
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        # Tesseract inserts spaces between vertical Han glyphs.
        line = re.sub(r"(?<=[\u3400-\u9fff])\s+(?=[\u3400-\u9fff])", "", line)
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def ocr_tesseract_vertical(path: Path) -> str:
    tmp = OCR_DIR / "tmp" / f"{path.stem}-gray.png"
    prep_vertical(path, tmp)
    result = subprocess.run(
        ["tesseract", str(tmp), "stdout", "-l", "chi_tra_vert", "--psm", "5"],
        check=False,
        capture_output=True,
    )
    text = result.stdout.decode("utf-8", "replace")
    cleaned = clean_vertical(text)
    if not cleaned:
        # Fall back to Vision rather than dropping the page.
        cleaned = ocr_vision(path)
    han = len(HAN_RE.findall(cleaned))
    if han < 8:
        cleaned = (cleaned + "\n[OCR未讀清]").strip()
    return cleaned


def essay_images(n: int) -> list[Path]:
    folder = PICS / f"{n:02d}"
    if not folder.exists():
        return []
    files = [
        p
        for p in folder.iterdir()
        if p.suffix.lower() in {".jpeg", ".jpg", ".png", ".webp", ".gif"}
    ]
    return sorted(files, key=lambda p: p.name)


def ocr_essay(n: int) -> dict[int, str]:
    out_dir = OCR_DIR / f"{n:02d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    recovered: dict[int, str] = {}
    for image in essay_images(n):
        index = int(image.stem)
        dest = out_dir / f"{image.stem}.txt"
        # Keep a previous transcription if it already exists. Essay 14 pages
        # that were visually corrected must not be overwritten by Tesseract.
        # Empty files are retried so logos and photos still get an OCR pass.
        if dest.exists() and dest.read_text(encoding="utf-8").strip():
            text = dest.read_text(encoding="utf-8").strip()
        else:
            text = ocr_tesseract_vertical(image) if n == 14 else ocr_vision(image)
            dest.write_text(text + ("\n" if text else ""), encoding="utf-8")
            print(f"ocr {n:02d}/{image.stem} chars={len(text)}")
        recovered[index] = text
    return recovered


def merge_source(n: int, recovered: dict[int, str]) -> None:
    path = SOURCE / f"{n:02d}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for block in data["blocks"]:
        if block.get("type") != "figure":
            continue
        text = recovered.get(int(block["index"]), "")
        block["ocr_text"] = text
        # Proofread figure text stays in `text`. OCR only fills a missing reading.
        if "text" not in block:
            block["text"] = text
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"merged OCR into {path.name}")


def main() -> int:
    OCR_DIR.mkdir(parents=True, exist_ok=True)
    missing_images: list[str] = []
    for n in range(1, 20):
        images = essay_images(n)
        source = json.loads((SOURCE / f"{n:02d}.json").read_text(encoding="utf-8"))
        expected = sum(1 for b in source["blocks"] if b.get("type") == "figure")
        if expected and len(images) < expected:
            missing_images.append(f"{n:02d}: have {len(images)} / {expected}")
        if not images:
            continue
        recovered = ocr_essay(n)
        merge_source(n, recovered)
    if missing_images:
        print("missing images:")
        for item in missing_images:
            print(" ", item)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
