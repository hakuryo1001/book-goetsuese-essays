# Mandarinisation audit — 吳語文集

Memo for `goetsuese-siauzy-skills`. Source: `book-goetsuese-essays`, PDF `out/goetsuese-essays.pdf`, Wu text in `raw/translations/NN.json` (`han` field). Date: 2026-12-22.

This memo records where the 吳語文集 translations still follow Standard Written Chinese (SWC) grammar, checks the observations against the pack dictionaries, and names the pack files whose gaps or rules let the pattern through. It does not revise the book or the pack.

Every proposed Wu form below is either cited to a dictionary hit or labelled unattested. Candidate rewrites are marked **needs lookup**. They are illustrations of the defect, not approved replacements.

The 1925 Shanghai primer in essay 14 is 藍青官話. This memo uses it only for lexical attestation and as a sentence-length baseline. It is not a syntax model.

---

## 1. Summary

The translations replace Mandarin words with Wu words and keep Mandarin clause structure. That is the pack’s 高階化 failure: a Mandarin paragraph pronounced in Wu.

The surface is already partly Wu. Across the 17 translated essays the text has 勿 (425), 嘸沒 (134), 實蓋 (76), 撥人 (8), and 播音體 aspect (`tseq` 165, `iq hu` 10). The skeleton is still written Chinese:

- correlative pairs 因為…所以… and 雖然…但是…
- SWC frames 以…為基礎, 由…形成, 作為, 成為, 進行, 以來, 只可以, 理解成
- heavy left-branching modifiers before 個 + noun
- almost no topic 末
- 第個 used as a one-for-one copy of 這個
- long dense sentences

The pack already names discourse interference and 高階化. Two pack rules actively suppress the Wu alternatives: `discourse.md` tells agents not to use 咾, and `specification.md` tells agents not to treat 搿 as Shanghai “this”. 播音體 has no declared demonstrative. `critic.md` never checks sentence length, correlative pairs, or topic marking.

---

## 2. Evidence

### 2.1 How the PDF is produced

`scripts/build_essays.py` renders translations. It does not generate Wu. The Wu wording lives in `raw/translations/NN.json`. Mandarinisation is a translation-step problem, which is why a skills-pack fix is the right lever.

### 2.2 Counting method

Reproduce with the script in §7.

- Corpus: essays 01–13 and 15–18. Essay 14 and `14-front` are excluded (already-Wu primer and its front matter).
- Counts are substring counts on the space-separated `han` field.
- A sentence is a span split on `。；！？` or newline, kept only if it has more than 3 Han characters.
- Essay 14 median uses the same splitter, for baseline only.

### 2.3 Counts, 17 translated essays

| Marker | Count | Note |
| --- | ---: | --- |
| 因為 | 67 | |
| 所以 | 85 | |
| 因為…所以 in one sentence | 17 | correlative pair |
| 雖然 | 25 | |
| 但是 | 37 | |
| 雖然…但是 in one sentence | 11 | correlative pair |
| 可以 | 179 | word is attested; the frame is the problem |
| 只 可以 | 10 | SWC 只可以, spaced |
| 一直 | 10 | attested; keep |
| 以來 | 5 | no dictionary headword |
| 理解 成 | 7 | SWC 理解成, spaced |
| 為了 | 8 | |
| 進行 | 18 | no dictionary headword |
| 作為 | 32 | Wiktionary gloss is 行為舉止, not “as / in the capacity of” |
| 成為 | 36 | Wiktionary gloss 變成 |
| 認為 | 16 | |
| 通過 | 9 | |
| 並 | 17 | |
| 而且 | 23 | |
| 以 | 479 | includes 可以, 以後, 以來, 以為; still a high SWC residue |
| 為 基礎 | 7 | 以…為基礎 frame |
| 由 | 49 | |
| 由  | 38 | 由 as a separate token |
| 之間 | 13 | |
| 方面 | 20 | |
| 咾 | 0 | |
| 佬 | 0 | |
| 末 | 36 | topic / pause marker; essay 14 has 220 |
| 實蓋 | 76 | |
| 第個 | 254 | |
| 第種 | 24 | |
| 箇 | 0 | pack examples use 箇 |
| 搿 | 0 | |
| 撥 人 | 8 | |
| 拿 | 37 | |
| 勿 | 425 | |
| 嘸沒 | 134 | |
| 是 (spaced token) | 516 | |

Sentence length, 17 essays, 2299 sentences:

| Measure | Value |
| --- | ---: |
| Median Han characters | 17 |
| Mean | 23.4 |
| Longer than 40 | 382 |
| Longer than 60 | 141 |
| Longer than 100 | 20 |

Essay 14 baseline: 2642 sentences, median 7, mean 9.8.

Essay 13 alone has 92 第個. Essays 03 and 06 carry most of the 可以 / 因為 / 所以 load (grammar essays translated close to the Chinese source).

### 2.4 Quoted sentences

Han counts use the same splitter as §2.2. Spaces in the JSON are omitted in the quotations below.

**Essay 01, block 3, 34 Han — long modifier**

> 德語個書面形式開端勒公元8世紀以來僧侶編撰個一批拉丁語對應德語個詞彙表。

Chinese source (`chapters/zh/01.tex`):

> 德語的書面形式開端於公元8世紀以來由僧侶們編撰的一批拉丁語對應德語的詞彙表。

The Wu line keeps the Chinese modifier stack: time phrase + subject + verb + relative, then the head 詞彙表. The 由 of the source is dropped; the left branch is otherwise intact.

**Essay 01, block 3, 54 Han — 因為…所以, 第個, no topic 末**

> 勒當時個歐洲，因為幾乎只存在拉丁語語法個概念，所以第個德語文本勒詞彙搭句法方面交關依賴拉丁語，搭口語個德語差別蠻大。

**Essay 01, block 3, 29 Han — 只可以理解成, 一直**

> 當時個德語還勿是一種統一個語言，只可以理解成各部落方言個總合。

Same block, later:

> 勒相當長個辰光裏向，拉丁語一直是德意志人個書面語言搭教育載體語言 iq hu。

**Essay 01, block 5, 69 Han — 因為 without 所以, still a written-Chinese cause chain**

> 因為法國個騎士搭宮廷文化是當時德國社會個效仿對象，法語逐漸成為德國貴族個教育載體語言，法語詞彙也開始進入德語，中古德語詞彙末撥人認為是過時個講法。

**Essay 01, block 6 — 以…為基礎**

> 除第種詩歌文體以外，勒低地德語區漸漸形成服務商業個功能性書面語言——以中部低地德語方言為基礎個商業語言（後來隨著漢薩同盟個衰退就消失 tseq）；勒高地德語區，逐漸形成兩種服務政治個功能性書面語言——以東中部高地德語方言為基礎個公文語言，搭以東南部高地德語方言為基礎個公文語言。

**Essay 01, block 10, 69 Han — 但是，因為…才…**

> 但是，因為中古德語、中東部德語搭近代德語成分相互混雜，各種語法現象搭詞彙凌亂出現，路德個語言形式經過交關長一段辰光個發展以後，才逐漸變得有章可循起來 tseq。

**Essay 03, block 5, 139 Han — rhythm**

> 而第8種搭第9種用法有人會覺得是屬於持續體個用法，就是受普通話思維搭普通話字面意思個影響，因為勒普通話裏向相對應個講法是「V 著」，不過勒吳語裏向個意思勿是表持續個意味，而是祈使動作個完成搭完成狀態個保持，第個搭動詞搭動結式個原型表祈使語氣個用法是一脈相承個，所以從廣義上來講動詞個完成體也是動結式個種

**Essay 13, block 4, 150 Han — rhythm**

> 更加有人考證：「南京布」原初個西文翻譯本來就是「松江布」，不過勿是英語譯詞，是葡萄牙語搭西班牙語個譯詞，根據是從1580年開始記錄個耶穌會士個購貨清單裏向就明確提到「松江布」，撥人譽為「松江美布」，所以可以認定，西方語言裏向是先有「松江布」個表述（葡萄牙語搭西班牙語），後有「南京布」個表述（英語），只是後來英人長期成為西方對華貿易個主體，英語稱謂方才流行開來 [3]

**Essay 13, block 15 — 只可以通過**

> …而廣州又是唯一個開放口岸，外商只可以通過廣州行商訂貨。

---

## 3. Findings by observation

### 3.1 因為…所以… — confirmed

**Verdict.** Confirmed as a written-Chinese frame. 因為 and 所以 are both attested as words. The defect is the correlative pair and the default use of 因為 to open a cause clause.

**Dictionary.**

