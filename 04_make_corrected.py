# -*- coding: utf-8 -*-
"""
ЧЕКОР 4 — Подготовка на коригираната верзија.

Прави копија од суровиот OCR излез во:
  text/<book>_corrected.txt

Оваа копија е таа што ЈА КОРИГИРАТЕ РАЧНО — отворете ја и поправете ги
печатните грешки додека ја споредувате со сликите. Суровиот фајл во
ocr_output/ останува недопрен, така што постои јасна разлика меѓу двете
верзии (што е задолжително барање).

Скриптата нема да ја прегази постоечката коригирана верзија (за да не ви ги
избрише исправките). Користете --force ако сепак сакате нова копија.

Употреба:
    python 04_make_corrected.py
    python 04_make_corrected.py --force
"""
import os
import sys
import shutil

import config


def main():
    raw = os.path.join(config.DIR_OCR, f"{config.BOOK_NAME}_ocr_raw.txt")
    if not os.path.exists(raw):
        print("Нема суров OCR излез. Прво извршете 03_ocr.py.")
        return

    os.makedirs(config.DIR_TEXT, exist_ok=True)
    corrected = os.path.join(config.DIR_TEXT, f"{config.BOOK_NAME}_corrected.txt")

    if os.path.exists(corrected) and "--force" not in sys.argv:
        print(f"Веќе постои: {corrected}")
        print("Нема да ја прегазам. Користете --force за нова копија.")
        return

    shutil.copyfile(raw, corrected)
    print(f"Создадена копија за рачна корекција: {corrected}")
    print("Отворете ја, споредете со сликите и поправете ги грешките.")
    print("Обележете наслови со # и поднаслови со ## (за автоматска содржина).")


if __name__ == "__main__":
    main()
