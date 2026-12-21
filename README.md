# 吳語文集

PUTARA 吳語建構論文。原文漢字一律加吳語小字注音；另附播音體吳語譯文，虛詞用小字，實詞用漢字加小字注音，詞間空格分詞。

編譯：

```shell
python3 scripts/fetch_images.py
python3 scripts/ocr_essays.py
python3 scripts/build_readings.py
python3 scripts/build_essays.py
python3 -c "from svglib.svglib import svg2rlg; from reportlab.graphics import renderPDF; renderPDF.drawToFile(svg2rlg('goetsu-flag-ink.svg'), 'goetsu-flag-ink.pdf')"
xelatex -output-directory=out goetuese-essays.tex
xelatex -output-directory=out goetuese-essays.tex
```

編成之後嘅 PDF 喺 `out/goetuese-essays.pdf`。文體規則見 `STYLE.md`。
