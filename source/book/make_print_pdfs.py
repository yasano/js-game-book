#!/usr/bin/env python3
"""自分で装丁するための印刷用PDFを作る。

- 本文PDF: 本体PDFの2〜80ページ（表紙を外す）＋末尾白紙1枚 = 80ページ
  （両面印刷で40枚。公開版・非公開版の両方）
- 表紙見開きPDFは cover_print.cjs が作る（背幅4/6/8mm）

使い方: python3 make_print_pdfs.py
"""
import sys
from pathlib import Path

HIDDEN = Path(__file__).parent
FILES = HIDDEN.parent / "files"
OUT = FILES / "印刷用"
sys.path.insert(0, str(HIDDEN / "vendor"))
from pypdf import PdfReader, PdfWriter  # noqa: E402
from pypdf.generic import NameObject, NumberObject  # noqa: E402

SOURCES = [
    ("Knight-and-Slime-プログラミング入門.pdf",
     "本文80ページ-公開版.pdf"),
    ("Knight-and-Slime-プログラミング入門-非公開版.pdf",
     "本文80ページ-非公開版.pdf"),
]


def make_body(src_name, out_name):
    reader = PdfReader(str(FILES / src_name))
    assert len(reader.pages) == 80, f"{src_name}: {len(reader.pages)} pages"
    writer = PdfWriter()
    # 1ページ目（表紙）を外し、2〜80ページを本文にする
    for page in reader.pages[1:]:
        writer.add_page(page)
    # 末尾に白紙1枚を足して本文80ページ（両面40枚）にする
    w = float(reader.pages[0].mediabox.width)
    h = float(reader.pages[0].mediabox.height)
    writer.add_blank_page(width=w, height=h)
    assert len(writer.pages) == 80
    writer.add_metadata({
        "/Title": "ゲームを作って学ぶ JavaScript プログラミング入門 本文（印刷用）",
    })
    out = OUT / out_name
    with open(out, "wb") as f:
        writer.write(f)
    print(f"body: {out} (80 pages)")


def main():
    OUT.mkdir(exist_ok=True)
    for src, out in SOURCES:
        make_body(src, out)


if __name__ == "__main__":
    main()
