#!/usr/bin/env python3
"""本のHTMLを生成する。
コードの before/after は missions.json（検証で実際に適用したもの）から埋め込む。

使い方:
  python3 make_booklet.py            公開版 booklet.html（正式URL入り）
  python3 make_booklet.py --private  非公開版 booklet-private.html
                                     （zipを大人から直接もらう形。QR・仮URLなし）
PDF化は print_booklet.cjs（引数なし＝公開版、--private＝非公開版）。"""
import html, json, sys
from pathlib import Path

PRIVATE = "--private" in sys.argv[1:]

BASE = Path(__file__).parent
# 書籍タイトル。差し替えるときはここだけ変える。表紙は案B（白・入門書）で確定。
BOOK_TITLE = "ゲームを作って学ぶ JavaScript プログラミング入門"
BOOK_SUBTITLE = "Knight and Slime"
missions = {m["id"]: m for m in json.loads((BASE / "missions.json").read_text(encoding="utf-8"))["missions"]}

def code_pair(patch, note=""):
    return f"""
<div class="codepair">
  <div class="code before"><div class="codelabel">まえ</div><pre>{html.escape(patch['before'])}</pre></div>
  <div class="arrow">⬇ こう書きかえる</div>
  <div class="code after"><div class="codelabel">あと</div><pre>{html.escape(patch['after'])}</pre></div>
  {f'<p class="codenote">{note}</p>' if note else ''}
</div>"""

def patches(mid, notes):
    return "".join(code_pair(p, notes[i] if i < len(notes) else "")
                   for i, p in enumerate(missions[mid]["patches"]))

CSS = """
/* B5（182×257mm）2穴バインダー用（2026-12-19、浅野さん決定）。
   2穴は紙の端から9〜15mmの範囲に開くため、綴じ側の余白は20mm取る。
   両面印刷では綴じ側が表と裏で左右入れ替わる：奇数ページ（:right）は左20mm・右10mm、
   偶数ページ（:left）は左10mm・右20mm。内容幅152mm。 */
@page { size: 182mm 257mm; margin: 9mm 10mm 11mm 20mm; }
@page :right { margin: 9mm 10mm 11mm 20mm; }
@page :left { margin: 9mm 20mm 11mm 10mm; }
@page :first { margin: 0; }
* { box-sizing: border-box; }
body { font-family: "Noto Sans CJK JP", sans-serif; color: #22304a; font-size: 11.7pt; line-height: 1.64; margin: 0; }
h1,h2,h3 { line-height: 1.35; }
ruby rt { font-size: 0.52em; color: #5a6b8a; }
.page { page-break-after: auto; }
.page.newpage { page-break-after: always; }
.page:last-child { page-break-after: auto; }
img.shot { width: 84%; display: block; border-radius: 10px; border: 3px solid #bcd6f2; margin: 6px auto 7px; }
.point { background: #fff4e5; border: 3px solid #f39c12; border-radius: 14px;
  padding: 8px 14px; margin: 10px 0; break-inside: avoid; }
.point .point-head { font-weight: bold; color: #b3541e; font-size: 13.5pt; margin-bottom: 4px; }
.point p { margin: 4px 0; }
 .map-row { display: flex; gap: 10px; align-items: center; background: #f7faff;
  border: 2.5px solid #bcd6f2; border-radius: 14px; padding: 4px 10px; margin: 3px 0;
  break-inside: avoid; }
.map-row img { width: 17%; border-radius: 8px; border: 2px solid #bcd6f2; }
.map-row .map-text { flex: 1; }
.map-row .map-title { font-weight: bold; font-size: 12.5pt; color: #1b2a4a; margin: 2px 0 4px; }
.map-row p { margin: 2px 0; font-size: 11pt; line-height: 1.55; }
.map-arrow { text-align: center; color: #e67e22; font-weight: bold; font-size: 11pt; margin: -5px 0; line-height: 1.2; }
.caption { text-align: center; color: #5a6b8a; font-size: 10pt; margin-top: -4px; }
/* 表紙は案B（白・入門書）で確定（2026-12-19に選択） */
.cover { background: #fff; color: #1b2a4a; margin: 0; padding: 20mm 16mm 0 22mm; width: 182mm; height: 256.5mm; position: relative; }
.cover .label { color: #27ae60; letter-spacing: .35em; font-size: 10pt; font-weight: bold; }
.cover h1 { font-size: 42pt; line-height: 1.4; margin-top: 8mm; font-weight: 900; }
.cover h1 .js { background: linear-gradient(transparent 62%, #ffe066 62%); }
.cover .band { position: absolute; left: 0; right: 0; bottom: 0; height: 56mm;
  background: #27ae60; color: #fff; padding: 11mm 16mm 10mm 22mm; }
.cover .band .sub { font-size: 20pt; font-weight: bold; letter-spacing: .06em; }
.cover .band small { display: block; margin-top: 3mm; font-size: 10.5pt;
  letter-spacing: .25em; color: #d8f3e3; }
.mission-head { display: flex; align-items: center; gap: 12px; margin: 12px 0 6px; }
.mission-no { background: linear-gradient(#ffd23f,#f39c12); color: #5b3400; font-weight: bold;
  border-radius: 14px; padding: 7px 14px; font-size: 13pt; white-space: nowrap;
  box-shadow: 0 3px 0 #b3541e; }
.mission-head h2 { font-size: 16.5pt; margin: 0; color: #1b2a4a; }
.goal { background: #fff7e0; border: 2.5px dashed #f0b429; border-radius: 12px;
  padding: 7px 13px; margin: 7px 0 9px; }
.goal b { color: #b3541e; }
.step { font-weight: bold; color: #1b6ac9; margin: 8px 0 3px; font-size: 12pt; }
.codepair { margin: 5px 0 9px; }
.code { border-radius: 10px; padding: 5px 11px 6px; position: relative; }
.code pre { margin: 2px 0 0; font-family: "Noto Sans Mono CJK JP", monospace;
  font-size: 10.2pt; line-height: 1.45; white-space: pre-wrap; word-break: break-all; }
.code.before { background: #eef1f6; border: 2px solid #c3cede; color: #5a6b8a; }
.code.after { background: #eafaf0; border: 2.5px solid #27ae60; color: #14532d; }
.codelabel { font-size: 9pt; font-weight: bold; letter-spacing: .2em; }
.code.before .codelabel { color: #8494b3; }
.code.after .codelabel { color: #27ae60; }
.arrow { text-align: center; font-weight: bold; color: #e67e22; margin: 3px 0; font-size: 11pt; }
.codenote { margin: 4px 2px 0; font-size: 11pt; }
.check { background: #eaf4ff; border: 2.5px solid #7ec8f7; border-radius: 12px;
  padding: 7px 13px; margin: 9px 0; }
.check b { color: #1b6ac9; }
table { border-collapse: collapse; width: 100%; margin: 5px 0 8px; font-size: 11.7pt; }
th, td { border: 2px solid #bcd6f2; padding: 4px 9px; text-align: left; }
th { background: #dceeff; color: #1b2a4a; }
.key { display: inline-block; background: #22304a; color: #fff; border-radius: 7px;
  padding: 1px 10px; font-weight: bold; font-size: 10.5pt; margin: 0 2px; }
.warn { background: #ffeef0; border: 2.5px solid #f1948a; border-radius: 12px; padding: 7px 13px; margin: 8px 0; }
.advanced { background: #f4ecff; border: 2.5px dashed #9b59b6; border-radius: 12px; padding: 8px 14px; margin: 9px 0; }
.advanced h3 { color: #7d3c98; margin: 2px 0 6px; font-size: 14pt; }
.stamp { display: inline-block; width: 34px; height: 34px; border: 3px solid #f0b429;
  border-radius: 50%; vertical-align: middle; margin-right: 10px; background: #fff; }
ul { margin: 4px 0 7px; padding-left: 1.4em; }
li { margin: 1.5px 0; }
.small { font-size: 10.5pt; color: #5a6b8a; }
.qrbox { border: 3px dashed #8494b3; border-radius: 14px; padding: 18px; text-align: center;
  background: #f7faff; margin: 12px 0; }
.qrbox .qr { width: 150px; height: 150px; margin: 0 auto 10px; border: 3px solid #22304a;
  border-radius: 10px; display: flex; align-items: center; justify-content: center;
  font-weight: bold; color: #5a6b8a; background: #fff; font-size: 12pt; line-height: 1.5; }
.qrbox .url { font-family: "Noto Sans Mono CJK JP", monospace; font-size: 12pt;
  background: #22304a; color: #fff; border-radius: 8px; padding: 6px 14px; display: inline-block; }
/* 非公開版「もらうもの」ボックス（公開版のQRボックスと同じ場所・同じくらいの高さ） */
.qrbox .receive-head { font-weight: bold; font-size: 14pt; color: #1b2a4a; margin-bottom: 10px; }
.qrbox .receive-row { background: #fff; border: 2.5px solid #bcd6f2; border-radius: 12px;
  padding: 9px 14px; margin: 7px auto; max-width: 88%; font-size: 12pt; text-align: left; }
.qrbox .receive-row b { font-family: "Noto Sans Mono CJK JP", monospace; color: #1b2a4a; }
.codepair, .goal, .check, .warn, .advanced, .qrbox, table, .mission-head { break-inside: avoid; }
.step, .mission-head, h2, h3 { break-after: avoid; }
.next-row { background: #f7faff; border: 2.5px solid #bcd6f2; border-radius: 14px;
  padding: 6px 12px; margin: 6px 0; break-inside: avoid; }
.next-row .next-title { font-weight: bold; font-size: 13pt; color: #1b2a4a; }
.next-row p { margin: 3px 0; font-size: 11.5pt; line-height: 1.6; }
.next-row .entrance { color: #b3541e; font-weight: bold; }
.page.flow { page-break-after: auto; }
.caption { break-before: avoid; }
img.shot { break-inside: avoid; }
img.shot.narrow { width: 86%; }
p, li { orphans: 2; widows: 2; }
.rule-row { background: #f7faff; border: 2px solid #bcd6f2; border-radius: 12px;
  padding: 4px 11px; margin: 4px 0; break-inside: avoid; }
.rule-row .rule-title { font-weight: bold; font-size: 12pt; color: #1b2a4a; }
.rule-row p { margin: 2px 0; font-size: 10.8pt; line-height: 1.55; }
.rule-row .lbl { font-weight: bold; color: #b3541e; }
table.scratch { font-size: 10.8pt; }
table.scratch th, table.scratch td { padding: 6px 9px; line-height: 1.5; }
.trio { display: flex; gap: 8px; margin: 8px 0; }
.trio .card { flex: 1; border-radius: 14px; padding: 12px 14px; border: 3px solid; break-inside: avoid; }
.trio .card h3 { margin: 0 0 4px; font-size: 15pt; }
.trio .card p { margin: 2px 0; font-size: 11pt; line-height: 1.6; }
.trio .html { background: #fff4e5; border-color: #f39c12; }
.trio .css { background: #eaf4ff; border-color: #3498db; }
.trio .js { background: #eafaf0; border-color: #27ae60; }
.trio-arrow { text-align: center; font-weight: bold; color: #e67e22; font-size: 12pt; margin: 2px 0; }
.part { text-align: center; background: #22304a; color: #fff; border-radius: 14px;
  padding: 8px; font-size: 13.5pt; font-weight: bold; margin: 4px 0 8px; }
.trace { border: 2.5px solid #bcd6f2; border-radius: 14px; padding: 7px 13px; margin: 7px 0; break-inside: avoid; }
.trace .trace-head { font-weight: bold; font-size: 12.5pt; }
.trace pre { font-family: "Noto Sans Mono CJK JP", monospace; font-size: 10.6pt;
  background: #f7faff; border-radius: 8px; padding: 8px 12px; margin: 6px 0; white-space: pre-wrap; word-break: break-all; }
.trace p { margin: 2px 0; font-size: 11.5pt; }
.grid2 { display: flex; flex-wrap: wrap; gap: 9px; margin: 7px 0; }
.grid2 .cell { width: 48.5%; break-inside: avoid; }
.grid2 .cell img { width: 100%; border-radius: 10px; border: 3px solid #bcd6f2; display: block; }
.grid2 .cell .cap { font-size: 11pt; line-height: 1.55; margin-top: 4px; }
.grid2 .cell .cap b { color: #1b2a4a; }
.nest { border: 3.5px solid #f39c12; background: #fffaf2; border-radius: 16px;
  padding: 9px 14px; margin: 8px 0; break-inside: avoid; }
.nest .nest-head { font-weight: bold; font-size: 14pt; color: #b3541e; }
.nest .nest-sub { font-size: 11pt; margin: 2px 0 10px; }
.nest .parts { display: flex; gap: 10px; margin: 8px 0; }
.nest .partbox { flex: 1; background: #22304a; color: #fff; border-radius: 12px;
  padding: 10px 12px; text-align: center; font-weight: bold; font-size: 12pt; }
.nest .partbox .small { color: #bcd6f2; font-weight: normal; }
.nest .workers { display: flex; gap: 10px; margin-top: 10px; }
.nest .worker { flex: 1; border-radius: 12px; padding: 10px 14px; border: 3px dashed; }
.nest .worker h3 { margin: 0 0 2px; font-size: 13.5pt; }
.nest .worker p { margin: 2px 0; font-size: 11pt; line-height: 1.6; }
.nest .worker.css { background: #eaf4ff; border-color: #3498db; }
.nest .worker.js { background: #eafaf0; border-color: #27ae60; }
.nest .down { text-align: center; font-weight: bold; color: #e67e22; margin: 4px 0 0; font-size: 11.5pt; }
"""

def R(word, yomi):
    return f"<ruby>{word}<rt>{yomi}</rt></ruby>"

# 公開版／非公開版で言い回しが変わる小さな部品。
# 非公開版では「公開ページからダウンロード」「ホーム画面に追加」を前提にしない。
if PRIVATE:
    GLOSSARY_NET_ROW = ('<tr><td><b>USBメモリ</b></td><td>ファイルを入れて持ち運べる、小さな道具。'
                        '大人の人からゲームを受け取るときに使うことがあるよ。</td></tr>')
    ICON_DESC = "ゲームのアイコン（絵の印）の絵"
    MANIFEST_DESC = "ゲームの名前やアイコンの場所を書いた設定メモ"
    SW_DESC = "ブラウザにファイルを覚えてもらうための係"
else:
    GLOSSARY_NET_ROW = ('<tr><td><b>URL</b></td><td>インターネットの住所のこと。'
                        'ブラウザの上の欄に打つと、そのページが開くよ。</td></tr>')
    ICON_DESC = "iPhoneのホーム画面に出るアイコン（絵の印）"
    MANIFEST_DESC = "アプリみたいに表示するための設定メモ（名前やアイコンの場所）"
    SW_DESC = "インターネットが無いときでも遊べるように、ファイルを覚えておく係"

pages = []

# 表紙（案B 白・入門書で確定。BOOK_TITLE / BOOK_SUBTITLE を変えれば差し替えられる）
pages.append(f"""
<div class="page cover newpage">
  <div class="label">SCRATCH の次に</div>
  <h1>ゲームを作って学ぶ<br><span class="js">JavaScript</span><br>プログラミング入門</h1>
  <div class="band">
    <div class="sub">{BOOK_SUBTITLE}</div>
    <small>剣士とスライムの大群　HTML / CSS / JavaScript</small>
  </div>
</div>""")

# B5バインダー用：表紙（1ページ目）の裏は空白ページ（2ページ目。2026-12-19決定）
if PRIVATE:
    pages.append('<div class="page newpage" style="height:200mm"></div>')
else:
    pages.append('''<div class="page newpage" style="height:200mm; position:relative">
  <div style="position:absolute; left:0; right:0; bottom:6mm; text-align:center">
    <p style="font-size:11pt; color:#5a6b8a; margin:0 0 4px">ゲームはここから遊べる・ダウンロードできるよ</p>
    <p style="font-family:'Noto Sans Mono CJK JP',monospace; font-size:17pt; font-weight:bold; color:#1b2a4a; margin:0">https://yasano.github.io/js-game-book/</p>
  </div>
</div>''')

# ミッションマップ（目次）
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">もくじ</div><h2>ミッションマップ</h2></div>
  <p>ミッションは13つ。1つ終わるごとに、きみのゲームが育っていくよ。
  全部終わると、完成版と同じゲームになって、二人{R('対戦','たいせん')}や難しさの調整までできる！</p>
  <div class="map-row"><img src="shots/complete-play.png"><div class="map-text">
    <div class="map-title">ミッション0　完成版で遊ぼう</div>
    <p>まずは遊んで、どんなゲームになるのか覚えよう。まずはステージ1のボスを倒すのが目標だよ。全クリアは、できたらでOK。</p></div></div>
  <div class="map-arrow">⬇</div>
  <div class="map-row"><img src="shots/book-title.png"><div class="map-text">
    <div class="map-title">ミッション1〜4　キャラクターを作ろう</div>
    <p>何もない画面にキャラクターを登場させ、見た目を変えて左右に動かし、ジャンプ、剣を振るところまで。</p></div></div>
  <div class="map-arrow">⬇</div>
  <div class="map-row"><img src="shots/book-attack.png"><div class="map-text">
    <div class="map-title">ミッション5〜8　敵と戦おう</div>
    <p>敵を登場させ、攻撃し合い、敵の体力を減らし、倒せるようになったら敵が次々出てくる。</p></div></div>
  <div class="map-arrow">⬇</div>
  <div class="map-row"><img src="shots/book-jump.png"><div class="map-text">
    <div class="map-title">ミッション9　数字を変えて、ゲームを変えよう</div>
    <p>敵の数・速さ・{R('剣','けん')}の強さを、数字を変えるだけで変えられるようになる。</p></div></div>
  <div class="map-arrow">⬇</div>
  <div class="map-row"><img src="shots/stage4-hero.png"><div class="map-text">
    <div class="map-title">ミッション10　自分のキャラクターにしよう</div>
    <p>主人公の名前を、自分の好きな名前にできる。（絵の差し替えはミッション2でやるよ）</p></div></div>
  <div class="map-arrow">⬇</div>
  <div class="map-row"><img src="shots/book-magic.png"><div class="map-text">
    <div class="map-title">ミッション11　はやいスライムと、{R('魔法','まほう')}4種類と、ボス</div>
    <p>新しい敵と{R('魔法','まほう')}（雷・火・氷・回復）とボスを足して、完成版と同じゲームになる。</p></div></div>
  <div class="map-arrow">⬇</div>
  <div class="map-row"><img src="shots/book-versus.png"><div class="map-text">
    <div class="map-title">ミッション12　二人{R('対戦','たいせん')}モードにしよう</div>
    <p>友達や家族と、同じ画面で{R('対戦','たいせん')}できるようになる。</p></div></div>
  <div class="map-arrow">⬇</div>
  <div class="map-row"><img src="shots/book-stage3.png"><div class="map-text">
    <div class="map-title">ミッション13　自分好みの難しさにチューニング（調整）しよう</div>
    <p>ステージごとの数字を変えて、敵やボスの強さを自分好みに調整できる。</p></div></div>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>あせらなくて大丈夫。1つのミッションが終わったら、必ずゲームを開いて遊んでみよう。
  「自分が変えたところが動いた！」という瞬間が、一番楽しいところだよ。</p></div>
