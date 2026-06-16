# -*- coding: utf-8 -*-
"""
ЧЕКОР 6 — Пакување во <индекс>.zip според пропишаната структура.

Финалната архива содржи ТОЧНО:
    <индекс>.zip
    ├── images/        page_001.jpg ...
    ├── ocr_output/    <book>_ocr_raw.txt
    ├── text/          <book>_corrected.txt
    └── docx/          <book>.docx

Помошните папки (images_prep/, ocr_output/pages/) НЕ се вклучуваат.
Скриптата ќе откаже ако недостасува некој задолжителен елемент.

Употреба:
    python 06_make_zip.py
"""
import os
import sys
import glob
import zipfile

import config


def main():
    raw = os.path.join(config.DIR_OCR, f"{config.BOOK_NAME}_ocr_raw.txt")
    corrected = os.path.join(config.DIR_TEXT, f"{config.BOOK_NAME}_corrected.txt")
    docx = os.path.join(config.DIR_DOCX, f"{config.BOOK_NAME}.docx")
    images = sorted(glob.glob(os.path.join(config.DIR_IMAGES, "page_*.*")))

    problems = []
    if not images:
        problems.append("нема слики во images/")
    if not os.path.exists(raw):
        problems.append("нема суров OCR (ocr_output/)")
    if not os.path.exists(corrected):
        problems.append("нема коригиран текст (text/)")
    if not os.path.exists(docx):
        problems.append("нема Word документ (docx/)")
    # Проверка дека двете текстуални верзии се РАЗЛИЧНИ
    if os.path.exists(raw) and os.path.exists(corrected):
        with open(raw, encoding="utf-8") as a, open(corrected, encoding="utf-8") as b:
            if a.read() == b.read():
                problems.append("коригираниот текст е ИДЕНТИЧЕН со суровиот "
                                "(мора да има јасна разлика — коригирајте го)")
    if problems:
        print("Не може да се пакува:")
        for p in problems:
            print("  - " + p)
        sys.exit(1)

    out = f"{config.INDEX}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for img in images:
            z.write(img, os.path.join("images", os.path.basename(img)))
        z.write(raw, os.path.join("ocr_output", os.path.basename(raw)))
        z.write(corrected, os.path.join("text", os.path.basename(corrected)))
        z.write(docx, os.path.join("docx", os.path.basename(docx)))

    print(f"Создадена архива: {out}")
    print(f"  images/      {len(images)} страници")
    print(f"  ocr_output/  {os.path.basename(raw)}")
    print(f"  text/        {os.path.basename(corrected)}")
    print(f"  docx/        {os.path.basename(docx)}")


if __name__ == "__main__":
    main()
