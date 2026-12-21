#!/usr/bin/env python3
"""Build essay chapters: plain Chinese, then mixed-script 播音體."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from han_to_ngven import FUNCTION_HAN, PUNCT, tokenize, word_to_ngven
from ngven_convert import ALIASES, SYLLABLES, resolve, strip_tone

BOOK = Path(__file__).resolve().parents[1]
SOURCE = BOOK / "raw" / "source"
READINGS = BOOK / "raw" / "readings" / "chars.json"
TRANSLATIONS = BOOK / "raw" / "translations"
LEXICON = BOOK / "raw" / "wu-lexicon.json"
CHAPTERS = BOOK / "chapters"
PICS = BOOK / "pics" / "essays"
POEMS = BOOK / "raw" / "poems"
# Charts, tables, photos, posters, and illustrated pages go back into the PDF.
# Prose and slide screenshots stay as recovered text.
# Essay 01 Chinese currently hides the first scan; keep that local edit.
HIDDEN_ZH_FIGURES = {(1, 1)}
VISUAL_FIGURES = {
    (1, 1), (1, 2), (1, 3), (1, 4),
    (2, 1), (2, 2), (2, 3), (2, 4), (2, 5),
    (3, 1),
    (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11),
    (5, 1),
    (6, 1),
    (8, 1),
    (9, 1),
    (10, 1), (10, 2), (10, 3),
    (11, 1), (11, 2), (11, 3), (11, 4), (11, 7), (11, 8), (11, 9),
    (12, 1), (12, 2), (12, 3), (12, 4), (12, 5), (12, 6), (12, 7),
    (12, 8), (12, 9), (12, 10), (12, 11), (12, 12), (12, 13), (12, 14),
    (13, 1),
    (16, 1), (16, 2), (16, 3), (16, 4), (16, 5), (16, 6),
    (18, 1),
    (19, 1), (19, 2), (19, 3), (19, 4),
}
# Translated poems recovered from visual figures. Kept in the poems appendix,
# and omitted from the essay chapter that shows the image.
POEM_FIGURES = {
    (1, 2): {
        "slug": "01-002-o-fortuna",
        "title": "O Fortuna",
        "source_label": "第一篇圖002，《布蘭詩歌》輪盤頁",
        "source_label_han": "第一篇 圖 002，《布蘭詩歌》輪盤頁。播音體 翻譯。",
        "source_label_wu": "di iq phie du 002 , 《 pu lae shiy kou 》 liun boe yaq . pou in thi fae yiq .",
    },
}

HAN_RE = re.compile(r"[\u3400-\u9fff]")
KANA_RE = re.compile(r"[\u3040-\u30ff]")
LATEX_ESCAPE = (
    ("\\", r"\textbackslash{}"),
    ("{", r"\{"),
    ("}", r"\}"),
    ("&", r"\&"),
    ("%", r"\%"),
    ("$", r"\$"),
    ("#", r"\#"),
    ("^", r"\textasciicircum{}"),
    ("_", r"\_"),
    ("~", r"\textasciitilde{}"),
)
PUNCT_MAP = {
    ",": "，",
    ".": "。",
    "?": "？",
    "!": "！",
    ":": "：",
    ";": "；",
    "(": "（",
    ")": "）",
}
COLLOQUIAL_ESSAYS = {14}
STACKED = (
    "leqthaqtseqli",
    "leqthaqzeqli",
    "leqhutseqli",
    "leqhuzeqli",
    "chileqthaqtseq",
    "chileqthaqeli",
    "chileqthaqtseqli",
    "chileqthaqzeqli",
    "chileqhutseq",
    "chileqhuli",
    "chileqhueli",
    "chileqhutseqli",
    "chileqhuzeqli",
    "sheqleqthaqtseq",
    "sheqleqthaqli",
    "sheqleqthaqeli",
    "sheqleqthaqtseqli",
    "sheqleqthaqzeqli",
    "sheqleqhutseq",
    "sheqleqhuli",
    "sheqleqhueli",
    "sheqleqhutseqli",
    "sheqleqhuzeqli",
    "leqthaqtseq",
    "leqthaqli",
    "leqthaqeli",
    "leqhutseq",
    "leqhuli",
    "leqhueli",
    "chileqthaq",
    "chileqhu",
    "sheqleqthaq",
    "sheqleqhu",
    "tseqli",
    "zeqli",
    "leqthaq",
    "iqthaq",
    "leqhu",
    "iqhu",
)
STACK_SPLIT = {
    "leqthaqtseqli": "leq thaq tseq li",
    "leqthaqzeqli": "leq thaq zeq li",
    "leqhutseqli": "leq hu tseq li",
    "leqhuzeqli": "leq hu zeq li",
    "chileqthaqtseq": "chi leq thaq tseq",
    "chileqthaqeli": "chi leq thaq eli",
    "chileqthaqtseqli": "chi leq thaq tseq li",
    "chileqthaqzeqli": "chi leq thaq zeq li",
    "chileqhutseq": "chi leq hu tseq",
    "chileqhuli": "chi leq hu li",
    "chileqhueli": "chi leq hu eli",
    "chileqhutseqli": "chi leq hu tseq li",
    "chileqhuzeqli": "chi leq hu zeq li",
    "sheqleqthaqtseq": "sheq leq thaq tseq",
    "sheqleqthaqli": "sheq leq thaq li",
    "sheqleqthaqeli": "sheq leq thaq eli",
    "sheqleqthaqtseqli": "sheq leq thaq tseq li",
    "sheqleqthaqzeqli": "sheq leq thaq zeq li",
    "sheqleqhutseq": "sheq leq hu tseq",
    "sheqleqhuli": "sheq leq hu li",
    "sheqleqhueli": "sheq leq hu eli",
    "sheqleqhutseqli": "sheq leq hu tseq li",
    "sheqleqhuzeqli": "sheq leq hu zeq li",
    "leqthaqtseq": "leq thaq tseq",
    "leqthaqli": "leq thaq li",
    "leqthaqeli": "leq thaq eli",
    "leqhutseq": "leq hu tseq",
    "leqhuli": "leq hu li",
    "leqhueli": "leq hu eli",
    "chileqthaq": "chi leq thaq",
    "chileqhu": "chi leq hu",
    "sheqleqthaq": "sheq leq thaq",
    "sheqleqhu": "sheq leq hu",
    "tseqli": "tseq li",
    "zeqli": "zeq li",
    "leqthaq": "leq thaq",
    "iqthaq": "iq thaq",
    "leqhu": "leq hu",
    "iqhu": "iq hu",
}


HANGUL_RE = re.compile(r"[\uac00-\ud7a3]+")
LATIN_RUN_RE = re.compile(r"[A-Za-z]{8,}")
RUBY_RE = re.compile(r"\\ruby\{[^{}]*\}\{[^{}]*\}")


def escape_latex(text: str) -> str:
    text = text.replace("⋯", "……").replace("∅", "Ø")
    for old, new in LATEX_ESCAPE:
        text = text.replace(old, new)
    return HANGUL_RE.sub(lambda m: r"{\koreanfont " + m.group(0) + "}", text)


def break_latin_runs(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        raw = match.group(0)
        return r"\allowbreak{}".join(raw[i : i + 4] for i in range(0, len(raw), 4))

    return LATIN_RUN_RE.sub(repl, text)


def break_table_runs(text: str) -> str:
    text = break_latin_runs(text)
    return RUBY_RE.sub(lambda m: m.group(0) + r"\allowbreak{}", text)


def lookup_siauzy(token: str) -> str | None:
    key = resolve(token)
    if not key:
        return None
    entry = SYLLABLES.get(key)
    if not entry:
        return None
    return entry.get("goetsu") or None


def siauzy_run(tokens: list[str], missing: list[str]) -> str:
    glyphs: list[str] = []
    for tok in tokens:
        glyph = lookup_siauzy(tok)
        if glyph:
            glyphs.append(glyph)
        else:
            missing.append(tok)
            glyphs.append(escape_latex(tok))
    return "".join(glyphs)


def load_lexicon() -> tuple[set[str], dict[str, str], int]:
    data = json.loads(LEXICON.read_text(encoding="utf-8"))
    function = set(data["function"])
    content = {k.lower(): v for k, v in data["content"].items()}
    max_len = 1
    for key in list(function) + list(content):
        max_len = max(max_len, len(key.split()))
    return function, content, max_len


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


def _split_glue(tokens: list[str]) -> list[str]:
    out: list[str] = []
    for tok in tokens:
        if tok == "\n" or tok in PUNCT_CHARS:
            out.append(tok)
            continue
        buf = ""
        for ch in tok:
            if ch in GLUE_PUNCT:
                if buf:
                    out.append(buf)
                    buf = ""
                out.append(ch)
            else:
                buf += ch
        if buf:
            out.append(buf)
    return out


def tokenize_han_wu(text: str) -> list[str]:
    return _split_glue(tokenize(text))


def tokenize_wu(text: str) -> list[str]:
    tokens: list[str] = []
    for raw in text.replace("\n", " \n ").split():
        if raw == "\n":
            tokens.append("\n")
            continue
        if raw.startswith(("http://", "https://", "@", "zh.")):
            tokens.append(raw)
            continue
        buf = ""
        for i, ch in enumerate(raw):
            if ch == "." and _keep_dot(raw, i):
                buf += ch
                continue
            if ch in PUNCT_CHARS:
                if buf:
                    tokens.append(buf)
                    buf = ""
                tokens.append(ch)
            else:
                buf += ch
        if buf:
            tokens.append(buf)
    return tokens


def _latin_neighbour(tokens: list[str], i: int) -> bool:
    """True when a Latin word sits next to another Latin word or a capitalised run."""
    def latin(tok: str) -> bool:
        return bool(re.search(r"[A-Za-z]", tok))

    prev = tokens[i - 1] if i else ""
    nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
    return latin(prev) or latin(nxt)


# English words that are also 播音體 function syllables.
ENGLISH_AMBIGUOUS = {"a", "to"}
PHONETIC_LATIN_ESSAYS = {4}
# Grammar charts glue ＋ to markers; citations glue ］ to dialect labels.
GLUE_PUNCT = set("＋+［］[]")
PUNCT_CHARS = set(PUNCT) | set(PUNCT_MAP) | GLUE_PUNCT | set("，。？！：；、（）「」『』《》")


def _plain_latin(tok: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z]+", tok))


def _particle_syllables(function: set[str]) -> set[str]:
    return {syll for phrase in function for syll in phrase.split()}


def _function_phrase_at(
    tokens: list[str], i: int, function: set[str], max_len: int
) -> tuple[int, str] | None:
    """Longest function phrase starting at i, including fused stacks such as iqhu."""
    limit = min(max_len, len(tokens) - i)
    for n in range(limit, 0, -1):
        span = tokens[i : i + n]
        if any(
            t == "\n" or t in PUNCT_CHARS or not _plain_latin(t) for t in span
        ):
            continue
        key = " ".join(strip_tone(t) for t in span)
        if key in function:
            return n, key
        if n == 1:
            parts = split_roman(span[0])
            if parts:
                fused = " ".join(parts)
                if fused in function:
                    return 1, fused
    return None


def _english_ambiguous_keep(
    tokens: list[str], i: int, n: int, key: str, function: set[str]
) -> bool:
    """Keep English 'a' / 'to' when they sit inside an English run."""
    sylls = key.split()
    if not sylls or any(s not in ENGLISH_AMBIGUOUS for s in sylls):
        return False
    particles = _particle_syllables(function)

    def english_neighbour(tok: str) -> bool:
        if not tok or tok == "\n" or tok in PUNCT_CHARS:
            return False
        if re.search(r"[A-Z]", tok):
            return True
        if not re.search(r"[A-Za-z]", tok):
            return False
        return strip_tone(tok) not in particles

    prev = tokens[i - 1] if i else ""
    nxt = tokens[i + n] if i + n < len(tokens) else ""
    return english_neighbour(prev) or english_neighbour(nxt)


def function_phrase_latex(key: str, missing: list[str]) -> tuple[str, str]:
    """Render a 播音體 function phrase. eli has no Siauzy glyph and stays Latin."""
    parts: list[str] = []
    saw_glyph = False
    for tok in key.split():
        if strip_tone(tok) == "eli":
            if parts and not parts[-1].endswith(" "):
                parts.append(" ")
            parts.append("eli")
            continue
        glyph = lookup_siauzy(tok)
        if glyph:
            if parts and parts[-1] == "eli":
                parts.append(" ")
            parts.append(glyph)
            saw_glyph = True
        else:
            missing.append(tok)
            parts.append(escape_latex(tok))
    body = "".join(parts)
    if not saw_glyph:
        return body, "latin"
    return body, "function"


def segment_wu(
    tokens: list[str],
    function: set[str],
    content: dict[str, str],
    max_len: int,
    keep_phonetic_latin: bool = False,
):
    out = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok == "\n":
            out.append(("break", "\n", ""))
            i += 1
            continue
        if tok in PUNCT_CHARS:
            out.append(("punct", PUNCT_MAP.get(tok, tok), ""))
            i += 1
            continue
        if (
            re.fullmatch(r"[0-9]+(?:[.:/-][0-9]+)*", tok)
            or re.fullmatch(r"(?:[A-Za-z]\.)+[A-Za-z]?", tok)
            or tok.startswith(("http://", "https://", "@", "zh."))
            or re.search(r"[A-Z]", tok)
        ):
            out.append(("latin", tok, ""))
            i += 1
            continue
        # English words such as "to" and "a" are also Wu function syllables.
        # Inside a Latin span, keep them as Latin. Known 播音體 particles and
        # stacks stay eligible for Siauzy even when the next token is Latin.
        if re.fullmatch(r"[A-Za-z]+", tok) and _latin_neighbour(tokens, i):
            phrase = None if keep_phonetic_latin else _function_phrase_at(
                tokens, i, function, max_len
            )
            if not phrase or _english_ambiguous_keep(
                tokens, i, phrase[0], phrase[1], function
            ):
                out.append(("latin", tok, ""))
                i += 1
                continue
        matched = False
        for n in range(min(max_len, len(tokens) - i), 0, -1):
            span = tokens[i : i + n]
            if any(t == "\n" or t in PUNCT_CHARS for t in span):
                continue
            key = " ".join(strip_tone(t) for t in span)
            if key in function and not (
                keep_phonetic_latin and all(_plain_latin(t) for t in span)
            ):
                out.append(("function", key, key))
                i += n
                matched = True
                break
            if key in content:
                out.append(("content", key, content[key]))
                i += n
                matched = True
                break
        if matched:
            continue
        key = strip_tone(tok)
        if key == "m":
            out.append(("unknown", "m", "m"))
        elif keep_phonetic_latin and re.fullmatch(r"[A-Za-z]+", tok):
            out.append(("latin", tok, ""))
        elif key in function or key == "zy":
            out.append(("function", key, key))
        elif re.fullmatch(r"[A-Za-z]+", tok):
            out.append(("unknown", key, key))
        else:
            out.append(("latin", tok, ""))
        i += 1
    return out


def wu_content_latex(ngven: str, han: str, missing: list[str]) -> str:
    glyphs: list[str] = []
    for tok in ngven.split():
        glyph = lookup_siauzy(tok)
        if not glyph:
            missing.append(tok)
            glyph = tok
        glyphs.append(glyph)
    if not han:
        return "".join(glyphs)
    return r"\ruby{" + escape_latex(han) + "}{" + "".join(glyphs) + "}"


HAN_FUNCTION = set(FUNCTION_HAN)


def aligned_mixed_latex(
    han: str,
    wu: str,
    readings: dict,
    register: str,
    function: set[str],
    essay_n: int = 0,
) -> tuple[str, list[str]] | None:
    """Render mixed script from sidecar hanzi aligned to citation ngven."""
    missing: list[str] = []
    han_toks = tokenize_han_wu(han)
    wu_toks = tokenize_han_wu(wu)
    if not han_toks or not wu_toks:
        return None
    paragraphs: list[str] = []
    current: list[str] = []
    wi = 0
    hi = 0
    max_len = max((len(key.split()) for key in function), default=1)
    keep_phonetic_latin = essay_n in PHONETIC_LATIN_ESSAYS

    def flush_para() -> None:
        if current:
            paragraphs.append("".join(current))
            current.clear()

    def add_piece(piece: str, kind: str) -> None:
        if current and kind != "punct":
            prev = current[-1]
            if not prev.endswith(("，", "。", "？", "！", "：", "；", "、", "（", "《", "「", "『", "【", "＋", "+", "［", "[")):
                current.append(" ")
        current.append(piece)

    def consume_latin_wu(tok: str) -> None:
        nonlocal wi
        if wi < len(wu_toks) and wu_toks[wi].strip(".,;:") == tok.strip(".,;:"):
            wi += 1
        elif wi < len(wu_toks) and re.search(r"[A-Za-z]", wu_toks[wi]):
            wi += 1

    while hi < len(han_toks):
        tok = han_toks[hi]
        if tok == "\n":
            flush_para()
            while wi < len(wu_toks) and wu_toks[wi] == "\n":
                wi += 1
            hi += 1
            continue
        if tok in PUNCT_CHARS:
            add_piece(escape_latex(PUNCT_MAP.get(tok, tok)), "punct")
            if wi < len(wu_toks) and wu_toks[wi] in PUNCT_CHARS:
                wi += 1
            hi += 1
            continue
        # Convert 播音體 markers before treating leftover Latin as English.
        # Essay 04 keeps rhyme labels such as iq（亦） and eq 出 as written.
        if not any(HAN_RE.match(ch) for ch in tok) and re.search(r"[A-Za-z]", tok):
            phrase = None if keep_phonetic_latin else _function_phrase_at(
                han_toks, hi, function, max_len
            )
            if phrase and not _english_ambiguous_keep(
                han_toks, hi, phrase[0], phrase[1], function
            ):
                n, key = phrase
                sylls = key.split()
                taken: list[str] = []
                if (
                    wi < len(wu_toks)
                    and wu_toks[wi] not in PUNCT_CHARS
                    and wu_toks[wi] != "\n"
                    and split_roman(wu_toks[wi]) == sylls
                ):
                    taken.append(wu_toks[wi])
                    wi += 1
                else:
                    while wi < len(wu_toks) and len(taken) < len(sylls):
                        if wu_toks[wi] == "\n" or wu_toks[wi] in PUNCT_CHARS:
                            break
                        taken.append(wu_toks[wi])
                        wi += 1
                taken_key = " ".join(strip_tone(t) for t in taken)
                if taken_key != key and not (
                    len(taken) == 1 and split_roman(taken[0]) == sylls
                ):
                    return None
                piece, kind = function_phrase_latex(key, missing)
                add_piece(piece, kind)
                hi += n
                continue
            # Latin reference titles keep English "to" and "a"; those strings are
            # also Wu function syllables and must not become Siauzy here.
            add_piece(escape_latex(tok), "latin")
            consume_latin_wu(tok)
            hi += 1
            continue
        ng = word_to_ngven(tok, readings, register)
        han_chars = [ch for ch in tok if HAN_RE.match(ch)]
        if not ng and not han_chars:
            if tok == "m":
                missing.append("m")
                add_piece("m", "latin")
                if wi < len(wu_toks) and wu_toks[wi] == "m":
                    wi += 1
                hi += 1
                continue
            return None
        expected = ng.split() if ng else []
        need = len(expected) if expected else len(han_chars)
        taken = []
        while wi < len(wu_toks) and len(taken) < need:
            if wu_toks[wi] == "\n" or wu_toks[wi] in PUNCT_CHARS:
                break
            taken.append(wu_toks[wi])
            wi += 1
        if expected and taken == expected:
            sylls = expected
        elif han_chars and len(taken) == len(han_chars):
            # Resegmented words keep the sidecar pronunciation.
            sylls = taken
        else:
            return None
        key = " ".join(strip_tone(t) for t in sylls)
        latin_marker = tok.lower() in {
            "tseq", "li", "tsy", "eli", "chi", "sheq", "hu", "eq", "keq",
            "tseqli", "zeqli", "leqthaq", "iqthaq", "leqhu", "iqhu",
        } or key in function and not any(HAN_RE.match(ch) for ch in tok)
        if tok in HAN_FUNCTION:
            add_piece(siauzy_run(sylls, missing), "function")
        elif latin_marker and all(lookup_siauzy(t) or t in {"eli", "m"} for t in sylls):
            if tok.lower() == "eli" or key == "eli":
                add_piece(escape_latex(tok), "latin")
            else:
                add_piece(siauzy_run(sylls, missing), "function")
        elif not any(HAN_RE.match(ch) for ch in tok):
            add_piece(escape_latex(tok), "latin")
        else:
            add_piece(wu_content_latex(" ".join(sylls), tok, missing), "content")
        hi += 1
    flush_para()
    if wi < len(wu_toks) and any(t not in PUNCT_CHARS and t != "\n" for t in wu_toks[wi:]):
        return None
    body = "\n\n".join(paragraphs)
    return body, missing


def wu_to_mixed_latex(
    text: str,
    function: set[str],
    content: dict[str, str],
    max_len: int,
    keep_phonetic_latin: bool = False,
) -> tuple[str, list[str]]:
    missing: list[str] = []
    unknown: list[str] = []
    tokens = tokenize_wu(text)
    segmented = segment_wu(
        tokens, function, content, max_len, keep_phonetic_latin=keep_phonetic_latin
    )
    paragraphs: list[str] = []
    current: list[str] = []

    def flush_para() -> None:
        if current:
            paragraphs.append("".join(current))
            current.clear()

    for kind, surface, payload in segmented:
        if kind == "break":
            flush_para()
            continue
        if kind == "punct":
            piece = escape_latex(surface)
        elif kind == "latin":
            piece = escape_latex(surface)
        elif kind == "function":
            piece = siauzy_run(surface.split(), missing)
        elif kind == "content":
            piece = wu_content_latex(surface, payload, missing)
        else:
            if surface == "m":
                missing.append("m")
                piece = "m"
            elif lookup_siauzy(surface):
                piece = siauzy_run(surface.split(), missing)
            elif re.fullmatch(r"[A-Za-z]+", surface):
                # Essay romanization without a Siauzy glyph, e.g. eli.
                piece = escape_latex(surface)
            else:
                unknown.append(surface)
                piece = escape_latex(surface)
        if current and kind != "punct":
            prev = current[-1]
            if not prev.endswith(("，", "。", "？", "！", "：", "；", "、", "（", "《", "「", "『", "＋", "+", "［", "[")):
                current.append(" ")
        current.append(piece)
    flush_para()
    body = "\n\n".join(paragraphs)
    return body, missing + unknown


def register_for(n: int, text: str) -> str:
    if n in COLLOQUIAL_ESSAYS:
        return "colloquial"
    if n == 5 and re.search(r"\b(tseq|leqthaq|iqthaq|leqhu)\b", text):
        return "colloquial"
    return "literary"


def split_roman(token: str) -> list[str] | None:
    low = token.lower()
    if low in STACK_SPLIT:
        return STACK_SPLIT[low].split()
    if lookup_siauzy(low):
        return [low]
    # Greedy split of concatenated 播音體 markers.
    parts: list[str] = []
    rest = low
    markers = sorted(STACK_SPLIT, key=len, reverse=True)
    while rest:
        hit = None
        for marker in markers:
            if rest.startswith(marker):
                hit = marker
                break
        if hit:
            parts.extend(STACK_SPLIT[hit].split())
            rest = rest[len(hit) :]
            continue
        # consume a known syllable prefix
        found = None
        for n in range(min(8, len(rest)), 0, -1):
            if lookup_siauzy(rest[:n]):
                found = rest[:n]
                break
        if not found:
            return None
        parts.append(found)
        rest = rest[len(found) :]
    return parts or None


class Annotator:
    def __init__(self, readings: dict):
        self.chars = readings["chars"]
        self.literary = readings["literary_default"]
        self.colloquial = readings["colloquial_default"]
        self.comp_lit = readings["compound_literary"]
        self.comp_col = readings["compound_colloquial"]
        self.missing: list[str] = []

    def reading_for(self, ch: str, register: str) -> str | None:
        table = self.colloquial if register == "colloquial" else self.literary
        reading = table.get(ch)
        if reading:
            return reading
        options = self.chars.get(ch) or []
        return options[0] if options else None

    def ruby_word(self, han: str, readings: list[str | None]) -> str:
        glyphs: list[str] = []
        for ch, reading in zip(han, readings):
            if not reading:
                self.missing.append(ch)
                return escape_latex(han)
            glyph = lookup_siauzy(reading)
            if not glyph:
                self.missing.append(f"{ch}:{reading}")
                return escape_latex(han)
            glyphs.append(glyph)
        return r"\ruby{" + escape_latex(han) + "}{" + "".join(glyphs) + "}"

    def annotate(self, text: str, register: str) -> str:
        compounds = self.comp_col if register == "colloquial" else self.comp_lit
        max_len = max((len(k) for k in compounds), default=1)
        out: list[str] = []
        i = 0
        while i < len(text):
            matched = None
            for n in range(min(max_len, len(text) - i), 1, -1):
                span = text[i : i + n]
                if span in compounds:
                    matched = span
                    break
            if matched:
                sylls = compounds[matched].split()
                out.append(self.ruby_word(matched, sylls))
                i += len(matched)
                continue
            ch = text[i]
            if HAN_RE.match(ch):
                out.append(self.ruby_word(ch, [self.reading_for(ch, register)]))
                i += 1
                continue
            if ch.isascii() and (ch.isalpha() or ch in "'-"):
                j = i + 1
                while j < len(text) and text[j].isascii() and (text[j].isalpha() or text[j] in "'-"):
                    j += 1
                token = text[i:j]
                # Keep English names and labels such as PUTARA / BASIC as Latin.
                if any(ch.isupper() for ch in token):
                    out.append(escape_latex(token))
                else:
                    parts = split_roman(token)
                    if parts:
                        out.append(siauzy_run(parts, self.missing))
                    else:
                        out.append(escape_latex(token))
                i = j
                continue
            out.append(escape_latex(ch))
            i += 1
        return "".join(out)


def figure_path(n: int, index: int) -> str | None:
    folder = PICS / f"{n:02d}"
    if not folder.exists():
        return None
    for suffix in (".pdf", ".png", ".jpeg", ".jpg", ".webp", ".svg"):
        candidate = folder / f"{index:03d}{suffix}"
        if candidate.exists():
            return f"pics/essays/{n:02d}/{candidate.name}"
    matches = list(folder.glob(f"{index:03d}.*"))
    if not matches:
        return None
    return f"pics/essays/{n:02d}/{matches[0].name}"


def is_visual_figure(n: int, block: dict) -> bool:
    return (n, int(block.get("index") or 0)) in VISUAL_FIGURES


def is_poem_figure(n: int, block: dict) -> bool:
    return (n, int(block.get("index") or 0)) in POEM_FIGURES


LATEX_FIGURES = {
    (2, 2): r"\WuAdjectiveDegreeChart",
    (2, 3): r"\WuAdjectiveXChart",
    (2, 4): r"\WuAdjectiveYChart",
    (2, 5): r"\WuAdjectiveZChart",
}


SENTENCE_END = re.compile(r"[。！？.]$")
COLON_END = re.compile(r"[：:]$")
LEADIN_START = re.compile(r"^(下面|以下)")
CAPTION_SKIP_START = re.compile(r"^(下面|以下|於此|原文|語句|現代)")
CAPTION_LIKE_RECOVERED = 180


def caption_minipage(text: str) -> str:
    return "\n".join(
        [
            r"\begin{minipage}{0.92\linewidth}",
            r"\centering\small",
            text,
            r"\end{minipage}",
        ]
    )


def flatten_figure_text(text: str) -> str:
    return re.sub(r"\s*\n+\s*", " ", (text or "").strip())


def join_figure_notes(*parts: str) -> str:
    bits = [flatten_figure_text(part) for part in parts if part and part.strip()]
    return r"\\[0.35em]".join(bits)


def recovered_han_len(block_tr: dict, block: dict) -> int:
    han = (block_tr.get("han") or figure_text(block) or "")
    return len(re.sub(r"\s+", "", han))


def figure_note(text: str) -> str:
    body = (text or "").strip().replace("\n\n", r"\par ")
    if not body:
        return ""
    return r"\par\smallskip\noindent{\small " + body + r"\par}"


def is_leadin_caption(text: str) -> bool:
    t = (text or "").strip()
    return bool(t) and len(t) <= 80 and bool(LEADIN_START.match(t))


def is_after_caption(blocks: list[dict], fig_i: int) -> bool:
    if fig_i + 1 >= len(blocks):
        return False
    nxt = blocks[fig_i + 1]
    if nxt.get("type") != "para":
        return False
    text = (nxt.get("text") or "").strip()
    if not text:
        return False
    if text.startswith("來源"):
        return True
    if len(text) > 80:
        return False
    if SENTENCE_END.search(text) or COLON_END.search(text):
        return False
    if CAPTION_SKIP_START.match(text):
        return False
    after = blocks[fig_i + 2] if fig_i + 2 < len(blocks) else None
    if after is None:
        return True
    if after.get("type") != "para":
        return False
    after_text = (after.get("text") or "").strip()
    if after_text and (len(after_text) < 80 or not re.search(r"[。！？]", after_text)):
        return False
    return True


def figure_caption_plan(
    n: int, blocks: list[dict]
) -> tuple[set[int], dict[int, int], dict[int, int]]:
    consumed: set[int] = set()
    above: dict[int, int] = {}
    below: dict[int, int] = {}
    for i, block in enumerate(blocks):
        if block.get("type") != "figure" or not is_visual_figure(n, block):
            continue
        if i > 0 and (i - 1) not in consumed:
            prev = blocks[i - 1]
            if prev.get("type") == "para" and is_leadin_caption(prev.get("text") or ""):
                above[i] = i - 1
                consumed.add(i - 1)
        if i + 1 < len(blocks) and (i + 1) not in consumed:
            nxt = blocks[i + 1]
            if nxt.get("type") == "caption" or is_after_caption(blocks, i):
                below[i] = i + 1
                consumed.add(i + 1)
    return consumed, above, below


def render_visual_figure(
    n: int,
    block: dict,
    caption_above: str = "",
    caption_below: str = "",
    hide: bool = False,
    compact: bool = False,
) -> str:
    index = int(block.get("index") or 0)
    latex = LATEX_FIGURES.get((n, index))
    path = figure_path(n, index)
    if latex:
        bits = [
            r"\par\noindent\begin{minipage}{\linewidth}",
            r"\centering",
        ]
        if caption_above:
            bits.append(caption_minipage(caption_above))
            bits.append(r"\\[0.40em]")
        if path:
            bits.append(
                rf"\includegraphics[width=\linewidth,height=0.32\textheight,keepaspectratio]{{{path}}}"
            )
            bits.append(r"\\[0.40em]")
        bits.append(rf"\resizebox{{\linewidth}}{{!}}{{{latex}}}")
        if caption_below:
            bits.append(r"\\[0.40em]")
            bits.append(caption_minipage(caption_below))
        bits.append(r"\end{minipage}")
        body = "\n".join(bits)
    elif not path:
        return ""
    else:
        has_caption = bool(caption_above or caption_below)
        if compact:
            img_height = r"0.55\textheight"
        elif has_caption:
            img_height = r"0.62\textheight"
        else:
            img_height = r"0.85\textheight"
        bits = [r"\begin{center}"]
        if has_caption:
            bits.append(r"\begin{minipage}{\linewidth}")
            bits.append(r"\centering")
        if caption_above:
            bits.append(caption_minipage(caption_above))
            bits.append(r"\\[0.40em]")
        bits.append(
            rf"\includegraphics[width=\linewidth,height={img_height},keepaspectratio]{{{path}}}"
        )
        if caption_below:
            bits.append(r"\\[0.40em]")
            bits.append(caption_minipage(caption_below))
        if has_caption:
            bits.append(r"\end{minipage}")
        bits.append(r"\end{center}")
        body = "\n".join(bits)
    if hide:
        commented = "\n".join("% " + line if line else "%" for line in body.splitlines())
        return "% Don't show the image\n" + commented
    return body


def figure_text(block: dict) -> str:
    # A confirmed blank figure keeps empty `text` and must not fall back to OCR.
    if "text" in block:
        return (block.get("text") or "").strip()
    return (block.get("ocr_text") or "").strip()


def annotate_lines(text: str, annotator: Annotator, register: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            out.append("")
            continue
        out.append(annotator.annotate(stripped, register))
    return "\n\n".join(part for part in out if part is not None)


def plain_lines(text: str) -> str:
    parts = [escape_latex(line.strip()) for line in text.splitlines() if line.strip()]
    return "\n\n".join(parts)


def zh_paragraph(body: str) -> str:
    if not body.strip():
        return ""
    return body.strip()


def heading_zh(block: dict) -> str:
    text = escape_latex((block.get("text") or "").strip())
    if not text:
        return ""
    level = int(block.get("level") or 2)
    size = r"\large" if level <= 2 else r"\normalsize"
    return rf"\par\medskip\noindent{{\bfseries{size} {text}\par}}"


def heading_wu(mixed: str, block: dict) -> str:
    text = (mixed or "").strip()
    if not text:
        return ""
    level = int(block.get("level") or 2)
    size = r"\large" if level <= 2 else r"\normalsize"
    return rf"\par\medskip\noindent{{\bfseries{size} {text}\par}}"


def render_list_zh(block: dict) -> str:
    env = "enumerate" if block.get("ordered") else "itemize"
    lines = [rf"\begin{{{env}}}"]
    for item in block.get("items") or []:
        text = escape_latex((item.get("text") or "").strip())
        lines.append(rf"\item {text}")
        child = item.get("children")
        if child:
            lines.append(render_list_zh(child))
    lines.append(rf"\end{{{env}}}")
    return "\n".join(lines)


def render_list_wu(block: dict, trans_list: dict | None, mixed_fn) -> tuple[str, list[str]]:
    env = "enumerate" if block.get("ordered") else "itemize"
    lines = [rf"\begin{{{env}}}"]
    missing: list[str] = []
    trans_items = (trans_list or {}).get("items") or []
    for i, item in enumerate(block.get("items") or []):
        tr = trans_items[i] if i < len(trans_items) else {}
        mixed, miss = mixed_fn(tr if tr.get("wu") or tr.get("han") else {"han": item.get("text") or ""})
        missing.extend(miss)
        body = mixed or escape_latex((item.get("text") or "").strip())
        lines.append(rf"\item {body}")
        child = item.get("children")
        if child:
            child_tr = tr.get("children") if isinstance(tr, dict) else None
            nested, nested_miss = render_list_wu(child, child_tr, mixed_fn)
            missing.extend(nested_miss)
            lines.append(nested)
    lines.append(rf"\end{{{env}}}")
    return "\n".join(lines), missing


def translated_table(source_table: dict, trans_table: dict | None) -> dict:
    if not trans_table:
        return source_table
    headers = []
    src_headers = source_table.get("headers") or []
    tr_headers = trans_table.get("headers") or []
    for i, header in enumerate(src_headers):
        cell = tr_headers[i] if i < len(tr_headers) else header
        headers.append(cell)
    rows = []
    src_rows = source_table.get("rows") or []
    tr_rows = trans_table.get("rows") or []
    for r, row in enumerate(src_rows):
        tr_row = tr_rows[r] if r < len(tr_rows) else []
        out_row = []
        for c, cell in enumerate(row):
            out_row.append(tr_row[c] if c < len(tr_row) else cell)
        rows.append(out_row)
    return {"headers": headers, "rows": rows, "caption": source_table.get("caption") or ""}


def cell_plain(cell) -> str:
    if isinstance(cell, dict):
        return str(cell.get("han") or cell.get("text") or "")
    return str(cell or "")


def siauzy_or_annotate(cell: str, annotator: Annotator, register: str) -> str:
    raw = (cell or "").strip()
    if not raw:
        return ""
    glyph = lookup_siauzy(raw)
    if glyph and re.fullmatch(r"[A-Za-z]+(?:\([A-Za-z]+\))?", raw):
        return r"\goetsuinline{" + glyph + "}"
    return annotator.annotate(raw, register)


def table_needs_longtable(table: dict) -> bool:
    headers = table.get("headers") or []
    rows = table.get("rows") or []
    cols = max(len(headers), max((len(r) for r in rows), default=0), 1)
    chars = sum(len(cell_plain(c)) for row in rows for c in row)
    return len(rows) > 8 or cols >= 5 or chars > 400


def render_table(table: dict, cell_fn) -> str:
    headers = list(table.get("headers") or [])
    rows = table.get("rows") or []
    cols = max(len(headers), max((len(r) for r in rows), default=0), 1)
    chars = sum(len(cell_plain(c)) for row in rows for c in row)
    use_long = table_needs_longtable(table)
    if cols >= 5:
        size = r"\scriptsize"
    elif chars > 400:
        size = r"\footnotesize"
    else:
        size = r"\small"
    def render_cell(cell) -> str:
        return break_table_runs(cell_fn(cell))
    ruby_setup = [
        r"\renewcommand{\rubyfont}{\fontsize{5.0}{5.6}\selectfont}",
        r"\renewcommand{\ruby}[2]{\origRuby{#1}{{\rubyfont #2}}}",
        r"\setlength{\extrarowheight}{1.6pt}",
        r"\emergencystretch=1.5em",
    ]
    if use_long:
        width = rf"\dimexpr 0.98\linewidth/{cols}-2\tabcolsep\relax"
        spec = " ".join([rf">{{\raggedright\arraybackslash}}p{{{width}}}"] * cols)
        env_begin = rf"\begin{{longtable}}{{{spec}}}"
        env_end = r"\end{longtable}"
        open_bits = [
            r"\begingroup",
            size,
            *ruby_setup,
            r"\setlength{\tabcolsep}{2.2pt}",
            env_begin,
            r"\hline",
        ]
        close_bits = [r"\hline", env_end, r"\endgroup"]
    else:
        spec = " ".join([r">{\raggedright\arraybackslash}X"] * cols)
        open_bits = [
            r"\begin{center}",
            r"\begingroup",
            size,
            *ruby_setup,
            rf"\begin{{tabularx}}{{\linewidth}}{{{spec}}}",
            r"\hline",
        ]
        close_bits = [r"\hline", r"\end{tabularx}", r"\endgroup", r"\end{center}"]
    lines = list(open_bits)
    if headers:
        padded = headers + [""] * (cols - len(headers))
        lines.append(" & ".join(render_cell(h) for h in padded) + r" \\")
        lines.append(r"\hline")
        if use_long:
            lines.append(r"\endhead")
    for row in rows:
        cells = list(row) + [""] * (cols - len(row))
        lines.append(" & ".join(render_cell(c) for c in cells) + r" \\")
    lines.extend(close_bits)
    return "\n".join(lines)


def render_figure_zh(
    n: int,
    block: dict,
    caption_above: str = "",
    caption_below: str = "",
) -> str:
    # Visual figures embed the original screenshot. Prose and slide figures
    # stay as recovered plain Chinese. All files remain in pics/essays.
    if is_visual_figure(n, block):
        hide = (n, int(block.get("index") or 0)) in HIDDEN_ZH_FIGURES
        return render_visual_figure(
            n, block, caption_above, caption_below, hide=hide
        )
    text = figure_text(block)
    layout = (block.get("layout") or "").strip() or ("scan" if n == 14 else "plain")
    table = block.get("table")
    bits: list[str] = []
    if table:
        caption = (table.get("caption") or "").strip()
        if caption:
            bits.append(zh_paragraph(escape_latex(caption)))
        bits.append(render_table(table, lambda cell: escape_latex((cell or "").strip())))
        extra = text
        if extra and extra != caption:
            body = plain_lines(extra) if layout != "plain" else escape_latex(extra)
            bits.append(zh_paragraph(body))
        return "\n".join(bit for bit in bits if bit)
    if not text:
        return ""
    body = plain_lines(text) if layout in {"prose", "chart", "scan"} else escape_latex(text)
    return zh_paragraph(body)


def render_figure_wu(n: int, block: dict, annotator: Annotator, register: str) -> str:
    if is_visual_figure(n, block):
        return render_visual_figure(n, block)
    text = figure_text(block)
    layout = (block.get("layout") or "").strip() or ("scan" if n == 14 else "plain")
    table = block.get("table")
    bits: list[str] = []
    if table:
        bits.append(
            render_table(
                table,
                lambda cell: siauzy_or_annotate(cell, annotator, register),
            )
        )
        extra = text
        caption = (table.get("caption") or "").strip()
        if extra and extra != caption:
            bits.append(
                annotate_lines(extra, annotator, register)
                if layout != "plain"
                else annotator.annotate(extra, register)
            )
        caption_bits = []
        if caption:
            caption_bits.append(annotator.annotate(caption, register))
        return "\n".join(caption_bits + bits)
    if not text:
        return ""
    if layout in {"prose", "chart", "scan"}:
        bits.append(annotate_lines(text, annotator, register))
    else:
        bits.append(annotator.annotate(text, register))
    return "\n".join(bits)


AUTHOR_LABEL = re.compile(r"作者\s*[：:]")
AUTHOR_LABEL_RUBY = re.compile(r"\\ruby\{作者\}\{[^}]*\}\s*[：:]")


def display_title(title: str) -> str:
    return AUTHOR_LABEL.sub("", title or "").strip()


def strip_author_label_mixed(text: str) -> str:
    text = AUTHOR_LABEL_RUBY.sub("", text or "")
    text = AUTHOR_LABEL.sub("", text)
    return re.sub(r"[ \t]+", " ", text).strip()


def chapter_title_zh(title: str) -> str:
    plain = escape_latex(display_title(title))
    return rf"\chapter[{plain}]{{{plain}}}"


def mixed_heading(title: str, annotator: Annotator, mixed: str = "") -> str:
    if mixed.strip():
        annotated = strip_author_label_mixed(mixed)
    else:
        annotated = annotator.annotate(display_title(title), "literary")
    return "\n".join(
        [
            r"\clearpage",
            r"\begingroup",
            r"\wuessaysetup",
            r"\noindent{\Large\bfseries " + annotated + r"\par}",
            r"\vspace{0.8em}",
        ]
    )


AUTHOR_LINE = re.compile(r"^作者\s*[：:]\s*(.+)$")
TITLE_AUTHOR = re.compile(
    r"(?:作者\s*[：:]\s*|/\s*)([^\s/]+)\s*$"
    r"|–\s*([^\s–—]+)\s+\d{4}\s*$"
)


def normalize_heading(text: str) -> str:
    return re.sub(r"\s+", "", (text or "").strip())


def essay_author(source: dict) -> str:
    for block in source.get("blocks") or []:
        match = AUTHOR_LINE.match((block.get("text") or "").strip())
        if match:
            return match.group(1).strip()
    title = (source.get("title") or "").strip()
    match = TITLE_AUTHOR.search(title)
    if match:
        name = (match.group(1) or match.group(2) or "").strip()
        if name and name != source.get("author"):
            return name
    return (source.get("author") or "").strip()


def skip_opening_block(block: dict, title: str, author: str) -> bool:
    text = (block.get("text") or "").strip()
    if not text:
        return False
    if normalize_heading(text) == normalize_heading(title):
        return True
    match = AUTHOR_LINE.match(text)
    if match and match.group(1).strip() == author:
        return True
    # Essay 13 repeats the paper title and author in English after the Chinese heading.
    if text == "Guo Weidong" and author == "郭衛東":
        return True
    if text.startswith("The Silk Road (Continued)") and "南京布" in title:
        return True
    return False


TEXTBOOK_WORDS = [
    "上海", "上海語", "實用", "增補", "儂", "我倪", "伊拉", "阿拉", "地頭", "地個", "地歇",
    "阿里", "啥人", "啥地方", "今朝", "明朝", "昨日", "辰光", "物事", "事體", "交關",
    "勿要", "勿曾", "嘸沒", "無沒", "曉得", "有數", "那能", "幾化", "白相", "銅錢",
    "洋錢", "德律風", "黃包車", "東洋", "東洋車", "新聞紙", "小菜", "生活", "先生",
    "學生子", "學堂", "朋友", "弟兄", "自家", "大家", "一道", "常莊", "作興", "格咯",
    "實蓋", "哪能", "啥辰光", "現在", "因為", "所以", "但是", "而且", "如果", "比較",
    "王廷珏", "小林榮居", "藤村義朗", "村井倉松", "吳淞路", "大興里", "海甯路",
    "印刷所", "發行所", "出版部", "通商口岸", "鳳毛麟角", "中國", "中日", "日本",
    "研究", "學習", "關係", "經驗", "學者", "政治", "經濟", "發展", "彼此", "溝通",
    "親善", "出版", "著者", "版權", "所有", "複製", "不許", "發行", "印刷", "電話",
]


def load_word_list(readings: dict) -> list[str]:
    data = json.loads(LEXICON.read_text(encoding="utf-8"))
    words = set(TEXTBOOK_WORDS)
    words.update(data.get("content", {}).values())
    words.update(readings.get("words") or {})
    words.update(readings.get("compound_literary") or {})
    words.update(readings.get("compound_colloquial") or {})
    words.update(
        [
            "個", "勿", "勒", "是", "過", "撥", "搭", "末", "咾", "哉", "也", "呀",
            "呢", "吧", "啦", "勒海", "勒拉", "勒浪", "勿要", "嘸沒", "是勿是", "勿是",
        ]
    )
    for path in sorted(TRANSLATIONS.glob("*.json")):
        trans = json.loads(path.read_text(encoding="utf-8"))
        for block in trans.get("blocks") or []:
            for tok in (block.get("han") or "").replace("\n", " ").split():
                hans = "".join(ch for ch in tok if HAN_RE.match(ch))
                if len(hans) > 1:
                    words.add(hans)
    try:
        import jieba
    except ImportError:
        jieba = None
    if jieba is not None:
        jieba.initialize()
        for word in words:
            if len(word) > 1:
                jieba.add_word(word, freq=10**6)
    return sorted((w for w in words if w and len(w) > 1), key=len, reverse=True)


def han_is_char_spaced(han: str) -> bool:
    toks = [tok for tok in tokenize(han) if any(HAN_RE.match(ch) for ch in tok)]
    if len(toks) < 8:
        return False
    singles = sum(1 for tok in toks if len([ch for ch in tok if HAN_RE.match(ch)]) == 1)
    return singles / len(toks) >= 0.7


def resegment_han(han: str, words: list[str]) -> str:
    punct = set("，。？！：；、,.!?:;（）「」『』《》〈〉“”‘’—…·□【】")
    word_set = set(words)
    try:
        import jieba
    except ImportError:
        jieba = None
    out_lines: list[str] = []
    for line in han.splitlines():
        i = 0
        tokens: list[str] = []
        while i < len(line):
            ch = line[i]
            if ch.isspace():
                i += 1
                continue
            if ch in punct:
                tokens.append(ch)
                i += 1
                continue
            if not HAN_RE.match(ch):
                j = i + 1
                while (
                    j < len(line)
                    and not line[j].isspace()
                    and line[j] not in punct
                    and not HAN_RE.match(line[j])
                ):
                    j += 1
                tokens.append(line[i:j])
                i = j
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
        if jieba is not None:
            merged: list[str] = []
            buf: list[str] = []

            def flush_buf() -> None:
                if not buf:
                    return
                text = "".join(buf)
                if len(text) == 1:
                    merged.append(text)
                else:
                    merged.extend(tok for tok in jieba.cut(text) if tok)
                buf.clear()

            for tok in tokens:
                if len(tok) == 1 and HAN_RE.match(tok) and tok not in word_set:
                    buf.append(tok)
                else:
                    flush_buf()
                    merged.append(tok)
            flush_buf()
            tokens = merged
        glued: list[str] = []
        for tok in tokens:
            if glued and tok in punct:
                glued[-1] += tok
            else:
                glued.append(tok)
        out_lines.append(" ".join(glued))
    return "\n".join(out_lines)


def author_line_zh(author: str) -> str:
    if not author:
        return ""
    return r"\noindent " + escape_latex(author)


def author_line_wu(author: str, annotator: Annotator) -> str:
    if not author:
        return ""
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9 .'-]*", author):
        name = escape_latex(author)
    elif all(HAN_RE.match(ch) for ch in author):
        readings = [annotator.reading_for(ch, "literary") for ch in author]
        name = annotator.ruby_word(author, readings)
    else:
        name = annotator.annotate(author, "literary")
    return r"\noindent " + name


def load_translation(n: int) -> dict:
    path = TRANSLATIONS / f"{n:02d}.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def mixed_translation(
    n: int,
    block_tr: dict,
    function,
    content,
    max_len,
    readings: dict,
    words: list[str] | None = None,
) -> tuple[str, list[str]]:
    wu = block_tr.get("wu") or ""
    han = block_tr.get("han") or ""
    if not wu.strip():
        return "", []
    original_han = han
    if words and (n == 14 or han_is_char_spaced(han)):
        han = resegment_han(han, words)
    register = "colloquial" if n in COLLOQUIAL_ESSAYS else "literary"
    aligned = (
        aligned_mixed_latex(han, wu, readings, register, function, n) if han.strip() else None
    )
    if not aligned and han != original_han and original_han.strip():
        aligned = aligned_mixed_latex(original_han, wu, readings, register, function, n)
    if aligned:
        return aligned
    return wu_to_mixed_latex(
        wu, function, content, max_len, keep_phonetic_latin=n in PHONETIC_LATIN_ESSAYS
    )


def build_chapter(
    n: int, annotator: Annotator, function, content, max_len, readings: dict,
    words: list[str] | None = None,
) -> tuple[str, str, str, list[str]]:
    source = json.loads((SOURCE / f"{n:02d}.json").read_text(encoding="utf-8"))
    trans = load_translation(n)
    trans_blocks = {int(b["i"]): b for b in trans.get("blocks") or []}
    missing: list[str] = []
    author = essay_author(source)
    heading_mixed = ""
    blocks = source.get("blocks") or []
    if blocks and blocks[0].get("type") == "heading":
        heading_mixed, miss = mixed_translation(
            n, trans_blocks.get(0) or {}, function, content, max_len, readings, words
        )
        missing.extend(miss)
    zh = [
        f"% Essay {n:02d} Chinese; rebuilt by scripts/build_essays.py",
        chapter_title_zh(source["title"]),
        "",
    ]
    wu = [
        f"% Essay {n:02d} Goetsuese; rebuilt by scripts/build_essays.py",
        mixed_heading(source["title"], annotator, heading_mixed),
        "",
    ]
    title_has_author = bool(author) and author in source["title"]
    zh_author = "" if title_has_author else author_line_zh(author)
    wu_author = "" if title_has_author else author_line_wu(author, annotator)
    if zh_author:
        zh.append(zh_author)
        zh.append("")
    if wu_author:
        wu.append(wu_author)
        wu.append("")
    consumed, caption_above, caption_below = figure_caption_plan(n, source["blocks"])

    def caption_pair(block_i: int | None) -> tuple[str, str]:
        if block_i is None:
            return "", ""
        cap_block = source["blocks"][block_i]
        cap_text = (cap_block.get("text") or "").strip()
        zh_cap = escape_latex(cap_text)
        cap_tr = trans_blocks.get(block_i) or {}
        wu_cap, cap_miss = mixed_translation(
            n, cap_tr, function, content, max_len, readings, words
        )
        missing.extend(cap_miss)
        if not wu_cap and cap_text:
            wu_cap = annotator.annotate(cap_text, register_for(n, cap_text))
        return zh_cap, wu_cap

    for i, block in enumerate(source["blocks"]):
        if i in consumed:
            continue
        if skip_opening_block(block, source["title"], author):
            continue
        register = register_for(n, block.get("text") or "")
        block_tr = trans_blocks.get(i) or {}
        mixed, miss = mixed_translation(
            n, block_tr, function, content, max_len, readings, words
        )
        missing.extend(miss)
        if block["type"] == "heading":
            zh_head = heading_zh(block)
            if zh_head:
                zh.append(zh_head)
                zh.append("")
            wu_head = heading_wu(mixed, block)
            if wu_head:
                wu.append(wu_head)
                wu.append("")
            elif block.get("text"):
                wu.append(heading_wu(annotator.annotate(block.get("text") or "", register), block))
                wu.append("")
            continue
        if block["type"] == "list":
            zh.append(render_list_zh(block))
            zh.append("")
            wu_list, list_miss = render_list_wu(
                block,
                block_tr,
                lambda tr: mixed_translation(
                    n, tr, function, content, max_len, readings, words
                ),
            )
            missing.extend(list_miss)
            wu.append(wu_list)
            wu.append("")
            continue
        if block["type"] == "table":
            source_table = block.get("table") or {}
            zh.append(render_table(source_table, lambda cell: escape_latex(cell_plain(cell).strip())))
            zh.append("")
            wu_table = translated_table(source_table, block_tr.get("table"))
            def wu_cell(cell, _n=n):
                if isinstance(cell, dict) and (cell.get("wu") or cell.get("han")):
                    rendered, cell_miss = mixed_translation(
                        _n, cell, function, content, max_len, readings, words
                    )
                    missing.extend(cell_miss)
                    if rendered:
                        return rendered
                return siauzy_or_annotate(cell_plain(cell), annotator, register)
            wu.append(render_table(wu_table, wu_cell))
            wu.append("")
            continue
        if block["type"] == "caption":
            text = block.get("text") or ""
            zh_body = zh_paragraph(plain_lines(text) or escape_latex(text))
            if zh_body:
                zh.append(zh_body)
                zh.append("")
            if mixed:
                wu.append(mixed)
                wu.append("")
            elif text.strip():
                wu.append(annotator.annotate(text, register))
                wu.append("")
            continue
        if block["type"] == "figure":
            zh_above, wu_above = caption_pair(caption_above.get(i))
            zh_below, wu_below = caption_pair(caption_below.get(i))
            if not zh_below:
                alt = (block.get("alt") or "").strip()
                if alt:
                    zh_below = escape_latex(alt)
                    wu_below = annotator.annotate(alt, register)
            zh_figure = render_figure_zh(n, block, zh_above, zh_below)
            if zh_figure:
                zh.append(zh_figure)
                zh.append("")
            if is_visual_figure(n, block):
                recovered = "" if is_poem_figure(n, block) else (mixed.strip() if mixed else "")
                recovered_len = recovered_han_len(block_tr, block)
                caption_like = bool(recovered) and recovered_len <= CAPTION_LIKE_RECOVERED
                long_note = bool(recovered) and not caption_like
                wu_below_final = wu_below
                if caption_like:
                    wu_below_final = join_figure_notes(wu_below, recovered)
                wu_figure = render_visual_figure(
                    n,
                    block,
                    wu_above,
                    wu_below_final,
                    compact=long_note,
                )
                if wu_figure:
                    wu.append(wu_figure)
                    wu.append("")
                if long_note:
                    note = figure_note(mixed)
                    if note:
                        wu.append(note)
                        wu.append("")
            elif mixed:
                wu.append(mixed)
                wu.append("")
            else:
                wu_figure = render_figure_wu(n, block, annotator, register)
                if wu_figure:
                    wu.append(wu_figure)
                    wu.append("")
        else:
            text = block.get("text") or ""
            zh_body = zh_paragraph(plain_lines(text) or escape_latex(text))
            if zh_body:
                zh.append(zh_body)
                zh.append("")
            if mixed:
                wu.append(mixed)
                wu.append("")
            elif text.strip():
                wu.append(annotator.annotate(text, register))
                wu.append("")
    wu.append(r"\endgroup")
    wrapper = "\n".join(
        [
            f"% Essay {n:02d}; rebuilt by scripts/build_essays.py",
            f"% Chinese, then Goetsuese.",
            rf"\input{{chapters/zh/{n:02d}.tex}}",
            rf"\input{{chapters/wu/{n:02d}.tex}}",
            "",
        ]
    )
    return "\n".join(zh) + "\n", "\n".join(wu) + "\n", wrapper, missing


def verse_lines(text: str) -> list[str]:
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def render_zh_verse(text: str) -> str:
    lines = [escape_latex(line) for line in verse_lines(text)]
    if not lines:
        return ""
    return "\\\\\n".join(lines) + r"\par"


def render_wu_verse(
    n: int,
    han: str,
    wu: str,
    function,
    content,
    max_len,
    readings: dict,
    words: list[str] | None,
) -> tuple[str, list[str]]:
    han_lines = verse_lines(han)
    wu_lines = verse_lines(wu)
    missing: list[str] = []
    rendered: list[str] = []
    count = max(len(han_lines), len(wu_lines))
    for i in range(count):
        block_tr = {
            "han": han_lines[i] if i < len(han_lines) else "",
            "wu": wu_lines[i] if i < len(wu_lines) else "",
        }
        mixed, miss = mixed_translation(
            n, block_tr, function, content, max_len, readings, words
        )
        missing.extend(miss)
        if mixed:
            rendered.append(mixed)
        elif block_tr["han"]:
            rendered.append(escape_latex(block_tr["han"]))
    if not rendered:
        return "", missing
    return "\\\\\n".join(rendered) + r"\par", missing


def find_figure_block(source: dict, index: int) -> tuple[int, dict] | None:
    for i, block in enumerate(source.get("blocks") or []):
        if block.get("type") == "figure" and int(block.get("index") or 0) == index:
            return i, block
    return None


def collect_poems() -> list[dict]:
    records: list[dict] = []
    for (n, index), meta in POEM_FIGURES.items():
        source = json.loads((SOURCE / f"{n:02d}.json").read_text(encoding="utf-8"))
        found = find_figure_block(source, index)
        if not found:
            continue
        block_i, block = found
        trans = load_translation(n)
        trans_blocks = {int(b["i"]): b for b in trans.get("blocks") or []}
        block_tr = trans_blocks.get(block_i) or {}
        records.append(
            {
                "essay": n,
                "figure": index,
                "block": block_i,
                "slug": meta["slug"],
                "title": meta["title"],
                "source_label": meta["source_label"],
                "source_label_han": meta.get("source_label_han") or "",
                "source_label_wu": meta.get("source_label_wu") or "",
                "source": figure_text(block),
                "han": block_tr.get("han") or "",
                "wu": block_tr.get("wu") or "",
            }
        )
    return records


def build_poems_chapter(
    annotator: Annotator,
    function,
    content,
    max_len,
    readings: dict,
    words: list[str] | None = None,
) -> tuple[str, str, str, list[str]]:
    records = collect_poems()
    missing: list[str] = []
    title_zh = "詩歌翻譯"
    title_han = "詩歌 翻譯"
    title_wu = "shiy kou fae yiq"
    title_note_zh = "從圖裏譯出的詩歌。原先不屬於論文正文，留在這裏備用。"
    title_note_han = "搿種 詩歌 是 從 圖 裏向 翻譯 出來 個。原來 勿 屬於 論文，保留 勒 此地，以後 好 用。"
    title_note_wu = (
        "gheq cion shiy kou zy tson du li hian fae yiq tsheq lai gheq ."
        " ngioe lai veq cioq i len ven , pau lieu leq tsy di , yi gheu hau yon ."
    )
    heading_mixed, heading_miss = mixed_translation(
        1,
        {"han": title_han, "wu": title_wu},
        function,
        content,
        max_len,
        readings,
        words,
    )
    missing.extend(heading_miss)
    if not heading_mixed:
        heading_mixed = annotator.annotate(title_zh, "literary")
    note_mixed, note_miss = mixed_translation(
        1,
        {"han": title_note_han, "wu": title_note_wu},
        function,
        content,
        max_len,
        readings,
        words,
    )
    missing.extend(note_miss)
    if not note_mixed:
        note_mixed = annotator.annotate(title_note_zh, "literary")
    zh = [
        "% Poems appendix Chinese/original; rebuilt by scripts/build_essays.py",
        chapter_title_zh(title_zh),
        "",
        title_note_zh,
        "",
    ]
    wu = [
        "% Poems appendix Goetsuese; rebuilt by scripts/build_essays.py",
        mixed_heading(title_zh, annotator, heading_mixed),
        "",
        note_mixed,
        "",
    ]
    for rec in records:
        zh.append(r"\noindent{\bfseries " + escape_latex(rec["title"]) + r"\par}")
        zh.append("")
        zh.append(escape_latex(rec["source_label"]) + r"。拉丁語原文。")
        zh.append("")
        zh_verse = render_zh_verse(rec["source"])
        if zh_verse:
            zh.append(r"{\raggedright")
            zh.append(zh_verse)
            zh.append("}")
            zh.append("")
        wu.append(r"\noindent{\bfseries " + escape_latex(rec["title"]) + r"\par}")
        wu.append("")
        label_mixed, label_miss = mixed_translation(
            rec["essay"],
            {"han": rec.get("source_label_han") or "", "wu": rec.get("source_label_wu") or ""},
            function,
            content,
            max_len,
            readings,
            words,
        )
        missing.extend(label_miss)
        wu.append(label_mixed or annotator.annotate(rec["source_label"] + "。播音體翻譯。", "literary"))
        wu.append("")
        wu_verse, miss = render_wu_verse(
            rec["essay"],
            rec["han"],
            rec["wu"],
            function,
            content,
            max_len,
            readings,
            words,
        )
        missing.extend(miss)
        if wu_verse:
            wu.append(r"{\raggedright")
            wu.append(wu_verse)
            wu.append("}")
            wu.append("")
    wu.append(r"\endgroup")
    wrapper = "\n".join(
        [
            "% Poems appendix; rebuilt by scripts/build_essays.py",
            "% Original, then Goetsuese.",
            r"\input{chapters/zh/poems.tex}",
            r"\input{chapters/wu/poems.tex}",
            "",
        ]
    )
    POEMS.mkdir(parents=True, exist_ok=True)
    (POEMS / "index.json").write_text(
        json.dumps({"poems": records}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return "\n".join(zh) + "\n", "\n".join(wu) + "\n", wrapper, missing


def main() -> int:
    parser = argparse.ArgumentParser(description="Build essay chapters")
    parser.add_argument("--only", type=int, default=0, help="Build a single essay number")
    args = parser.parse_args()
    readings = json.loads(READINGS.read_text(encoding="utf-8"))
    annotator = Annotator(readings)
    function, content, max_len = load_lexicon()
    words = load_word_list(readings)
    CHAPTERS.mkdir(parents=True, exist_ok=True)
    (CHAPTERS / "zh").mkdir(parents=True, exist_ok=True)
    (CHAPTERS / "wu").mkdir(parents=True, exist_ok=True)
    all_missing: list[str] = []
    essay_numbers = [args.only] if args.only else list(range(1, 20))
    for n in essay_numbers:
        zh_body, wu_body, wrapper, missing = build_chapter(
            n, annotator, function, content, max_len, readings, words
        )
        zh_out = CHAPTERS / "zh" / f"{n:02d}.tex"
        wu_out = CHAPTERS / "wu" / f"{n:02d}.tex"
        wrap_out = CHAPTERS / f"{n:02d}.tex"
        zh_out.write_text(zh_body, encoding="utf-8")
        wu_out.write_text(wu_body, encoding="utf-8")
        wrap_out.write_text(wrapper, encoding="utf-8")
        all_missing.extend(f"{n:02d}:{tok}" for tok in missing)
        print(f"wrote zh/{zh_out.name} wu/{wu_out.name} {wrap_out.name}")
    if not args.only:
        zh_body, wu_body, wrapper, missing = build_poems_chapter(
            annotator, function, content, max_len, readings, words
        )
        (CHAPTERS / "zh" / "poems.tex").write_text(zh_body, encoding="utf-8")
        (CHAPTERS / "wu" / "poems.tex").write_text(wu_body, encoding="utf-8")
        (CHAPTERS / "poems.tex").write_text(wrapper, encoding="utf-8")
        all_missing.extend(f"poems:{tok}" for tok in missing)
        print("wrote zh/poems.tex wu/poems.tex poems.tex")
    unknown = sorted({item.split(':', 1)[1] for item in all_missing})
    if annotator.missing:
        miss_chars = sorted(set(annotator.missing))
        (BOOK / "raw" / "readings" / "missing-annotation.json").write_text(
            json.dumps(miss_chars, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"annotation gaps: {len(miss_chars)}")
    if unknown:
        print(f"unmapped Wu tokens ({len(unknown)}):")
        for item in unknown[:80]:
            print(" ", item)
    print("chapters built")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
