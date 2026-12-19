// sw.js ― インターネットにつながっていないとき（オフライン）でも
// 遊べるように、ゲームのファイルを覚えておく係。
// 覚えておく場所のことをキャッシュという。
// 普通はインターネットからファイルを取ってくるけれど、
// キャッシュに覚えてあれば、つながっていなくても開ける。
// 触らなくてOK。ファイル名を変えたら、ここも直す必要があるよ。
const CACHE = "kenshi-slime-v8";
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

self.addEventListener("install", e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(FILES))
      .then(() => self.skipWaiting())
  );
});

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

self.addEventListener("fetch", e => {
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true })
      .then(hit => hit || fetch(e.request))
  );
});
