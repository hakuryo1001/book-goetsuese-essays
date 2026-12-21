# 吳語文集 STYLE

Locality and register: **吳語播音體** written Wu, matching the analects mixed-script treatment. Academic essay voice. Not Shanghai street colloquial, and not Standard Written Chinese with Wu words swapped in.

## Script layers

1. Compose the language first as 播音體 Wu.
2. Spell citation ngven (`q` for entering tone; no surface sandhi).
3. Render mixed script:
   - function words in Siauzy (`\wupart`)
   - content words in hanzi with Siauzy furigana (`\wuruby`)
   - spaces between words
4. Source 原文 keeps original wording. Every kanji gets Siauzy ruby. Latin, numbers, kana, and IPA stay as written.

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
- Essay 14 is already Wu: annotate with Shanghai/播音體 readings; the 吳語 block is a 播音體 mixed-script rendering of that Wu.

## Build

```shell
python3 scripts/fetch_images.py
python3 scripts/ocr_essays.py
python3 scripts/merge_ocr.py
python3 scripts/build_readings.py
python3 scripts/han_to_ngven.py
python3 scripts/build_essays.py
xelatex -output-directory=out goetuese-essays.tex
xelatex -output-directory=out goetuese-essays.tex
```