</div>""")


# 道具と言葉・フォルダの地図
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>道具と言葉、そしてフォルダの地図</h2></div>
  <p>ここは参照用のページだよ。先に全部覚えなくて大丈夫。ミッションで分からない言葉が出てきたら、このページに戻ってきてね。</p>
  <table>
    <tr><th>言葉</th><th>意味</th></tr>
    <tr><td><b>ファイル</b></td><td>コンピューターの中の1つのまとまり。ゲーム本体も絵も、1つ1つがファイルだよ。</td></tr>
    <tr><td><b>フォルダ</b></td><td>ファイルを入れる箱。スターターフォルダの中に、ゲームのファイルが入っている。</td></tr>
    <tr><td><b>拡張子</b>（かくちょうし）</td><td>ファイル名の最後の <b>.html</b> や <b>.css</b>、<b>.js</b>、<b>.png</b> の部分。「何の種類のファイルか」の印だよ。</td></tr>
    <tr><td><b>ブラウザ</b></td><td>ページやゲームを表示する道具。iPhoneのSafariもブラウザの1つ。</td></tr>
    <tr><td><b>エディタ（VS Code）</b></td><td>コード（プログラムの文字）を書くための道具。この本では <b>VS Code</b>（ブイエスコード）というエディタを使うよ。ブラウザは見る道具、エディタは書きかえる道具だ。入れ方はあとのページ。</td></tr>
    <tr><td><b>検索</b></td><td>VS Codeの中で言葉を探すこと。<b>Ctrl</b>キーを押しながら<b>F</b>キー（Macでは<b>Command</b>キー＋<b>F</b>キー）を押して、探したい言葉を打つと、その場所へ飛べるよ。</td></tr>
    <tr><td><b>保存・上書き</b></td><td>書きかえた内容をファイルに記録すること。保存しないと、閉じたときに消えてしまう。同じファイルに保存し直すことを上書きと言うよ。</td></tr>
    <tr><td><b>再読み込み</b></td><td>ブラウザにもう一度読み直させること。丸い矢印のボタンだよ。保存したあとに押すと、書きかえが画面に出る。</td></tr>
    <tr><td><b>コピー</b></td><td>同じものをもう1つ作ること。予備（よび）を作っておくと、失敗しても戻せる。</td></tr>
    <tr><td><b>ダブルクリック／右クリック</b></td><td>マウスのボタンを2回続けて押すのがダブルクリック、右のボタンを押すのが右クリック。右クリックすると「どうやって開くか」のメニューが出るよ。</td></tr>
    <tr><td><b>ダウンロード</b></td><td>インターネットの置き場所から、自分のコンピューターへファイルを持ってくること。</td></tr>
    <tr><td><b>zip（ジップ）／解凍</b>（かいとう）</td><td>zipは、フォルダを1つのファイルに小さくまとめたもの。ダブルクリックで元に戻すことを解凍と言うよ。</td></tr>
    {GLOSSARY_NET_ROW}
    <tr><td><b>コンソール</b></td><td>ブラウザの中にある、プログラムからのお知らせが出る場所。エラー（間違いのお知らせ）もここに出る。くわしくは「バグの探し方」のページで。</td></tr>
    <tr><td><b>PNG</b>（ピング）</td><td>絵のファイルの種類の1つ。背景を透明（とうめい＝透けて見える）にできるよ。</td></tr>
    <tr><td><b>インストール</b></td><td>道具やアプリを、自分のコンピューターに入れて使えるようにすること。VS Codeもインストールして使うよ。</td></tr>
    <tr><td><b>オフライン</b></td><td>インターネットにつながっていない状態のこと。つながっているときは「オンライン」と言うよ。</td></tr>
    <tr><td><b>音源ファイル</b>（おんげんファイル）</td><td>音そのものを入れたファイル。普通のゲームは音楽や効果音をこういうファイルで用意して鳴らす。このゲームは使わず、音をコードで作っているよ。</td></tr>
    <tr><td><b>判定・当たり判定</b>（はんてい）</td><td>判定は、条件を比べて「そうかどうか」を決めること。当たり判定は、剣や体が相手に届いたかどうかを決める判定だよ。</td></tr>
    <tr><td><b>座標</b>（ざひょう）</td><td>画面のどこかを表す数字の組（x, y）。このゲームでは左上が (0, 0) で、右ほど x、下ほど y が大きい。</td></tr>
    <tr><td><b>乱数・ランダム・確率</b></td><td>乱数はサイコロみたいに毎回ちがう数字が出る仕組みで、ランダムは「でたらめ」という意味。確率は「どれくらい起きやすいか」だよ。</td></tr>
    <tr><td><b>重力</b>（じゅうりょく）</td><td>ものを下へ引っぱる力。ジャンプのあと落ちてくるのは、この計算があるからだよ。</td></tr>
    <tr><td><b>描画・フレーム</b>（びょうが）</td><td>描画は画面に絵を描くこと。フレームは画面を1回描き替えることで、1秒に何十回も描き替えて少しずつ動かすと、なめらかに動いて見える。</td></tr>
    <tr><td><b>イベント・ゲームループ</b></td><td>イベントはキーを押す・ボタンを触るといった出来事。ゲームループは「進める→描く」を何十回も繰り返す仕組みだよ。</td></tr>
    <tr><td><b>データ</b></td><td>数字や文字など、コンピューターが覚えている中身のこと。</td></tr>
    <tr><td><b>スプライト</b></td><td>キャラクターの絵のこと。Scratchのスプライトと同じで、sprites フォルダに入っている。</td></tr>
    <tr><td><b>ゲージ・ダメージ</b></td><td>ゲージは溜まっている量を棒の長さで見せるもの。ダメージは攻撃で相手の体力が減る量だよ。</td></tr>
    <tr><td><b>チューニング</b></td><td>数字を変えて、難しさや強さを自分好みに調整すること。</td></tr>
  </table>
  <div class="point"><div class="point-head">★ ゲームは3つのファイルでできている</div>
  <p>スターターフォルダの中に、大事なファイルが3つあるよ。</p>
  <ul>
    <li><b>index.html</b> … 部品を置く土台（HTML）。ボタンや、絵を描く場所がある。</li>
    <li><b>style.css</b> … 見た目のルール（CSS）。色・大きさ・場所を決める。</li>
    <li><b>game.js</b> … 動きと判定の命令（JavaScript）。ミッションで書きかえるのは、ほとんどこれだよ。</li>
  </ul>
  <p>完成版フォルダは、遊ぶ・見比べるための見本。書きかえるのはスターターの方だ。
  目印を検索するときは、VS Codeで <b>game.js</b> を開いて、Ctrl＋F（MacはCommand＋F）で探そう。</p></div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>フォルダの中身の地図</h2></div>
  <p>スターターも完成版も、中身は同じ形だよ。どれが何で、いつ触るのかを見ておこう。</p>
  <table>
    <tr><th>名前</th><th>何か</th><th>触るとき</th></tr>
    <tr><td><b>index.html</b></td><td>部品を置く土台（HTML）。ボタンや canvas がある。style.css と game.js を読み込む係でもある</td><td>ブラウザで開けばゲームが始まる。部品を増やしたいときに開く</td></tr>
    <tr><td><b>style.css</b></td><td>見た目のルール（CSS）。色・大きさ・場所</td><td>ボタンの色や大きさを変えたいときに開く</td></tr>
    <tr><td><b>game.js</b></td><td>動きと判定の命令（JavaScript）</td><td><b>ミッションで毎回開くのはこれ</b>。VS Codeで開いて書きかえる</td></tr>
    <tr><td><b>はじめて.html</b></td><td>文字とボタンだけの最小サンプル。HTMLとCSSを体験するためのもの</td><td>気になったときに開いてみるだけ。ミッションでは触らない</td></tr>
    <tr><td><b>sprites フォルダ</b></td><td>キャラクター・敵・魔法の絵（.png）が入った箱</td><td>自分の絵に差し替えるとき（発展ミッション）だけ。中身を入れ替える</td></tr>
    <tr><td><b>icon-192.png／icon-512.png</b></td><td>{ICON_DESC}</td><td>触らない</td></tr>
    <tr><td><b>manifest.webmanifest</b></td><td>{MANIFEST_DESC}</td><td>触らない</td></tr>
    <tr><td><b>sw.js</b></td><td>{SW_DESC}</td><td>触らない</td></tr>
  </table>
  <div class="goal"><b>覚え方</b><br>
  覚え方は3つ。<b>index.html は置く、style.css は見た目、game.js は動き</b>。
  ミッションで開くのは、ほとんど <b>スターター/game.js</b> だよ。絵を変えるときだけ <b>sprites</b> フォルダ。
  ほかのファイルは、名前も場所も変えないで置いておこう。名前が変わると、index.html が読み込めなくなるからだよ。
  動かなくなったら、まず「game.js を開いて保存したか」を確かめよう。</div>
</div>""")


# VS Code の入れ方と使い方
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">じゅんび</div><h2>エディタ「VS Code」を用意しよう</h2></div>
  <p>コードを書きかえる道具は、<b>VS Code</b>（ブイエスコード）というエディタだよ。
  ラズパイでもWindowsでも動く。無料で使える。大人の人と一緒に入れよう。</p>
  <p class="step">ラズパイに入れる</p>
  <ul>
    <li>画面左上のメニューから「おすすめソフト」（Recommended Software）を開く。</li>
    <li>一覧の中の <b>Visual Studio Code</b> にチェックを入れて、OKを押す。</li>
    <li>見つからないときは、大人の人に頼んで、ターミナルで <b>sudo apt install code</b> と打ってもらおう。</li>
    <li>入ったら、メニューの「プログラミング」の中に <b>Visual Studio Code</b> が出るよ。</li>
  </ul>
  <p class="step">Windowsに入れる</p>
  <ul>
    <li>公式サイト <b>code.visualstudio.com</b> をブラウザで開く。</li>
    <li>ダウンロードのボタンを押して、入ってきたファイルを開く。</li>
    <li>画面の案内どおりに進めれば入るよ。</li>
  </ul>
  <p class="step">VS Codeでゲームを開く（毎回の流れ）</p>
  <ul>
    <li>VS Codeを開く。</li>
    <li>メニューの「ファイル」→「フォルダーを開く」で、<b>スターターフォルダ</b>を選ぶ。</li>
    <li>左側にファイルの一覧が出る。<b>index.html／style.css／game.js</b> の3つが見えるはずだよ。</li>
    <li>書きかえたいファイルをクリックすると、中身が開く。ミッションでは <b>game.js</b> を選ぼう。</li>
    <li>探したい言葉は <b>Ctrl＋F</b>（MacはCommand＋F）で検索できる。言葉を打つと、その場所へ飛べるよ。</li>
    <li>書きかえたら <b>Ctrl＋S</b>（MacはCommand＋S）で保存する。保存しないと、ゲームには出てこないよ。</li>
    <li>ブラウザで <b>index.html</b> を開き直す（再読み込みの丸い矢印）して、変わったか確かめよう。</li>
  </ul>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>VS Codeは「書きかえる道具」、ブラウザは「見る道具」だよ。
  書きかえる → 保存する → ブラウザで開き直す。この3つを1セットで覚えよう。</p>
  <p>コードの中の<b>空行</b>（何も書いていない行）は、意味のまとまりの区切りだよ。
  空行から空行までが1つの塊。コメントの説明と、その下のコードが1組になっているよ。</p></div>
  <div class="check"><b>チェック：</b> □ VS Codeが開いた　□ スターターフォルダが開けた　□ game.js が見えた</div>
</div>""")

# はじめに
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>この本の使い方</h2></div>
  <p>きみが使うものは、主にこの2つだよ。</p>
  <table>
    <tr><th>もの</th><th>中身</th></tr>
    <tr><td><b>完成版フォルダ</b></td><td>最後まで遊べる見本のゲーム。ボスも{R('魔法','まほう')}も入っている</td></tr>
    <tr><td><b>スターターフォルダ</b></td><td>きみが{R('改造','かいぞう')}していくゲーム。ミッションは全部ここでやる</td></tr>
    <tr><td><b>基礎の本</b>（ある場合）</td><td>JavaScriptの基本が書いてある本。もらっていたら、分からない言葉が出たときに開いてみよう。無くてもこの本だけで進められるよ</td></tr>
  </table>
  <div class="goal"><b>進め方の約束</b><br>
  ミッションは0→1→2→…→13の順にやろう。1つ終わるごとにゲームを開く。動くことを確かめてから、次へ進もう。
  途中で止まっても大丈夫。その時点までのゲームは、ちゃんと遊べるよ。</div>
  <p class="step">ゲームの開き方（ラズパイ＝小さなコンピューター）</p>
  <ul>
    <li>スターターフォルダ（ファイルを入れる箱）の中の <b>index.html</b> をダブルクリックすると、ブラウザ（表示する道具）でゲームが開くよ。</li>
    <li>コードを書きかえるときは、VS Codeでスターターフォルダを開いて、左の一覧から <b>game.js</b> を選ぼう。VS Codeは、コードを書くための道具（エディタ）だよ。入れ方は前のページ。</li>
    <li>書きかえたら<b>保存</b>（ファイルに記録すること）して、ブラウザを<b>再読み込み</b>（丸い矢印のボタン）すると変わるよ。</li>
  </ul>
  <div class="warn"><b>大事な準備：コピーを作っておこう</b><br>
  スターターフォルダをコピーして、「スターター（予備）」という名前で置いておこう。
  書きかえを間違えても大丈夫。予備からやり直せるよ。</div>
  <img class="shot" src="shots/book-title.png">
  <p class="caption">ゲームのタイトル画面。「スタート」ボタンで始まるよ</p>
</div>""")


# ゲームの受け取り方（非公開版：zipを大人から直接もらう）／ダウンロード（公開版）
if PRIVATE:
    pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">じゅんび</div><h2>ゲームを受け取ろう</h2></div>
  <p>このゲームは、インターネットの置き場所からダウンロード（自分のコンピューターへ持ってくること）するのではなく、
  大人の人から直接もらう形だよ。大人の人と一緒に準備しよう。</p>
  <div class="qrbox">
    <div class="receive-head">📦 もらうものは2つ</div>
    <div class="receive-row"><b>スターター.zip</b> … きみが{R('改造','かいぞう')}していくゲーム。ミッションは全部こっちでやるよ</div>
    <div class="receive-row"><b>完成版.zip</b> … 最後まで遊べる見本のゲーム。遊んで、見比べるためのものだよ</div>
    <p class="small">※ USBメモリ（ファイルを入れて持ち運べる小さな道具）に入れてもらったり、
    大人の人のコンピューターから直接コピー（同じものをもう1つ作ること）してもらったりして受け取ろう</p>
  </div>
  <p class="step">受け取ってから、開くまでの手順</p>
  <ul>
    <li>大人の人から <b>スターター.zip</b> と <b>完成版.zip</b> を受け取って、ラズパイ（小さなコンピューター）かパソコンの、分かりやすい場所に置こう。</li>
    <li>zip（フォルダを1つのファイルにまとめたもの）をダブルクリックすると、<b>スターター</b>フォルダと<b>完成版</b>フォルダが出てくる（解凍＝元に戻すこと）。うまく出てこないときは、大人の人に手伝ってもらおう。</li>
    <li>フォルダの中身は、そのままの形で置いておこう。ファイルの名前や場所を変えると、ゲームが読み込めなくなるよ。</li>
    <li>遊ぶときは、フォルダの中の <b>index.html</b> をダブルクリックすると、ブラウザ（表示する道具）でゲームが開くよ。完成版も同じ開き方だ。</li>
    <li>書きかえるときは、VS Codeで<b>スターターフォルダごと</b>開こう（開き方はあとのページ）。ファイル1つだけを取り出して開かないこと。</li>
  </ul>
  <div class="point"><div class="point-head">★ iPhoneではどうするの？</div>
  <p>作る作業（コードの書きかえ）は、ラズパイかパソコンでやるのが基本だよ。
  iPhoneは、できあがったゲームを遊んで確かめる場所だと思ってね。
  iPhoneで開くには大人の人の準備が必要で、開き方は家の環境によって違うから、この本では決まった手順は書かないよ。
  開けたときは、画面のボタン（◀ ▶ ジャンプ ⚔ まほう）で遊べる。横向きにすると画面いっぱいに大きくなるよ。縦向きのときは、ボタンの置き場が画面の下に出るよ。</p></div>
  <div class="goal"><b>フォルダの中身（地図はあとのページ）</b><br>
  大事な3ファイルは <b>index.html</b>（置く）・<b>style.css</b>（見た目）・<b>game.js</b>（動き）。
  ミッションで書きかえるのは、ほとんど game.js だよ。<b>sprites</b> フォルダはキャラクターの絵で、自分の絵にするときだけ触るよ。
  <b>はじめて.html</b> は最小サンプル、<b>icon-192.png／icon-512.png</b> はアイコンの絵、
  <b>manifest.webmanifest</b> は表示の設定メモ、<b>sw.js</b> はブラウザにファイルを覚えてもらう係。どれも触らなくてOK。<br>
  フォルダの形のまま置いておくのが大事だよ。ファイルを1つだけ取り出すと、絵や見た目が読み込めなくなるからね。</div>
  <img class="shot" src="shots/book-iphone.png">
  <p class="caption">画面のボタンでも遊べるよ（iPhoneの画面の大きさで見たところ）</p>
