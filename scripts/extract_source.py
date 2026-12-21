#!/usr/bin/env python3
"""Extract cleaned source blocks from essay JSON, preserving figure order."""

from __future__ import annotations

import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
ESSAYS = BOOK / "essays"
OUT = BOOK / "raw" / "source"


class EssayHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[dict] = []
        self._buf: list[str] = []
        self._tag: str | None = None
        self._img_i = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"p", "h3", "h4", "li", "blockquote"}:
            self._flush()
            self._tag = tag
        elif tag == "br":
            self._buf.append("\n")
        elif tag == "img":
            self._flush()
            self._img_i += 1
            src = ""
            alt = ""
            for key, value in attrs:
                if key == "src":
                    src = value or ""
                elif key == "alt":
                    alt = value or ""
            self.blocks.append({"type": "figure", "index": self._img_i, "src": src, "alt": alt})
        elif tag == "figure":
            self._flush()

    def handle_endtag(self, tag: str) -> None:
        if tag in {"p", "h3", "h4", "li", "blockquote"}:
            self._flush()
            self._tag = None

    def handle_data(self, data: str) -> None:
        self._buf.append(data)

    def _flush(self) -> None:
        text = html.unescape("".join(self._buf)).replace("\xa0", " ").strip()
        self._buf = []
        if not text:
            return
        kind = "heading" if self._tag in {"h3", "h4"} else "para"
        self.blocks.append({"type": kind, "text": text})

    def close(self) -> None:
        self._flush()
        super().close()


def essay_files() -> list[Path]:
    files = list(ESSAYS.glob("*.json"))
    return sorted(files, key=lambda p: int(p.name.split("_", 1)[0]))


def clean_text(text: str) -> str:
    text = text.replace("\u202a", "").replace("\u202c", "").replace("\u200b", "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    index = []
    for path in essay_files():
        data = json.loads(path.read_text(encoding="utf-8"))
        n = int(path.name.split("_", 1)[0])
        parser = EssayHTMLParser()
        parser.feed(data.get("content_html") or "")
        parser.close()
        blocks = []
        for block in parser.blocks:
            if block["type"] == "figure":
                blocks.append(block)
            else:
                text = clean_text(block["text"])
                if text:
                    blocks.append({"type": block["type"], "text": text})
        record = {
            "n": n,
            "id": data.get("id"),
            "title": data.get("title"),
            "author": data.get("author"),
            "url": data.get("url"),
            "published_at": data.get("published_at"),
            "blocks": blocks,
        }
        out_path = OUT / f"{n:02d}.json"
        out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        index.append({"n": n, "title": data.get("title"), "blocks": len(blocks)})
        print(f"wrote {out_path.name} blocks={len(blocks)}")
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
