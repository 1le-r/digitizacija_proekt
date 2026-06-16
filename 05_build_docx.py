# -*- coding: utf-8 -*-
"""
ЧЕКОР 5 — Изработка на Word документот со автоматска содржина.

Ја чита коригираната верзија text/<book>_corrected.txt и гради
docx/<book>.docx форматиран приближно како оригиналот:

  - Големина на страница B5 (176 x 250 mm) — формат „Б 5“ како во оригиналот
  - Сериф фонт (Times New Roman) за да наликува на печатот од 1956 г.
  - Наслови/поднаслови преку Word стилови Heading 1 / Heading 2
  - АВТОМАТСКА СОДРЖИНА (TOC поле) на почеток

КОНВЕНЦИИ во коригираниот текст:
  # Наслов            -> Heading 1
  ## Поднаслов        -> Heading 2
  [[image: page_012.jpg]]  -> вметнува слика од images/ на тоа место
  ----- page NNN -----     -> се претвора во нова страница
  празен ред               -> нов пасус

По отворање на .docx во Word: десен клик на содржината -> „Update Field“
(или притиснете F9) за да се пополни содржината со точните броеви на страници.

Употреба:
    python 05_build_docx.py
"""
import os
import re

from docx import Document
from docx.shared import Mm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

import config

BODY_FONT = "Times New Roman"
BODY_SIZE = 11
IMG_RE = re.compile(r"^\[\[image:\s*(.+?)\]\]$", re.IGNORECASE)
PAGE_RE = re.compile(r"^-{3,}\s*page\s+\d+\s*-{3,}$", re.IGNORECASE)


def set_page_b5(section):
    section.page_width = Mm(176)
    section.page_height = Mm(250)
    section.top_margin = Mm(18)
    section.bottom_margin = Mm(18)
    section.left_margin = Mm(18)
    section.right_margin = Mm(18)


def set_default_font(doc):
    style = doc.styles["Normal"]
    style.font.name = BODY_FONT
    style.font.size = Pt(BODY_SIZE)
    # Осигурај фонт и за кирилица (complex/east-asian мапирања)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), BODY_FONT)


def add_toc(doc):
    """Вметнува поле за автоматска содржина."""
    p = doc.add_paragraph()
    run = p.add_run()
    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = r'TOC \o "1-2" \h \z \u'
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "Содржина — десен клик и „Update Field“ за пополнување."
    sep.append(placeholder)
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr, sep, end):
        run._r.append(el)


def enable_update_fields(doc):
    """Word ќе понуди да ја освежи содржината при отворање."""
    settings = doc.settings.element
    upd = OxmlElement("w:updateFields"); upd.set(qn("w:val"), "true")
    settings.append(upd)


def add_image(doc, name):
    path = os.path.join(config.DIR_IMAGES, name)
    if not os.path.exists(path):
        doc.add_paragraph(f"[слика недостасува: {name}]")
        return
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Mm(120))


def main():
    src = os.path.join(config.DIR_TEXT, f"{config.BOOK_NAME}_corrected.txt")
    if not os.path.exists(src):
        print("Нема коригиран текст. Прво извршете 04_make_corrected.py и коригирајте.")
        return

    doc = Document()
    set_page_b5(doc.sections[0])
    set_default_font(doc)

    # Насловна + содржина
    title = doc.add_heading("Современост 1 – 2 (1956)", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Литературно списание — критики, осврти и прилози").alignment = \
        WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    doc.add_heading("Содржина", level=1)
    add_toc(doc)
    doc.add_page_break()

    with open(src, encoding="utf-8") as f:
        lines = f.read().splitlines()

    buf = []

    def flush():
        if buf:
            text = " ".join(s.strip() for s in buf).strip()
            if text:
                doc.add_paragraph(text)
            buf.clear()

    for line in lines:
        s = line.strip()
        if not s:
            flush(); continue
        if PAGE_RE.match(s):
            flush(); doc.add_page_break(); continue
        m = IMG_RE.match(s)
        if m:
            flush(); add_image(doc, m.group(1).strip()); continue
        if s.startswith("## "):
            flush(); doc.add_heading(s[3:].strip(), level=2); continue
        if s.startswith("# "):
            flush(); doc.add_heading(s[2:].strip(), level=1); continue
        buf.append(s)
    flush()

    enable_update_fields(doc)

    os.makedirs(config.DIR_DOCX, exist_ok=True)
    out = os.path.join(config.DIR_DOCX, f"{config.BOOK_NAME}.docx")
    doc.save(out)
    print(f"Создаден документ: {out}")
    print("Отворете го во Word и освежете ја содржината (F9) за броеви на страници.")


if __name__ == "__main__":
    main()
