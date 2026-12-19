# ゲームを作って学ぶ JavaScript プログラミング入門

## Knight and Slime

Scratchの次に、HTML・CSS・JavaScriptで横スクロール剣士ゲームを作って学ぶための教材です。

## まず遊ぶ

https://yasano.github.io/js-game-book/

ブラウザでそのまま遊べます。iPhoneではSafariで開き、共有ボタンから「ホーム画面に追加」すると、アプリのように全画面で遊べます。一度オンラインで開いておくと、その後はオフラインでも遊べます。

操作は画面のボタン、またはキーボードです。魔法は画面の絵をタップするか、1・2・3・4キーでも使えます。

## ダウンロード

- [スターター.zip](https://yasano.github.io/js-game-book/%E3%82%B9%E3%82%BF%E3%83%BC%E3%82%BF%E3%83%BC.zip)：本のミッションで改造していく土台です。解凍して、VS Codeでフォルダを開いてください。
- [完成版.zip](https://yasano.github.io/js-game-book/%E5%AE%8C%E6%88%90%E7%89%88.zip)：完成したゲーム一式です。
- [本のPDF](book/Knight-and-Slime-%E3%83%97%E3%83%AD%E3%82%B0%E3%83%A9%E3%83%9F%E3%83%B3%E3%82%B0%E5%85%A5%E9%96%80.pdf)：『ゲームを作って学ぶ JavaScript プログラミング入門』（Knight and Slime）です。ミッション0から順に進めてください。

## フォルダ構成

- ルート：完成版ゲームそのもの。GitHub Pagesで公開され、URLを開くと遊べます。
  - `index.html`：部品を置く土台
  - `style.css`：見た目
  - `game.js`：動き
  - `sprites/`：キャラクターや魔法の絵
  - `manifest.webmanifest`、`sw.js`、アイコン：ホーム画面追加とオフライン用
- `スターター.zip` / `完成版.zip`：ダウンロード用
- `book/`：本のPDF
- `source/starter/`：スターターの元ファイル
- `source/book/`：本の元ファイルと生成プログラム
  - `booklet.html`：本の中身
  - `make_booklet.py`：本のHTMLを生成するプログラム
  - `print_booklet.cjs`：HTMLからPDFを作るプログラム
  - `cover_designs.html`、`cover_print.cjs`：表紙まわり
  - `missions.json`：本のミッションと、実際に検証した書き換えデータ
  - `shots/`：本に入っているゲーム画面の絵
