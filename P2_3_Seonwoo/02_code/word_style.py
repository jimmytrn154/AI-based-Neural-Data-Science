"""One Word explanation per publication figure, based only on saved tables."""
from pathlib import Path
from copy import deepcopy
import re
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
from publication_figures import FIGURES


def font(style, size, bold=False):
    style.font.name="Arial"
    style.font.size=Pt(size)
    style.font.bold=bold
    style.font.color.rgb=RGBColor(0,0,0)
    rpr=style.element.get_or_add_rPr()
    rf=rpr.find(qn("w:rFonts"))
    if rf is None:
        rf=OxmlElement("w:rFonts");rpr.insert(0,rf)
    for key,value in [("ascii","Arial"),("hAnsi","Arial"),("eastAsia","Noto Sans CJK KR")]:
        rf.set(qn("w:"+key),value)


def new_doc(title):
    d=Document();s=d.sections[0]
    s.page_width=Inches(8.5);s.page_height=Inches(11)
    s.top_margin=Inches(.6);s.bottom_margin=Inches(.6)
    s.left_margin=Inches(.65);s.right_margin=Inches(.65)
    for name,size,bold in [("Normal",10.5,False),("List Bullet",10.5,False),
                           ("Title",20,True),("Heading 1",11.5,True)]:
        font(d.styles[name],size,bold)
    for name in ["Normal","List Bullet"]:
        st=d.styles[name];st.paragraph_format.space_after=Pt(4)
        st.paragraph_format.line_spacing=Pt(14)
    for style in d.styles:
        for border in list(style.element.iter(qn("w:pBdr"))):
            border.getparent().remove(border)
        if style.type == 1:
            pp=style.element.get_or_add_pPr()
            snap=OxmlElement("w:snapToGrid");snap.set(qn("w:val"),"0");pp.append(snap)
    d.styles["Title"].paragraph_format.space_after=Pt(5)
    d.styles["Heading 1"].paragraph_format.space_before=Pt(7)
    d.styles["Heading 1"].paragraph_format.space_after=Pt(4)
    d.add_paragraph(title,style="Title")
    p=d.add_paragraph("김선우  |  P2.3  |  2026년 11월 18일")
    p.paragraph_format.space_after=Pt(9)
    for r in p.runs:r.font.size=Pt(9)
    d.core_properties.author="Seonwoo Kim"
    d.core_properties.title=title
    d.core_properties.subject="P2.3 publication figure interpretation"
    return d


def bullet(d,text):
    p=d.add_paragraph(text,style="List Bullet")
    p.paragraph_format.keep_together=True
    return p


def section(d,title,items):
    d.add_paragraph(title,style="Heading 1")
    for x in items:bullet(d,x)


def table(d,headers,rows,widths):
    t=d.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    for c,w in zip(t.columns,widths):c.width=Inches(w)
    for i,h in enumerate(headers):t.rows[0].cells[i].text=str(h)
    for row in rows:
        cells=t.add_row().cells
        for i,value in enumerate(row):cells[i].text=str(value)
    for ri,row in enumerate(t.rows):
        trpr=row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if ri==0:trpr.append(OxmlElement("w:tblHeader"))
        for ci,cell in enumerate(row.cells):
            cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=cell._tc.get_or_add_tcPr()
            margins=OxmlElement("w:tcMar")
            for tag in ["top","bottom","left","right"]:
                el=OxmlElement("w:"+tag);el.set(qn("w:w"),"70");el.set(qn("w:type"),"dxa");margins.append(el)
            tcpr.append(margins)
            borders=OxmlElement("w:tcBorders")
            for tag in ["top","bottom","left","right"]:
                b=OxmlElement("w:"+tag);b.set(qn("w:val"),"single");b.set(qn("w:sz"),"4");b.set(qn("w:color"),"D9D9D9");borders.append(b)
            tcpr.append(borders)
            if ri==0:
                sh=OxmlElement("w:shd");sh.set(qn("w:fill"),"E9EFF4");tcpr.append(sh)
            for p in cell.paragraphs:
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=Pt(12)
                for r in p.runs:
                    r.font.size=Pt(9);r.bold=ri==0;r.font.color.rgb=RGBColor(0,0,0)
    p=d.add_paragraph();p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=Pt(3)


