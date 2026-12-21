# 吳語文集

PUTARA 吳語建構論文。每篇先排原文漢字，不加小字注音；同一章隨即排出播音體吳語譯文，虛詞用小字，實詞用漢字加小字注音，詞間空格分詞。原文在 `chapters/zh/`，吳語在 `chapters/wu/`，`chapters/NN.tex` 一次排入兩種文本。

編譯：

```shell
python3 scripts/fetch_images.py
python3 scripts/ocr_essays.py
python3 scripts/apply_figure_text.py
python3 scripts/build_readings.py
python3 scripts/han_to_ngven.py
python3 scripts/build_essays.py
python3 -c "from svglib.svglib import svg2rlg; from reportlab.graphics import renderPDF; renderPDF.drawToFile(svg2rlg('goetsu-flag-ink.svg'), 'goetsu-flag-ink.pdf')"
xelatex -output-directory=out goetsuese-essays.tex
xelatex -output-directory=out goetsuese-essays.tex
```

編成之後嘅 PDF 喺 `out/goetsuese-essays.pdf`。文體規則見 `STYLE.md`。

圖表、相片、海報同插圖頁會由 `pics/essays/` 嵌入內文 PDF，原文同吳語各排一次。屬於該圖嘅說明文字會同圖排埋一齊，唔再單獨成段。吳語半邊入面，圖入面復原出嚟嘅短句會當圖說排喺圖下；較長嘅復原文字會緊接喺圖後作圖注。從插圖譯出嘅詩歌另外排喺第十八篇之後嘅《詩歌翻譯》附錄，原文一半保留原來文字，吳語一半排播音體譯文，唔再插入論文正文。留底喺 `raw/poems/index.json`。第二篇圖 002–005 形容詞程度級語法圖，原圖同白底 TikZ 重畫會排喺同一頁，原文同吳語各排一次。第十九篇圖 001–004 係 Zero Studio 語法圖譜，原文同吳語各嵌入一次，圖說排喺圖下；圖 001 來源頁冇 FIG 行，就用 alt 文字做圖說。散文同投影片截圖仍然只排復原文字。333 張參考圖全部留喺 `pics/essays/`。封面圖同內封旗幟照舊保留。

寫作規則同字典喺 `submodules/goetsuese-siauzy-skills`。第一次 clone 要行：

```shell
git submodule update --init --recursive
```