</div>""")
else:
    pages.append(f"""
    <div class="page">
      <div class="mission-head"><div class="mission-no">じゅんび</div><h2>ゲームのダウンロード</h2></div>
      <p>ゲームはインターネットの置き場所（GitHub Pages＝ページを置いておける場所）からダウンロード（自分のコンピューターへ持ってくること）できるよ。
      大人の人と一緒にやってみよう。</p>
      <div class="qrbox">
        <p class="small">ブラウザの上の欄に、このURL（インターネットの住所）を打とう</p>
        <div class="url" style="font-size:16pt; font-weight:bold; margin:14px 0;">https://yasano.github.io/js-game-book/</div>
        <p class="small">開いたゲームのタイトル画面の下に「⬇ スターターをダウンロード」と「📖 本のPDF」のリンクがあるよ。押すだけでダウンロードできる。</p>
        <p class="small" style="margin-top:16px;">打ち間違えやすいところ：<b>yasano</b> のあとの点、<b>js-game-book</b> の間のハイフン（-）だよ。<br>
        最後の <b>/</b>（スラッシュ）まで打とう。</p>
        <p class="small" style="margin-top:12px;">開けたら、まずそのまま遊んでみよう。<br>
        改造を始めるときは、スターター.zip をダウンロードして解凍しよう。</p>
      </div>
      <p class="step">ダウンロードの手順</p>
      <ul>
        <li>上のURLを開くと、ゲームのページが出るよ。そのままブラウザでも遊べる。</li>
        <li>改造用に、タイトル画面の下の「⬇ スターターをダウンロード」を押して <b>スターター.zip</b> をダウンロードしよう。</li>
        <li>ダウンロードしたzip（フォルダを1つにまとめたファイル）をダブルクリックすると、<b>スターター</b>フォルダが出てくる（解凍＝元に戻すこと）。</li>
        <li>フォルダの中の <b>index.html</b> をダブルクリックすればゲームが開くよ。</li>
        <li>iPhoneで遊びたいときは、URLをSafari（iPhoneのブラウザ）で開いて、共有ボタンから「ホーム画面に追加」を選ぼう。アプリ（道具のプログラム）みたいに全画面（画面いっぱい）で遊べるよ。</li>
      </ul>
      <div class="goal"><b>フォルダの中身（地図はあとのページ）</b><br>
      大事な3ファイルは <b>index.html</b>（置く）・<b>style.css</b>（見た目）・<b>game.js</b>（動き）。
      ミッションで書きかえるのは、ほとんど game.js だよ。<b>sprites</b> フォルダはキャラクターの絵で、自分の絵にするときだけ触るよ。
      <b>はじめて.html</b> は最小サンプル、<b>icon-192.png／icon-512.png</b> はホーム画面のアイコン、
      <b>manifest.webmanifest</b> は表示の設定メモ、<b>sw.js</b> はインターネットが無いとき用の係。どれも触らなくてOK。<br>
      この形のまま置いておけば、ラズパイでもiPhoneでも同じように動くよ。</div>
      <img class="shot" src="shots/book-iphone.png">
      <p class="caption">iPhoneのホーム画面に追加すれば、アプリみたいに遊べる</p>
    </div>""")

# ミッション0
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 0</div><h2>完成版で遊ぼう</h2></div>
  <div class="goal"><b>ゴール：</b>完成版を開いて遊び、ステージ1のボス（王冠スライム）を倒すこと。まず「どんなゲームになるのか」を体で覚えよう。ステージ2・3や全クリアは、できたらでOKだよ。</div>
  <table>
    <tr><th>操作</th><th>キーボード</th><th>画面のボタン</th></tr>
    <tr><td>左右に歩く</td><td><span class="key">←</span><span class="key">→</span></td><td>◀ ▶ ボタン</td></tr>
    <tr><td>ジャンプ（空中でもう一度で二段ジャンプ）</td><td><span class="key">↑</span></td><td>ジャンプボタン</td></tr>
    <tr><td>{R('剣','けん')}で斬る（続けて押すと3回連続攻撃）</td><td><span class="key">スペース</span></td><td>⚔ こうげきボタン</td></tr>
    <tr><td>{R('魔法','まほう')}（ゲージが40以上たまったとき。使う魔法で40〜100）</td><td><span class="key">X</span></td><td>魔法の絵をタップ</td></tr>
  </table>
  <ul>
    <li>スライムを斬ると、ダメージの数字が跳ねるよ。攻撃を続けて押すと、1回目→2回目の払い切り→3回目の跳んで斬る連続攻撃になる。3回目はダメージも吹き飛ばしも強いよ。たまに大きな数字が出るのは「クリティカル」！</li>
    <li>倒すと{R('魔法','まほう')}ゲージ（たまった量を見せるメーター）が大きくたまり、剣を当てるだけでも少しずつたまるよ。ボス戦でも攻撃を当て続ければ魔法が使える。ゲージがたまったら、魔法の絵をタップして使おう。</li>
    <li>ステージ1は30匹、2は40匹、3は50匹倒すと、ボスが出てくる。ボスを倒すとクリア画面が出て、「つぎのステージへ」ボタンを押すと次のステージへ進むよ。音は、最初のタップで始まるよ。画面の上の小さな「♪ おと」ボタンで消したり付けたりできるよ。音が出ないときは、そのボタンが「♪ おと ON」になっているかと、iPhoneの横の消音スイッチを確認してね。</li>
    <li>{R('魔法','まほう')}は4種類。画面右側の ⚡🔥❄💚 の絵をタップするか、キーボードで Z・X・C・Vキー（雷・火・氷・回復の順。1・2・3・4キーでも同じ）を押すと、その魔法がそのまま出るよ。</li>
    <li>剣が当たると、ボスじゃない敵は吹き飛ぶよ（ノックバック）。攻撃を受けたら少しの間点滅して無敵になる。その間は敵をすり抜けられるから、重なってしまったら逃げよう。危ないときは二段ジャンプで逃げて、体力が減ったら💚回復の魔法を使おう。</li>
    <li>やられてしまっても、そのステージから再挑戦できるよ。</li>
  </ul>
  <table>
    <tr><th>ステージ</th><th>場所</th><th>ボス</th><th>ボスの動き</th></tr>
    <tr><td><b>1</b></td><td>草原</td><td>👑 王冠スライム（体力550）</td><td>右側から現れて、ロイヤルチャージ・クラウンショット・ロイヤルプレスをランダムに出す</td></tr>
    <tr><td><b>2</b></td><td>夕焼けの丘</td><td>🔥 炎の角スライム（体力800）</td><td>右側から現れて、フレイムチャージ・フレイムブラスト・バーニングプレスをランダムに出す</td></tr>
    <tr><td><b>3</b></td><td>夜の魔王城</td><td>😈 魔王スライム（体力5000）</td><td>右側から現れて、ダークネスチャージ・デーモンブラスト・メテオプレスをランダムに出す</td></tr>
  </table>
  <table>
    <tr><th>{R('魔法','まほう')}</th><th>ゲージ</th><th>効果</th></tr>
    <tr><td>⚡ かみなり</td><td>100</td><td>画面の敵全員に220ダメージ（大技）</td></tr>
    <tr><td>🔥 ほのお</td><td>50</td><td>目の前の敵に320ダメージ</td></tr>
    <tr><td>❄ こおり</td><td>40</td><td>敵全員を凍らせて3秒止める（70ダメージ）</td></tr>
    <tr><td>💚 かいふく</td><td>40</td><td>自分の体力を60回復する</td></tr>
  </table>
  <img class="shot" src="shots/book-stage2.png">
  <p class="caption">ステージ2「夕焼けの丘」。空も敵も変わるよ</p>
  <img class="shot" src="shots/book-stage3.png">
  <p class="caption">ステージ3「夜の魔王城」。星空とお城が見える</p>
  <img class="shot" src="shots/book-jump.png">
  <p class="caption">ジャンプでスライムを飛び越えることもできる</p>
  <img class="shot" src="shots/complete-clear.png">
  <p class="caption">魔王スライムを倒すと全クリア画面！ ここまで行けたらすごい（ミッション0はステージ1のボスまででOK）</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>作る前に、まず完成した姿で遊ぶのがコツ。
  「敵が次々出てくる」「ダメージの数字が跳ねる」「{R('魔法','まほう')}で敵全員に当たる」。
  この面白さが、ミッション1〜11で1つずつ自分の手で作れるようになるよ。</p></div>
  <div class="check"><b>チェック：</b> □ ステージ1のボスを倒した　□ （できたら）ステージ2に進んだ／全クリア画面を見た</div>
</div>""")

# 導入：プログラムって何？
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>プログラムって何？</h2></div>
  <p><b>プログラム</b>は、コンピューターへの<b>命令</b>を集めたものだよ。
  「右に動け」「剣を振れ」「敵を出せ」。ゲームの中の動きは、全部だれかが書いた命令で起きているんだ。</p>
  <p>コンピューターは、書かれたとおりにしか動かないよ。
  言われていないことはしない。書き方を間違えると、「分からない！」と止まってしまう。
  だから、命令の書き方には<b>ルール（文法＝ぶんぽう）</b>があるよ。
  日本語に「てにをは」のルールがあるのと同じだね。</p>
  <p>Scratchのブロックも、実は同じ命令だよ。
  ブロックを並べる代わりに、<b>文字で命令を書く</b>。それが <b>JavaScript</b>（ジャバスクリプト）という言葉だよ。
  書き方はちがっても、考え方はScratchと同じ。「命令を順番に実行する」んだ。</p>
  <div class="point"><div class="point-head">★ ゲームは3つの言葉、3つのファイルでできている</div>
  <p><b>HTML</b>は「画面に何を置くか」（ボタンや、絵を描く場所）。
  <b>CSS</b>は「置いたものの見た目」（大きさ・色・場所）。
  <b>JavaScript</b>は「動きと判定の命令」だよ。</p>
  <p>このゲームでは、言葉ごとにファイルが分かれている。
  <b>index.html</b> がHTML、<b>style.css</b> がCSS、<b>game.js</b> がJavaScriptだ。
  本で書きかえるのは、ほとんど game.js だよ。
  HTMLだけ見たいときは index.html だけ開けばいい。分けると、読みやすくなるんだ。</p></div>
  <div class="point"><div class="point-head">★ ゲームは「繰り返し」と「出来事」で動いている</div>
  <p>JavaScriptとしては、プログラムは上から下へ1回だけ動くのではないよ。
  このゲームでは、<b>loop</b> という関数が、1秒に何十回も繰り返している。
  中身は「状態を進める → 絵を描く」だよ。
  これを<b>ゲームループ</b>という。敵が少しずつ近づいて見えるのは、この繰り返しのおかげだ。
  そして、キーを押す・ボタンを触る。そんな<b>出来事（イベント）</b>が起きたとき、
  予約しておいた命令が実行されるよ。Scratchの「ずっと」と「キーが押されたとき」と同じ仕組みだね。</p></div>
  <h3>記号の早見表（困ったらここを見よう）</h3>
  <p>記号の意味は、<b>JavaScriptとしての意味</b>と、<b>このゲームでの使い方</b>を分けて書くよ。
  前者は他のプログラムでも通じる知識、後者はこのゲームだけの約束だ。</p>
  <table>
    <tr><th>記号・言葉</th><th>JavaScriptでは</th><th>このゲームでは</th></tr>
    <tr><td>const</td><td>後から入れ替えられない箱を用意する（入れ替えられる箱は let）</td><td>設定や仕組みの名前付け</td></tr>
    <tr><td>=（イコール）</td><td>箱に中身を「入れる」（算数の「等しい」じゃない）</td><td>設定の数字を入れる</td></tr>
    <tr><td>===（イコール3つ）</td><td>同じかどうかを比べる。答えは true か false</td><td>モードや敵の種類の判定</td></tr>
    <tr><td>;（セミコロン）</td><td>文の終わり。日本語の句点（。）</td><td>命令1つの終わり</td></tr>
    <tr><td>" "（ダブルクォート）</td><td>囲んだ中身は「文字」のデータ。数字の3と文字の"3"は別物</td><td>名前やモードの文字</td></tr>
    <tr><td>名前: 中身（: はコロン）</td><td>オブジェクトのプロパティ。「何の」データかを名前で示す</td><td>enemyMax: 3 は敵の数の設定</td></tr>
    <tr><td>[ ]（角かっこ）</td><td>配列。ものを順番に並べ、番号（0から数える）で取り出す</td><td>MAGICS[0] が雷の魔法</td></tr>
    <tr><td>//（スラッシュ2つ）</td><td>後ろは人間向けのメモ。コンピューターは読まない</td><td>コードの説明コメント</td></tr>
    <tr><td>()（丸かっこ）</td><td>関数を呼ぶ合図。中身は引数（材料）、返ってくるのが戻り値</td><td>showMessage("…", 1.4) で言葉を出す</td></tr>
    <tr><td>true / false</td><td>「本当」と「うそ」という値の種類</td><td>ボスを出すかどうか等の判定に使う</td></tr>
    <tr><td>if</td><td>条件が本当のときだけ、中の命令を実行する</td><td>当たり判定・ゲージの判定</td></tr>
    <tr><td>for</td><td>同じ命令を繰り返す</td><td>敵全員・粒全部への処理</td></tr>
    <tr><td>#（シャープ）</td><td>CSSで id の名前札で部品を選ぶ印</td><td>#btnAtk は、こうげきボタン</td></tr>
    <tr><td>.（ドット）</td><td>CSSで class の仲間を選ぶ印。JavaScriptでは「の中の」という意味にもなる</td><td>.btn はボタン全部。SETTINGS.enemyMax は設定の中の敵の数</td></tr>
    <tr><td>{{ }}（波かっこ）</td><td>命令のまとまりや、オブジェクト（情報カード）を囲む</td><td>if の中身、魔法の設定カード</td></tr>
    <tr><td>,（カンマ）</td><td>「次もあるよ」という区切り</td><td>設定や引数の区切り</td></tr>
    <tr><td>!==（イコールでない）</td><td>同じではないかどうかを比べる</td><td>モードが対戦ではない、などの判定</td></tr>
    <tr><td>&lt; &gt; &lt;= &gt;=</td><td>より小さい／より大きい／以下／以上を比べる</td><td>ゲージが足りているかの判定</td></tr>
    <tr><td>+ - * / %</td><td>足す・引く・かける（*）・割る（/）・あまり（%）</td><td>体力や位置の計算</td></tr>
    <tr><td>&amp;&amp;（アンド）</td><td>両方とも本当のときだけ本当</td><td>キーが押されていて、地面にいるとき</td></tr>
    <tr><td>||（オア）</td><td>どちらかが本当なら本当。左が空っぽなら右を使う、という使い方もある</td><td>forceKind || "slime"</td></tr>
    <tr><td>!（ビックリマーク）</td><td>本当とうそを逆にする</td><td>!game.started は「まだ始まっていない」</td></tr>
    <tr><td>? :（はてなとコロン）</td><td>条件が本当なら左、うそなら右を選ぶ（三項演算子）</td><td>はやいスライムか普通か選ぶ</td></tr>
    <tr><td>=&gt;（アロー）</td><td>関数の短い書き方。矢印の先が中身</td><td>ボタンの出来事の予約など</td></tr>
    <tr><td>' '（シングルクォート）</td><td>" " と同じく、囲んだ中身は文字のデータ</td><td>コードの中の文字</td></tr>
    <tr><td>` `（バッククォート）</td><td>文字の中に ${{ }} で値を埋め込める書き方</td><td>メッセージに数字を入れる</td></tr>
  </table>
  <p class="small"><b>記号の打ち方：</b>= は「ほ」のキー、; は「れ」のキー、" は Shift を押しながら「ふ」のキー、{{ }} は Shift＋「へ」「む」のキーだよ（キーボードの種類で少し違うことがある）。
  大文字は Shift を押しながら打つ。コードでは大文字と小文字は別物だから、名前はそのまま写そう。</p>
  <p class="small"><b>コードの英語の読み方：</b>spawn（スポーン＝出す）、push（プッシュ＝追加する）、overlay（オーバーレイ＝上に重なる画面）、
  HUD（ハッド＝体力などの表示）、vx・vy（ブイエックス・ブイワイ＝横・縦の速さ）、dt（ディーティー＝前の画面からの時間）。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>この本では「これを書けば動くよ」だけじゃなく、
  「これはこういう意味だから、こう動く」まで説明するよ。
  意味が分かれば、自分で書きかえて新しい動きを作れるようになる。
  それがプログラミングを学ぶということだよ。</p></div>
</div>""")

# 導入：HTMLとCSSとJavaScriptの関係（図）
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>HTMLとCSSとJavaScriptの関係</h2></div>
  <p>ウェブページの土台は<b>HTML</b>だよ。HTMLという文書の中に、部品が置かれている。
  その部品に、CSSが見た目を与える。JavaScriptが動きを与える。
  3つが同じ立場で並んでいるのではないよ。<b>HTMLが土台で、CSSとJavaScriptはその上で働く</b>んだ。図で見てみよう。</p>
  <div class="nest">
    <div class="nest-head">HTML（土台の文書）</div>
    <p class="nest-sub">画面に何があるかを決める。部品は全部、この中にある。
    Scratchでいうと、ステージにスプライトを置くこと。</p>
    <div class="parts">
      <div class="partbox">canvas<br><span class="small">絵を描く四角い場所<br>id="game"</span></div>
      <div class="partbox">⚔ こうげきボタン<br><span class="small">押すための部品<br>id="btnAtk"</span></div>
      <div class="partbox">文字<br><span class="small">タイトルや説明</span></div>
    </div>
    <div class="down">⬆ この部品たちに対して働く ⬆</div>
    <div class="workers">
      <div class="worker css"><h3>CSS（style.css に書く）</h3>
        <p>HTMLの部品の<b>見た目</b>（色・大きさ・場所）を操作する。
        部品が無ければ、飾る相手がいない。HTMLが無いと役に立たないんだ。
        Scratchでいうと、スプライトの見た目・大きさ・場所。</p></div>
      <div class="worker js"><h3>JavaScript（game.js に書く）</h3>
        <p>HTMLの部品に<b>動き</b>を作る。ボタンが押されたら剣を振る、canvasの中に絵を描く、当たり判定をする。
        Scratchでいうと、スクリプト（ブロックの並び）。</p></div>
    </div>
  </div>
  <p>たとえば <b>canvas</b> はHTMLのタグだよ。絵を描く四角い場所を置くものだ。
  その四角の中に絵を描くのは、JavaScriptの仕事だよ。
  置く場所はHTML。中身を描くのはJavaScript。そんな分担だね。</p>
  <p>CSSとJavaScriptは、それぞれ別の言葉（言語）だよ。ファイルも分かれている。
  でも、土台はHTMLだ。index.html が、style.css と game.js を読み込んで、
  部品に対して見た目と動きを与えている。だから、まずHTMLから理解するのが基本なんだ。</p>
  <div class="point"><div class="point-head">★ 読み込みの仕組み：index.html が2人を呼ぶ</div>
  <p>index.html の中には、こんな2行があるよ。</p>
  <div class="code after"><pre>&lt;link rel="stylesheet" href="style.css"&gt;
&lt;script src="game.js"&gt;&lt;/script&gt;</pre></div>
  <p>上の行は「見た目の表（stylesheet）は style.css だよ」という合図。
  <b>href</b>（エイチレフ）は、読み込むファイルの名前だよ。</p>
  <p>下の行は「動きの命令は game.js だよ」という合図。
  <b>src</b>（ソース）は、読み込むファイルの名前だよ。
  部品を全部置いたあとに読み込むので、game.js はボタンをすぐつかめるんだ。</p>
  <p>だから、ファイルの名前を変えると読み込めなくなる。
  名前を変えたら、この2行も直す必要があるよ。</p></div>
  <div class="point"><div class="point-head">★ 3つは「名前札」でつながっている</div>
  <p>HTMLで置くとき、部品に<b>名前札</b>を付けるよ。</p>
  <p><b>id</b>（アイディー）は、その部品だけの名前札。例：<b>id="btnAtk"</b> は「こうげきボタン」という名前。
  CSSは <b>#btnAtk</b> と書いてその部品を見つけ、JavaScriptも同じ名前で部品をつかむ。</p>
  <p><b>class</b>（クラス）は「同じ見た目の仲間」の名前。例：<b>class="btn"</b> の仲間は全部、CSSの <b>.btn</b> のルールで同じ丸いボタンの見た目になる。</p>
  <p>つまり、<b>土台のHTMLが部品と名前を用意し、CSSとJavaScriptがその名前で部品を探して働く</b>。これが3つの関係だよ。</p></div>
  <div class="check"><b>チェック：</b> □ HTMLは置く、CSSは見た目、JavaScriptは動き　□ id は名前札、class は仲間の名前</div>
</div>""")

