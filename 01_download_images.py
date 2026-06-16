# -*- coding: utf-8 -*-
"""
ЧЕКОР 1 — Подготовка на сликите (преземање).

Го чита omeka-xml излезот на објектот, ги вади сите <src> линкови по редослед
и ги презема во images/page_001.jpg, page_002.jpg ... со водечки нули.

Употреба:
    python 01_download_images.py
"""
import os
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

import config

HEADERS = {"User-Agent": "Mozilla/5.0 (OCR-student-project)"}


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def get_image_urls():
    """Враќа листа со URL-и на страниците, по редослед како во архивата."""
    raw = fetch(config.ITEM_OMEKA_XML)
    root = ET.fromstring(raw)
    # Omeka XML користи namespace; <src> елементите ги бараме без оглед на него.
    urls = [el.text.strip() for el in root.iter()
            if el.tag.endswith("}src") or el.tag == "src"]
    if not urls:
        sys.exit("Не се пронајдени линкови до слики во omeka-xml.")
    return urls


def main():
    os.makedirs(config.DIR_IMAGES, exist_ok=True)
    urls = get_image_urls()
    print(f"Пронајдени {len(urls)} страници. Започнувам преземање...")

    for i, url in enumerate(urls, start=1):
        ext = os.path.splitext(url)[1] or ".jpg"
        out = os.path.join(config.DIR_IMAGES, f"page_{i:03d}{ext}")
        if os.path.exists(out) and os.path.getsize(out) > 0:
            print(f"  [{i:03d}] постои, прескокнувам")
            continue
        for attempt in range(3):
            try:
                data = fetch(url)
                with open(out, "wb") as f:
                    f.write(data)
                print(f"  [{i:03d}] {len(data)//1024} KB -> {out}")
                break
            except Exception as e:
                print(f"  [{i:03d}] обид {attempt+1} не успеа: {e}")
                time.sleep(2)
        else:
            print(f"  [{i:03d}] ПРЕСКОКНАТА по 3 обиди")
        time.sleep(0.3)  # културно кон серверот

    print("Готово. Проверете ја папката images/.")


if __name__ == "__main__":
    main()
