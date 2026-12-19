// sw.js ― インターネットにつながっていないとき（オフライン）でも
// 遊べるように、ゲームのファイルを覚えておく係。
// 覚えておく場所のことをキャッシュという。
// 普通はインターネットからファイルを取ってくるけれど、
// キャッシュに覚えてあれば、つながっていなくても開ける。
// 触らなくてOK。ファイル名を変えたら、ここも直す必要があるよ。
//
// JavaScriptとしては：self は、この係（Service Workerという
// 裏方）自身のこと。addEventListener は「○○が起きたら
// この命令をして」という予約で、Scratchの『○○のとき』に近い。
// => は関数を作る書き方（アロー関数）。
// .then(...) は「前の仕事が終わったら、次にこれをして」という
// つなぎ方。キャッシュの出し入れには時間がかかるため、
// 終わるのを待ってから次へ進む書き方になっている。
//
// このゲームでは：install（インストール＝最初に用意する時）に
// ファイルを全部覚え、activate（アクティベート＝使い始める時）に
// 古い覚え書きを消し、fetch（フェッチ＝ファイルを取りに行く時）に
// 覚えているものがあればそれを渡す、という3つの場面で働く。
const CACHE = "kenshi-slime-v10";
const FILES = [
  "./",
  "./index.html",
  "./style.css",
  "./game.js",
  "./manifest.webmanifest",
  "./icon-192.png",
  "./icon-512.png",
  "./sprites/hero-idle.png",
  "./sprites/hero-run1.png",
  "./sprites/hero-run2.png",
  "./sprites/hero-jump.png",
  "./sprites/hero-attack.png",
  "./sprites/hero-attack2.png",
  "./sprites/hero-attack3.png",
  "./sprites/hero-hurt.png",
  "./sprites/hero-magic.png",
  "./sprites/slime.png",
  "./sprites/fast-slime.png",
  "./sprites/boss.png",
  "./sprites/boss2.png",
  "./sprites/boss3.png",
  "./sprites/magic-thunder.png",
  "./sprites/magic-fire.png",
  "./sprites/magic-ice.png",
];

// install：最初にこの係が用意されるときの場面。
// FILES のファイルを全部キャッシュに覚える。
// e.waitUntil は「この仕事が終わるまで待って」という合図。
// skipWaiting は「順番待ちを飛ばして、すぐ使い始めてよい」
// という命令で、新しい版がすぐ効くようにしている。
self.addEventListener("install", e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(FILES))
      .then(() => self.skipWaiting())
  );
});

// activate：新しい版が使い始められるときの場面。
// CACHE の名前が違う古い覚え書きを消して、古い版が残らないようにする。
// clients.claim は「今開いているページも、すぐこの係が担当する」
// という命令。claim は「担当を引き受ける」という意味だよ。
self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(k => k !== CACHE)
            .map(k => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

// fetch：ページがファイルを取りに行くときの場面。
// まずキャッシュを探し（caches.match）、見つかればそれを渡す。
// 無ければ fetch でインターネットから取ってくる。
// e.respondWith は「答えはこれだよ」と渡す合図。
// ignoreSearch: true は、URLの後ろの ?... を無視して探す指定。
self.addEventListener("fetch", e => {
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true })
      .then(hit => hit || fetch(e.request))
  );
});
