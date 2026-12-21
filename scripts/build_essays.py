#!/usr/bin/env python3
"""Build essay chapters: annotated source plus mixed-script 播音體."""

from __future__ import annotations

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


def escape_latex(text: str) -> str:
    text = text.replace("⋯", "……").replace("∅", "Ø")
    for old, new in LATEX_ESCAPE:
        text = text.replace(old, new)
    return text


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
    return r"\wupart{" + "".join(glyphs) + "}"


def load_lexicon() -> tuple[set[str], dict[str, str], int]:
    data = json.loads(LEXICON.read_text(encoding="utf-8"))
    function = set(data["function"])
    content = {k.lower(): v for k, v in data["content"].items()}
    max_len = 1
    for key in list(function) + list(content):
        max_len = max(max_len, len(key.split()))
    return function, content, max_len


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
        for ch in raw:
            if ch in PUNCT_MAP or ch in "，。？！：；、（）「」『』《》":
                if buf:
                    tokens.append(buf)
                    buf = ""
                tokens.append(ch)
            else:
                buf += ch
        if buf:
            tokens.append(buf)
    return tokens


def segment_wu(tokens: list[str], function: set[str], content: dict[str, str], max_len: int):
    out = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok == "\n":
            out.append(("break", "\n", ""))
            i += 1
            continue
        if tok in PUNCT_MAP or tok in "，。？！：；、（）「」『』《》":
            out.append(("punct", PUNCT_MAP.get(tok, tok), ""))
            i += 1
            continue
        if re.fullmatch(r"[0-9]+(?:[.:/-][0-9]+)*", tok) or tok.startswith(("http://", "https://", "@", "zh.")) or (
            re.search(r"[A-Z]", tok)
        ):
            out.append(("latin", tok, ""))
            i += 1
            continue
        matched = False
        for n in range(min(max_len, len(tokens) - i), 0, -1):
            span = tokens[i : i + n]
            if any(t == "\n" or t in PUNCT_MAP or t in "，。？！：；、（）「」『』《》" for t in span):
                continue
            key = " ".join(strip_tone(t) for t in span)
            if key in function:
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
        if key in function or key == "zy":
            out.append(("function", key, key))
        elif re.fullmatch(r"[A-Za-z]+", tok):
            out.append(("unknown", key, key))
        else:
            out.append(("latin", tok, ""))
        i += 1
    return out


def wu_content_latex(ngven: str, han: str, missing: list[str]) -> str:
    sylls = ngven.split()
    chars = list(han)
    if len(chars) != len(sylls):
        glyphs = []
        for tok in sylls:
            glyph = lookup_siauzy(tok)
            if not glyph:
                missing.append(tok)
                glyph = tok
            glyphs.append(glyph)
        return r"\wuruby{" + escape_latex(han) + "}{" + "".join(glyphs) + "}"
    bits: list[str] = []
    for ch, tok in zip(chars, sylls):
        if not HAN_RE.match(ch):
            bits.append(escape_latex(ch))
            continue
        glyph = lookup_siauzy(tok)
        if not glyph:
            missing.append(tok)
            bits.append(escape_latex(ch))
        else:
            bits.append(r"\wuruby{" + escape_latex(ch) + "}{" + glyph + "}")
    return "".join(bits)


HAN_FUNCTION = set(FUNCTION_HAN)


def aligned_mixed_latex(
    han: str,
    wu: str,
    readings: dict,
    register: str,
    function: set[str],
) -> tuple[str, list[str]] | None:
    """Render mixed script from sidecar hanzi aligned to citation ngven."""
    missing: list[str] = []
    han_toks = tokenize(han)
    wu_toks = tokenize(wu)
    if not han_toks or not wu_toks:
        return None
    paragraphs: list[str] = []
    current: list[str] = []
    wi = 0

    def flush_para() -> None:
        if current:
            paragraphs.append("".join(current))
            current.clear()

    def add_piece(piece: str, kind: str) -> None:
        if current and kind != "punct":
            prev = current[-1]
            if not prev.endswith(("，", "。", "？", "！", "：", "；", "、", "（", "《", "「", "『", "【")):
                current.append(" ")
        current.append(piece)

    for tok in han_toks:
        if tok == "\n":
            flush_para()
            while wi < len(wu_toks) and wu_toks[wi] == "\n":
                wi += 1
            continue
        if tok in PUNCT or tok in PUNCT_MAP:
            add_piece(escape_latex(PUNCT_MAP.get(tok, tok)), "punct")
            if wi < len(wu_toks) and (wu_toks[wi] in PUNCT or wu_toks[wi] in PUNCT_MAP):
                wi += 1
            continue
        ng = word_to_ngven(tok, readings, register)
        if not ng:
            return None
        sylls = ng.split()
        taken: list[str] = []
        while wi < len(wu_toks) and len(taken) < len(sylls):
            if wu_toks[wi] == "\n" or wu_toks[wi] in PUNCT or wu_toks[wi] in PUNCT_MAP:
                break
            taken.append(wu_toks[wi])
            wi += 1
        if taken != sylls:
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
            add_piece(wu_content_latex(ng, tok, missing), "content")
    flush_para()
    if wi < len(wu_toks) and any(t not in PUNCT and t != "\n" for t in wu_toks[wi:]):
        return None
    body = "\n\n".join(r"\begin{mixedwu}" + p + r"\end{mixedwu}" for p in paragraphs)
    return body, missing