- 因為: Wiktionary Wu, Northern `in-we`, 「用來提起所述的原因、理由。」
- 所以: Wiktionary Wu, Northern `su-i`, 「因此，因而」; Pott, Shanghai, “therefore.”; DINISHING vocabulary, `su yi`, “therefore”.
- 咾: Wiktionary Wu, Shanghai `lau`, senses 「或」, 「所以」, 「噪音，聲音」.
- 佬: Pott, Shanghai, “and.” DINISHING vocabulary has 佬 `lau` with no gloss.
- Suzhou examples join clauses with 佬:
  - 发极: 「弗拨俚去佬~哉。（不让他去\<所以\>着急了。）」 DINISHING Suzhou
  - 推头: 「~身体弗适意佬朆去。（推脱身体不舒服就没去。）」 DINISHING Suzhou

**Pack gap.** `discourse.md` says: 「咾 is attested as a Wuxi affirmative and as Wiktionary 或. Do not sprinkle 咾 as a universal Wu “and then” without lookup.」 That note records two senses and omits the Wiktionary 所以 sense, the Pott 佬 “and” gloss, and the Suzhou 佬 examples. Agents following the pack never reach for 咾 / 佬. The 17-essay corpus has zero 咾 and zero 佬.

`discourse.md` lists 所以 as the Wu “draw an inference” device and does not flag 因為…所以… as a pair.

**Candidate rewrite, needs lookup.** Essay 01 block 3:

> 當時歐洲幾乎只有拉丁語語法個概念。第個德語文本咾，詞彙搭句法交關靠拉丁語，搭口語德語差別蠻大。

Keep 所以 when the second clause is an inference the writer is drawing. Drop the 因為…所以… pair as the default cause frame. Prefer juxtaposition, or 咾 / 佬 after the cause clause, once the maintainer confirms the 播音體 spelling (咾 vs 佬).

### 3.2 Long left-branching modifiers — confirmed

**Verdict.** Confirmed. The pack never mentions modifier length or the need to split a heavy 個-modifier.

**Example.** Essay 01 block 3, quoted in §2.4. The Chinese source already has the stack; the Wu line copies it.

**Pack gap.** `syntax.md` covers 把／被, classifiers, and topic, and stops there. `critic.md` never asks how many clauses sit in front of the head noun.

**Candidate rewrite, needs lookup.** Split into two or three clauses:

> 德語書面形式，開端勒公元8世紀。僧侶編撰一批詞彙表，拉丁語對應德語。

or, with a topic:

> 德語書面形式末，開端勒公元8世紀。當時僧侶編撰一批詞彙表，拿拉丁語對應德語。

拿 as disposal is attested in Suzhou and Wuxi (`syntax.md`); confirm before using it in 播音體. Bare juxtaposition may be enough.

Working cap for the pack: a 個-modifier holds about one clause. A time phrase, a subject, a verb, and a relative in front of one noun is a split, not a polish.

### 3.3 可以理解成, 一直, 只可以, 以來 — partly confirmed

**Verdict.** Partly confirmed. 一直 is attested and should stay. 可以 is attested; the SWC frames 只可以, 可以理解成, and 可以 + verb as the default modal are the problem. 以來 and 理解 have no headword in this pack.

**一直 — keep.**

- Wiktionary Wu, Shanghai `iq-zeq`: 「直行，不停向前」; 「連續/持續不斷」; 「用來表示全範圍」.
- Ningbo ionkaon 一直 `iq jiq` is a different word: 「扯平；相抵」. Do not paste that gloss onto Shanghai / 播音體.
- Essay 14 uses 一直 16 times, mostly 「一直去」. Lexical attestation only.

A later critic pass that purges 一直 as Mandarin would be a false correction. `register.md` already warns against false corrections.

**可以 — attested, frame is SWC.**

- Pott, Shanghai: “can, may.”
- Wiktionary Wu, Shanghai `khu-i`: 「表示允許、許可」; 「能夠，可能」; 「表示具有某種用途」.
- Essay 14 uses 可以 46 times.

Do not ban the word. Flag 只可以 (10 hits), 可以理解成, 可以認定, 可以講 as SWC modal + verb frames.

**只可以 / 只好 / 勿過 / 好.**

