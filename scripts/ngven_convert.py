#!/usr/bin/env python3
"""Convert DINISHING / Wiktionary Wu spellings to citation ngven."""

from __future__ import annotations

import json
import re
from pathlib import Path

MAPPING = Path("/Users/bon/Documents/goetsuese/goetsu-siauzy-mapping/mapping/goetsu-siauzy.json")

_MAP = json.loads(MAPPING.read_text(encoding="utf-8"))
SYLLABLES: dict = _MAP["syllables"]
ALIASES: dict = _MAP.get("aliases", {})

SUPER_TONES = str.maketrans("¹²³⁴⁵⁶⁷⁸", "12345678")
NASAL_ASPIRATES = ("ph", "th", "kh", "ch", "sh", "zh", "gh", "mh", "nh", "lh", "nyh")

# Longest-first DINISHING / school-Wugniu rime rewrites into ngven.
RIME_REWRITES = (
    ("iung", "ion"),
    ("iong", "iaon"),
    ("iang", "ian"),
    ("uang", "uan"),
    ("ang", "an"),
    ("ing", "in"),
    ("eng", "en"),
    ("ong", "aon"),
    ("ung", "on"),
    ("iuk", "ioq"),
    ("iuh", "ioq"),
    ("iek", "ieq"),
    ("ieh", "ieq"),
    ("ik", "iq"),
    ("ih", "iq"),
    ("ek", "eq"),
    ("eh", "eq"),
    ("ak", "aq"),
    ("ah", "aq"),
    ("ok", "oq"),
    ("oh", "oq"),
    ("uk", "oq"),
    ("uh", "oq"),
)


def strip_tone(token: str) -> str:
    token = token.strip().lower().translate(SUPER_TONES)
    token = re.sub(r"^[0-9]+", "", token)
    token = re.sub(r"[0-9]+$", "", token)
    if token.endswith(("-x", "-·")):
        token = token[:-2]
    if token and token[-1] in "-'`<":
        token = token[:-1]
    return token


def has_glyph(key: str) -> bool:
    entry = SYLLABLES.get(key)
    return bool(isinstance(entry, dict) and entry.get("goetsu"))


def resolve(token: str) -> str | None:
    key = strip_tone(token)
    if not key:
        return None
    key = ALIASES.get(key, key)
    if key in SYLLABLES and has_glyph(key):
        return key
    return None


def rewrite_rimes(stem: str) -> str:
    s = stem.lower()
    for src, dst in RIME_REWRITES:
        if s.endswith(src):
            return s[: -len(src)] + dst
    if s.endswith("k") or (
        s.endswith("h") and not s.endswith(NASAL_ASPIRATES)
    ):
        return s[:-1] + "q"
    return s


def to_ngven(raw: str) -> str | None:
    """Return a citation ngven syllable, or None if it cannot be resolved."""
    if not raw:
        return None
    text = str(raw).strip()
    text = text.translate(SUPER_TONES)
    text = re.sub(r"\([^)]*\)", " ", text)
    text = text.replace("/", " ").replace(",", " ")
    parts = [p for p in re.split(r"\s+", text) if p]
    if not parts:
        return None
    # Prefer the first convertible syllable.
    for part in parts:
        hit = resolve(part)
        if hit:
            return hit
        stem = strip_tone(part)
        candidates = [stem, rewrite_rimes(stem)]
        if stem.startswith("tz"):
            rest = stem[2:]
            candidates.extend(["ts" + rest, rewrite_rimes("ts" + rest), "c" + rest, rewrite_rimes("c" + rest)])
        if stem.startswith("ts") and not stem.startswith("tsh"):
            rest = stem[2:]
            candidates.extend(["c" + rest, rewrite_rimes("c" + rest)])
        for cand in candidates:
            hit = resolve(cand)
            if hit:
                return hit
    return None


def to_ngven_list(raw) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        out: list[str] = []
        for item in raw:
            ng = to_ngven(str(item))
            if ng and ng not in out:
                out.append(ng)
        return out
    ng = to_ngven(str(raw))
    return [ng] if ng else []