# 導入：ボタン1つを追う
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>ボタン1つを追ってみよう</h2></div>
  <p>⚔ こうげきボタンを例に、同じ部品を3つの言語がどう扱うか、順番に見ていこう。</p>
  <div class="trace"><div class="trace-head">① HTML（index.html の &lt;body&gt; の中）― 置く</div>
    <pre>&lt;button class="btn" id="btnAtk"&gt;⚔ こうげき&lt;/button&gt;</pre>
    <p><b>タグ</b>という書き方で部品を置く。開始タグと終了タグで文字を挟むとボタンになる。
    名前札は id="btnAtk"、仲間の名前は class="btn"。
    この時点では、まだ見た目も動きも無い。文字を変えたければ、ここを変える。</p></div>
  <div class="trio-arrow">⬇ 名前札 btnAtk を手がかりに ⬇</div>
  <div class="trace"><div class="trace-head">② CSS（style.css）― 見た目</div>
    <pre>.btn {{
  border-radius: 50%;
  background: rgba(255, 255, 255, .18);
}}
#btnAtk {{
  right: 10px;
  bottom: 10px;
  width: var(--atk);
  height: var(--atk);
  background: rgba(231, 76, 60, .4);
}}</pre>
    <p>左側が「どの部品に」を選ぶ部分で、<b>セレクタ</b>という。<b>#</b>（シャープ）は id で選ぶ印で、上の例の #btnAtk がそれだよ。<b>.</b>（ドット）は class で選ぶ印で、上の例の .btn がそれだよ。
    .btn で仲間全部を丸く半透明にし、#btnAtk で右下の場所と大きさ（var(--atk) は大きさに付けた名前で、画面に合わせて変わる）と赤っぽい色を決める。
    色や大きさを変えたければ、ここを変える。</p></div>
  <div class="trio-arrow">⬇ 同じ名前札でつかんで ⬇</div>
  <div class="trace"><div class="trace-head">③ JavaScript（game.js）― 動き</div>
    <pre>bindButton("btnAtk", "atk");</pre>
    <p>「btnAtk という名前のボタンが押されたら、atk（攻撃）の入力として覚えておけ」という命令だ。
    実際に剣を振る判定は、ゲームループの中で keys.atk を見て行われている。
    動きを変えたければ、ここから先を変える。</p></div>
  <table>
    <tr><th>ファイル</th><th>言葉</th><th>中身</th></tr>
    <tr><td><b>index.html</b> の &lt;head&gt;</td><td>HTML</td><td>タイトルや設定。style.css を読み込む行もある</td></tr>
    <tr><td><b>style.css</b></td><td><b>CSS</b></td><td>ボタンや画面の見た目のルール</td></tr>
    <tr><td><b>index.html</b> の &lt;body&gt;</td><td><b>HTML</b></td><td>canvas とボタンなど、画面に置くものの一覧</td></tr>
    <tr><td><b>game.js</b></td><td><b>JavaScript</b></td><td>動きと判定の命令。本のミッション1以降はここ</td></tr>
  </table>
  <p class="small">このゲームは、index.html・style.css・game.js の3ファイルだよ。
  HTMLとCSSだけの最小サンプル「はじめて.html」も入っている。
  あちらは小さいので、CSSを &lt;style&gt; の中に書いている。開いて見比べてみよう。</p>
</div>""")

# 導入：消してみるとどうなるか
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>1つ消すと、どうなる？</h2></div>
  <p>HTMLが土台で、CSSとJavaScriptがその上で働く関係は、1つ消してみると一番よく分かる。index.html の読み込みの行を外して撮った画面だよ。</p>
  <div class="grid2">
    <div class="cell"><img src="shots/trio-full.png">
      <div class="cap"><b>全部そろっている</b><br>置く・見た目・動きがそろって、遊べるゲームになる。</div></div>
    <div class="cell"><img src="shots/trio-htmlonly.png">
      <div class="cap"><b>HTMLだけ</b>（CSSもJavaScriptも無い）<br>文字とボタンが並ぶだけ。絵も動きも無い。これが「置く」だけの姿だよ。</div></div>
    <div class="cell"><img src="shots/trio-nocss.png">
      <div class="cap"><b>style.css を読まない</b>（HTMLとJavaScriptはある）<br>ゲームは動くけど、ボタンは素の四角い姿で、場所も大きさもバラバラ。見た目が崩れる。</div></div>
    <div class="cell"><img src="shots/trio-nojs.png">
      <div class="cap"><b>game.js を読まない</b>（HTMLとCSSはある）<br>真っ白で何も起きない。絵を描くのも、ボタンを効かせるのもJavaScriptの仕事だからだよ。</div></div>
  </div>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>Scratchでは、置くこと・見た目・スクリプトが1つの画面で見えていたね。
  コードでは、土台の index.html が、見た目の style.css と動きの game.js を読み込んでいる。
  変えたいものがあったら、まず「これは置く・見た目・動きの、どれの担当かな？」と考えよう。
  次のミッション1では、何もない画面にキャラクターを登場させるよ。
  最初は剣を振ることもジャンプもできなくて大丈夫。基礎から積み上げよう。</p></div>
  <div class="check"><b>チェック：</b> □ style.css が無いと見た目が崩れる　□ game.js が無いと何も起きない</div>
</div>""")

# ミッション1〜8：ステップ列（何もない→キャラ→動き→敵→倒す→繰り返し）
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 1</div><h2>キャラクターを登場させよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>何もない画面に、キャラクターが登場すること。</div>
  <p>まずスターターの index.html をブラウザで開いて、スタートしてみよう。背景だけがあって、キャラクターも敵もいないはずだよ。これが「何もない」状態だ。</p>
  <p>キャラクターを置く場所は、HTMLの <b>&lt;canvas id="game"&gt;</b> という絵を描く四角だよ。
  その見た目・大きさ・場所は style.css の <b>canvas</b> のルールで決まっている。
  そして「キャラクターを描くかどうか」は game.js のスイッチで決める。
  VS Codeで game.js を開いて、STEP の中の hero を書きかえよう。</p>
  {code_pair(missions[1]['patches'][0], 'false（うそ）を true（本当）に変えるだけ。STEP はステップのスイッチの集まりで、hero はその1つだよ。')}
  <p>保存して再読み込みしてみよう。キャラクターが登場したはずだ。まだ動けないけど、それでOK。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>置く場所は index.html（canvas）、見た目は style.css、描くかどうかと動きは game.js。
  Scratchでステージにスプライトを置くのと同じことを、3つの言葉で分担しているよ。</p></div>
  <div class="check"><b>チェック：</b> □ キャラクターが登場した</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 2</div><h2>見た目を変えて、左右に動かそう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>キャラクターが絵の見た目になり、左右キー（またはボタン）で動くこと。</div>
  {code_pair(missions[2]['patches'][0], 'move のスイッチを入れる。これで左右の入力が、速さ（vx）の計算につながるようになる。')}
  {code_pair(missions[2]['patches'][1], 'USE_SPRITE を true にすると、コードで描いた丸い姿から、用意してある絵（sprites フォルダ）に差し替わるよ。')}
  <p>保存して再読み込みし、左右に動かしてみよう。</p>
  <div class="advanced"><h3>★ 自分で1行書いてみよう</h3>
  <p>スイッチを入れるだけじゃなく、数字も1つ自分で変えてみよう。game.js の上の方にある
  <b>heroSpeed: 260,</b>（主人公のはやさ）を探して、<b>heroSpeed: 360,</b> に書きかえて保存し、再読み込みしてみよう。
  主人公が速く走るようになったら成功だ。速すぎたら、好きな数字に直してOK。
  これが「自分が書いた命令でゲームが変わる」体験だよ。数字の意味はミッション9でくわしくやるね。</p></div>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>左右の動きは「速さ×時間」で位置を変える計算だよ。Scratchの「x座標を○ずつ変える」と同じ考え方で、
  コードでは h.x += 速さ * dt と書かれている。dt は前の画面からの時間だ。</p></div>
  <div class="check"><b>チェック：</b> □ 絵の見た目になった　□ 左右に動けた　□ heroSpeed の数字を自分で変えた</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 3</div><h2>ジャンプできるようにしよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>上キー（またはジャンプボタン）でジャンプして、落ちてくること。</div>
  {code_pair(missions[3]['patches'][0], 'jump のスイッチを入れる。')}
  <p>ジャンプは2つの計算でできているよ。まず上向きの速さを与える（h.vy = -640）。
  そのあと毎回、重力が下向きの速さを少しずつ増やす（h.vy += 1650 * dt）。
  だから上がって、止まって、落ちてくる。落ちてくる計算はこの重力の行だよ。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>ジャンプしただけでは落ちてこない。重力の計算があるから落ちてくるんだ。
  Scratchで重力を自分で作ったことがあるなら、その計算がここに書かれているよ。</p></div>
  <p>空中でもう一度ジャンプボタンを押すと、二段ジャンプでもう一度跳べるよ。何回跳んだかを jumpCount という数字で覚えていて、着地すると0に戻るんだ。</p>
  <div class="check"><b>チェック：</b> □ ジャンプして落ちてきた　□ 二段ジャンプできた</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 4</div><h2>剣を振れるようにしよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>スペースキー（または攻撃ボタン）で剣を振ること。まだ敵はいない。</div>
  {code_pair(missions[4]['patches'][0], 'sword のスイッチを入れる。振るポーズに切り替わり、剣の届く範囲（当たり判定の四角）が作られるようになる。')}
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>剣を振るのは、ポーズの切り替え（Scratchのコスチューム切り替え）と、
  「剣が届く範囲」という四角の計算の組み合わせだよ。続けて押すと3回連続攻撃になり、2回目は払い切り、3回目は少し跳んで斬るよ。当たるかどうかは、次のミッションで敵が出てから分かる。</p></div>
  <div class="check"><b>チェック：</b> □ 剣を振れた</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 5</div><h2>敵を登場させよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>スライムが1匹登場して、近づいてくること。</div>
  {code_pair(missions[5]['patches'][0], 'enemy のスイッチを入れる。spawnEnemy という関数が敵を作って、敵のリスト（配列）に追加するようになる。')}
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>敵を出すのは、Scratchの「クローンを作る」と同じ考え方だよ。
  コードでは、敵1匹分の情報カード（オブジェクト）を作って、配列に push（追加）する。
  敵は画面の外から歩いて入ってくるので、入ってくる姿が見えるよ。ボスも同じだよ。</p></div>
  <div class="check"><b>チェック：</b> □ スライムが登場した</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 6</div><h2>敵と攻撃し合おう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>剣が敵に当たることと、敵がぶつかってくると主人公の体力が減ること。</div>
  {code_pair(missions[6]['patches'][0], 'enemyAttack のスイッチを入れる。これまでは剣が当たっても効かず、敵がぶつかっても主人公は平気だったはずだよ。')}
  <p>当たるかどうかは、剣の四角と敵の四角が重なっているかを数字で比べる計算だよ（Scratchの「○○に触れた」）。
  敵の攻撃は、敵と主人公が重なったときに hurtHero という関数が主人公の体力を減らす。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>攻撃には2つの向きがある。自分の攻撃が敵に当たることと、敵の攻撃が自分に当たること。
  どちらも「四角の重なり」の判定で決まっているよ。敵の体力は、まだ減らない。次で減らすよ。</p></div>
  <div class="check"><b>チェック：</b> □ 剣が当たった　□ 敵にぶつかると体力が減った</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 7</div><h2>敵の体力を減らそう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>剣が当たるたびに、敵の体力（HP）が減って、ダメージ数字が出ること。</div>
  {code_pair(missions[7]['patches'][0], 'enemyHp のスイッチを入れる。damageEnemy という関数が、敵の hp からダメージの数字を引くようになる。')}
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>体力は敵の情報カードの中の hp という数字だよ。ダメージは「hp から引く」という計算で、
  引いた数字がダメージ数字として画面に跳ねる。まだ倒しきれないけど、それでOK。</p></div>
  <div class="check"><b>チェック：</b> □ 敵の体力が減った　□ ダメージ数字が出た</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション 8</div><h2>敵を倒して、次々出てくるようにしよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>敵を倒せるようになり、倒すと次の敵が次々出てくること。</div>
  {code_pair(missions[8]['patches'][0], 'repeat のスイッチを入れる。体力が0になった敵が倒れ、タイマーが新しい敵を次々出すようになる。')}
  <p>ここまでで、ゲームの芯ができたよ。登場する・動く・ジャンプ・剣・敵・攻撃・体力・倒す・繰り返し。
  この後のミッションは、この芯を育てる改造だよ。数字を変える、名前を変える、魔法とボスを足す、二人対戦、チューニング。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>敵が次々出てくるのは、タイマー（spawnTimer）と繰り返しの組み合わせだよ。
  Scratchの「ずっと」と「○秒待つ」を合わせたような仕組みで、コードでは dt ずつタイマーを減らして判定している。</p></div>
  <div class="check"><b>チェック：</b> □ 敵を倒せた　□ 次の敵が出てきた</div>
</div>""")


# 導入2：if文とfor文
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>判定と繰り返し：if文とfor文</h2></div>
  <p>このゲームの game.js には、<b>if</b> が150か所以上、<b>for</b> が40か所以上もある。
  ゲームの動きのほとんどは、この2つの組み合わせでできているんだ。else が23か所、while が2か所、switch が1か所も使われているよ。</p>
  <div class="point"><div class="point-head">★ if文：条件が本当のときだけ実行する</div>
  <p>JavaScriptとしては、<b>if (条件) {{ 命令 }}</b> と書くと、条件が true（本当）のときだけ中の命令が実行される。
  条件が false（うそ）なら、その命令は飛ばされる。Scratchの「もし〜なら」とまったく同じだよ。</p>
  <p>このゲームでは、例えば魔法の判定に使われている。</p>
  <div class="code after"><pre>if (game.magic &lt; m.cost) {{
  showMessage("まほうゲージが たまっていない！", 0.9);
  return;
}}</pre></div>
  <p>「ゲージが、魔法に必要な量より小さい」という条件が本当なら、言葉を出して <b>return</b>（ここで終わり）する。
  十分に溜まっていれば、この中身は飛ばされて、魔法が出る方へ進むんだ。</p>
  <p>当たり判定も if だよ。「敵が剣の範囲の中にいる」という条件が本当のときだけ、ダメージの命令が実行される。
  条件の比べ方には、&lt;（より小さい）、&gt;（より大きい）、&lt;=（以下）、===（同じ）、!==（同じではない）などがある。
  = は「入れる」、=== は「比べる」。ここを取り違えると、思った判定にならないよ。</p></div>
  <div class="point"><div class="point-head">★ for文：同じ命令を繰り返す</div>
  <p>JavaScriptとしては、<b>for</b> は同じ命令を繰り返す書き方だよ。代表的な形は2つある。</p>
  <div class="code after"><pre>for (const e of game.enemies) {{
  damageEnemy(e, 220, true);
}}</pre></div>
  <p>これは「enemies（敵の配列）の中身を、1つずつ e という名前で取り出して、同じ命令をする」という意味。
  このゲームでは、雷の魔法が敵全員に当たるのは、この繰り返しのおかげだ。
  Scratchで「スプライトのクローン全部に同じことをする」のに近い考え方だね。</p>
  <div class="code after"><pre>for (let i = 0; i &lt; 7; i++) {{
  game.clouds.push(雲を1つ作る);
}}</pre></div>
  <p>こちらは回数を数える形。i を0から始めて、7より小さい間、1ずつ増やしながら繰り返す。
  つまり7回実行される。Scratchの「7回繰り返す」と同じだよ。
  ここで let を使うのは、i の中身を後から増やすから。const では増やせないんだ。</p></div>
  <div class="check"><b>チェック：</b> □ if は「本当のときだけ」　□ for は「繰り返し」　□ = と === の違いが分かった</div>
</div>""")


# 導入2b：else・while・switch
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>判定と繰り返しの仲間：else・while・switch</h2></div>
  <div class="point"><div class="point-head">★ else / else if：そうでなければ</div>
  <p>JavaScriptとしては、<b>else</b> は「if の条件がうそだったとき」の命令、<b>else if</b> は「そうでなくて、もし次の条件が本当なら」という判定のつなぎ方だよ。
  Scratchの「もし〜なら、でなければ」に相当する。</p>
  <div class="code after"><pre>const k = e.key.toLowerCase();
if (k === "z" || e.key === "1") castMagicIndex(0);
else if (k === "x" || e.key === "2") castMagicIndex(1);
else if (k === "c" || e.key === "3") castMagicIndex(2);
else if (k === "v" || e.key === "4") castMagicIndex(3);</pre></div>
  <p>このゲームでは、Z・X・C・Vキー（1・2・3・4キーでも同じ）で魔法を使う判定がこの形だよ。上から順に比べて、最初に当たった1つだけが実行される。</p></div>
  <div class="point"><div class="point-head">★ while文：条件が本当の間、繰り返す</div>
  <p>JavaScriptとしては、<b>while (条件) {{ 命令 }}</b> は、条件が本当の間ずっと繰り返す書き方だよ。
  for と違い、回数が決まっていない繰り返しに使う。終わる条件を間違えると止まらなくなるので注意。
  Scratchの「○まで繰り返す」に相当する。</p>
  <div class="code after"><pre>while (y &lt; e.y - 50) {{
  y += 46;
  x += Math.random() * 44 - 22;
  ctx.lineTo(x, y);
}}</pre></div>
  <p>このゲームでは、雷の線を空から敵のところまで、少しずつ下へ引くのに使われている。
  もう1か所は、音楽の次の音を先に用意する場所だよ。</p></div>
  <div class="point"><div class="point-head">★ switch文：値によって行き先を分ける</div>
  <p>JavaScriptとしては、<b>switch (値)</b> は、値によって行き先を分ける書き方だよ。
  <b>case</b> が行き先の名前、<b>break</b> が「ここで終わり」の合図。if をたくさん並べるのと同じことができる。
  Scratchに対応するブロックは無いけれど、「もし〜なら」を並べるのと同じ考え方だよ。</p>
  <div class="code after"><pre>switch (kind) {{
  case "swing": 剣の風切りの音; break;
  case "hit": 命中音; break;
  case "jump": ジャンプの音; break;
}}</pre></div>
  <p>このゲームでは、効果音の種類（kind）ごとに音を分ける playSound の中で使われている。
  case を1つ増やせば、新しい効果音の種類を増やせるよ。</p></div>
  <div class="check"><b>チェック：</b> □ else は「そうでなければ」　□ while は「本当の間繰り返す」　□ switch は「値で行き先を分ける」</div>