- 只可以: no headword.
- 只好: no headword. Examples only: Suzhou 吃粥 「饭匣吃不起，只好~。」; Wuxi 笃笃转 「我只好急到~咧啘。」; Wuxi 咧啘 「我只好去~。」
- 只得: Pott, Shanghai, “only.”
- 總只: Ningbo ionkaon, 「1. 只是，只不過；2. 只能，只好」. Ningbo only; do not paste into 播音體 without a 播音體 decision.
- 勿過: Pott “inability.” Ningbo ionkaon: verb complement 「容納不下」; adjective complement 「程度深」. Neither gloss is “but” or “only”. Unattested for the suggested sense.
- 不過: Pott, Shanghai, “only.” The pack’s `discourse.md` already offers 不過 as the Wu alternative to 然而.
- 好: Pott “good, very, superlative.” Wiktionary 好 is adjective / degree. Wuxi 好 before a verb means 「容易」: 「伊个事体么~弄个啘。」 A Shanghai / 播音體 modal “can” gloss for 好 is missing from this pack. Do not insert 好 as a 可以 replacement until lookup shows that function.

**以來, 理解.**

- 以來: no headword in any pack dictionary.
- 理解: no headword.
- 理解成 appears 7 times, including essay 06 「可以理解成」, which is the source essay’s own SWC.

**Candidate rewrite, needs lookup.** Essay 01 block 3:

> 當時個德語還勿是一種統一個語言，只好看成功各部落方言個總合。

只好 here rests on Suzhou / Wuxi examples, not on a 播音體 headword. Safer until lookup: recast without a modal, e.g. 「當時個德語還勿統一，各部落方言加起來算。」 That second line is also needs lookup; 加起來 and 算 are not checked in this memo.

For 以來, split the time phrase out (see §3.2) rather than hunting a synonym that the dictionaries do not list.

### 3.4 No topic markers or 咾 — confirmed

**Verdict.** Confirmed. The 17 essays have 36 末 and 0 咾 / 佬. Essay 14 has 220 末. The translations run as SWC sentence chains.

**Dictionary.**

- 末: Pott, Shanghai, “at last, end, interrogative particle, a negative, a conditional particle.”
- 末: Ningbo ionkaon, 「1. 用在上半句末尾，表示假設語氣；2. 用在句中，表示提頓語氣」.
- `particles.md` already says Shanghai and Ningbo attest 末, and that academic Wu still uses Wu clause structure.
- `discourse.md` and `syntax.md` already show 「箇樁事體末，我是覺得……」 and 「……末，就……」.

**Pack gap.** The rule exists. `critic.md` never checks for topic marking. Particle frequency is not the goal (`SKILL.md`); zero 咾 and 36 末 against 2299 sentences is a discourse-shape failure, not a quota miss.

**Candidate rewrite, needs lookup.** Essay 01 block 3, second sentence of the paragraph:

> 第個詞彙表末，伊拉參照伊，用拉丁語句式夾雜德語詞彙，向德意志地區個教眾宣揚教義。

伊 as resumptive pronoun is the 播音體 set in `syntax.md`. Confirm 末 as topic in 播音體: Pott lists conditional / interrogative; Ningbo lists pause. The pack already treats 末 as a topic marker in examples.

### 3.5 第個 for “this” — not a spelling error; frequency and pack inconsistency are the faults

**Verdict.** 第個 is attested Shanghai. It is a house spelling, not a wrong character. Two other things are wrong: the pack contradicts the dictionaries on 搿, and the translations copy 這個 as 第個 254 times.

**Dictionary.**

- 第個: Pott, Shanghai, “this, these.”
- 第: Pott, Shanghai, “this, the, a series.”
- 地個: 王廷珏 1925, Shanghai, 「這個。」 Essay 14 writes 地個 62 times. Same morpheme, primer spelling.
- 搿個: Wiktionary Wu, Shanghai `geq-geq`, 「這個」.
- 搿能: Wiktionary Wu, Shanghai `geq-nen`, 「這樣；這麼」.
- 搿个: DINISHING Suzhou, “这个或那个”, with examples 「搿个老师蛮~葛。」
- 箇個: DINISHING vocabulary, `gek kek`, “this”.
- 該個: Ningbo, 「這個；那個」. Ningbo only.
- 伊個: Pott “that, those.”; Wiktionary Shanghai `i-geq` 「那個」; 1925 「那個。」
- 迭個: no headword in this pack. Unattested here.
- 箇 as a bare demonstrative: Ningbo index only, suffix sense. The pack’s 箇 is not a dictionary headword for Shanghai “this”.

**Pack defects.**

