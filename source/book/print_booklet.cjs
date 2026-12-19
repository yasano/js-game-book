// 本のPDFを生成する:
//   node print_booklet.cjs            booklet.html -> files/Knight-and-Slime-プログラミング入門.pdf（公開版）
//   node print_booklet.cjs --private  booklet-private.html -> files/Knight-and-Slime-プログラミング入門-非公開版.pdf
// 先に make_booklet.py（非公開版は --private 付き）でHTMLを生成しておくこと。
//
// フッター「<タイトル> - N -」は3ページ目以降だけに付ける（表紙と表紙裏の空白ページには付けない）。
// Chromium の displayHeaderFooter は全ページ一律で消し分けできないため、
// 1) フッター無しのベースPDFを印刷し、
// 2) フッターだけの重ね刷り用PDFを作って、
// 3) stamp_footer.py で3ページ目以降にマージする。
// タイトルは make_booklet.py の BOOK_TITLE から読むので、
// タイトルを差し替えて再生成してもフッターは自動で追随する。
const fs = require("fs");
const os = require("os");
const path = require("path");
const { execFileSync } = require("child_process");
const { chromium } = require("/home/hatch/workspace/study-pdca-local/node_modules/playwright-core");

const HIDDEN = "/home/hatch/workspace/goals/5-pwa/hidden_files";
const PRIVATE = process.argv.includes("--private");
const HTML_NAME = PRIVATE ? "booklet-private.html" : "booklet.html";
const OUT = PRIVATE
  ? "/home/hatch/workspace/goals/5-pwa/files/Knight-and-Slime-プログラミング入門-非公開版.pdf"
  : "/home/hatch/workspace/goals/5-pwa/files/Knight-and-Slime-プログラミング入門.pdf";
const SKIP_PAGES = 2; // 表紙（1ページ目）と表紙裏の空白ページ（2ページ目）

function bookTitle() {
  const src = fs.readFileSync(path.join(HIDDEN, "make_booklet.py"), "utf-8");
  const m = src.match(/^BOOK_SUBTITLE\s*=\s*"([^"]*)"/m);
  if (!m) throw new Error("BOOK_SUBTITLE not found in make_booklet.py");
  return m[1];
}

(async () => {
  const title = bookTitle().replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "booklet-"));
  const basePdf = path.join(tmp, "base.pdf");
  const overlayPdf = path.join(tmp, "footer-overlay.pdf");

  const browser = await chromium.launch({ args: ["--no-sandbox"] });
  const page = await browser.newPage();
  await page.goto("file://" + path.join(HIDDEN, HTML_NAME),
                  { waitUntil: "networkidle" });
  await page.pdf({
    path: basePdf,
    width: "182mm", height: "257mm", printBackground: true,
    displayHeaderFooter: false, preferCSSPageSize: true,
  });

  const total = parseInt(execFileSync(
    "python3", [path.join(HIDDEN, "stamp_footer.py"), "count", basePdf],
    { encoding: "utf-8" }).trim(), 10);

  // フッターだけの重ね刷り用ページ（3ページ目〜最終ページ分）
  const footers = Array.from({ length: total - SKIP_PAGES }, (_, i) =>
    `<div class="fpage"><div class="footer">${title}　- ${i + SKIP_PAGES + 1} -</div></div>`
  ).join("");
  await page.setContent(`<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><style>
    @page { size: 182mm 257mm; margin: 0; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Noto Sans CJK JP", sans-serif; }
    .fpage { position: relative; width: 182mm; height: 257mm; page-break-after: always; }
    .fpage:last-child { page-break-after: auto; }
    .footer { position: absolute; left: 0; right: 0; bottom: 6.5mm;
              text-align: center; font-size: 9pt; color: #8494b3; }
  </style></head><body>${footers}</body></html>`, { waitUntil: "networkidle" });
  await page.pdf({
    path: overlayPdf,
    width: "182mm", height: "257mm", printBackground: true,
    displayHeaderFooter: false,
    margin: { top: "0", bottom: "0", left: "0", right: "0" },
  });
  await browser.close();

  execFileSync("python3",
    [path.join(HIDDEN, "stamp_footer.py"), "merge", basePdf, overlayPdf, OUT],
    { stdio: "inherit" });
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`pdf done: ${total} pages -> ${OUT}`);
})().catch(e => { console.error(e); process.exit(1); });
