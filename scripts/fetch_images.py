#!/usr/bin/env python3
"""Download Medium images referenced by the essay JSON files."""

from __future__ import annotations

import json
import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path

try:
    import certifi
except ImportError:  # pragma: no cover
    certifi = None

BOOK = Path(__file__).resolve().parents[1]
ESSAYS = BOOK / "essays"
OUT = BOOK / "pics" / "essays"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
SSL_CTX = ssl.create_default_context(cafile=certifi.where() if certifi else None)


def essay_files() -> list[Path]:
    files = list(ESSAYS.glob("*.json"))
    return sorted(files, key=lambda p: int(p.name.split("_", 1)[0]))


def medium_url(url: str) -> str:
    # cdn-images-1.medium.com is currently Cloudflare-challenged; miro.medium.com still serves the files.
    marker = "/max/1400/"
    if "cdn-images-1.medium.com" in url and marker in url:
        name = url.split(marker, 1)[1]
        return f"https://miro.medium.com/v2/resize:fit:1400/{name}"
    return url


def suffix_for(url: str, content_type: str | None) -> str:
    lower = url.lower()
    if ".png" in lower or (content_type and "png" in content_type):
        return ".png"
    if ".webp" in lower or (content_type and "webp" in content_type):
        return ".webp"
    if ".gif" in lower or (content_type and "gif" in content_type):
        return ".gif"
    return ".jpeg"


def download(url: str, dest: Path) -> None:
    req = urllib.request.Request(
        medium_url(url),
        headers={"User-Agent": UA, "Referer": "https://medium.com/"},
    )
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp:
                data = resp.read()
                ctype = resp.headers.get("Content-Type")
            if dest.suffix == "":
                dest = dest.with_suffix(suffix_for(url, ctype))
            dest.write_bytes(data)
            return
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            last_err = err
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"failed to download {url}: {last_err}")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    failed: list[str] = []
    total = 0
    for path in essay_files():
        data = json.loads(path.read_text(encoding="utf-8"))
        n = int(path.name.split("_", 1)[0])
        essay_dir = OUT / f"{n:02d}"
        essay_dir.mkdir(parents=True, exist_ok=True)
        images = data.get("images") or []
        for i, image in enumerate(images, 1):
            src = image.get("src") or ""
            if not src:
                continue
            total += 1
            existing = list(essay_dir.glob(f"{i:03d}.*"))
            if existing and existing[0].stat().st_size > 0:
                continue
            dest = essay_dir / f"{i:03d}{suffix_for(src, None)}"
            try:
                download(src, dest)
                print(f"ok {n:02d}/{i:03d} {dest.name}")
            except Exception as err:  # noqa: BLE001
                failed.append(f"{n:02d}/{i:03d} {src} ({err})")
                print(f"FAIL {n:02d}/{i:03d}: {err}")
    print(f"images referenced: {total}")
    if failed:
        print("failed downloads:")
        for item in failed:
            print(" ", item)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