</div>""")

# 導入3：関数の作り方
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>関数の作り方：命令に名前を付けよう</h2></div>
  <p>関数は、使うだけじゃなく、自分で作ることもできるよ。
  JavaScriptとしては、<b>function 名前(引数) {{ 中身 }}</b> と書くと関数が作れる。
  これはScratchの「定義」ブロックで、自分のブロックを作るのと同じ考え方だ。
  作った関数は、<b>名前(値)</b> と書いて呼ぶ。渡した値が、中身の引数の場所に入って使われるんだ。</p>
  <p class="step">実物1：言葉を出す関数 showMessage</p>
  <div class="code after"><pre>function showMessage(text, sec) {{
  game.message = text;
  game.messageTimer = sec || 1.6;
}}</pre></div>
  <p>定義の <b>text</b> と <b>sec</b> は、材料を受け取る場所（引数）の名前だよ。
  呼ぶときは、こう書く。</p>
  <div class="code after"><pre>showMessage("まだ まほうを おぼえていない！", 1.4);</pre></div>
  <p>渡した文字が text に、1.4 が sec に入って、中身が実行される。
  つまり game.message にその文字が入り、game.messageTimer に1.4が入る。
  このゲームでは、画面の真ん中の言葉は、その文字と残り時間を見て描かれているんだ。
  sec を渡さなかったときは、sec || 1.6 の働きで1.6秒になる。</p>
  <p class="step">実物2：答えを返す関数 heroPose</p>
  <div class="code after"><pre>function heroPose(h) {{
  if (h.magicPose &gt; 0) return "magic";
  if (h.dead || h.hurt &gt; 0) return "hurt";
  if (h.swing &gt; 0) return "attack";
  if (!h.onGround) return "jump";
  if (Math.abs(h.vx) &gt; 10)
    return Math.floor(h.runTime * 9) % 2 === 0 ? "run1" : "run2";
  return "idle";
}}</pre></div>
  <p>こちらは <b>return</b> で答えを返す関数だよ。引数 h に主人公の状態を渡すと、
  if文で上から順に判定して、最初に当たったポーズの名前を返して終わる。
  呼ぶ側では、返ってきた答えをその場で使っている。</p>
  <div class="code after"><pre>const key = "hero-" + heroPose(h);</pre></div>
  <p>heroPose(h) の答えが "attack" なら、key には "hero-attack" という文字が入る。
  このゲームでは、その名前でスプライトの絵を選んでいるんだ。
  showMessage は「仕事をする関数」、heroPose は「答えを返す関数」。両方とも関数だよ。</p>
  <div class="advanced"><h3>★ 練習：自分の関数を書いてみよう（任意）</h3>
  <p>まず予想してみよう。下の関数に "カイト" を渡すと、何が返ってくるかな？</p>
  <div class="code after"><pre>function cheer(name) {{
  return name + "、がんばれ！";
}}</pre></div>
  <p>答えは「カイト、がんばれ！」だね。name の場所に "カイト" が入り、文字同士が + でつながって返ってくる。
  慣れてきたら、予備のコピーで、showMessage の定義のすぐ下にこの関数を書き足して、
  スタート時の言葉を <b>showMessage(cheer(HERO.name), 2);</b> に変えてみよう。
  関数の答えを、別の関数の引数として渡すこともできるんだ。</p></div>
  <div class="check"><b>チェック：</b> □ 定義と呼び出しの対応が分かった　□ 引数と戻り値が分かった</div>
</div>""")

# 基礎：Canvasと座標、デバッグ
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>Canvasと座標の基本</h2></div>
  <p>ゲームの画面は、HTMLの <b>&lt;canvas id="game" width="960" height="540"&gt;</b> という四角だよ。
  この四角の中に、JavaScriptが絵を描く。描くための道具が <b>ctx</b>（コンテキスト）だ。</p>
  <p class="step">座標：原点は左上</p>
  <p>Canvasの座標は、左上が (0, 0)。右へ行くほど x が大きくなり、下へ行くほど y が大きくなる。
  Scratchのステージは真ん中が (0, 0) で上がプラスだったけど、Canvasは逆だよ。ここは間違えやすい。</p>
  <ul>
    <li><b>ctx.fillRect(x, y, 幅, 高さ)</b>：四角を塗る。背景や体力バーはこれ。</li>
    <li><b>ctx.arc(x, y, 半径, 0, Math.PI * 2)</b>：丸を描く。スライムの体や粒はこれ。</li>
    <li><b>ctx.fillText(文字, x, y)</b>：文字を描く。ダメージ数字はこれ。</li>
    <li><b>ctx.drawImage(絵, x, y, 幅, 高さ)</b>：用意した絵を貼る。キャラクターはこれ。</li>
  </ul>
  <p>毎回、画面を全部消して描き直しているよ（clearRect や背景の塗り直し）。
  消さずに描き続けると、前の絵が残って線のようになってしまう。Scratchのペンの跡と同じだね。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>HTMLが置く場所（canvas）を用意し、CSSが見た目と大きさを決め、JavaScriptが ctx で中身を描く。
  座標は左上が原点で、下ほど y が大きい。これがCanvasの基本だよ。</p></div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>バグの探し方（デバッグ）</h2></div>
  <p>書きかえたら動かなくなった。それは失敗じゃなくて、プログラマーの日常だよ。探し方には順番がある。</p>
  <p class="step">1. まずエラーメッセージを読む</p>
  <p>ブラウザの開発者ツール（作る人のための調べる道具。F12キー、または右クリック→検証）の「コンソール」（プログラムからのお知らせが出る場所）に、赤いエラー（間違いのお知らせ）が出る。
  何行目で、どんなエラーかが書いてある。英語でも、行番号（何行目かを示す数字）だけ見れば場所が分かるよ。バグはプログラムの間違い、デバッグはその間違いを探して直すことだよ。</p>
  <p class="step">2. 最後に変えたところを疑う</p>
  <p>動いていた状態から変えたのは、たいてい1か所だ。そこを見直そう。
  よくある間違い：カンマやセミコロンの忘れ、" " の閉じ忘れ、{{ }} の対応ずれ、全角の文字（日本語入力のまま打った文字）が混ざる。</p>
  <p class="step">3. 数字を出して確かめる</p>
  <div class="code after"><pre>console.log(game.hero.x);</pre></div>
  <p>console.log は、コンソールに値（数字や文字の中身）を出す命令だよ。「思った数字になっているか」を確かめるのがデバッグの芯だ。
  確かめたら消そう。出しっぱなしだとコンソールが埋まってしまう。</p>
  <p class="step">4. 一つずつ戻す</p>
  <p>分からなくなったら、変えたところを1つ戻して動くか確かめる。動いたら、原因はそこだ。
  だから書きかえは1回に1か所ずつ、確かめながら進めるのが近道だよ。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>デバッグは「エラーを読む→最後の変更を疑う→数字を出して確かめる→一つずつ戻す」。
  Scratchでブロックを1つ外して確かめるのと、同じ考え方だよ。</p></div>
</div>""")


# Scratchとコードの対応
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>Scratchとコードの対応</h2></div>
  <p>きみはScratchをたくさんやってきたから、ブロックの機能はもう知っているはずだね。
  じゃあ、Scratchでやれることは、このゲームではどう書いているんだろう？
  このページから3ページで、その対応を見ていこう。
  コードの中にも <b>「Scratchでいう『ずっと』」</b> のような目印コメントを入れてあるから、
  VS Codeでスターターの game.js を開いて、Ctrl＋F（MacはCommand＋F）で「Scratch」と検索すると、対応する場所がそのまま見つかるよ。</p>
  <table class="scratch">
    <tr><th>Scratchでは</th><th>このゲームのコードでは</th></tr>
    <tr><td><b>ずっと</b></td><td><b>loop</b> 関数が update（進める）と draw（描く）を1秒に何十回も繰り返す。これがゲームループ</td></tr>
    <tr><td><b>もし〜なら</b></td><td><b>if (条件) {{ 命令 }}</b>。当たり判定もゲージの判定もこれ</td></tr>
    <tr><td><b>〜回繰り返す</b></td><td><b>for</b>。敵全員への処理は for (const e of game.enemies)</td></tr>
    <tr><td><b>変数</b></td><td><b>const / let</b> の箱と、オブジェクトの<b>プロパティ</b>（SETTINGS の数字など）</td></tr>
    <tr><td><b>リスト</b></td><td><b>配列 [ ]</b>。MAGICS、STAGES、game.enemies。番号は0から数える</td></tr>
    <tr><td><b>定義ブロック</b></td><td><b>function</b>。showMessage や heroPose のように、自分で命令を作る</td></tr>
    <tr><td><b>コスチュームを切り替える</b></td><td><b>heroPose</b> が状態を判定して絵の名前を返し、その絵を描く</td></tr>
    <tr><td><b>○○に触れた</b></td><td>四角同士が<b>重なっているか</b>を数字で比べる（swordHitbox と if文）</td></tr>
    <tr><td><b>クローンを作る</b></td><td><b>spawnEnemy</b> が敵のオブジェクトを作って enemies 配列に足す（push）</td></tr>
    <tr><td><b>メッセージを送る</b></td><td>そのままの仕組みは無い。代わりに<b>関数を呼ぶ</b>ことと、出来事の予約（イベント）でやっている</td></tr>
    <tr><td><b>○○キーが押されたとき</b></td><td><b>addEventListener</b> で「押されたらこの関数」と予約しておく</td></tr>
    <tr><td><b>○秒待つ</b></td><td>止まって待つのではなく、<b>残り時間を dt ずつ減らす</b>（タイマー）。次のページで説明するよ</td></tr>
    <tr><td><b>○秒で○○へ行く</b></td><td>そのままの命令は無い。<b>速さ × 時間</b>の計算で少しずつ動かす。次のページで説明するよ</td></tr>
    <tr><td><b>向きを変える</b></td><td><b>dir</b>（1か-1）を覚えて、絵を左右反転（scale）して描く。回転は ctx.rotate</td></tr>
    <tr><td><b>音を鳴らす</b></td><td><b>playSound</b>。ただし音のファイルではなく、コードで音を作っている</td></tr>
    <tr><td><b>○から○までの乱数</b></td><td><b>Math.random()</b>。0以上1未満の数で、掛け算して範囲を合わせる</td></tr>
    <tr><td><b>x座標・y座標</b></td><td><b>x / y</b>。ただしScratchと違い、原点は画面の<b>左上</b>で、yは下へ行くほど大きい</td></tr>
  </table>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>Scratchのブロックは、裏側ではこういうコードでできているんだ。
  ブロックが1個でやってくれたことを、コードでは計算と判定に分けて書く。
  だから最初は長く見えるけど、やっていることはきみが知っていることばかりだよ。</p></div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>ジャンプと重力：落ちてくる計算はここ</h2></div>
  <p>Scratchでジャンプを作るとき、「y座標を増やして、少しずつ減らして…」と工夫したことがあると思う。
  このゲームでは、その工夫が<b>速さ（velocity）</b>という考え方で書かれているよ。
  主人公の上下の速さは <b>vy</b>、左右の速さは <b>vx</b> という名前で覚えている。</p>
  <div class="code after"><pre>if (input.jump &amp;&amp; !h.jumpHeld &amp;&amp; h.onGround) {{
  h.vy = -640;          // 上向きの速さを与える（jumpPower）
  h.onGround = false;   // 地面から離れた
}}
h.vy += 1650 * dt;      // 重力：下向きの速さを少しずつ増やす
h.y += h.vy * dt;       // 速さの分だけ、位置を動かす
if (h.y &gt;= GROUND_Y) {{  // 地面に届いたら
  h.y = GROUND_Y; h.vy = 0; h.onGround = true;
}}</pre></div>
  <p>読み方を順番に見よう。yは下へ行くほど大きい数字だから、<b>上向きの速さはマイナス</b>だよ。</p>
  <ul>
    <li>ジャンプボタンを押した瞬間、vy に -640 という大きな上向きの速さを与える。これだけでは、ずっと上へ行き続けてしまう。</li>
    <li>そこで毎回、<b>重力</b>が vy に下向きの分を足していく（1650 × dt）。上向きの速さがだんだん小さくなり、やがて0になって、一番高いところに着く。</li>
    <li>さらに重力が足され続けると、vy はプラス（下向き）になり、落ちる速さがどんどん速くなる。<b>落ちてくる計算は、まさにこの1行</b>だよ。</li>
    <li>地面の高さ GROUND_Y（462）に届いたら、位置を地面にそろえて vy を0に戻し、着地にする。</li>
  </ul>
  <div class="point"><div class="point-head">★ dt って何？「○秒待つ」との関係</div>
  <p><b>dt</b> は「前回の繰り返しから、どれだけ時間がたったか」（秒）だよ。
  位置の計算は全部 <b>速さ × dt</b> でやっている。だから、パソコンの速さが違っても、動きの速さは同じになるんだ。</p>
  <p>Scratchの「○秒待つ」は、プログラムをその場で止める書き方だね。
  このゲームでは止められない（止めると画面全体が固まる）ので、
  「残り時間を覚えておいて、毎回 dt ずつ減らし、0になったら次へ」という<b>タイマー</b>の形で書いている。
  敵が出る間隔（spawnTimer）も、言葉が出ている時間（messageTimer）も、この形だよ。</p></div>
  <div class="check"><b>チェック：</b> □ ジャンプの速さは vy　□ 落ちてくるのは重力の1行　□ dt はたった時間</div>
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">はじめに</div><h2>滑らかな動き：イージングと速さの計算</h2></div>
  <p>Scratchの「○秒で○○へ行く」は、最初ゆっくり・途中速く・最後ゆっくり、という滑らかな動きを自動でやってくれる。
  こういう「速さの変わり方の工夫」を<b>イージング</b>というよ。
  コードにはそのままの命令が無いので、計算で作る。やり方は大きく2つある。</p>
  <p class="step">やり方1：速さに割合を掛け続ける（だんだん止まる）</p>
  <div class="code after"><pre>for (const d of game.dmgTexts) {{
  d.life -= dt; d.y += d.vy * dt; d.vy *= 0.92;
}}</pre></div>
  <p>ダメージの数字は、上へ跳ねて、だんだんゆっくりになって止まる。
  これは毎回、速さ vy に <b>0.92</b> を掛けているからだよ。速さが少しずつ小さくなるので、滑らかに止まって見える。
  0.92 を 0.98 にすると長く動き続け、0.8 にするとすぐ止まる。数字1つで気持ちよさが変わるんだ。</p>
  <p class="step">やり方2：波の形を使う（上下に揺れる）</p>
  <div class="code after"><pre>e.hop += dt * 7;
e.x += dirToHero * sp * (1 + Math.abs(Math.sin(e.hop))) * dt;</pre></div>
  <p><b>Math.sin</b> は、なめらかな波の形を返す関数だよ。スライムはこの波に合わせて速さが変わるので、跳ねながら近づいて見える。
  主人公が走るときの上下の揺れや、星のまたたきも、同じ波の計算で作られている。</p>
  <p class="step">「○秒で○○へ行く」を自分で書くなら</p>
  <p>考え方はこうだよ。まず<b>残りの距離</b>を計算して、その何割かを毎回進む。
  残りが大きいときは大きく進み、近づくほど小さく進むので、最後はそっと止まる。これもイージングだね。</p>
  <div class="code after"><pre>// 目標 targetX へ、滑らかに近づく（考え方の例）
h.x += (targetX - h.x) * 0.1;</pre></div>
  <p class="small">このゲーム自体は「速さ × dt」の形で動かしているので、上の書き方は使っていない。
  でも、敵やアイテムを滑らかに動かしたくなったら、この考え方が入口になるよ。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>Scratchではブロック1個だった滑らかな動きも、コードでは「速さをどう変えるか」の計算だよ。
  ジャンプの重力も、ダメージ数字の止まり方も、スライムの跳ね方も、全部この仲間だ。
  速さの変え方を工夫できるようになると、動きの気持ちよさを自分で作れるようになる。</p></div>
  <div class="check"><b>チェック：</b> □ イージングは速さの工夫　□ 割合を掛けるとだんだん止まる　□ 波は Math.sin</div>
</div>""")


# ミッション9
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション9</div><h2>数字を変えて、ゲームを変えよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>スターターの数字を3つ書きかえて、敵が増えて速くなり、{R('剣','けん')}が強くなること。</div>
  <p>VS Codeでスターターフォルダを開き、<b>game.js</b> を選ぼう。
  上の方に「ミッション9で変える場所」という{ R('設定','せってい') }の{ R('塊','かたまり') }があるよ。
  そこにある数字を、下のように書きかえてみよう。</p>
  <div class="point"><div class="point-head">★ コードの読み方（はじめての人へ）</div>
  <p>JavaScriptとしては、<b>enemyMax: 3,</b> は変数ではなく、<b>SETTINGS というオブジェクトのプロパティ</b>だよ。
  「enemyMax という名前で、3 という中身が入っている」という意味で、取り出すときは SETTINGS.enemyMax と書く。
  Scratchの変数に近い考え方だけど、名前の付き方が違うんだ。
  最後の <b>,</b>（カンマ）は「次もあるよ」の区切り。
  <b>//</b> の後ろは人間向けのメモで、コンピュータは読まないから、消しても平気。</p></div>
  <p class="step">ステップ1：敵の数を増やす</p>
  {code_pair(missions[9]['patches'][0], '一度に出てくるスライムが3体から5体に増えるよ。')}
  <p class="step">ステップ2：敵を速くする</p>
  {code_pair(missions[9]['patches'][1], 'スライムの近づく速さが上がる。ドキドキ感アップ！')}
  <p class="step">ステップ3：{R('剣','けん')}を強くする</p>
  {code_pair(missions[9]['patches'][2], 'ダメージが30から50に。今まで3回斬らないと倒せなかったスライムが、2回で倒せるようになるよ。')}
  <p>保存して、ブラウザを再読み込みして遊んでみよう。</p>
  <div class="check"><b>チェック：</b> □ スライムがたくさん出てくる　□ 2回斬ると倒せる</div>
  <h3>もっと試してみよう</h3>
  <table>
    <tr><th>数字</th><th>変えるとどうなる？</th><th>おすすめの範囲</th></tr>
    <tr><td>enemyMax</td><td>敵の数。多いほど大変！</td><td>1〜8</td></tr>
    <tr><td>enemySpeed</td><td>敵の速さ</td><td>30〜130</td></tr>
    <tr><td>swordDamage</td><td>{R('剣','けん')}のダメージ。90にすると一撃！</td><td>10〜90</td></tr>
    <tr><td>heroSpeed</td><td>主人公の速さ</td><td>180〜380</td></tr>
    <tr><td>jumpPower</td><td>ジャンプの高さ</td><td>480〜820</td></tr>
    <tr><td>heroHp</td><td>主人公の体力。多いほど何回当たっても大丈夫</td><td>50〜300</td></tr>
  </table>
  <p class="small">数字を変えるだけなら、まず壊れることはないよ。好きなバランスを探してみよう。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>ここで変えた数字は、SETTINGS というオブジェクトのプロパティ。
  考え方はScratchの「変数」に近くて、ゲームはその中身を見て動いているんだ。
  箱の中身を変えれば、敵の数も速さも{R('剣','けん')}の強さも変わる。
  これがプログラミングの一番大事な仕組みだよ。</p></div>
