# 吳語文集 STYLE

Language rules live in [`submodules/goetsuese-siauzy-skills`](submodules/goetsuese-siauzy-skills). Read that pack’s `SKILL.md` first, then apply this file. Local conventions win on glossary, mixed-script layout, proof formulae, and essay voice.

Locality and register: **吳語播音體** written Wu, matching the analects mixed-script treatment. Academic essay voice. Not Shanghai street colloquial, and not Standard Written Chinese with Wu words swapped in.

## Script layers

1. Compose the language first as 播音體 Wu.
2. Spell citation ngven (`q` for entering tone; no surface sandhi).
3. Render mixed script as ordinary paragraphs. Font selection lives in the preamble (`\goetsuPUAOn`); chapter files do not wrap paragraphs in `mixedwu` or `srcwu`:
   - function words as raw Siauzy
   - content words as hanzi with Siauzy furigana over the whole word: `\ruby{遠雷弗響}{…}`
   - Siauzy base with Han ruby: `\ruby{}{弗是}`
   - spaces between words
   - each Wu chapter starts with `\wuessaysetup` for leading and ragged-right
   - `\wuruby`, `\wupart`, `mixedwu`, `srcwu`, and `srczh` remain only as unused compatibility aliases
4. Source 原文 keeps original wording as plain Chinese paragraphs, with no Siauzy ruby. Latin, numbers, kana, and IPA stay as written.
5. Each displayed chapter is the full Chinese essay, then the full Goetsuese essay. Chinese lives in `chapters/zh/`; Goetsuese lives in `chapters/wu/`; `chapters/NN.tex` inputs both.
6. The chapter title and author name appear once at the opening. Print the author name alone, with no `作者：` label. Do not repeat the title as the first body paragraph, and do not add a second Medium byline when the essay already names its author.

## Readings

- MSC, classical Chinese, Japanese kanji, bibliography titles: literary 文讀.
- Quoted Wu and the 1925 Shanghai textbook: colloquial 白讀 where the dictionaries mark the split.
- Citation ngven only.

## 播音體 function words (Siauzy in running text)

Core particles and markers, stored as ngven:

- `gheq` 個, `veq` 勿, `leq` 勒, `zy` 是, `ku` 過
- `peq` 撥, `taeq` 搭, `va`, `niq`, `meq` 末, `ze`, `tu`, `zeu`
- `leq he`, `leq laq`, `leq laon`, `veq yeu`, `a veq`
- 播音體 aspect from essay 5: `tseq`, `li`, `tsy`, `eli`, `leq thaq`, `iq thaq`, `leq hu`, `iq hu`, `chi`, `sheq`, and stacked forms such as `leq thaq tseq`

Pronouns in 播音體 mixed script stay as content words with ruby unless the local lexicon marks them as function words: 我、儂、伊、阿拉.

## Translation rules

- Faithful to the source argument and tone.
- Wu syntax: 勿／嘸沒／個, topic-comment, resultative 得／勿, no 把／被／嗎 calques.
- Keep shared technical terms.
- Look up content words before coining.
- Quoted Old Yue in essay 16 is annotated as kanji with Goetsuese readings; do not invent Old Yue pronunciations.
- Essay 14 is already Wu: the Chinese half keeps the source wording without Siauzy; the Goetsuese half is a 播音體 mixed-script rendering of that Wu.

## Figures

Visual figures — charts, tables, photos, posters, and illustrated pages — are embedded from `pics/essays/` in both the Chinese half and the Goetsuese half. A caption that belongs to a figure is set with that figure, under the image or above it when the line introduces the following image, so it does not stand as a separate body paragraph. In the Goetsuese half, recovered text from a visual figure is set with that figure: short recovered lines as a caption under the image, and longer recovered transcriptions as a figure note immediately after the image. Translated poems recovered from visual figures are kept in the 詩歌翻譯 appendix after essay 18, with the original wording in the first half and the 播音體 rendering in the second half; they are omitted from the essay chapter that shows the image. A durable copy lives in `raw/poems/index.json`. Essay 02 figures 002–005, the adjective-degree grammar charts, keep the original image and add a white-ground TikZ redraw on the same page, in both halves. Essay 19 figures 001–004, the Zero Studio grammar-atlas charts, are embedded as visual figures in both halves, with the published caption under the image. Figure 001 has no FIG line on the source page, so the alt text is set as its caption. Prose and slide screenshots stay as recovered plain Chinese in the Chinese half, and as mixed-script rendering in the Goetsuese half. All 333 files remain in `pics/essays/` for reference. Cover art and the inner-cover flag stay.

## Build

```shell
python3 scripts/fetch_images.py
python3 scripts/ocr_essays.py
python3 scripts/apply_figure_text.py
python3 scripts/build_readings.py
python3 scripts/han_to_ngven.py
python3 scripts/build_essays.py
xelatex -output-directory=out goetsuese-essays.tex
xelatex -output-directory=out goetsuese-essays.tex
```
