#!/usr/bin/env python3
"""Word-space the 1925 Shanghai textbook for the essay 14 吳語 block."""

from __future__ import annotations

import json
import re
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
SOURCE = BOOK / "raw" / "source" / "14.json"
LEXICON = BOOK / "raw" / "wu-lexicon.json"
OUT = BOOK / "raw" / "translations" / "14.json"

HAN_RE = re.compile(r"[\u3400-\u9fff]")
PUNCT = set("，。？！：；、,.!?:;（）「」『』《》〈〉“”‘’—…·□")

# Extra textbook words that should stay together even if the local lexicon
# does not list them. Readings are resolved later by han_to_ngven.py.
EXTRA_WORDS = [
    "上海",
    "儂",
    "我倪",
    "伊拉",
    "阿拉",
    "地頭",
    "地個",
    "地歇",
    "阿里",
    "啥人",
    "啥地方",
    "今朝",
    "明朝",
    "昨日",
    "辰光",
    "物事",
    "事體",
    "交關",
    "勿要",
    "勿曾",
    "嘸沒",
    "無沒",
    "曉得",
    "有數",
    "那能",
    "幾化",
    "白相",
    "銅錢",
    "洋錢",
    "德律風",
    "黃包車",
    "東洋",
    "東洋車",
    "新聞紙",
    "小菜",
    "生活",
    "先生",
    "學生子",
    "學堂",
    "朋友",
    "弟兄",
    "自家",
    "大家",
    "一道",
    "常莊",
    "作興",
    "格咯",
    "實蓋",
    "哪能",
    "啥辰光",
    "現在",
    "因為",
    "所以",
    "但是",
    "而且",
    "如果",
    "比較",
]


def load_words() -> list[str]:
    data = json.loads(LEXICON.read_text(encoding="utf-8"))
    words = set(EXTRA_WORDS)
    words.update(data.get("content", {}).values())
    words.update(
        [
            "個",
            "勿",
            "勒",
            "是",
            "過",
            "撥",
            "搭",
            "末",
            "咾",
            "哉",
            "也",
            "呀",
            "呢",
            "吧",
            "啦",
            "勒海",
            "勒拉",
            "勒浪",
            "勿要",
            "嘸沒",
            "是勿是",
            "勿是",
        ]
    )
    return sorted((w for w in words if w), key=len, reverse=True)


def space_text(text: str, words: list[str]) -> str:
    out_lines: list[str] = []
    for line in text.splitlines():
        i = 0
        tokens: list[str] = []
        while i < len(line):
            ch = line[i]
            if ch.isspace():
                i += 1
                continue
            if ch in PUNCT or not HAN_RE.match(ch):
                tokens.append(ch)
                i += 1
                continue
            hit = None
            for word in words:
                if line.startswith(word, i):
                    hit = word
                    break
            if hit:
                tokens.append(hit)
                i += len(hit)
            else:
                tokens.append(ch)
                i += 1
        # Keep punctuation attached to the previous token.
        glued: list[str] = []
        for tok in tokens:
            if glued and tok in PUNCT:
                glued[-1] += tok
            else:
                glued.append(tok)
        out_lines.append(" ".join(glued))
    return "\n".join(out_lines)


def main() -> int:
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    words = load_words()
    blocks = []
    for i, block in enumerate(source["blocks"]):
        text = (block.get("text") or "").strip()
        blocks.append({"i": i, "han": space_text(text, words) if text else ""})
    OUT.write_text(
        json.dumps({"n": 14, "blocks": blocks}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {OUT} blocks={len(blocks)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