def wu_to_mixed_latex(text: str, function: set[str], content: dict[str, str], max_len: int) -> tuple[str, list[str]]:
    missing: list[str] = []
    unknown: list[str] = []
    tokens = tokenize_wu(text)
    segmented = segment_wu(tokens, function, content, max_len)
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
            if lookup_siauzy(surface):
                piece = siauzy_run(surface.split(), missing)
            elif re.fullmatch(r"[A-Za-z]+", surface):
                # Essay romanization without a Siauzy glyph, e.g. eli.
                piece = escape_latex(surface)
            else:
                unknown.append(surface)
                piece = escape_latex(surface)
        if current and kind != "punct":
            prev = current[-1]
            if not prev.endswith(("，", "。", "？", "！", "：", "；", "、", "（", "《", "「", "『")):
                current.append(" ")
        current.append(piece)
    flush_para()
    body = "\n\n".join(r"\begin{mixedwu}" + p + r"\end{mixedwu}" for p in paragraphs)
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

    def ruby_char(self, ch: str, reading: str | None) -> str:
        if not reading:
            self.missing.append(ch)
            return escape_latex(ch)
        glyph = lookup_siauzy(reading)
        if not glyph:
            self.missing.append(f"{ch}:{reading}")
            return escape_latex(ch)
        return r"\wuruby{" + escape_latex(ch) + "}{" + glyph + "}"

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
                for ch, syl in zip(matched, sylls):
                    out.append(self.ruby_char(ch, syl))
                i += len(matched)
                continue
            ch = text[i]
            if HAN_RE.match(ch):
                out.append(self.ruby_char(ch, self.reading_for(ch, register)))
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
    matches = list(folder.glob(f"{index:03d}.*")) if folder.exists() else []
    if not matches:
        return None
    return f"pics/essays/{n:02d}/{matches[0].name}"


def render_figure(n: int, block: dict, annotator: Annotator, register: str) -> str:
    path = figure_path(n, int(block["index"]))
    bits = []
    if path:
        bits.append(
            r"\begin{figure}[H]"
            "\n"
            r"\centering"
            "\n"
            rf"\includegraphics[width=\linewidth]{{{path}}}"
            "\n"
            r"\end{figure}"
        )
    text = (block.get("text") or block.get("ocr_text") or "").strip()
    if text:
        bits.append(r"\begin{srcwu}")
        bits.append(annotator.annotate(text, register))
        bits.append(r"\end{srcwu}")
    return "\n".join(bits)


def chapter_title(n: int, title: str, annotator: Annotator) -> str:
    annotated = annotator.annotate(title, "literary")
    toc = escape_latex(title)
    return rf"\chapter[{toc}]{{{annotated}}}"


def load_translation(n: int) -> dict:
    path = TRANSLATIONS / f"{n:02d}.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def build_chapter(n: int, annotator: Annotator, function, content, max_len, readings: dict) -> tuple[str, list[str]]:
    source = json.loads((SOURCE / f"{n:02d}.json").read_text(encoding="utf-8"))
    trans = load_translation(n)
    trans_blocks = {int(b["i"]): b for b in trans.get("blocks") or []}
    missing: list[str] = []
    lines = [
        f"% Essay {n:02d}; rebuilt by scripts/build_essays.py",
        chapter_title(n, source["title"], annotator),
        "",
    ]
    if source.get("author"):
        lines.append(r"\noindent " + annotator.annotate(f"作者：{source['author']}", "literary"))
        lines.append("")
    for i, block in enumerate(source["blocks"]):
        register = register_for(n, block.get("text") or "")
        lines.append(r"\qablock{原文}{")
        if block["type"] == "figure":
            lines.append(render_figure(n, block, annotator, register))
        else:
            text = block.get("text") or ""
            env = "srcwu"
            lines.append(rf"\begin{{{env}}}")
            lines.append(annotator.annotate(text, register))
            lines.append(rf"\end{{{env}}}")
        lines.append("}")
        block_tr = trans_blocks.get(i) or {}
        wu = block_tr.get("wu") or ""
        han = block_tr.get("han") or ""
        if wu.strip():
            register = "colloquial" if n in COLLOQUIAL_ESSAYS else "literary"
            aligned = aligned_mixed_latex(han, wu, readings, register, function) if han.strip() else None
            if aligned:
                mixed, miss = aligned
            else:
                mixed, miss = wu_to_mixed_latex(wu, function, content, max_len)
            missing.extend(miss)
            lines.append(r"\qablock{吳語}{")
            lines.append(mixed)
            lines.append("}")
        lines.append("")
    return "\n".join(lines) + "\n", missing


def main() -> int:
    readings = json.loads(READINGS.read_text(encoding="utf-8"))
    annotator = Annotator(readings)
    function, content, max_len = load_lexicon()
    CHAPTERS.mkdir(parents=True, exist_ok=True)
    all_missing: list[str] = []
    for n in range(1, 19):
        body, missing = build_chapter(n, annotator, function, content, max_len, readings)
        out = CHAPTERS / f"{n:02d}.tex"
        out.write_text(body, encoding="utf-8")
        all_missing.extend(f"{n:02d}:{tok}" for tok in missing)
        print(f"wrote {out.name}")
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
