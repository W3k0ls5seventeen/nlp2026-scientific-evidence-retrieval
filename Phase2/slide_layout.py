"""Shared design for the PDF progress talk, including a data-driven line chart."""
from reportlab.graphics import renderPDF
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from layout import BASE, WHITE, ink, gray, teal, rule
from slide_results import METHODS

SIZE = (960, 540)
MINT = "#B8E8D9"
ORANGE = "#B34B1A"
BLUE = "#405F91"
SOURCE = "https://github.com/W3k0ls5seventeen/nlp2026-scientific-evidence-retrieval/tree/main/Phase2"


def heading(page, number, title, sub, source):
    assert not title.endswith((".", "。")) and not sub.endswith((".", "。"))
    page.text(46, 29, title, 32, "Bold", ink, maxw=868)
    page.text(46, 80, sub, 18, "Regular", gray, maxw=868)
    page.line(46, 490, 868)
    page.text(46, 503, source, 10.5, "Regular", gray, maxw=804)
    page.c.linkURL(SOURCE, (46, 21, 850, 42))
    page.text(914, 502, f"{number} / 5", 11, "Bold", teal, True)


def opening(page, kicker, title, question, author, date):
    page.rect(0, 0, *SIZE, ink)
    page.text(55, 48, kicker, 15, "Bold", MINT, maxw=850)
    page.text(52, 148, title, 55, "Bold", WHITE, maxw=855)
    for i, line in enumerate(question):
        page.text(55, 242 + 39*i, line, 27, "Regular", MINT, maxw=850)
    page.text(55, 407, author, 18, "Bold", WHITE, maxw=850)
    page.text(55, 443, date, 15, "Regular", MINT, maxw=850)
    page.end()


def detail(page):
    # Real browser capture, framed on the selected paper and all three ranks.
    image = ImageReader(str(BASE / "desmond.png"))
    iw, ih = image.getSize()
    w = 808
    page.c.drawImage(image, 54, page.h-123-w*ih/iw, w, w*ih/iw)


def score_table(page, labels, topics, examples):
    rows = [labels]
    for qid, topic in zip(("1158", "1156"), topics):
        ex = examples[qid]
        rows.append([topic, f"{ex['score']:.5f}", f"{ex['cutoff']:.5f}", ex['ranks'][2]])
    page.table(46, 148, [277, 200, 218, 173], rows, 51, 18, highlight=2, pad=16)


def hit_plot(page, counts, x_title, y_title, face="Regular"):
    # Full recorded values for k=1..10. Labels at the left and right ends
    # identify the two reading depths compared during the presentation.
    x, y, w, h = 92, 158, 450, 220
    d = Drawing(w, h)
    plot = LinePlot()
    plot.x, plot.y, plot.width, plot.height = 0, 0, w, h
    plot.data = [list(enumerate(counts[m], 1)) for m in METHODS]
    plot.gridFirst = True
    for i, color in enumerate((ORANGE, BLUE, teal)):
        series = plot.lines[i]
        series.strokeColor = HexColor(color)
        series.strokeWidth = 2.5 if i != 2 else 3.5
        series.symbol = makeMarker(["FilledSquare", "FilledDiamond", "FilledCircle"][i])
        series.symbol.fillColor = series.strokeColor
        series.symbol.strokeColor = series.strokeColor
        series.symbol.size = 6 if i != 2 else 7
    for axis, lo, hi, step in [(plot.xValueAxis, 1, 10, 1), (plot.yValueAxis, 100, 180, 20)]:
        axis.valueMin, axis.valueMax, axis.valueStep = lo, hi, step
        axis.strokeColor = HexColor(rule)
        axis.visibleTicks = 0
        axis.labels.fontName = face
        axis.labels.fontSize = 13
        axis.labels.fillColor = HexColor(gray)
    plot.yValueAxis.visibleGrid = 1
    plot.yValueAxis.gridStrokeColor = HexColor(rule)
    plot.yValueAxis.gridStrokeWidth = 0.65
    plot.xValueAxis.labels.dy = -9
    plot.yValueAxis.labels.dx = -10
    d.add(plot)
    renderPDF.draw(d, page.c, x, page.h-y-h)
    page.text(46, 125, y_title, 16, "Bold", ink, maxw=528)
    page.text(x, 416, x_title, 15, "Regular", gray, maxw=w)
    for index, (m, color) in enumerate(zip(METHODS, (ORANGE, BLUE, teal))):
        last = counts[m][-1]
        yy = y + h*(180-last)/80
        page.text(x+w+11, yy-9+(-1, 8, -11)[index],
                  f"{m}  {last}", 14.5, "Bold", color, maxw=106)


def conclusion(page, n, caption, breakdown, remaining, next_label, actions):
    page.text(40, 125, n, 86, "Bold", teal, maxw=337)
    for i, line in enumerate(caption):
        page.text(46, 247+31*i, line, 22.5, "Bold", ink, maxw=338)
    for i, line in enumerate(breakdown):
        page.text(411, 151+29*i, line, 20, "Regular", ink, maxw=503)
    for i, line in enumerate(remaining):
        page.text(411, 243+29*i, line, 20, "Regular", ink, maxw=503)
    page.line(46, 345, 868)
    page.text(46, 366, next_label, 21, "Bold", teal, maxw=868)
    for i, line in enumerate(actions):
        page.text(46, 405+28*i, line, 18, "Regular", ink, maxw=868)
    page.end()
    page.save()