</div>""")

# ミッション10
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション10</div><h2>自分のキャラクターの名前にしよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>主人公の名前を、自分の好きな名前にすること。絵の差し替えはミッション2で終わっているよ。</div>
  <p>ミッション2で、主人公は <b>sprites</b> フォルダの絵の見た目になったね。
  ここでは名前を変えて、自分のキャラクターにしよう。</p>
  <div class="point"><div class="point-head">★ const って何？</div>
  <p><b>const USE_SPRITE = false;</b> は、4つの部品でできているよ。
  JavaScriptとしては、<b>const</b> は「後から入れ替えられない、名前のついた箱を用意する」という意味。
  入れ替えられる箱がほしいときは <b>let</b> という別の言葉を使う。
  <b>USE_SPRITE</b> が箱の名前、<b>=</b> は算数の「等しい」じゃなくて「入れる」という意味。
  <b>false</b> は「うそ」という値で、それ自体はオフという意味ではない。
  最後の <b>;</b>（セミコロン）は、文の終わりの句点（。）みたいなもの。</p>
  <p>このゲームでは、USE_SPRITE が true（本当）のときだけ画像で描く、という約束にしてある。
  だから false から true に書きかえると、絵が切り替わるんだ。オン・オフは、このゲームでの使い方だよ。</p></div>
  
  <p class="step">名前を変える</p>
  {code_pair(missions[10]['patches'][0], '「カイト」は例だよ。自分の名前や、考えたキャラクターの名前に変えてOK。" "（ダブルクォート）で囲むと、数字じゃなくて「文字」として扱われるよ。')}
  <p>保存して再読み込みしてみよう。主人公の頭の上の名前が変わっているはずだよ。</p>
  <img class="shot" src="shots/stage4-hero.png">
  <p class="caption">赤いはちまきの主人公。頭の上の名前が変わるよ</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>JavaScriptとしては、<b>true</b> は「本当」、<b>false</b> は「うそ」という値の種類だよ。
  if文の条件が本当かうそか、という判定の答えにもなる。
  このゲームでは、それを「画像を使うかどうか」の判定に使っている。電気のスイッチのオン・オフに似た使い方だけど、
  true / false 自体の意味は「本当／うそ」だということを覚えておこう。
  そして、歩く・走る・ジャンプで絵が切り替わるのは、Scratchのコスチューム切り替えとまったく同じ仕組みだよ。</p></div>
  <div class="check"><b>チェック：</b> □ 名前が変わった　□ 走ると足が動く</div>
</div>""")

# スプライト一覧＋発展
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション10</div><h2>用意してある絵の一覧</h2></div>
  <p>spritesフォルダには、この絵が全部入っているよ。
  主人公は「待つ・走る1・走る2・ジャンプ・攻撃・払い切り・跳んで斬る・やられる・魔法」の9枚で1セット。
  敵はスライム、はやいスライムと、ボス3種類（王冠・炎の角・魔王）の5枚。魔法の絵（雷・火・氷）が3枚で、全部で17枚だよ。</p>
  <img class="shot narrow" src="shots/sprite-lineup.png">
  <div class="advanced">
    <h3>★ 発展ミッション（やらなくてOK）：自分の絵を描く</h3>
    <p>慣れてきたら、自分のキャラクターの絵に差し替えることもできるよ。</p>
    <ul>
      <li>絵の大きさは <b>256×256</b>、背景は{R('透明','とうめい')}なPNGにしよう。</li>
      <li>ファイル名を同じにして、spritesフォルダの絵と入れ替えるだけ。コードは変えなくてOK。</li>
      <li>例えば hero-idle.png を自分の絵にすれば、待っているときの姿が変わるよ。hero-magic.png は魔法を使うときの姿だよ。</li>
      <li>元の絵は、名前を変えて残しておくと戻せるよ。</li>
    </ul>
    <p class="small">Scratchで描いたコスチュームをPNGで書き出して使うのもいいね。</p>
  </div>
</div>""")

# ミッション11
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション11</div><h2>はやいスライムと、{R('魔法','まほう')}（雷・火・氷・回復）と、ボス</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>オレンジ色のはやいスライムが出て、4種類の{R('魔法','まほう')}（雷・火・氷・回復）が使えて、決まった数を倒すとステージごとのボスが出ること。これで完成版と同じになるよ。</div>
  <p class="step">ステップ1：はやいスライムを出す</p>
  <p>VS Codeでスターターの game.js を開いて、Ctrl＋F（MacはCommand＋F）で <b>★ミッション11</b> と検索して、その場所を探そう。
  その下の1行を書きかえる。</p>
  {code_pair(missions[11]['patches'][0],
    'この1行で「次に出る敵の種類」を決めているよ。意味は下のポイントで説明するね。')}
  <div class="point"><div class="point-head">★ この1行の意味</div>
  <p><b>const kind = ...</b> は「kind（種類）という箱に、右側で決めた中身を入れる」という意味。
  中身は <b>"fast"</b> か <b>"slime"</b> のどちらかで、" " で囲んであるから文字のデータだよ。
  ゲームの中では <b>type: "slime"</b> のように「名前: 中身」の形で種類を表す場所もある。
  コロン（:）は「名前と中身をつなぐ」記号だね。</p>
  <p>JavaScriptとしては、<b>関数</b>は「名前のついた命令のまとまり」だよ。
  名前に <b>()</b> を付けて呼ぶと実行される。() の中に入れる材料を<b>引数（ひきすう）</b>、
  仕事の結果として返ってくるものを<b>戻り値（もどりち）</b>という。
  例えば <b>showMessage("まだ まほうを おぼえていない！", 1.4)</b> は、
  「出す言葉」と「出す秒数」の2つの引数を渡して、言葉を出させる関数だ。
  こちらは戻り値を使っていない。</p>
  <p><b>Math.random()</b> の <b>Math</b> は数学の道具が集まったオブジェクト、<b>random</b> はその中の関数の名前。
  引数は無く、戻り値として0以上1未満の数がランダム（でたらめ）に返ってくる。
  このゲームでは、その戻り値を使って「はやいスライムが出るかどうか」を決めているんだ。</p>
  <p><b>Math.random() &lt; 0.35 ? "fast" : "slime"</b> は、選び方の書き方。
  <b>&lt;</b> は「より小さい」。答えが0.35より小さければ（約35%の確率）<b>?</b> の後ろの "fast" を、
  そうでなければ <b>:</b> の後ろの "slime" を選ぶ。
  Scratchの「もし〜なら、でなければ」とまったく同じ考え方だよ。
  先頭の <b>forceKind ||</b> の <b>||</b> は「または」という意味で、左が空っぽ（undefined）や false なら右側を使う。つまり、決まった種類が指定されていたらそれを優先し、指定が無ければ右側の選び方で決める、という意味だよ。</p></div>
  <p class="step">ステップ2：{R('魔法','まほう')}を覚える</p>
  <p>もう1つの <b>★ミッション11</b> の場所にある1行を、下の1行に書きかえよう。</p>
  {code_pair(missions[11]['patches'][1])}
  <ul>
    <li><b>castSelectedMagic();</b> … 選んでいる{R('魔法','まほう')}を使う命令だよ。<b>()</b> は「実行して！」の合図で、<b>;</b> は文の終わり。</li>
    <li>⚡ かみなり（ゲージ100）：画面の敵全員に220ダメージ</li>
    <li>🔥 ほのお（ゲージ50）：目の前の敵に320ダメージ</li>
    <li>❄ こおり（ゲージ40）：敵全員を凍らせて3秒止める</li>
    <li>💚 かいふく（ゲージ40）：自分の体力を60回復する。回復する量は MAGICS の heal で変えられるよ</li>
    <li>画面右側の ⚡🔥❄💚 の絵をタップするか、Z・X・C・Vキー（雷・火・氷・回復の順。1・2・3・4キーでも同じ）を押すと、その魔法がそのまま出るよ。魔法を使うと、主人公が剣を空へ掲げて少しためてから魔法が出て、余韻も長く残るよ。長さは MAGICS の castTime で変えられるよ。</li>
  </ul>
  <p class="step">ステップ3：ボスを出す</p>
  {code_pair(missions[11]['patches'][2], '決まった数を倒すと、そのステージのボスが画面の右側から現れるようになるよ。ボスの技には名前が付いていて、出すときに画面に表示されるよ。王冠スライムはロイヤルチャージ・クラウンショット・ロイヤルプレス、炎の角スライムはフレイムチャージ・フレイムブラスト・バーニングプレス、魔王スライムはダークネスチャージ・デーモンブラスト・メテオプレスだ。ステージ1は王冠スライム、2は炎の角スライム、3は魔王スライムだ。')}
  <img class="shot" src="shots/book-enemies.png">
  <p class="caption">スライム、はやいスライム、王冠スライムが勢ぞろい</p>
  <img class="shot" src="shots/book-magic.png">
  <p class="caption">雷の魔法！ 敵全員にダメージが入る</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>このミッションの主役は2つ。<b>ランダム</b>は、サイコロみたいに毎回ちがう数字が出る仕組み。
  だから、はやいスライムが出るかどうかは毎回変わる。
  <b>繰り返し</b>は、同じ命令を敵全員に順番にやる仕組みで、コードでは <b>for</b> と書くよ。</p>
  <div class="code after"><pre>for (const e of game.enemies) {{
  damageEnemy(e, m.damage, true);
}}</pre></div>
  <p>「敵の配列の中身を1つずつ e として取り出して、ダメージを与える」という意味だ。
  雷と氷の{R('魔法','まほう')}が敵全員に当たるのは、この for 文のおかげだよ。</p></div>
  <div class="check"><b>チェック：</b> □ オレンジのスライムが出た　□ 4種類の{R('魔法','まほう')}が使えた　□ ボスが出た</div>
</div>""")

# ミッション12
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション12</div><h2>二人{R('対戦','たいせん')}モードにしよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>友達や家族と、同じ画面で{R('対戦','たいせん')}できること。モードは「やり方の種類」という意味だよ。</div>
  <p class="step">ステップ1：モードを切り替える</p>
  {code_pair(missions[12]['patches'][0], '"solo"（一人用）を "versus"（対戦）に変えるだけ。" " で囲まれた中身は「文字」で、ゲームはこの文字を見てモードを決めているよ。')}
  <p class="step">ステップ2：2Pの名前と色を変える</p>
  {code_pair(missions[12]['patches'][1], '2Pの名前。「ダーク」は例だよ。')}
  {code_pair(missions[12]['patches'][2], '2Pの服の色（コードで描く絵のときの色）。')}
  <table>
    <tr><th></th><th>歩く</th><th>ジャンプ</th><th>斬る</th></tr>
    <tr><td><b>1P</b></td><td><span class="key">←</span><span class="key">→</span></td><td><span class="key">↑</span></td><td><span class="key">スペース</span></td></tr>
    <tr><td><b>2P</b></td><td><span class="key">A</span><span class="key">D</span></td><td><span class="key">W</span></td><td><span class="key">F</span></td></tr>
  </table>
  <p>画面のボタンでも操作できるよ（2Pのボタンは画面の上に現れる）。
  2Pは主人公の色違いで出てくるよ。相手のHPを0にした方が勝ち！</p>
  <img class="shot" src="shots/book-versus.png">
  <p class="caption">カイト VS ダーク！</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>{R('対戦','たいせん')}モードの秘密は、「主人公の仕組みを2人分に増やす」こと。
  歩く・ジャンプ・斬るという同じ仕組みを、1Pと2Pの両方に使っているんだ。
  ゲーム作りでは、作った仕組みを使い回すのが大事な考え方だよ。</p></div>
  <div class="check"><b>チェック：</b> □ 2Pが動いた　□ 剣が当たってHPが減った　□ 勝ち負けが決まった</div>
  <p class="small">一人用に戻したいときは、"versus" を "solo" に戻すだけだよ。</p>
</div>""")

# ミッション13（チューニング）
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">ミッション13</div><h2>自分好みの難しさにチューニングしよう</h2></div>
  <p class="small"><b>開くファイル：</b>VS Codeでスターターフォルダを開き、左の一覧から <b>game.js</b> を選ぶ。探したい言葉は Ctrl＋F（MacはCommand＋F）で検索できるよ。</p>
  <div class="goal"><b>ゴール：</b>ステージごとの数字を変えて、敵やボスの強さを自分好みに調整すること。ミッション9の続きだよ。</div>
  <p>ゲームの難しさは、敵の強さだけで決まるんじゃない。
  主人公の速さ・攻撃力・ジャンプ・体力と、敵の強さの<b>バランス</b>で決まるんだ。
  この両方の数字を調整して、ちょうどいい難しさにするのが、ゲームを作るプログラマーの大事な仕事だよ。</p>
  <p>VS Codeでスターターの game.js を開くと、上の方に数字の設定が2か所あるよ。
  1つはミッション9で触った <b>SETTINGS</b>（主人公と敵の基本の数字）、
  もう1つは <b>「ステージの設定（チューニングはここ！）」</b>（ステージごとの数字）だ。
  魔法の強さは <b>「魔法の設定」</b> の <b>MAGICS</b> で変えられるよ（cost＝使うゲージ、damage＝威力）。
  どの数字を変えるとどうなるかは、下の表を見てね。</p>
  <p class="step">味方（主人公）の数字 ― SETTINGS</p>
  <table>
    <tr><th>数字の名前</th><th>大きくすると</th><th>小さくすると</th></tr>
    <tr><td><b>swordDamage</b>（攻撃力）</td><td>少ない回数で敵を倒せる</td><td>何回も斬る必要がある</td></tr>
    <tr><td><b>heroSpeed</b>（速さ）</td><td>速く走って逃げられる</td><td>敵に追いつかれやすくなる</td></tr>
    <tr><td><b>jumpPower</b>（ジャンプ）</td><td>高く跳んで敵を飛び越えやすい</td><td>低くしか跳べない</td></tr>
    <tr><td><b>heroHp</b>（体力）</td><td>何回当たっても大丈夫</td><td>すぐやられてしまう</td></tr>
    <tr><td><b>enemyMax</b>（敵の数）</td><td>画面が敵だらけになる</td><td>敵が少なくて楽になる</td></tr>
    <tr><td><b>enemySpeed</b>（敵の速さ）</td><td>敵が速く迫ってくる</td><td>敵がゆっくりになる</td></tr>
    <tr><td><b>knockback</b>（吹き飛ばす強さ）</td><td>敵が遠くまで吹き飛ぶ</td><td>敵があまり飛ばない</td></tr>
    <tr><td><b>invulnTime</b>（無敵時間・秒）</td><td>攻撃を受けたあと長く点滅し、その間は当たらず敵をすり抜けられる</td><td>すぐまた当たるようになる</td></tr>
    <tr><td><b>pushApart</b>（押し合いの強さ）</td><td>敵と重なったとき早く離れる</td><td>重なったまま離れにくくなる</td></tr>
    <tr><td><b>bossWait</b>（ボスの技の待ち時間・秒）</td><td>ボスの技がゆっくりになる</td><td>ボスが次々技を出してくる</td></tr>
    <tr><td><b>combo2Damage / combo3Damage</b>（連続攻撃の倍率）</td><td>2回目・3回目のダメージが強くなる</td><td>連続攻撃の強さの差が小さくなる</td></tr>
    <tr><td><b>combo3Knockback / comboWindow</b></td><td>3回目で遠くへ吹き飛ばし、ゆっくり押してもつながる</td><td>吹き飛ばしが弱く、速く押さないとつながらない</td></tr>
  </table>
  <p class="step">敵とステージの数字 ― ステージの設定</p>
  <table>
    <tr><th>数字の名前</th><th>大きくすると</th><th>小さくすると</th></tr>
    <tr><td><b>need</b></td><td>ボスが出るまでが長くなる</td><td>すぐボスが出る</td></tr>
    <tr><td><b>hpMul</b></td><td>敵が固くなり、何回も斬る必要がある</td><td>敵がすぐ倒れる</td></tr>
    <tr><td><b>speedMul</b></td><td>敵が速く迫ってくる</td><td>敵がゆっくりになる</td></tr>
    <tr><td><b>spawnInterval</b></td><td>敵が出る間隔が長くなる</td><td>敵が次々出てくる</td></tr>
    <tr><td><b>fastRate</b></td><td>はやいスライムが増える（最大1）</td><td>はやいスライムが減る（最小0）</td></tr>
    <tr><td><b>bossHp</b></td><td>ボス戦が長くなる</td><td>ボスがすぐ倒れる</td></tr>
    <tr><td><b>bossSpeed</b></td><td>ボスが速く動く</td><td>ボスがゆっくりになる</td></tr>
  </table>
  <p class="step">魔法の数字 ― MAGICS（魔法の設定）</p>
  <table>
    <tr><th>数字の名前</th><th>大きくすると</th><th>小さくすると</th></tr>
    <tr><td><b>cost</b>（使うゲージ）</td><td>魔法が使いにくくなる</td><td>何回も魔法が使える</td></tr>
    <tr><td><b>damage</b>（威力）</td><td>敵を少ない回数で倒せる。大魔法になる</td><td>威力が弱くなる</td></tr>
    <tr><td><b>heal</b>（回復する量）</td><td>💚かいふくで体力がたくさん戻る</td><td>少ししか回復しない</td></tr>
    <tr><td><b>freeze</b>（凍る秒数）</td><td>❄こおりで敵が長く止まる</td><td>すぐ動き出す</td></tr>
    <tr><td><b>range / size</b>（届く距離／見た目の大きさ）</td><td>🔥ほのおが遠くまで届き、見た目も派手になる</td><td>近くにしか届かなくなる</td></tr>
    <tr><td><b>castTime</b>（詠唱と余韻の長さ・秒）</td><td>ためてから出て、魔法の姿と余韻が長く残る</td><td>すぐ出て、すぐ終わる</td></tr>
  </table>
  <div class="point"><div class="point-head">★ 仕組みも設定で変えられる</div>
  <p>回復魔法、魔法の絵をタップ／キーで発動、ボスの名前付きの3つの技（ロイヤルチャージなど）と右側からの登場、
  二段ジャンプ、3回連続攻撃、魔法の詠唱と余韻、ノックバック、無敵時間、敵と重なったときの押し合い。これらは全部、
  上の表の数字（heal・castTime・combo3Damage・bossWait・knockback・invulnTime・pushApart など）で強さや長さを変えられる設定になっているよ。
  コードの中のコメントにも「変えるとどうなるか」が書いてあるから、数字を変える前に読んでみよう。</p></div>
  <p class="step">例1：ステージ2の敵をもっと固くする</p>
  {code_pair(missions[13]['patches'][0], 'ステージ2の hpMul を大きくすると、スライムを倒すのに斬る回数が増えるよ。')}
  <p class="step">例2：ステージ3はボスまでを短くする</p>
  {code_pair(missions[13]['patches'][1], 'ステージ3の need を小さくすると、魔王スライムに早く会えるよ。')}
  <p class="step">例3：魔王スライムを少し弱くする</p>
  {code_pair(missions[13]['patches'][2], 'ステージ3の bossHp を小さくすると、魔王スライムを倒しやすくなるよ。')}
  <p class="step">例4：主人公の体力を増やす</p>
  {code_pair(missions[13]['patches'][3], 'SETTINGS の heroHp を大きくすると、何回当たっても大丈夫になるよ。敵を弱くする代わりに、主人公を強くしてもバランスは取れるんだ。')}
  <div class="point"><div class="point-head">★ {{ }} のまとまり＝オブジェクト</div>
  <p>魔法の設定に出てくる <b>{{ id: "thunder", name: "かみなり", cost: 100, damage: 220 }}</b> のような
  {{ }} のまとまりを、JavaScriptでは<b>オブジェクト</b>と呼ぶよ。
  {{ }} の中に「名前: 中身」のペアを並べると、1つのもの（ここでは魔法1つ分）の情報カードになるんだ。
  ペア1つ1つは<b>プロパティ</b>という名前だよ。</p>
  <p>このカードのプロパティは、<b>id</b>＝コンピューター用の名前、<b>name</b>＝画面に出る名前、
  <b>icon</b>＝ボタンの絵文字、<b>cost</b>＝使うのに必要なゲージ、<b>damage</b>＝威力、<b>size</b>＝見た目の大きさ、<b>castTime</b>＝詠唱と余韻の長さ。
  ステージの設定（STAGES）も同じ考え方で、ステージ1つ分の情報カードが [ ] の中に並んでいるよ。</p>
  <p>JavaScriptとしては、[ ] のまとまりを<b>配列</b>という。ものを順番に並べたリストで、
  取り出すときは番号を使う。番号は<b>0から数える</b>のが約束で、MAGICS[0] が雷、MAGICS[1] が火、MAGICS[2] が氷、MAGICS[3] が回復だ。
  また、MAGICS は const の箱だけど、箱そのものを入れ替えるのではなく、中のカードのプロパティ（damageなど）を
  書きかえることはできる。const が守るのは「箱の入れ替え」で、中身の書き直しまで止めるものではないんだ。</p></div>
  <p class="step">例5：雷の魔法を大魔法（必殺技）にする</p>
  {code_pair(missions[13]['patches'][4], 'MAGICS は魔法のリストで、[ ] の中に { } で囲まれた魔法の説明カードが並んでいるよ。カードの中は「名前: 中身」の集まり（cost はゲージ、damage は威力）。「魔法の設定」の MAGICS で、かみなりの damage を大きくすると超強力な大魔法になるよ。size を大きくすると雷の本数と光も増えて、見た目も派手になる。火は range と size、氷は freeze と size、回復は heal（回復する量）が効くよ。')}
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>チューニングのコツは、<b>1回に1つの数字だけ</b>変えて、遊んで確かめること。
  「敵が強すぎる」と感じたら、敵を弱くする方法と、主人公を強くする方法の2つがある。
  どっちが面白くなるか試すのが、プログラマーの仕事だよ。
  一度に全部変えると、どれが効いたのか分からなくなるよ。
  極端な数字にしてもゲームは壊れないように作ってあるから、思い切って試してOK。
  難しすぎたら数字を戻せばいいんだ。</p></div>
  <div class="check"><b>チェック：</b> □ 数字を1つ変えて遊んだ　□ 自分好みの難しさになった</div>
</div>""")

