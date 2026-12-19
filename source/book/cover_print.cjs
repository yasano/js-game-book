// 表紙見開き（裏表紙＋背表紙＋表紙、案B）の印刷用PDFを作る。
//   node cover_print.cjs
// 出力（files/印刷用/）:
//   表紙見開き-背幅4mm.pdf / 6mm / 8mm   … 仕上がりサイズちょうど（印刷店・実寸印刷用）
//   表紙見開き-背幅{4,6,8}mm-A3トンボ付き.pdf … A3横に配置、裁断・折り目マークと
//     作業案内（裁断後は残らない位置）付き（自宅でカバー方式に装丁する用）
// 装丁はカバー方式が推奨: 本文の束はホチキス＋製本テープで固め、表紙見開きは
// 背の内側だけ糊付けして包む。表紙の内側（表・裏）は本文に貼らない。
// 背幅の目安: 本文80ページ=両面40枚。コピー用紙1枚約0.09〜0.11mmで束は約4mm。
// ホチキス＋製本テープを付けた後の束の厚さを実測し、+1〜2mmの余裕を見て
// 4/6/8mmから選ぶ（迷ったら大きい方）。
const fs = require("fs");
const path = require("path");
const { chromium } = require("/home/hatch/workspace/study-pdca-local/node_modules/playwright-core");

const OUT = "/home/hatch/workspace/goals/5-pwa/files/印刷用";
const SPINES = [4, 6, 8];

function spreadHtml(spineMm) {
  const W = 190 * 2 + spineMm;
  return `<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: "Noto Sans CJK JP", sans-serif; }
  .spread { display: flex; width: ${W}mm; height: 240mm; overflow: hidden; }
  .front, .back { width: 190mm; height: 240mm; position: relative; flex: none;
                  background: #fff; color: #1b2a4a; }
  .spine { width: ${spineMm}mm; height: 240mm; flex: none; position: relative;
           background: #27ae60; color: #fff; }
  .spine .v { writing-mode: vertical-rl; position: absolute; top: 12mm; left: 50%;
              transform: translateX(-50%); white-space: nowrap;
              font-size: 9pt; letter-spacing: .15em; font-weight: bold; }
  .label { letter-spacing: .35em; font-size: 10pt; font-weight: bold; color: #27ae60; }
  .mono { font-family: "Noto Sans Mono CJK JP", monospace; }
  .front { padding: 18mm 16mm 0; }
  h1 { font-size: 42pt; line-height: 1.4; margin-top: 8mm; font-weight: 900; }
  h1 .js { background: linear-gradient(transparent 62%, #ffe066 62%); }
  .band { position: absolute; left: 0; right: 0; bottom: 0; height: 52mm;
          background: #27ae60; color: #fff; padding: 10mm 16mm; }
  .band .sub { font-size: 20pt; font-weight: bold; letter-spacing: .06em; }
  .band small { display: block; margin-top: 3mm; font-size: 10.5pt;
                letter-spacing: .25em; color: #d8f3e3; }
  .back { padding: 20mm 16mm; }
  .back p { font-size: 13pt; line-height: 2; }
  .back .band { height: 30mm; }
  </style></head><body>
  <div class="spread">
    <div class="back">
      <div class="label">SCRATCH の次に</div>
      <p style="margin-top:10mm">何もない画面から、<br>自分のゲームを育てていく。</p>
      <div class="band"><small class="mono">HTML / CSS / JavaScript</small></div>
    </div>
    <div class="spine"><div class="v">ゲームを作って学ぶ JavaScript プログラミング入門　Knight and Slime</div></div>
    <div class="front">
      <div class="label">SCRATCH の次に</div>
      <h1>ゲームを作って学ぶ<br><span class="js">JavaScript</span><br>プログラミング入門</h1>
      <div class="band">
        <div class="sub">Knight and Slime</div>
        <small>剣士とスライムの大群　HTML / CSS / JavaScript</small>
      </div>
    </div>
  </div>
  </body></html>`;
}

// A3横（420x297mm）に見開きを中央配置し、裁断マークと折り目マークを付ける
function a3Html(spineMm) {
  const W = 190 * 2 + spineMm;
  const x0 = (420 - W) / 2, y0 = (297 - 240) / 2;
  const fold1 = x0 + 190, fold2 = x0 + 190 + spineMm;
  const mark = (x, y, w, h) =>
    `<div style="position:absolute;left:${x}mm;top:${y}mm;width:${w}mm;height:${h}mm;background:#000"></div>`;
  let marks = "";
  // 裁断マーク（四隅、仕上がり線の外側）
  for (const [cx, cy] of [[x0, y0], [x0 + W, y0], [x0, y0 + 240], [x0 + W, y0 + 240]]) {
    marks += mark(cx - (cx === x0 ? 8 : 2), cy, 6, 0.25);
    marks += mark(cx, cy - (cy === y0 ? 8 : 2), 0.25, 6);
  }
  // 折り目マーク（背の両端、上下の外側）
  for (const fx of [fold1, fold2]) {
    marks += mark(fx, y0 - 8, 0.25, 6);
    marks += mark(fx, y0 + 240 + 2, 0.25, 6);
  }
  // 作業案内（仕上がり線の外側だけに置く。裁断後は残らない）
  const label = (x, y, w, text, size = 9, align = "center") =>
    `<div style="position:absolute;left:${x}mm;top:${y}mm;width:${w}mm;` +
    `font-size:${size}pt;color:#444;text-align:${align};line-height:1.5">${text}</div>`;
  marks += label(x0, y0 - 22, 190, "裏表紙");
  marks += label(fold2, y0 - 22, 190, "表紙");
  marks += label(fold1 - 15, y0 - 16, 30 + spineMm, `背 ${spineMm}mm`);
  marks += label(fold1 - 32, y0 - 11, 30, "折り目 →", 8, "right");
  marks += label(fold2 + 2, y0 - 11, 30, "← 折り目", 8, "left");
  marks += label(6, y0 - 22, 60, "四隅の線が裁断線", 8, "left");
  marks += label(x0, y0 + 240 + 10, W,
    "カバー方式：糊は背の内側だけ。表紙・裏表紙の内側は本文に貼らない。" +
    "裁断の前に、上下の折り目マークを結ぶ位置へ筋を入れておくこと。", 9);
  return spreadHtml(spineMm).replace(
    "</style></head><body>",
    `</style></head><body>
     <div style="position:relative;width:420mm;height:297mm">
       ${marks}
       <div style="position:absolute;left:${x0}mm;top:${y0}mm">`
  ).replace("</body></html>", "</div></div></body></html>");
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ args: ["--no-sandbox"] });
  const page = await browser.newPage();
  for (const spine of SPINES) {
    await page.setContent(spreadHtml(spine), { waitUntil: "networkidle" });
    const out = path.join(OUT, `表紙見開き-背幅${spine}mm.pdf`);
    await page.pdf({
      path: out, width: `${190 * 2 + spine}mm`, height: "240mm",
      printBackground: true, displayHeaderFooter: false,
      margin: { top: "0", bottom: "0", left: "0", right: "0" },
    });
    console.log("cover:", out);
  }
  for (const spine of SPINES) {
    await page.setContent(a3Html(spine), { waitUntil: "networkidle" });
    const outA3 = path.join(OUT, `表紙見開き-背幅${spine}mm-A3トンボ付き.pdf`);
    await page.pdf({
      path: outA3, width: "420mm", height: "297mm",
      printBackground: true, displayHeaderFooter: false,
      margin: { top: "0", bottom: "0", left: "0", right: "0" },
    });
    console.log("cover:", outA3);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