- `specification.md`: 「Do not treat 搿 as Shanghai “this”: in Wuxi, 搿 means “hug”.」 Wiktionary attests Shanghai 搿個 「這個」 and 搿能 「這樣」. The Wuxi hug sense is real and irrelevant to the Shanghai demonstrative.
- `lexicon.md` row 這個: Shanghai cell is 「look up」; Suzhou is 搿个 / 哀个. Pott 第個 is missing from the row.
- Pack examples in `SKILL.md`, `critic.md`, `register.md`, `discourse.md`, `syntax.md`, and `lexicon.md` use 箇. The book uses 第個. `putara-grammar.json` has 33 entries, none of them a demonstrative.
- `syntax.md` already prefers a bare classifier: 「Bare classifier + noun is productive」. The translations do not follow that.

**Frequency.** 254 第個 in 17 essays. Essay 13 has 92. Many of those are anaphoric 這個 / 這種 copied as 第個 / 第種, where Wu would often use a bare classifier, 伊, or drop the demonstrative.

**Candidate rewrite, needs lookup.** After the first mention of 詞彙表:

> 伊拉參照詞彙表，…

or

> 伊拉參照伊個詞彙表，…

伊個 is attested Pott “that, those.” Use 第個 / 搿個 only when the demonstrative is doing real pointing work. The maintainer still has to pick one 播音體 spelling.

### 3.6 Rhythm — confirmed

**Verdict.** Confirmed. Median 17 Han is already more than double the essay 14 baseline of 7. 382 sentences run past 40 Han, 141 past 60, 20 past 100. Essays 03 and 13 supply the longest runs (139 and 150 Han), quoted in §2.4.

Long sentences are themselves a Mandarinisation signal: written Chinese packs several predicates into one stop. Wu academic prose can be dense; it still needs clause breaks, topic pauses, and recoverable-argument drop (`specification.md`, `discourse.md`).

**Pack gap.** No length or rhythm check in `critic.md`.

**Candidate rewrite, needs lookup.** Essay 13 block 15, last clause:

> 廣州又是唯一個開放口岸。外商只好通過廣州行商訂貨。

Split first. Then look up 只好 / 通過.

---

## 4. Other SWC residue the counts turned up

These were not in the original observation list. They belong in the same pack pass.

| Frame | Count | Dictionary | Note |
| --- | ---: | --- | --- |
| 以…為基礎 | 7 為 基礎 | 以 is not a Wu coverb in the pack tables | Essay 01 blocks 6, 10, 13 |
| 由…形成 / 由…組成 | 38 spaced 由 | 由 has no Wu gloss checked here | Essay 01 block 13 「由各種德語方言精華形成」 |
| 作為 | 32 | Wiktionary 「行為和舉止，行事; 成績」 | The “as / in the role of” sense is unattested in this pack |
| 成為 | 36 | Wiktionary Shanghai `zen-we` 「變成」 | Prefer 變成 after lookup; 成為 may be shared learned vocabulary — mark, do not auto-purge |
| 進行 | 18 | no headword | `lexicon.md` already flags 進行深入分析 as translationese |
| 為了 | 8 | not checked as a headword here | SWC purpose frame |
| 通過 | 9 | not checked as a headword here | Essay 13 「只可以通過」 |
| 方面 | 20 | | 「勒詞彙搭句法方面」 |
| 之間 | 13 | | |

`lexicon.md` translationese table already covers 進行 / 實現 / 作出. The translations still use 進行 18 times. The critic is not applying that table.

---

## 5. Pack defects and proposed edits

Do not invent entries. Where a form is missing, record the gap.

### 5.1 `discourse.md`

1. Replace the 咾 paragraph with a sourced note:

   - Wiktionary Wu 咾, Shanghai `lau`: 或; 所以; 噪音.
   - Pott 佬: “and.”
   - DINISHING Suzhou examples: 弗拨俚去佬发极哉; 推头身体弗适意佬朆去.
   - Wuxi 咾 remains the affirmative particle (`particles.md`). Do not mix that function into 播音體 without a 播音體 decision.
   - Open question: 播音體 spelling 咾 or 佬.

2. Add a connective row:

   | SWC | Wu, after lookup |
   | --- | --- |
   | 因為 X，所以 Y | X 咾 Y; or two sentences; keep 所以 only for a drawn inference |
   | 雖然 X，但是 Y | look up; 雖然 / 但是 are attested as words; the pair is the SWC frame |
   | 因為 X | juxtaposition, or 咾 after the cause clause |

