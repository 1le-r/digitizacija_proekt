# -*- coding: utf-8 -*-
"""
ЧЕКОР 3 — OCR.

Ги обработува претпроцесираните слики (или оригиналните, ако нема prep) со
Tesseract на македонски (mkd). Произведува:

  ocr_output/<book>_ocr_raw.txt        — споен суров текст од сите страници
  ocr_output/pages/page_NNN.txt        — суров текст по страница (помошно)

ВАЖНО: оваа датотека е ОРИГИНАЛНИОТ OCR излез и НЕ СМЕЕ да се коригира рачно.
Рачните исправки одат во посебна копија (види 04_make_corrected.py).

Употреба:
    python 03_ocr.py
"""
import os
import glob

import pytesseract
from PIL import Image

import config

# Tesseract е инсталиран преку Scoop (без admin права) во корисничкиот профил.
pytesseract.pytesseract.tesseract_cmd = os.path.expandvars(
    r"%USERPROFILE%\scoop\apps\tesseract\current\tesseract.exe")

PAGE_SEP = "\n\n----- page {n:03d} -----\n\n"


def source_dir():
    """Користи претпроцесирани слики ако постојат, инаку оригинални."""
    prep = sorted(glob.glob(os.path.join(config.DIR_PREP, "page_*.*")))
    if prep:
        print("Користам претпроцесирани слики (images_prep/).")
        return prep
    print("Нема images_prep/ — користам оригинални слики (images/).")
    return sorted(glob.glob(os.path.join(config.DIR_IMAGES, "page_*.*")))


def main():
    files = source_dir()
    if not files:
        print("Нема слики за обработка.")
        return

    os.makedirs(config.DIR_OCR, exist_ok=True)
    pages_dir = os.path.join(config.DIR_OCR, "pages")
    os.makedirs(pages_dir, exist_ok=True)

    combined = []
    cfg = "--oem 1 --psm 3"   # LSTM, автоматска сегментација на страница
    print(f"OCR на {len(files)} страници (јазик={config.OCR_LANG})...")

    for f in files:
        n = int("".join(ch for ch in os.path.basename(f) if ch.isdigit())[:3])
        text = pytesseract.image_to_string(Image.open(f),
                                           lang=config.OCR_LANG, config=cfg)
        with open(os.path.join(pages_dir, f"page_{n:03d}.txt"), "w",
                  encoding="utf-8") as out:
            out.write(text)
        combined.append(PAGE_SEP.format(n=n) + text)
        print(f"  page {n:03d}: {len(text)} знаци")

    raw_path = os.path.join(config.DIR_OCR, f"{config.BOOK_NAME}_ocr_raw.txt")
    with open(raw_path, "w", encoding="utf-8") as out:
        out.write("".join(combined))
    print(f"\nСуров OCR излез: {raw_path}")
    print("НЕ го менувајте овој фајл рачно — тоа е оригиналниот OCR output.")


if __name__ == "__main__":
    main()
