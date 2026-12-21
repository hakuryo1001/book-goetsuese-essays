#!/usr/bin/env python3
"""Build character and word ngven tables for source annotation."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

from ngven_convert import to_ngven, to_ngven_list

BOOK = Path(__file__).resolve().parents[1]
SOURCE = BOOK / "raw" / "source"
OUT = BOOK / "raw" / "readings"
DICT = BOOK / "submodules" / "goetsuese-siauzy-skills" / "dictionaries"
HAN_RE = re.compile(r"[\u3400-\u9fff]")

# Literary defaults for MSC / classical annotation. Values come from DINISHING
# or Wiktionary Wu; they are not guessed Mandarin-shaped readings.
LITERARY = {
    "大": "da",
    "下": "gho",
    "學": "ghoq",
    "人": "nin",
    "日": "niq",
    "物": "veq",
    "中": "cion",
    "上": "zhian",
    "是": "zy",
    "的": "tiq",
    "個": "kou",
    "不": "feq",
    "了": "liau",
    "在": "zai",
    "有": "yeu",
    "這": "cia",
    "那": "nou",
    "和": "ghou",
    "為": "yu",
    "會": "wei",
    "說": "shioq",
    "還": "wae",
    "著": "ciaq",
    "得": "teq",
    "地": "di",
    "長": "jian",
    "行": "ghan",
    "重": "jion",
    "樂": "loq",
    "校": "kau",
    "見": "kiae",
    "聽": "thin",
    "來": "lai",
    "去": "khei",
    "無": "vu",
    "沒": "meq",
    "們": "men",
    "他": "ta",
    "她": "ta",
    "我": "ngu",
    "你": "ni",
    "哪": "na",
    "隻": "ciaq",
    "鼻": "biq",
    "箇": "kou",
    "出": "tsheq",
    "吹": "tshy",
    "推": "the",
    "春": "tshen",
    "椿": "tshen",
    "樞": "sy",
    "炊": "tshoe",
    "唖": "o",
    "帮": "paon",
    "拉": "la",
}

# Colloquial defaults for quoted Wu and the 1925 textbook.
COLLOQUIAL = {
    "大": "dou",
    "下": "gho",
    "學": "ghoq",
    "人": "nyin",
    "日": "nyiq",
    "物": "meq",
    "中": "tson",
    "上": "zhian",
    "是": "zy",
    "的": "tiq",
    "個": "gheq",
    "不": "veq",
    "勿": "veq",
    "了": "liau",
    "在": "zai",
    "有": "yeu",
    "這": "cia",
    "那": "nou",
    "和": "ghou",
    "為": "yu",
    "會": "we",
    "說": "shioq",
    "還": "wae",
    "著": "tsaq",
    "得": "teq",
    "地": "di",
    "長": "jian",
    "行": "ghan",
    "來": "le",
    "去": "chi",
    "無": "vu",
    "沒": "meq",
    "們": "men",
    "他": "yi",
    "她": "yi",
    "我": "ngu",
    "你": "non",
    "儂": "non",
    "伊": "yi",
    "啥": "sa",
    "隻": "tsaq",
    "鼻": "beq",
    "箇": "gheq",
    "出": "tsheq",
    "吹": "tshy",
    "推": "the",
    "春": "tshen",
    "椿": "tshen",
    "樞": "sy",
    "炊": "tshoe",
    "唖": "o",
    "帮": "paon",
    "拉": "la",
}

COMPOUND_LITERARY = {
    "大學": "da ghoq",
    "大家": "da ko",
    "中國": "cion kueq",
    "上海": "zaon he",
    "日本": "niq pen",
    "學校": "ghoq kau",
    "伊拉": "i laq",
    "阿拉": "aq laq",
}

COMPOUND_COLLOQUIAL = {
    "上海": "zaon he",
    "物事": "meq zy",
    "阿拉": "aq laq",
    "伊拉": "yi laq",
}

# Looked-up leftovers that DINISHING has only inside compounds, or only as
# Shanghai / Suzhou IPA. Converted to citation ngven; not guessed.
LOOKED_UP = {
    "哪": ["na"],       # Wiktionary 哪能 ⁶na-nen (Shanghai)
    "嘚": ["teq"],      # SZ-suzhou IPA təʔ
    "噸": ["ten"],      # SH-zaonhe IPA tən
    "圾": ["shi"],      # Wiktionary 垃圾 ⁶la-shi (Shanghai)
    "妳": ["ngi"],      # Wiktionary 妳 ⁶gni (Shanghai)
    "崑": ["khuen"],    # Wiktionary 崑曲 ¹khuen-chiuq (Shanghai)
    "箇": ["gheq"],     # DINISHING 箇咾 gek lau; SH IPA gəʔ
    "莖": ["cin"],      # SH-zaonhe IPA ʨin
    "轄": ["haq"],      # SH-zaonhe IPA hᴀʔ
    "隻": ["ciaq", "tsaq"],  # DINISHING ciak; Wiktionary 三隻手 tsaq
    "鼻": ["biq", "beq"],    # Wiktionary 鼻涕 biq; 鼻頭 beq
    "出": ["tsheq", "chioq"],  # SH IPA ʦʰəʔ; DINISHING chiuh → chioq
    "吹": ["tshy"],         # SH-zaonhe IPA ʦʰɿ
    "推": ["the", "thei"],  # SH IPA tʰᴇ; DINISHING thei
    "春": ["tshen"],        # Wiktionary 春 ¹tshen (Northern)
    "椿": ["tshen"],        # SH-zaonhe IPA ʦʰən
    "樞": ["sy"],           # SH-zaonhe IPA sɿ
    "炊": ["tshoe"],        # SH-zaonhe IPA ʦʰø
    "唖": ["o"],            # variant of 啞; Wiktionary 啞 ⁵o (Shanghai)
    "啞": ["o"],
    "帮": ["paon"],         # simplified 幫; Wiktionary 幫 / SH IPA pɑ̃
    "廼": ["nai"],          # variant of 乃; DINISHING 乃 nai; SH 乃 IPA nᴇ
    "搾": ["tso"],          # variant of 榨; SH 榨 IPA ʦo; Ningbo 搾 tso
    "攧": ["ti"],           # Ningbo index ti1; Shanghai 顛 IPA ti
    "氷": ["pin"],          # variant of 冰; SH 冰 IPA pin; Ningbo 氷 pin
    "滙": ["khua", "wei"],  # variant of 匯; SH 滙 IPA ɦuᴇ; DINISHING 匯 khua / wei
    "敍": ["zi"],           # variant of 敘; DINISHING 敘 zi; SH 敘 IPA ʑy
    "鵞": ["ngou", "ngu"],  # variant of 鵝; DINISHING 鵝 ngou; Wiktionary 鵝 ⁶ngu (Shanghai)
    "搿": ["gheq"],         # house spelling, same as 箇/個; Wiktionary writes geq; SH IPA gəʔ
    "嗰": ["goq"],          # Ningbo IPA ɡoʔ; printed in essay 14 as 嗰啤酒公司
    "厦": ["gho"],          # simplified 廈; SH 廈 IPA ɦo; existing 廈 reading gho
    "拉": ["la", "laq"],    # Wiktionary 拉 ¹la; SH IPA lᴀ; 伊拉 uses laq
    "呉": ["ngu"],          # Japanese variant of 吳; existing 吳 reading ngu
    "弾": ["dae"],          # Japanese variant of 彈; SH 彈 IPA dᴇ; existing 彈 reading dae
    "弐": ["ni"],           # variant of 貳; chars.json 貳 ni
    "佢": ["gei", "gi"],    # TT-tiantai IPA gei; JX-tongxiang IPA gi
    "薬": ["liaq", "yaq"],  # Japanese variant of 藥; existing 藥 readings
}


def add_reading(table: dict[str, list[str]], key: str, reading: str | None) -> None:
    if not reading:
        return
    bucket = table.setdefault(key, [])
    if reading not in bucket:
        bucket.append(reading)


def load_dinishing(chars: dict, words: dict) -> None:
    root = DICT / "dinishing-vocabulary"
    for path in sorted(root.glob("chunk-*.json")):
        for entry in json.loads(path.read_text(encoding="utf-8")):
            hw = (entry.get("headword") or {}).get("display") or ""
            ph = entry.get("phonetic") or {}
            readings = to_ngven_list(ph.get("ngven")) or to_ngven_list(ph.get("original"))
            target = chars if entry.get("entry_type") == "character" and len(hw) == 1 else words
            for reading in readings:
                if " " in reading:
                    add_reading(target, hw, reading)
                else:
                    add_reading(target, hw, reading)


def load_wiktionary(chars: dict, words: dict) -> None:
    path = DICT / "wiktionary-wu.json"
    for entry in json.loads(path.read_text(encoding="utf-8")):
        hw = (entry.get("headword") or {}).get("display") or ""
        ph = entry.get("phonetic") or {}
        readings = to_ngven_list(ph.get("ngven")) or to_ngven_list(ph.get("original"))
        target = chars if len(hw) == 1 else words
        for reading in readings:
            add_reading(target, hw, reading)


def load_suzhou(chars: dict) -> None:
    path = DICT / "dinishing-sucieu.json"
    for entry in json.loads(path.read_text(encoding="utf-8")):
        hw = (entry.get("headword") or {}).get("display") or ""
        if len(hw) != 1:
            continue
        ph = entry.get("phonetic") or {}
        for reading in to_ngven_list(ph.get("ngven")) or to_ngven_list(ph.get("original")):
            add_reading(chars, hw, reading)


def fill_from_traditional(chars: dict[str, list[str]], needed: set[str]) -> None:
    try:
        from opencc import OpenCC
    except ImportError:
        return
    cc = OpenCC("s2t")
    jp = {"払": "拂", "気": "氣", "県": "縣", "覚": "覺", "増": "增", "敎": "教", "尙": "尚", "様": "樣", "薬": "藥"}
    for ch in needed:
        if chars.get(ch):
            continue
        trad = jp.get(ch) or cc.convert(ch)
        if trad != ch and chars.get(trad):
            chars[ch] = list(chars[trad])


def _collect_block_text(block: dict, bits: list[str]) -> None:
    bits.append(block.get("text") or "")
    bits.append(block.get("ocr_text") or "")
    bits.append(block.get("alt") or "")
    table = block.get("table")
    if isinstance(table, dict):
        bits.append(table.get("caption") or "")
        for cell in table.get("headers") or []:
            bits.append(cell if isinstance(cell, str) else "")
        for row in table.get("rows") or []:
            for cell in row:
                bits.append(cell if isinstance(cell, str) else "")
    for item in block.get("items") or []:
        bits.append(item.get("text") or "")
        child = item.get("children")
        if isinstance(child, dict):
            _collect_block_text(child, bits)


def collect_source_chars() -> set[str]:
    found: set[str] = set()
    for path in sorted(SOURCE.glob("*.json")):
        if path.name == "index.json":
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        bits = [data.get("title") or ""]
        for block in data.get("blocks") or []:
            _collect_block_text(block, bits)
        found.update(HAN_RE.findall("\n".join(bits)))
    return found


def pick_default(ch: str, readings: list[str], register: str) -> str | None:
    table = COLLOQUIAL if register == "colloquial" else LITERARY
    if ch in table:
        return table[ch]
    return readings[0] if readings else None


def main() -> int:
    if not DICT.is_dir():
        raise SystemExit(
            f"missing dictionaries at {DICT}; run git submodule update --init"
        )
    OUT.mkdir(parents=True, exist_ok=True)
    chars: dict[str, list[str]] = {}
    words: dict[str, list[str]] = {}
    load_dinishing(chars, words)
    load_wiktionary(chars, words)
    load_suzhou(chars)

    needed = collect_source_chars()
    fill_from_traditional(chars, needed)
    for ch, readings in LOOKED_UP.items():
        for reading in readings:
            add_reading(chars, ch, reading)
    missing = sorted(ch for ch in needed if ch not in chars or not chars[ch])
    literary = {ch: pick_default(ch, chars.get(ch, []), "literary") for ch in sorted(needed)}
    colloquial = {ch: pick_default(ch, chars.get(ch, []), "colloquial") for ch in sorted(needed)}

    payload = {
        "chars": chars,
        "words": words,
        "literary_default": literary,
        "colloquial_default": colloquial,
        "compound_literary": COMPOUND_LITERARY,
        "compound_colloquial": COMPOUND_COLLOQUIAL,
        "missing": missing,
    }
    (OUT / "chars.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"characters in dictionaries: {len(chars)}")
    print(f"source characters: {len(needed)}")
    print(f"missing readings: {len(missing)}")
    if missing:
        print("".join(missing[:200]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
