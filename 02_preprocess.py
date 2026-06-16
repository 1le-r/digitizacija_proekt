# -*- coding: utf-8 -*-
"""
ЧЕКОР 2 — Претпроцесирање.

За секоја слика од images/ применува:
  - сива скала
  - корекција на наклон (deskew)
  - адаптивна бинаризација (Otsu)
  - благо отстранување шум
Резултатот се снима во images_prep/ (помошна папка, НЕ влегува во ZIP).

Целта е почист влез за OCR. Параметрите се конзервативни — за стари
печатени страници од 1956 г. ова обично го подобрува резултатот, но
секогаш визуелно проверете неколку страници и прилагодете по потреба.

Употреба:
    python 02_preprocess.py
"""
import os
import glob

import cv2
import numpy as np

import config


def deskew(gray):
    """Проценува агол на наклон преку најголемиот текстуален блок и ротира."""
    inv = cv2.bitwise_not(gray)
    thr = cv2.threshold(inv, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    coords = np.column_stack(np.where(thr > 0))
    if len(coords) < 50:
        return gray
    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = 90 + angle
    if abs(angle) < 0.3:           # премал наклон — не ротирај
        return gray
    (h, w) = gray.shape
    M = cv2.getRotationMatrix2D((w // 2, h // 2), angle, 1.0)
    return cv2.warpAffine(gray, M, (w, h),
                          flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


def process(path_in, path_out):
    img = cv2.imread(path_in)
    if img is None:
        print(f"  ПРЕСКОК (не се чита): {path_in}")
        return
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = deskew(gray)
    gray = cv2.fastNlMeansDenoising(gray, h=10)
    # Otsu бинаризација
    bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    cv2.imwrite(path_out, bw)


def main():
    os.makedirs(config.DIR_PREP, exist_ok=True)
    files = sorted(glob.glob(os.path.join(config.DIR_IMAGES, "page_*.*")))
    if not files:
        print("Нема слики во images/. Прво извршете 01_download_images.py.")
        return
    print(f"Претпроцесирам {len(files)} страници...")
    for f in files:
        name = os.path.splitext(os.path.basename(f))[0] + ".png"
        out = os.path.join(config.DIR_PREP, name)
        process(f, out)
        print(f"  {os.path.basename(f)} -> {out}")
    print("Готово. Прегледајте неколку слики во images_prep/ пред OCR.")


if __name__ == "__main__":
    main()