3. Keep the existing warning against sprinkling 咾 as a dummy “and then”. The warning should not hide the 所以 / and senses.

### 5.2 `syntax.md`

Add a section **Heavy modifiers**.

- Cap a 個-modifier at about one clause.
- A time phrase + subject + verb + relative before one noun is a split.
- Prefer topic + comment, or two sentences.
- Worked example: the essay 01 公元8世紀 sentence, with the split in §3.2, marked needs lookup until the maintainer accepts the wording.

Keep the existing bare-classifier rule and point the critic at it: 第個 / 這個 copies are often a bare classifier in Wu.

### 5.3 `specification.md`

1. Replace the 搿 bullet. Suggested text:

   > Shanghai “this”: Pott attests 第個. Wiktionary Wu attests 搿個 (Shanghai geq-geq) and 搿能 (Shanghai geq-nen). Suzhou attests 搿个. DINISHING vocabulary attests 箇個. 王廷珏 1925 writes 地個. Wuxi 搿 “hug” is a different word. Do not ban Shanghai 搿個 on the Wuxi gloss. 播音體 demonstrative spelling is an open pack decision; until it is declared, look up and do not mix 第個, 搿個, 箇, and 地個 in one text.

2. Add: prefer a bare classifier over a demonstrative when the noun is already identified.

3. Add: 一直 is attested Shanghai “continuously” (Wiktionary). Do not purge it.

4. Add: 可以 is attested “can, may”. Flag 只可以, 可以理解成, and 可以 as the default modal frame.

### 5.4 `lexicon.md`

1. Fill the 這個 row:

   | Mandarin | Shanghai | Suzhou | Ningbo | Wuxi | Notes |
   | --- | --- | --- | --- | --- | --- |
   | 這個 | 第個 (Pott) SH; Wiktionary 搿個 SH; 1925 地個 SH | 搿个 / 哀个 SZ | 該個 NB | 伊个 WX | 播音體 spelling undeclared. Prefer bare classifier when the noun is given. |

2. Add rows, with gaps marked:

   | Form | Status |
   | --- | --- |
   | 一直 | Wiktionary Shanghai `iq-zeq` 連續/持續不斷. Keep. Ningbo 一直 is a different word. |
   | 以來 | no headword. Split the time phrase. Do not invent a synonym. |
   | 理解 / 理解成 | no headword. Recast. |
   | 只可以 | no headword. |
   | 只好 | examples in Suzhou and Wuxi; no headword. |
   | 只得 | Pott “only.” |
   | 勿過 | Pott “inability”; Ningbo complement. Not attested as “but / only”. |
   | 不過 | Pott “only.” Pack already uses 不過 for 然而. |
   | 作為 | Wiktionary gloss is 行為舉止, not “as”. The frame is unattested here. |
   | 成為 | Wiktionary 「變成」. |
   | 進行 | no headword. Already in the translationese table. |
   | 以…為基礎 | SWC frame. Recast after lookup. |
   | 由…形成 | SWC frame. Recast after lookup. |
   | 可以 + V | attested word, SWC default modal. Check 好 only after a modal gloss appears. |

3. Note in Gaps: modern Shanghai function words remain thin; 播音體 demonstrative, 咾/佬 spelling, and modal 好 are open.

### 5.5 `critic.md`

Add a discourse and rhythm pass after the syntax checklist:

1. Flag 因為…所以… and 雖然…但是… as pairs.
2. Flag 只可以, 理解成, 以…為基礎, 由…形成, 進行 + NP.
3. Flag a 個-modifier that contains more than one clause.
4. Flag a sentence longer than about 40 Han characters for a split review. 40 is a review trigger, not a hard cap; academic Wu may keep a long sentence that already has Wu clause structure.
5. Flag a paragraph with no topic 末 and no clause-joining 咾 / 佬, when the paragraph is a chain of SWC sentences.
6. Do not flag 一直, 可以 as a word, 第個 as a spelling, or 現在.

Optional: a small counting script that prints the §2.3 table for a draft. The critic stays a reading pass; the counts only show where to look.

### 5.6 `particles.md`

- Record Wiktionary 咾 「所以」 next to the existing 「或」 note.
- Record Pott 佬 “and.”
- Keep Wuxi affirmative 咾 in the Wuxi table.
- 末: add Ningbo pause 「提頓」 beside the existing hypothetical gloss, so topic 末 is sourced.

### 5.7 `dictionaries/putara-grammar.json`

