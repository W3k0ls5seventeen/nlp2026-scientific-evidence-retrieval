"""Typography and layout shared by the two PDF deliverables."""
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import json
import os

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "NLP2026_Team25_Demo" / "Phase2"
OUT.mkdir(parents=True, exist_ok=True)
DATA = BASE / "results"
run = json.loads((DATA / "summary.json").read_text())
results = run["results"]
cases = json.loads((DATA / "cases.json").read_text())
fontdir = Path(os.environ.get("WINDIR","C:/Windows")) / "Fonts"
for font, file in [("Regular","arial"),("Bold","arialbd"),("Italic","ariali"),
                   ("Serif","georgia"),("SerifBold","georgiab")]:
    pdfmetrics.registerFont(TTFont(font, str(fontdir/(file+".ttf"))))
pdfmetrics.registerFontFamily("Regular",normal="Regular",bold="Bold",italic="Italic",boldItalic="Bold")
ink, teal, gray, pale, rule, paper = "#142D34","#006C60","#455C63","#E3F3EC","#C9D8D6","#F6F8F6"
WHITE = "#FFFFFF"


class Paper:
    def __init__(self, filename, title, size=A4):
        self.w, self.h = size
        self.c = Canvas(str(OUT / filename), pagesize=size)
        self.c.setTitle(title)
        self.c.setAuthor("Tianhang Wang")
        self.c.setSubject("NLP 2026, Track B Demonstration, Team 25")

    def text(self,x,y,s,sz=10,font="Regular",color=ink,right=False,maxw=None):
        w = pdfmetrics.stringWidth(s,font,sz)
        if (maxw and w>maxw+.5) or (not right and x+w > self.w+1) or (right and x<w):
            raise ValueError((s,w,maxw))
        self.c.setFillColor(HexColor(color))
        self.c.setFont(font,sz)
        draw = self.c.drawRightString if right else self.c.drawString
        draw(x,self.h-y-sz,s)

    def para(self,x,y,w,s,sz=10.4,line=14.4,color=ink,font="Regular",limit=None):
        p = Paragraph(s, ParagraphStyle("p",fontName=font,fontSize=sz,leading=line,textColor=HexColor(color)))
        _,h = p.wrap(w,1000)
        if y+h > (limit or self.h-30):
            raise ValueError((s[:48],y+h,limit))
        p.drawOn(self.c,x,self.h-y-h)
        return y+h

    def rect(self,x,y,w,h,color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x,self.h-y-h,w,h,stroke=0,fill=1)

    def line(self,x,y,w,color=rule):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(.7)
        self.c.line(x,self.h-y,x+w,self.h-y)

    def table(self,x,y,widths,rows,rh=26,sz=9.5,highlight=None,pad=8):
        for i,row in enumerate(rows):
            assert len(widths)==len(row)
            if i==0 or i==highlight:
                self.rect(x,y,sum(widths),rh,ink if not i else pale)
            start=x
            for j, (s,w) in enumerate(zip(row,widths)):
                self.text(start+pad if not j else start+w-pad, y+(rh-sz)*.5-1, str(s),sz,
                          "Bold" if i in (0,highlight) or not j else "Regular",
                          WHITE if not i else teal if i==highlight else ink, j!=0, w-2*pad)
                start += w
            y += rh
            if i:
                self.line(x,y,sum(widths))
        return y

    def screenshot(self,x,y,w,fraction=1):
        img=ImageReader(str(BASE/"demo.png"))
        iw,ih=img.getSize()
        h=ih*w/iw
        self.c.saveState()
        frame = self.c.beginPath()
        frame.rect(x, self.h-y-h*fraction, w, h*fraction)
        self.c.clipPath(frame, stroke=0)
        self.c.drawImage(img,x,self.h-y-h,w,h)
        self.c.restoreState()
        return y+h*fraction

    def header(self,n,title):
        self.text(42,28,"NLP 2026     /     TRACK B     /     MIDTERM REPORT",8.3,"Bold",teal)
        self.text(self.w-42,28,"TEAM 25      /      16 DEC 2026",8.3,"Bold",gray,True)
        self.line(42,47,self.w-84)
        self.text(42,62,title,22,"SerifBold",maxw=self.w-84)
        self.line(42,self.h-45,self.w-84)
        self.text(42,self.h-33,"Tianhang Wang     /     2311601",8.7,"Regular",gray)
        self.text(self.w-42,self.h-33,f"Scientific evidence retrieval       {n} / 3",8.7,"Regular",gray,True)

    def section(self,y,s):
        self.text(42,y,s,13.2,"Bold",teal)
        return y+21

    def body(self,y,s):
        return self.para(42,y,self.w-84,s,10.35,14.35,limit=791)

    def end(self):
        self.c.showPage()

    def save(self):
        self.c.save()
