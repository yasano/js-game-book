#!/usr/bin/env python3
"""フッターを3ページ目以降だけに重ねる（print_booklet.cjs から呼ばれる）。

表紙（1ページ目）と表紙裏の空白ページ（2ページ目）にはフッターを付けない。
Chromium の displayHeaderFooter は全ページ一律で1・2ページ目だけ消せないため、
ベースPDFはフッター無しで印刷し、フッターだけの重ね刷り用PDF
（ページ数 = 総ページ数 - 2）を3ページ目以降にマージする。

使い方:
  stamp_footer.py count <base.pdf>                  # 総ページ数を出力
  stamp_footer.py merge <base.pdf> <overlay.pdf> <out.pdf>

依存: vendor/pypdf（同梱、BSDライセンス。pip install pypdf でも可）
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "vendor"))
from pypdf import PdfReader, PdfWriter  # noqa: E402

SKIP_PAGES = 2  # 表紙（1ページ目）と表紙裏の空白ページ（2ページ目）にはフッターを付けない


def main():
    cmd = sys.argv[1]
    if cmd == "count":
        print(len(PdfReader(sys.argv[2]).pages))
    elif cmd == "merge":
        base, overlay, out = sys.argv[2], sys.argv[3], sys.argv[4]
        base_reader = PdfReader(base)
        overlay_reader = PdfReader(overlay)
        expected = len(base_reader.pages) - SKIP_PAGES
        if len(overlay_reader.pages) != expected:
            raise SystemExit(
                f"overlay pages {len(overlay_reader.pages)} != expected {expected}")
        writer = PdfWriter(clone_from=base)
        for i in range(SKIP_PAGES, len(writer.pages)):
            writer.pages[i].merge_page(overlay_reader.pages[i - SKIP_PAGES])
        # マージで膨らむ分を圧縮して元のサイズ程度に戻す
        for page in writer.pages:
            page.compress_content_streams()
        writer.compress_identical_objects(remove_duplicates=True,
                                          remove_unreferenced=True)
        with open(out, "wb") as f:
            writer.write(f)
        print(f"merged: {len(base_reader.pages)} pages, "
              f"footer on pages {SKIP_PAGES + 1}-{len(base_reader.pages)}")
    else:
        raise SystemExit(f"unknown command: {cmd}")


if __name__ == "__main__":
    main()
