#!/usr/bin/env python3
"""本文PDF(190x240mm)をA4中央に配置し、裁断マーク(トンボ)を付けた版を作る。

本文PDFそのままをA4に100%印刷すると、プリンタードライバーが
中央寄せするか左上寄せするかで本文の位置が変わり、裁断位置が
決められない。A4サイズのページに本文を中央配置し、四隅に
トンボを描くことで、印刷後にマークへ定規を当てて切れるようにする。
両面印刷では表裏のトンボが重なるかで位置ずれも確認できる。
"""
import io
import sys
from pathlib import Path

HIDDEN = Path(__file__).parent
FILES = HIDDEN.parent / "files"
OUT = FILES / "印刷用"
sys.path.insert(0, str(HIDDEN / "vendor"))
from pypdf import PdfReader, PdfWriter, Transformation  # noqa: E402

A4_W, A4_H = 595.28, 841.89  # pt
SOURCES = [
    ("本文80ページ-公開版.pdf", "本文80ページ-公開版-A4トンボ付き.pdf"),
    ("本文80ページ-非公開版.pdf", "本文80ページ-非公開版-A4トンボ付き.pdf"),
]


def overlay_pdf(body_w, body_h):
    """A4 1ページに四隅のトンボだけを描いたPDFをbytesで返す。"""
    x0 = (A4_W - body_w) / 2
    y0 = (A4_H - body_h) / 2
    x1, y1 = x0 + body_w, y0 + body_h
    gap, length = 6.0, 18.0  # pt。左右余白は約28ptなので収まる
    lines = []
    for cx, cy, sx, sy in [
        (x0, y0, -1, -1), (x1, y0, 1, -1), (x0, y1, -1, 1), (x1, y1, 1, 1)
    ]:
        # 横線（左右方向）
        lines.append((cx + sx * gap, cy, cx + sx * (gap + length), cy))
        # 縦線（上下方向）
        lines.append((cx, cy + sy * gap, cx, cy + sy * (gap + length)))
    content = "0.25 w 0 G\n" + "\n".join(
        f"{a:.2f} {b:.2f} m {c:.2f} {d:.2f} l S" for a, b, c, d in lines
    ) + "\n"
    stream = content.encode()
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {A4_W} {A4_H}] "
         f"/Contents 4 0 R >>").encode(),
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"endstream",
    ]
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objs, 1):
        offsets.append(out.tell())
        out.write(b"%d 0 obj\n" % i + obj + b"\nendobj\n")
    xref = out.tell()
    out.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1))
    for off in offsets:
        out.write(b"%010d 00000 n \n" % off)
    out.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
              % (len(objs) + 1, xref))
    return out.getvalue()


def make(src_name, out_name):
    reader = PdfReader(str(OUT / src_name))
    assert len(reader.pages) == 80, f"{src_name}: {len(reader.pages)} pages"
    body_w = float(reader.pages[0].mediabox.width)
    body_h = float(reader.pages[0].mediabox.height)
    overlay = PdfReader(io.BytesIO(overlay_pdf(body_w, body_h))).pages[0]
    tx = (A4_W - body_w) / 2
    ty = (A4_H - body_h) / 2
    writer = PdfWriter()
    for page in reader.pages:
        sheet = writer.add_blank_page(width=A4_W, height=A4_H)
        sheet.merge_transformed_page(page, Transformation().translate(tx, ty))
        sheet.merge_page(overlay)
    assert len(writer.pages) == 80
    writer.add_metadata({
        "/Title": "ゲームを作って学ぶ JavaScript プログラミング入門 本文（A4トンボ付き）",
    })
    out = OUT / out_name
    with open(out, "wb") as f:
        writer.write(f)
    print(f"{out} (80 pages, body {body_w:.1f}x{body_h:.1f}pt at {tx:.1f},{ty:.1f})")


def main():
    for src, out in SOURCES:
        make(src, out)


if __name__ == "__main__":
    main()