# 発展：自分のスプライトを作ろう
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">発展</div><h2>自分のスプライトを作ろう（任意）</h2></div>
  <div class="goal"><b>ゴール：</b>主人公・敵・魔法の絵を、自分の描いた絵に差し替えること。</div>
  <p>用意された絵でそのまま遊べるけど、自分の絵に変えると、ぐっと「自分のゲーム」になるよ。
  主人公も、敵も、魔法も、全部自分の絵にできるんだ。</p>
  <p>index.html だけを単体で開くと、sprites フォルダの絵が読み込めないので、コードで描いた予備の絵が出るよ。いつもの絵で遊ぶには、フォルダごと開こう。</p>
  <p class="step">小さな一歩：まず1枚だけ真似て描き替える</p>
  <p>いきなり全部描かなくてOK。spritesフォルダの hero-idle.png を開いて見ながら、
  同じ大きさで真似して1枚描いてみよう。色だけ変えるのも立派な一歩だよ。</p>
  <p class="step">描く道具</p>
  <ul>
    <li><b>Scratchのコスチュームエディタ</b>：いつもの道具で描いて、コスチュームを右クリック→「書き出し」（ファイルとして取り出すこと）でPNG（絵のファイルの種類）として保存できるよ。ファイル名の最後が .png になるのが目印だよ。</li>
    <li>パソコンのお絵描きソフト（絵を描く道具）でもOK。大事なのは、保存するときにPNGを選ぶこと。</li>
  </ul>
  <p class="step">大きさと透明</p>
  <ul>
    <li>大きさは用意された絵と同じ <b>256×256</b> に合わせよう（ボスだけ384×384）。</li>
    <li>背景は{R('透明','とうめい')}にしよう。透明でないと、白い四角い背景ごと表示されてしまうよ。
    Scratchで描くときは、背景を塗らないでおけば透明になる。</li>
  </ul>
  <p class="step">主人公に必要なポーズとファイル名</p>
  <table>
    <tr><th>ポーズ</th><th>ファイル名</th></tr>
    <tr><td>待機</td><td>sprites/hero-idle.png</td></tr>
    <tr><td>走る1・走る2</td><td>sprites/hero-run1.png / hero-run2.png</td></tr>
    <tr><td>ジャンプ</td><td>sprites/hero-jump.png</td></tr>
    <tr><td>攻撃（1・2・3回目）</td><td>sprites/hero-attack.png、hero-attack2.png、hero-attack3.png</td></tr>
    <tr><td>魔法</td><td>sprites/hero-magic.png</td></tr>
    <tr><td>やられる</td><td>sprites/hero-hurt.png</td></tr>
  </table>
  <p>敵は slime.png、fast-slime.png、boss.png、boss2.png、boss3.png。
  魔法の絵は次のページで説明するよ。全部そろわなくても、1枚ずつ差し替えていける。</p>
  <div class="point"><div class="point-head">★ なぜ名前を合わせると使われるの？</div>
  <p>プログラムの中に「sprites/hero-idle.png という名前のファイルを読みに行け」という命令が書いてあるからだよ。
  コンピューターは名前を手がかりに探すので、同じ名前で置けば、自分の絵を主人公の絵として読み込むんだ。</p></div>
  <p class="step">置いたら確認しよう</p>
  <ol>
    <li>元の絵は名前を変えて残しておく（戻せるように）。</li>
    <li>自分の絵を決まった名前で spritesフォルダに入れる。</li>
    <li>ブラウザでゲームを再読み込みして、絵が変わったか見る。</li>
    <li>出てこないときは、ファイル名が1文字も違っていないか、置き場所が spritesフォルダか確かめよう。</li>
  </ol>
  <div class="check"><b>チェック：</b> □ 自分の絵がゲームに出た</div>
</div>""")

# 発展：自分の絵を必殺技に入れよう
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">発展</div><h2>自分の絵を必殺技に入れよう（任意）</h2></div>
  <div class="goal"><b>ゴール：</b>魔法を使ったときに、自分で描いた絵が出るようにすること。</div>
  <p>魔法の絵は、最初から用意してある見本（雷・火・氷）が入っているから、そのまま遊べるよ。
  慣れてきたら、その見本を自分の絵に差し替えてみよう。</p>
  <table>
    <tr><th>魔法</th><th>絵のファイル名</th></tr>
    <tr><td>⚡ かみなり</td><td>sprites/magic-thunder.png</td></tr>
    <tr><td>🔥 ほのお</td><td>sprites/magic-fire.png</td></tr>
    <tr><td>❄ こおり</td><td>sprites/magic-ice.png</td></tr>
  </table>
  <ul>
    <li>絵の大きさは <b>256×256</b> くらいが目安。背景は{R('透明','とうめい')}なPNGにしよう。
    透明というのは、絵のない部分が透けて見えること。白い四角が出てこないよ。</li>
    <li>自分の絵に、上のファイル名を付けて、spritesフォルダの中の見本と入れ替えるだけ。コードは変えなくてOK。</li>
    <li>元の見本は、名前を変えて残しておくと戻せるよ。</li>
  </ul>
  <div class="point"><div class="point-head">★ なぜ名前を合わせると使われるの？</div>
  <p>プログラムの中に「sprites/magic-thunder.png という名前のファイルを読みに行け」という命令が書いてあるからだよ。
  コンピューターは名前を手がかりにファイルを探す。だから、同じ名前で置けば、プログラムはそれを魔法の絵だと思って読み込むんだ。
  逆に名前が1文字でも違うと、見つけられなくて絵は出ない。
  絵が無いときは、今までの光のエフェクトだけが出るから、壊れることはないよ。</p></div>
  <div class="check"><b>チェック：</b> □ 魔法を使ったら自分の絵が出た</div>
</div>""")

# 困ったとき＋最後
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">おたすけ</div><h2>困ったときは</h2></div>
  <table>
    <tr><th>こんなとき</th><th>確かめること</th></tr>
    <tr><td>画面が真っ白になった</td><td>書きかえで記号を消してしまったかも。下の3つを見直そう</td></tr>
    <tr><td>変わっていない</td><td>保存した？ ブラウザを再読み込みした？</td></tr>
    <tr><td>絵が出ない</td><td>spritesフォルダが index.html と同じフォルダにある？</td></tr>
    <tr><td>どうしても直らない</td><td>予備のコピーから、そのミッションだけやり直そう</td></tr>
  </table>
  <p class="step">コードの3つの約束</p>
  <ul>
    <li>行の最後の <b>;</b>（セミコロン）と <b>,</b>（カンマ）を消さない。</li>
    <li><b>" "</b>（ダブルクォート）は、文字を囲む記号。片方だけ消さない。</li>
    <li>大文字と小文字は別物。<b>true</b> と <b>True</b> は違うよ。</li>
  </ul>
  <img class="shot narrow" src="shots/book-boss.png">
  <p class="caption">ボスとの決戦。魔法ゲージをためてから挑もう</p>
  <h2>ミッション完了スタンプ</h2>
  <p><span class="stamp"></span>ミッション0　完成版をクリアした</p>
  <p><span class="stamp"></span>ミッション1　キャラクターが登場した</p>
  <p><span class="stamp"></span>ミッション2　見た目を変えて左右に動けた</p>
  <p><span class="stamp"></span>ミッション3　ジャンプできた</p>
  <p><span class="stamp"></span>ミッション4　剣を振れた</p>
  <p><span class="stamp"></span>ミッション5　敵が登場した</p>
  <p><span class="stamp"></span>ミッション6　敵と攻撃し合えた</p>
  <p><span class="stamp"></span>ミッション7　敵の体力が減った</p>
  <p><span class="stamp"></span>ミッション8　敵を倒して次々出てきた</p>
  <p><span class="stamp"></span>ミッション9　数字を変えた</p>
  <p><span class="stamp"></span>ミッション10　自分のキャラクターにした</p>
  <p><span class="stamp"></span>ミッション11　はやいスライム・魔法・ボス</p>
  <p><span class="stamp"></span>ミッション12　二人対戦した</p>
  <p><span class="stamp"></span>ミッション13　自分好みにチューニングした</p>
  <div class="goal"><b>全部終わったら</b><br>
  きみのゲームは完成版と同じになったはず。ここからは自由研究だよ。
  ミッション9と13の数字をもっと変えて、自分だけのバランスを探したり、
  発展ミッションで自分の絵を描いたりしてみよう。
  基礎の本があれば開いてみよう。無くても、この本の巻末のルール一覧で調べられるよ。</div>
</div>""")

# 最後：次にやりたくなったら
def next_row(title, idea, entrance):
    return f'''<div class="next-row"><div class="next-title">{title}</div>
  <p>{idea}</p><p><span class="entrance">入口：</span>{entrance}</p></div>'''

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">さいごに</div><h2>次にやりたくなったら</h2></div>
  <p>ミッションが全部終わったら、ここからは自分の発想で作り込む番だよ。
  VS Codeでスターターの game.js を開くと、冒頭に<b>「コードの地図」</b>が書いてある。どの部分が何を担当しているか、
  変えたいときはどこを見ればいいかが、そこにまとまっている。
  コードの中には <b>「つぎにやりたくなったら：○○」</b> という目印も置いてあるから、
  VS Codeでスターターの game.js を開いて、Ctrl＋F（MacはCommand＋F）でその言葉を検索すると、下の一覧の入口がそのまま見つかるよ。見た目の目印は style.css、部品の目印は index.html にあるよ。
  コメントには「JavaScriptとしては」と「このゲームでは」を分けて書いてあるから、読めば意味が分かるはずだ。</p>
  {next_row("敵の種類を増やす", "飛ぶ敵、弾を撃つ敵、盾で守る敵、逃げる敵。動きの違いは判定（if文）で作れるよ。", "ENEMY_TYPES にカードを1枚足し、update の中のボスの動きの判定を見よう。目印は「つぎにやりたくなったら：敵の種類を増やす」。")}
  {next_row("武器と動き", "弓矢、ブーメラン、三段ジャンプ、ダッシュ。当たり判定の考え方は剣と同じだよ。", "updateHero（動き）と swordHitbox（届く範囲）。新しいキーやボタンは keys・keyMap・bindButton。")}
  {next_row("アイテムと成長", "回復アイテムを落とす敵、レベルアップ、剣が強くなる。数字を覚える場所を増やすのが第一歩。", "SETTINGS に数字を足し、killEnemy（敵が倒れたとき）で落とす仕組みを考えよう。")}
  {next_row("スコアと記録", "タイムアタック、コンボのご褒美、最高記録。覚える・表示する・比べる、の3つで作れるよ。", "game に点数を覚えるプロパティを足し、drawHUD で表示、endGame で結果を見せよう。")}
  {next_row("物語を付ける", "セリフ、タイトル画面、エンディング。言葉を出す仕組みはもうあるよ。", "overlay（タイトル画面）と startGame・endGame。言葉は showMessage で出せる。")}
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">さいごに</div><h2>次にやりたくなったら（つづき）</h2></div>
  {next_row("地形を作る", "足場、落とし穴、ジャンプ台。背景の絵と、実際に乗れる場所は別物だよ。", "GROUND_Y と updateHero の着地判定。背景の絵は drawBackground と STAGES の bg。")}
  {next_row("音を自分のものにする", "効果音の種類を増やす、曲のメロディを変える。音は全部コードで作られているよ。", "playSound の case を増やす、SONGS の melody の数字を変える。")}
  {next_row("大魔法にする", "雷・火・氷・回復を、超強力な必殺技に育てる。見た目も一緒に派手になるよ。", "MAGICS の damage と size。効果の出方は castSelectedMagic。")}
  {next_row("自分のスプライトにする", "主人公も敵も魔法も、自分の描いた絵に差し替える。発展ミッションの続きだよ。", "USE_SPRITE と sprites フォルダ。読み込みは loadSprite、ポーズの判定は heroPose。")}
  {next_row("ステージを増やす", "作り込みの大きなテーマ。4つ目のステージを作る。ステージは設定カード1枚で決まるので、カードを足すのが入口だよ。", "入口は STAGES 配列にカードを1枚足すこと。背景・敵の強さ・ボスはカードの中身で決まる。画面の切り替えは advanceStage が担当し、背景の描き分けは drawBackground。今は3つ前提の判定があるので、stageCfg と advanceStage も一緒に見よう。Scratchの背景切り替えと同じ考え方で、背景と設定をセットで替えるよ。")}
  {next_row("ボスを変える", "ボスの強さ、速さ、動き方を変える。新しいボスの動きも判定で作れるよ。", "STAGES の bossHp・bossSpeed と、update の中のボスの動きの判定。")}
  <div class="goal"><b>作り込みのコツ</b><br>
  1回に変えるのは1か所だけ。変えたら保存して、遊んで確かめる。
  思ったとおりに動かなかったら、コメントを読んで「どの判定でそうなったのか」を考えてみよう。
  それができれば、もう立派なプログラマーだよ。</div>
</div>""")


# 作り込みテーマ：ステージを増やす
pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">作り込みテーマ</div><h2>ステージを増やす</h2></div>
  <p>作り込みの大きなテーマの1つが、<b>ステージを増やす</b>ことだよ。
  今は草原・夕焼けの丘・夜の魔王城の3ステージ。4つ目、5つ目を作る入口を示すね。</p>
  <p class="step">入口：STAGES にカードを1枚足す</p>
  <p>ステージ1つ分は、STAGES という配列の中の設定カード1枚で決まっているよ。
  名前・ボスまでの数（need）・敵の体力倍率（hpMul）・速さ倍率（speedMul）・
  出現間隔（spawnInterval）・はやいスライムの割合（fastRate）・ボスの体力（bossHp）がカードの中身だ。
  既存のカードを写して数字を変えるのが、最初の一歩だよ。</p>
  <p class="step">画面の切り替えの考え方</p>
  <p>ボスを倒すと advanceStage という関数がクリア画面を出し、「つぎのステージへ」ボタンを押すと次のステージへ切り替える。
  背景の描き分けは drawBackground が、ステージの番号を見て担当している。
  つまり「ステージを増やす」は、カードを足すことと、背景の描き方を足すことの2つだよ。
  今は3ステージ前提の判定があるので、stageCfg と advanceStage も一緒に読もう。</p>
  <div class="point"><div class="point-head">★ ポイント</div>
  <p>Scratchの背景切り替えと同じ考え方だよ。Scratchでは背景を替えて、敵や難しさも一緒に替える。
  コードでは、背景と設定をセットにしたカード（STAGES の1枚）を切り替えるんだ。</p></div>
  <div class="check"><b>チェック：</b> □ STAGES のカードを読んだ　□ advanceStage の場所が分かった</div>