Record gaps. Do not invent morphemes.

Missing from the 33-entry 播音體 grammar file:

- demonstrative (第個 / 搿個 / 箇 / 地個)
- distal demonstrative (伊個)
- clause-joining 咾 / 佬
- topic 末 (末 is in Pott and Ningbo; it is not in `putara-grammar`)
- modal 可以 / 好
- 一直

Until those entries exist, generation should cite the locality books and say the 播音體 form is undeclared.

### 5.8 `SKILL.md` and examples

Pack examples currently use 箇 (「如果箇假設本身勿成立」, 「箇本書」, 「我箇書」). After the demonstrative decision, align the examples with the declared spelling. Until then, add one line: 箇 in examples is a placeholder, not a dictionary headword for Shanghai “this”.

### 5.9 `lexicon.md` 這個 row and `specification.md` 搿 bullet

These two files currently disagree with Wiktionary and with Pott. Fix them in the same pass as `discourse.md` 咾. Otherwise a later translation will reproduce the same 254 第個 and 0 咾.

---

## 6. Open questions for the pack maintainer

1. Which demonstrative should 播音體 use: 第個 (Pott), 搿個 (Wiktionary Shanghai), 箇 / 箇個 (pack examples / DINISHING vocabulary), or 地個 (1925 primer)?
2. Which spelling should 播音體 use for the clause-joiner: 咾 (Wiktionary) or 佬 (Pott “and”, Suzhou examples)?
3. Does 好 have an attested Shanghai / 播音體 modal “can” sense? This pack’s Shanghai glosses are adjective and degree only.
4. Does 勿過 or 只好 have an attested 播音體 “only / have to” sense? 只好 is example-only in Suzhou and Wuxi. 勿過 is unattested for that sense. 只得 is Pott “only.”
5. What sentence-length trigger should academic 播音體 use? This memo proposes 40 Han as a review flag, not a hard cap.
6. Should 成為 be kept as shared learned vocabulary, with 變成 as the Wu verb, or replaced throughout?
7. Is 末 a 播音體 topic marker? Pott glosses conditional / interrogative; Ningbo glosses pause. Pack examples already use topic 末.

---

## 7. Reproduction script

Run from `book-goetsuese-essays`:

```python
import json, glob, re, statistics

exclude = {"14.json", "14-front.json"}
pats = [
    "因為", "所以", "雖然", "但是", "可以", "一直", "以來", "理解 成",
    "為了", "進行", "作為", "成為", "認為", "通過", "並", "而且", "以",
    "由", "之間", "方面", "咾", "佬", "末", "實蓋", "第個", "第種",
    "只 可以", "為 基礎", "由 ", "勿", "嘸沒", "撥 人", "拿", "tseq", "iq hu",
]
tot = {p: 0 for p in pats}
sents = []
for f in sorted(glob.glob("raw/translations/*.json")):
    name = f.split("/")[-1]
    if name in exclude:
        continue
    data = json.load(open(f))
    text = "\n".join(
        b.get("han", "") for b in data["blocks"] if isinstance(b.get("han"), str)
    )
    for p in pats:
        tot[p] += text.count(p)
    for b in data["blocks"]:
        han = b.get("han")
        if not isinstance(han, str):
            continue
        for s in re.split(r"[。；！？\n]", han):
            n = len(re.findall(r"[\u4e00-\u9fff]", s))
            if n > 3:
                sents.append((n, s))
print(tot)
print(
    "sentences", len(sents),
    "median", statistics.median(n for n, _ in sents),
    "mean", round(statistics.mean(n for n, _ in sents), 1),
    ">40", sum(n > 40 for n, _ in sents),
    ">60", sum(n > 60 for n, _ in sents),
    ">100", sum(n > 100 for n, _ in sents),
)
print("因為…所以", sum(1 for n, s in sents if "因為" in s and "所以" in s))
print("雖然…但是", sum(1 for n, s in sents if "雖然" in s and "但是" in s))
```

Dictionary checks: follow `lookup.md`. Headword searches used in this memo were exact `headword.display` matches, plus example-sentence searches for 佬, 咾, and 只好.

---

## 8. What this memo does not do

- It does not revise `raw/translations/*.json` or rebuild the PDF.
- It does not edit the skills pack.
- It does not treat essay 14 as a syntax model.
- It does not approve the candidate rewrites. Each one still needs lookup against the pack dictionaries and a 播音體 spelling decision.
