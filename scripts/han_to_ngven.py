#!/usr/bin/env python3
"""Convert word-spaced Han Wu into citation ngven for the mixed-script builder."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ngven_convert import resolve

BOOK = Path(__file__).resolve().parents[1]
READINGS = BOOK / "raw" / "readings" / "chars.json"
LEXICON = BOOK / "raw" / "wu-lexicon.json"
TRANSLATIONS = BOOK / "raw" / "translations"

HAN_RE = re.compile(r"[\u3400-\u9fff]")
PUNCT = set("，。？！：；、,.!?:;（）「」『』《》【】—–-…⋯·“”‘’\"'/／")

FUNCTION_HAN = {
    "個": "gheq",
    "个": "gheq",
    "勿": "veq",
    "勒": "leq",
    "是": "zy",
    "過": "ku",
    "撥": "peq",
    "搭": "taeq",
    "末": "meq",
    "咾": "lau",
    "哉": "ze",
    "也": "a",
    "呀": "ia",
    "呢": "niq",
    "吧": "pa",
    "啦": "laq",
    "勒海": "leq he",
    "勒拉": "leq laq",
    "勒浪": "leq laon",
    "勿要": "veq iau",
    "嘸沒": "m meq",
    "是勿是": "zy veq zy",
    "勿是": "veq zy",
}

BOYINTI_FUNCTION = [
    "tseq",
    "li",
    "tsy",
    "eli",
    "tseq li",
    "zeq li",
    "keq",
    "leq thaq",
    "iq thaq",
    "leq hu",
    "iq hu",
    "hu",
    "eq",
    "chi",
    "sheq",
    "thie",
    "tshe",
    "koe",
    "leq thaq tseq",
    "leq thaq li",
    "leq thaq tseq li",
    "leq thaq zeq li",
    "leq hu tseq",
    "leq hu li",
    "leq hu tseq li",
    "leq hu zeq li",
    "chi leq thaq",
    "chi leq hu",
    "sheq leq thaq",
    "sheq leq hu",
    "m meq",
    "leq he",
]


def _keep_dot(raw: str, i: int) -> bool:
    """Keep '.' inside decimals and Latin initials."""
    if raw[i] != "." or i == 0:
        return False
    prev = raw[i - 1]
    nxt = raw[i + 1] if i + 1 < len(raw) else ""
    if prev.isdigit() and nxt.isdigit():
        return True
    if prev.isascii() and prev.isalpha() and (nxt == "" or nxt == "." or (nxt.isascii() and nxt.isalpha())):
        return True
    return False


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for raw in text.replace("\n", " \n ").split():
        if raw == "\n":
            tokens.append("\n")
            continue
        buf = ""
        for i, ch in enumerate(raw):
            if ch == "." and _keep_dot(raw, i):
                buf += ch
                continue
            if ch in PUNCT:
                if buf:
                    tokens.append(buf)
                    buf = ""
                tokens.append(ch)
            else:
                buf += ch
        if buf:
            tokens.append(buf)
    return tokens


def char_reading(ch: str, readings: dict, register: str) -> str | None:
    table = readings["colloquial_default"] if register == "colloquial" else readings["literary_default"]
    if table.get(ch):
        return table[ch]
    options = readings["chars"].get(ch) or []
    return options[0] if options else None


def word_to_ngven(word: str, readings: dict, register: str) -> str | None:
    if word in FUNCTION_HAN:
        return FUNCTION_HAN[word]
    compounds = readings["compound_colloquial"] if register == "colloquial" else readings["compound_literary"]
    if word in compounds:
        return compounds[word]
    if not any(HAN_RE.match(ch) for ch in word):
        return word
    sylls: list[str] = []
    i = 0
    while i < len(word):
        matched = None
        for n in range(min(4, len(word) - i), 1, -1):
            span = word[i : i + n]
            if span in compounds:
                matched = span
                break
            if span in FUNCTION_HAN:
                matched = span
                break
        if matched:
            ng = compounds.get(matched) or FUNCTION_HAN[matched]
            sylls.extend(ng.split())
            i += len(matched)
            continue
        ch = word[i]
        if not HAN_RE.match(ch):
            # Keep Latin markers such as chi / tseq intact.
            j = i + 1
            while j < len(word) and not HAN_RE.match(word[j]) and word[j] not in PUNCT:
                j += 1
            sylls.append(word[i:j])
            i = j
            continue
        reading = char_reading(ch, readings, register)
        if not reading:
            return None
        sylls.append(reading)
        i += 1
    return " ".join(sylls)


def convert_text(han: str, readings: dict, register: str) -> tuple[str, list[str]]:
    missing: list[str] = []
    out_paras: list[str] = []
    for para in han.split("\n"):
        converted: list[str] = []
        for tok in tokenize(para):
            if tok == "\n" or tok in PUNCT:
                converted.append(tok)
                continue
            ng = word_to_ngven(tok, readings, register)
            if ng is None:
                missing.append(tok)
                ng = tok
            converted.append(ng)
        out_paras.append(" ".join(converted))
    return "\n".join(out_paras), missing


def restore_lexicon() -> dict:
    data = json.loads(LEXICON.read_text(encoding="utf-8"))
    function = list(data.get("function") or [])
    seen = set(function)
    for item in BOYINTI_FUNCTION:
        if item not in seen:
            function.append(item)
            seen.add(item)
    data["function"] = function
    data.setdefault("content", {})
    return data


def add_content(lexicon: dict, ngven: str, han: str) -> None:
    if not ngven or not han:
        return
    if not any(HAN_RE.match(ch) for ch in han):
        return
    if ngven in lexicon["function"] or ngven in BOYINTI_FUNCTION:
        return
    lexicon["content"].setdefault(ngven, han)


def convert_sidecar(path: Path, register: str, readings: dict, lexicon: dict) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    missing_all: list[str] = []
    for block in data.get("blocks") or []:
        han = (block.get("han") or "").strip()
        if not han:
            continue
        wu, missing = convert_text(han, readings, register)
        block["wu"] = wu
        missing_all.extend(missing)
        han_toks = [t for t in tokenize(han.replace("\n", " ")) if t not in PUNCT]
        wu_toks = wu.replace("\n", " ").split()
        # Rebuild content map from whole words when syllable counts line up.
        wi = 0
        for tok in han_toks:
            ng = word_to_ngven(tok, readings, register)
            if not ng:
                continue
            n = len(ng.split())
            span = " ".join(wu_toks[wi : wi + n])
            wi += n
            if span == ng:
                add_content(lexicon, ng, tok)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return missing_all


def main() -> int:
    TRANSLATIONS.mkdir(parents=True, exist_ok=True)
    readings = json.loads(READINGS.read_text(encoding="utf-8"))
    lexicon = restore_lexicon()
    missing: list[str] = []
    for path in sorted(TRANSLATIONS.glob("*.json")):
        if not path.stem.isdigit():
            continue
        n = int(path.stem)
        register = "colloquial" if n == 14 else "literary"
        miss = convert_sidecar(path, register, readings, lexicon)
        missing.extend(f"{path.name}:{m}" for m in miss)
        print(f"converted {path.name} missing={len(miss)}")
    LEXICON.write_text(json.dumps(lexicon, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if missing:
        print("unconverted words:")
        for item in sorted(set(missing))[:80]:
            print(" ", item)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