</div>""")

# 巻末：JavaScriptルール一覧
def rule(title, js, game, scratch):
    return f'''<div class="rule-row"><div class="rule-title">{title}</div>
  <p><span class="lbl">JavaScriptでは：</span>{js}</p>
  <p><span class="lbl">このゲームでは：</span>{game}</p>
  <p><span class="lbl">Scratchだと：</span>{scratch}</p></div>'''

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">巻末</div><h2>JavaScriptルール一覧（1）値と箱</h2></div>
  <p>このゲームのコードで実際に使われているJavaScriptのルールを、全部並べた一覧だよ。
  記号早見表の拡張版として、最後に参照できるようにしてある。
  各項目は「JavaScriptとしての意味」「このゲームでの実例」「Scratchでの対応」の3点で書くよ。</p>
  {rule("数字（数値）", "そのまま書くと数字のデータ。小数も書ける。", "jumpPower の 640、重力の 1650、確率の 0.35 など。", "数字ブロックと同じ。")}
  {rule('"文字"（文字列）', '" " で囲むと文字のデータ。数字の3と文字の"3"は別物。+ で文字同士をつなげられる。', '"hero-" + heroPose(h) で絵の名前を作る。MODE の "solo" など。', "文字ブロックと「○と○をつなげる」に相当。")}
  {rule("true / false", "「本当」と「うそ」という値の種類。判定の答えになる。", "USE_SPRITE、BOSS_ON、onGround など。オン・オフはこのゲームでの使い方。", "真偽値ブロック（六角形のブロック）に相当。")}
  {rule("null / undefined", "null は「何もない」と決めて入れた値。undefined は「まだ決まっていない」状態。", "swordHitbox は振っていないとき null を返す。forceKind が無いときは undefined。", "対応するものは無い。Scratchでは空っぽを区別しない。")}
  {rule("NaN", "数字にできない計算の結果。「数字ではない」という特別な値。", "Number(...) で文字を数字に変えるときに出ることがあり、Number.isFinite で調べている。", "対応するものは無い。")}
  {rule("const / let", "const は後から入れ替えられない箱、let は入れ替えられる箱を用意する命令。", "設定や関数の名前は const、増えていく i や残り時間は let。", "変数を作ることに相当。ただしScratchの変数は全部 let のようなもの。")}
  {rule("=（入れる）", "右側の中身を、左側の箱に入れる。算数の「等しい」ではない。", "h.vy = -640 のように、速さや状態を決める。", "「変数を○にする」に相当。")}
  {rule("+= -= *=（増やす・減らす・掛ける）", "今の中身に足して入れ直す、などの短い書き方。h.x += 5 は h.x = h.x + 5 と同じ。", "h.x += h.vx * dt（位置を進める）、d.vy *= 0.92（速さを弱める）。", "「変数を○ずつ変える」に相当。")}
  {rule("++ / --（1増やす・1減らす）", "中身を1だけ増やす短い書き方。i++ は i += 1 と同じ。", "for文の i++、swingId++（振るたびに番号を増やす）。", "「変数を1ずつ変える」に相当。")}
  {rule("; と ,", "; は文の終わり。, は並べるときの区切り。", "命令の終わりと、設定や引数の区切り。", "対応するものは無い。ブロックの形が区切りの代わりをしている。")}
  {rule("// コメント", "// の後ろは人間向けのメモで、コンピューターは読まない。", "このコードには説明コメントがたくさん入っている。", "ブロックのコメント機能に相当。")}
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">巻末</div><h2>JavaScriptルール一覧（2）計算と比べ方</h2></div>
  {rule("+ - * /（四則演算）", "足し算・引き算・掛け算・割り算。* が掛け算、/ が割り算。", "速さ × dt、ダメージの計算、確率の計算など、いたるところ。", "演算ブロック（緑）と同じ。")}
  {rule("%（余り）", "割り算の余りを求める。偶数・奇数の判定や、繰り返しの位置に使う。", "走る絵の切り替え（% 2）、背景の模様の位置など。", "「○を○で割った余り」ブロックに相当。")}
  {rule("比較 < > <= >=", "小さい・大きい・以下・以上を比べ、答えは true か false。", "h.y >= GROUND_Y（地面に届いたか）、ゲージが足りるか、など。", "「○ < ○」などの真偽値ブロックに相当。")}
  {rule("=== / !==（同じ・同じではない）", "同じかどうかを比べる。= は入れる、=== は比べる。取り違えに注意。", 'MODE === "versus"、敵の種類 e.kind === "fast" など。', "「○ = ○」ブロックに相当。ただしScratchの = は比べる意味だけ。")}
  {rule("&&（かつ）/ ||（または）", "条件を組み合わせる。|| は「左が空っぽや false なら右を使う」という選び方にも使える。", "input.jump && h.onGround（押していて、地面にいるとき）。sec || 1.6（秒数が無ければ1.6）。", "「○かつ○」「○または○」ブロックに相当。選び方の使い方はScratchに無い。")}
  {rule("!（ではない）", "true と false をひっくり返す。!! は「値があるかどうか」を true / false に変える書き方。", "!h.onGround（地面にいない）、!e.dead（倒れていない）。", "「○ではない」ブロックに相当。")}
  {rule("条件 ? A : B（三項演算子）", "条件が本当ならA、うそならBを選ぶ書き方。値を1つ決めるのに使う。", 'Math.random() < 0.35 ? "fast" : "slime"（敵の種類の選び方）。', "「もし〜なら、でなければ」で値を決めるのに相当。")}
  {rule("( ) で囲む", "計算の順番を決める。囲んだ中を先に計算する。", "(input.right ? 1 : 0) - (input.left ? 1 : 0) で向きを計算する。", "ブロックをはめ込む形が、順番の代わりをしている。")}
  {rule("typeof / in", "typeof は値の種類を調べる。in は「その名前のものがあるか」を調べる。", 'typeof game !== "undefined"、"serviceWorker" in navigator。', "対応するものは無い。")}
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">巻末</div><h2>JavaScriptルール一覧（3）判定と繰り返し</h2></div>
  {rule("if / else if / else", "条件が本当のときだけ命令を実行する。else if は次の条件、else はどれでもないとき。", "当たり判定、ボスの動きの種類分け、魔法の判定など150か所。", "「もし〜なら」「もし〜なら、でなければ」に相当。")}
  {rule("for（回数を数える形）", "for (let i = 0; i < 7; i++) の形で、決めた回数だけ繰り返す。", "雲を7つ作る、粒を出す、など。", "「○回繰り返す」に相当。")}
  {rule("for (const e of 配列)", "配列の中身を1つずつ取り出して、同じ命令を繰り返す。", "for (const e of game.enemies) で敵全員に処理する。雷の魔法が全員に当たる仕組み。", "クローン全部に同じことをするのに近い。Scratchに直接の形は無い。")}
  {rule("while", "条件が本当の間、繰り返し続ける。終わる条件を間違えると止まらなくなる。", "雷の線を下まで引く、音楽の次の音を先に用意する、の2か所。", "「○まで繰り返す」に相当。")}
  {rule("continue / break", "continue は今の1回を飛ばして次へ。break は繰り返しや switch を終わらせる。", "倒れた敵や凍った敵を飛ばす continue、switch の各 case の終わりの break。", "対応するものは無い。")}
  {rule("switch / case", "値によって行き先を分ける書き方。if をたくさん並べる代わり。", "playSound の中で、音の種類（kind）ごとに音を分ける。", "対応するものは無い。「もし〜なら」を並べるのと同じことができる。")}
  {rule("return", "関数の仕事を終わらせて、答えを返す。答えが無いときは「ここで終わり」の意味。", "heroPose がポーズ名を返す。ゲージ不足のとき return で魔法を止める。", "「このスクリプトを止める」に近いが、答えを返す使い方はScratchに無い。")}
  {rule("{ }（まとまり）", "命令のまとまりを作る。if や for や関数の「中身」を囲む。", "判定の中身、繰り返しの中身、関数の中身。", "ブロックの中にブロックをはめる形に相当。")}
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">巻末</div><h2>JavaScriptルール一覧（4）関数</h2></div>
  {rule("function 名前(引数) { 中身 }", "名前のついた命令のまとまりを作る（定義）。引数は材料を受け取る場所。", "showMessage、heroPose、updateHero、spawnEnemy など48個。", "「定義」ブロックで自分のブロックを作るのに相当。")}
  {rule("名前(値)（呼び出し）", "作った関数を実行する。渡した値が引数の場所に入る。", 'showMessage("まだ まほうを おぼえていない！", 1.4)。', "定義したブロックを使うことに相当。")}
  {rule("引数と戻り値", "引数は渡す材料、戻り値は return で返ってくる答え。両方ない関数もある。", "Math.random() は引数なしで答えを返す。showMessage は引数ありで答えを使わない。", "引数は定義ブロックの入力に相当。戻り値はScratchに無い。")}
  {rule("=>（アロー関数）", "関数を短く書く書き方。(引数) => {{ 中身 }} の形。", "キーが押されたときの予約や、配列の filter の判定など38か所。", "対応するものは無い。定義ブロックの短い書き方だと思えばよい。")}
  {rule("関数を渡す（コールバック）", "関数そのものを材料として渡し、後で呼んでもらう仕組み。", "addEventListener で「押されたらこの関数」と予約する。filter や some の判定もこれ。", "「○○キーが押されたとき」の帽子ブロックに近い。")}
  {rule("変数の届く範囲（スコープ）", "関数の中で作った箱は、その関数の中でだけ使える。外の箱は中から読める。", "for文の i や e は、その繰り返しの中だけの名前。", "「このスプライトのみ」の変数に近い考え方。")}
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">巻末</div><h2>JavaScriptルール一覧（5）配列とオブジェクト</h2></div>
  {rule("[ ] 配列", "ものを順番に並べたリスト。番号は0から数え、MAGICS[0] のように取り出す。length は個数。", "MAGICS、STAGES、game.enemies、game.particles など。", "リストに相当。ただしScratchのリストは1から数える。ここが一番の違い。")}
  {rule("push（足す）", "配列の最後にものを1つ足す命令。", "game.enemies.push(e) で敵を出す。粒やダメージ数字も push で足す。", "「○をリストに追加する」に相当。クローンを作るのにも近い。")}
  {rule("filter（選び出す）", "条件に合うものだけを集めた、新しい配列を作る。", "倒れた敵を取り除く game.enemies.filter(e => !e.dead)。", "対応するものは無い。リストを全部見て選び直すのと同じ。")}
  {rule("some / find / forEach", "some は「1つでも合うものがあるか」、find は「合うものを探す」、forEach は「全部に同じことをする」。", "ボスが生きているかの判定、魔法ボタンの用意など。", "対応するものは無い。繰り返しと判定の組み合わせでできる。")}
  {rule("[...配列]（写しを作る）", "... は中身を広げる記号。[...game.enemies] は敵リストの写し。", "魔法で敵全員に当てる前に写しを作る（途中で倒れて配列が変わっても大丈夫なように）。", "対応するものは無い。")}
  {rule("{{ }} オブジェクト", "「名前: 中身」のペアを並べた、1つのものの情報カード。ペア1つ1つがプロパティ。", "魔法の設定カード、敵1体の状態、主人公の状態など。", "対応するものは無い。変数を名前付きでまとめたものだと思えばよい。")}
  {rule("名前.プロパティ / 名前[キー]", "オブジェクトの中身を取り出す書き方。ドットで名前を書くか、[ ] の中に文字で書く。", "SETTINGS.enemyMax と SETTINGS[key] の両方が出てくる。", "対応するものは無い。")}
  {rule("Object.assign", "オブジェクト同士を重ねて、新しいオブジェクトを作る命令。", "ステージの設定に、計算した値を重ねて使う（stageCfg）。", "対応するものは無い。")}
</div>""")

pages.append(f"""
<div class="page">
  <div class="mission-head"><div class="mission-no">巻末</div><h2>JavaScriptルール一覧（6）道具箱とブラウザ</h2></div>
  {rule("Math（数学の道具箱）", "数学の関数が集まったオブジェクト。random（乱数）、floor（切り捨て）、round（四捨五入）、abs（大きさ）、min / max（小さい方・大きい方）、sin / cos（波）、hypot（距離）、pow（累乗）、PI（円周率）。", "乱数で敵の種類、sin で跳ねる動き、min / max で画面の端に挟む、など。", "演算ブロックの「○の平方根」などに相当。random は「○から○までの乱数」に相当。")}
  {rule("Number(...) / String(...)", "文字を数字に、数字を文字に変える関数。", "設定の数字を安全に取り出す、ダメージ数字を文字にする。", "対応するものは無い。Scratchは自動で変えてくれる。")}
  {rule("document / getElementById", "HTMLの部品（ボタンや絵を描く場所）を、名前で取り出す仕組み。", "document.getElementById でボタンと canvas を取り出す。", "対応するものは無い。Scratchでは部品が最初から用意されている。")}
  {rule("addEventListener（出来事の予約）", "「○○が起きたら、この関数を実行して」と予約しておく書き方。", "キーが押された、ボタンが触られた、画面の大きさが変わった、など15か所。", "「○○キーが押されたとき」「このスプライトが押されたとき」に相当。")}
  {rule("canvas と ctx（絵筆）", "canvas は絵を描く四角い場所、ctx はその絵筆。fillRect（四角）、arc（円）、drawImage（絵を貼る）、translate / scale / rotate（場所・拡大反転・回転）、save / restore（設定を覚えて戻す）。", "背景、主人公、敵、バー、文字まで、画面の絵は全部これで描いている。", "ペン機能と見た目のブロックに近い。ただし毎回全部描き直している。")}
  {rule("requestAnimationFrame と performance.now", "次の画面の描き替えのときに呼んで、という予約と、今の時刻を細かく教えてくれる道具。", "loop が自分を予約し直してゲームループになり、時刻の差が dt になる。", "「ずっと」に相当。dt の計算はScratchでは自動でやってもらえる部分。")}
  {rule("new Image()（絵の読み込み）", "new は「新しいものを作る」命令。Image は絵の入れ物で、src にファイル名を入れると読み込む。", "spritesフォルダの絵を読み込む loadSprite。", "コスチュームを用意することに相当。ただしコードでは名前で読みに行く。")}
  {rule("音の道具（AudioContext など）", "ブラウザの音の仕組み。発振器やノイズで音を作り、音量を調整して鳴らす。", "playSound の効果音と、BGMの曲は全部コードで作られている。音のファイルは使っていない。", "「音を鳴らす」に相当。ただしScratchは録音した音、ここは計算で作る音。")}
  {rule("localStorage（覚えておく場所）", "ブラウザに小さな記録を残しておく仕組み。閉じても消えない。", "音のオン・オフの設定を覚えている。", "対応するものは無い。Scratchの変数は閉じると消える。")}
  {rule(".catch（失敗の受け止め）", "失敗してもプログラムを止めないための受け止め。", "インターネットにつながっていないとき（オフライン）でも遊べるようにする予約（serviceWorker）が失敗しても、そのまま遊べるようにしている。", "対応するものは無い。")}
  {rule("try / catch（失敗の受け止め）", "try の中で失敗が起きても、catch の中身を実行して止まらずに続ける書き方。", "音の設定を保存場所から読む所など。失敗してもゲームは続く。", "対応するものは無い。")}
  <div class="goal"><b>この一覧の使い方</b><br>
  コードを読んでいて分からない書き方が出たら、ここに戻ってこよう。
  Scratchで知っていることと結びつけると、意味がつかみやすくなるよ。
  ここに無い書き方（class、テンプレートリテラル（バッククォート）など）は、このゲームでは使っていない。
  必要になったときに、巻末のルール一覧や、基礎の本があればそれで調べれば大丈夫だよ。</div>
</div>""")


# 振り仮名：難しい漢字・専門の言葉は、各ページの初出に振る。
# コード（<pre>）と、すでに振り仮名がある場所には付けない。
RUBY_WORDS = [
    ("当たり判定", "あたりはんてい"), ("必殺技", "ひっさつわざ"),
    ("主人公", "しゅじんこう"), ("名前札", "なまえふだ"),
    ("効果音", "こうかおん"), ("拡張子", "かくちょうし"),
    ("判定", "はんてい"), ("座標", "ざひょう"), ("関数", "かんすう"),
    ("変数", "へんすう"), ("配列", "はいれつ"), ("敵", "てき"),
    ("魔法", "まほう"), ("剣", "けん"), ("対戦", "たいせん"),
    ("改造", "かいぞう"), ("命令", "めいれい"), ("条件", "じょうけん"),
    ("実行", "じっこう"), ("値", "あたい"), ("比較", "ひかく"),
    ("範囲", "はんい"), ("攻撃", "こうげき"), ("登場", "とうじょう"),
    ("重力", "じゅうりょく"), ("情報", "じょうほう"), ("記録", "きろく"),
    ("失敗", "しっぱい"), ("確認", "かくにん"), ("仕組み", "しくみ"),
    ("土台", "どだい"), ("部品", "ぶひん"), ("調整", "ちょうせい"),
    ("複雑", "ふくざつ"), ("正確", "せいかく"), ("透明", "とうめい"),
    ("魔王", "まおう"), ("設定", "せってい"), ("体力", "たいりょく"),
    ("画面", "がめん"), ("検索", "けんさく"), ("保存", "ほぞん"),
    ("説明", "せつめい"), ("意味", "いみ"), ("種類", "しゅるい"),
    ("計算", "けいさん"), ("距離", "きょり"), ("順番", "じゅんばん"),
    ("最初", "さいしょ"), ("最後", "さいご"), ("準備", "じゅんび"),
    ("手順", "てじゅん"), ("関係", "かんけい"), ("道具", "どうぐ"),
    ("音楽", "おんがく"), ("音量", "おんりょう"), ("必要", "ひつよう"),
    ("注意", "ちゅうい"), ("炎", "ほのお"), ("雷", "かみなり"),
    ("凍", "こお"), ("倒", "たお"), ("斬", "き"), ("跳", "と"),
]

def add_ruby(page):
    import re as _re
    # <pre>...</pre> と <ruby>...</ruby> を守る
    parts = _re.split(r"(<pre>.*?</pre>|<ruby>.*?</ruby>)", page, flags=_re.S)
    done = set()
    out = []
    for part in parts:
        if part.startswith("<pre>") or part.startswith("<ruby>"):
            out.append(part)
            continue
        # タグとテキストに分ける
        segs = _re.split(r"(<[^>]+>)", part)
        for i, seg in enumerate(segs):
            if seg.startswith("<"):
                continue
            for word, yomi in RUBY_WORDS:
                if word in done:
                    continue
                if word in seg:
                    seg = seg.replace(
                        word, f"<ruby>{word}<rt>{yomi}</rt></ruby>", 1)
                    done.add(word)
            segs[i] = seg
        out.append("".join(segs))
    return "".join(out)

# B5バインダー用（全81ページ。表紙＋表紙裏の空白＋本文79ページ。両面で41枚、100枚収容に十分入る）
def _find(marker):
    for i, pg in enumerate(pages):
        if marker in pg:
            return i
    raise SystemExit(f"page not found: {marker}")
_order = [_find("もくじ"),
          _find("ゲームのダウンロード") if not PRIVATE else _find("ゲームを受け取ろう"),
          _find('ミッション 0</div><h2>完成版で遊ぼう')]
_head = pages[:2] + [pages[i] for i in _order]
pages = _head + [pg for i, pg in enumerate(pages) if i >= 2 and i not in _order]
pages = [add_ruby(p) for p in pages]


html_doc = f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="UTF-8">
<title>{BOOK_TITLE} {BOOK_SUBTITLE}</title>
<style>{CSS}</style></head><body>
{''.join(pages)}
</body></html>"""

out_name = "booklet-private.html" if PRIVATE else "booklet.html"
(BASE / out_name).write_text(html_doc, encoding="utf-8")
print(out_name, "written", len(html_doc), "chars,", len(pages), "pages",
      "(非公開版)" if PRIVATE else "(公開版)")
