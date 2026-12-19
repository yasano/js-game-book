"use strict";

// ================================================================
// game.js ― 動きと判定の命令（JavaScript）
// index.html の <script src="game.js"> で読み込まれる。
// 部品（ボタンや canvas）は index.html、見た目は style.css。
// このファイルは、その部品をつかんで動かす係だよ。
// ================================================================
// ================================================================
// ★ コードの地図 ★（まずここを読もう）
// ================================================================
// このプログラムは、上から下へ1回だけ実行されるのではないよ。
// 大きく分けて、3つの動き方をしている。

// (1) 最初に1回だけ：設定を読み、ボタンの準備をし、絵を読みに行く。
// (2) ゲームループ：loop 関数が、1秒に何十回も
// 「update（状態を進める）→ draw（絵を描く）」を繰り返す。
// 敵が少しずつ近づいて見えるのは、この繰り返しのおかげ。
// (3) イベント：キーを押す・ボタンを触る、といった出来事が起きた
// ときに、その場で決められた命令が実行される。

// 設定（SETTINGS / MAGICS / STAGES）… 数字と名前の置き場所。
// 難しさ・魔法・ステージを変えたいときは、まずここ。
// 音（ensureAudio / playSound / SONGS）… BGMと効果音を作る。
// 入力（keys / keyMap / bindButton）… キーとボタンを読み取る。
// スプライト（loadSprite / spriteReady）… 絵のファイルを読み込む。
// ゲームの状態（game / makeHero / ENEMY_TYPES）…
// 今の体力・敵・ゲージなどを覚えておく場所。
// 敵（spawnEnemy / damageEnemy / killEnemy）… 敵を出し、
// ダメージを与え、倒れたときの処理をする。
// 魔法（magicCfg / selectMagic / castMagic / castSelectedMagic /
// unleashMagic）… 雷・火・氷・回復の4種類を選んで使う。
// 主人公の動き（updateHero / swordHitbox / hurtHero）
// 更新（update）… 毎フレームの判定の中心。当たり判定はここ。
// 絵を描く（drawBackground / drawHero / drawEnemy / drawHUD / draw）
// メインループ（loop）… update と draw を繰り返し呼ぶ。
// 全体の地図：どの部分が何を担当しているかは下のとおり。
// 変えたいときはどこを見る？
// 敵の数・速さ・剣の強さ → SETTINGS
// 魔法の強さ・大魔法 → MAGICS と castSelectedMagic
// ステージ・ボスの強さ → STAGES と spawnEnemy
// 主人公の名前・色 → HERO（2Pは HERO2）
// 絵を自分のものにする → USE_SPRITE と sprites フォルダ
// 音を変える → playSound と SONGS
// 当たり判定を変える → swordHitbox と update の中の判定
// 背景を変える → STAGES の bg と drawBackground
// 本の「次にやりたくなったら」との対応：
// コードの中に「つぎにやりたくなったら：○○」という目印を
// 置いてある。本の最後の一覧と、同じ言葉で対応しているよ。
// エディタの検索で「つぎにやりたくなったら」と探すと、
// 全部の入口が見つかる。
// コメントの読み方：
// // の後ろは人間向けのメモで、コンピューターは読まない。
// 説明は「JavaScriptとしてはこういう意味」と
// 「このゲームではこう使っている」を分けて書いてある。
// 前者は他のプログラムでも通じる知識、後者はこのゲームだけの約束だよ。
// ================================================================
// ================================================================
// ★ 言葉の意味 ★（分からない言葉が出たら、ここを見よう）
// ================================================================
// 判定（はんてい）…「当たったか」「倒れたか」などを、
// 条件を比べて決めること。当たり判定は、剣や体が相手に
// 届いたかどうかを決める判定のことだよ。
// 座標（ざひょう）…画面のどこかを表す数字の組（x, y）。
// このゲームでは左上が (0, 0) で、右ほど x、下ほど y が大きい。
// 乱数（らんすう）／ランダム…サイコロみたいに、毎回ちがう
// 数字が出る仕組み。確率（かくりつ）は「どれくらい起きやすいか」。
// 重力（じゅうりょく）…ものを下へ引っぱる力。ジャンプのあと
// 落ちてくるのは、この計算があるからだよ。
// 描画（びょうが）…画面に絵を描くこと。draw がその係。
// フレーム…画面を1回描き替えること。1秒に何十回も描き替えて、
// 少しずつ動かすと、なめらかに動いて見える。
// イベント…キーを押す、ボタンを触る、といった出来事のこと。
// ゲームループ…「進める→描く」を何十回も繰り返す仕組み。
// データ…数字や文字など、コンピューターが覚えている中身。
// スプライト…キャラクターの絵のこと。sprites フォルダに入っている。
// ゲージ…溜まっている量を棒の長さで見せるもの（魔法ゲージ）。
// ダメージ…攻撃で相手の体力が減る量のこと。
// チューニング…数字を変えて、難しさや強さを調整すること。
// 音源ファイル（おんげんファイル）…音そのものを入れたファイル。
// 普通のゲームは、音楽や効果音を音源ファイルで用意して鳴らす。
// このゲームは音源ファイルを使わず、音をコードで作っている。
// オフライン…インターネットにつながっていない状態のこと。
// ファイル…コンピューターの中の1つのまとまり。
// フォルダ…ファイルを入れる箱。
// ブラウザ…ページやゲームを表示する道具（Safariなど）。
// エディタ…コードを書きかえるための道具（VS Code）。
// 保存（ほぞん）…書きかえた内容をファイルに記録すること。
// 設定（せってい）…数字や名前など、変えられる決まりのこと。
// 入力（にゅうりょく）…キーやボタンで、人がコンピューターに
// 伝えること。処理（しょり）は、命令を実行して仕事をすること。
// 条件（じょうけん）…「もし〜なら」の「〜」の部分。
// 値（あたい）…数字や文字など、箱の中に入っている中身。
// モード…やり方の種類（1人用モード、対戦モードなど）。
// タイマー…時間を数える仕組み。割合（わりあい）は全体の中の
// 分量、倍率（ばいりつ）は何倍か、間隔（かんかく）は
// 次が出るまでの時間、範囲（はんい）は届く広さのこと。
// 透明（とうめい）…透けて見えること。背景（はいけい）は
// 後ろの絵、前景（ぜんけい）は手前の絵のことだよ。
/* ============================================================
   Knight and Slime
   ★のついた場所が、本のミッションで書きかえる場所だよ。
   ============================================================ */
// ----------------------------------------------------------------
// つぎにやりたくなったら：アイテムと成長
// 設定その1：SETTINGS（主人公と敵の基本の数字）

// JavaScriptとしては：
// const は「名前のついた箱を用意する」命令。ただし const の箱は、
// 後から箱ごと別のものに入れ替えることはできない。
// 入れ替えられる箱を作る命令は let という別の言葉だよ。
// {} のまとまりは「オブジェクト」。中にある enemyMax: 3 のような
// 「名前: 中身」のペア1つ1つを「プロパティ」と呼ぶ。
// つまり enemyMax は変数ではなく、SETTINGS というオブジェクトの
// プロパティ。取り出すときは SETTINGS.enemyMax と書く。
// const の箱でも、オブジェクトの中のプロパティは書きかえられる。
// 「箱そのものは替えられないが、中のカードは書き直せる」イメージ。

// このゲームでは：
// 難しさの数字を1か所に集めてある。数字を変えて保存し直すと、
// 次に開いたときから新しい難しさになる。
// 回復やレベルアップを
// 作るなら、ここに数字を足すところから始めよう。
// ----------------------------------------------------------------
// ===== ミッション9で変える場所（数字を変えるとゲームが変わる！）=====
// Scratchでいう『変数』に近い設定の集まり。ただし中身はオブジェクトのプロパティ。
const SETTINGS = {
  enemyMax: 5,      // てきが 一度に出る 最大の数。大きくすると画面が敵だらけになる
  enemySpeed: 60,   // てきの はやさ。大きくすると敵が速く迫ってくる
  swordDamage: 50,  // けんの ダメージ（主人公の攻撃力）。大きくすると少ない回数で倒せる
  heroSpeed: 260,   // 主人公の はやさ。大きくすると速く走れる
  jumpPower: 640,   // ジャンプの つよさ。大きくすると高く跳べる
  heroHp: 100,      // 主人公の体力。大きくすると何回当たっても大丈夫になる
  knockback: 300,   // 敵を吹き飛ばす強さ。大きくすると遠くまで飛ぶ（ボスには効かない）
  invulnTime: 1.8,  // 攻撃を受けたあとの無敵時間（秒）。大きくすると長く点滅して、その間は当たらないし敵をすり抜けられる
  bossWait: 2.8,    // ボスが技を出すまでの待ち時間（秒）。大きくするとボスの技がゆっくりになる
  combo2Damage: 1.25, // 連続攻撃2回目（払い切り）のダメージ倍率。大きくすると2回目が強くなる
  combo3Damage: 1.7,  // 連続攻撃3回目（跳んで斬る）のダメージ倍率。大きくすると3回目が強くなる
  combo3Knockback: 2.4, // 3回目で敵を吹き飛ばす強さの倍率。大きくすると遠くまで飛ぶ
  comboWindow: 1.0,   // 次の攻撃につながる時間（秒）。大きくするとゆっくり押しても連続攻撃になる
};

// ===== ステップの設定（ミッション1〜8で1つずつ true にする）=====
// 最初は何もない画面から始まる。本のミッションで1つずつ
// false（うそ）を true（本当）に変えると、できることが1つ増える。

// JavaScriptとしては：STEP はオブジェクトで、hero や move は
// そのプロパティ。STEP.hero と書いて取り出し、if で判定する。

// このゲームでは：各ステップの仕組み自体は下のコードに書かれていて、
// ここが「その仕組みを使うかどうか」のスイッチになっている。
const STEP = {
  hero: true,        // ミッション1：キャラクターが登場する
  move: true,        // ミッション2：左右に動ける
  jump: true,        // ミッション3：ジャンプできる
  sword: true,       // ミッション4：剣を振れる
  enemy: true,       // ミッション5：敵が登場する
  enemyAttack: true, // ミッション6：敵に攻撃が当たる／敵が攻撃してくる
  enemyHp: true,     // ミッション7：敵の体力が減る
  repeat: true,      // ミッション8：敵を倒せる→次々出てくる
};

// ===== 魔法の設定（チューニングはここ！）=====
// cost＝使うゲージの量、damage＝威力、size＝見た目の大きさ、castTime＝詠唱から余韻までの長さ（秒）。
// damageとsizeを大きくすると、超強力な大魔法（必殺技）になるよ！

// JavaScriptとしては：
// [] のまとまりは「配列」。ものを順番に並べたリストで、
// 取り出すときは番号を使う。番号は0から数えるのが約束で、
// MAGICS[0] が雷、MAGICS[1] が火、MAGICS[2] が氷、MAGICS[3] が回復だよ。
// 配列の中にオブジェクト（{} の情報カード）が4枚入っている形。

// このゲームでは：
// 魔法1つ分の設定カードが4枚並んでいる。カードを1枚足せば
// 魔法の種類を増やす入口になる（ボタンと効果の追加も必要）。
// damage と size を大きくすると
// 必殺技になる。見た目も一緒に派手になるように作ってある。
// つぎにやりたくなったら：大魔法
// Scratchでいう『リスト』：魔法の設定カードを順番に並べた配列。番号は0から。
const MAGICS = [
  // 画面全体に雷（大技）。sizeを大きくすると雷の本数と光が増える
  {
    id: "thunder", name: "かみなり", icon: "⚡",
    cost: 100, damage: 220, size: 1, castTime: 0.95,
  },
  // 前方の敵に大ダメージ。range＝届く距離、size＝炎の大きさ
  {
    id: "fire", name: "ほのお", icon: "🔥",
    cost: 50, damage: 320, range: 300, size: 1, castTime: 0.85,
  },
  // 敵を凍らせて止める。freeze＝止まる秒数、size＝光の強さ
  {
    id: "ice", name: "こおり", icon: "❄",
    cost: 40, damage: 70, freeze: 3, size: 1, castTime: 0.85,
  },

  // 自分の体力を回復する。heal＝回復する量。大きくするとたくさん回復する
  {
    id: "heal", name: "かいふく", icon: "💚",
    cost: 40, damage: 0, heal: 60, size: 1, castTime: 0.8,
  },
];

// 極端な数字に書きかえても壊れないように、安全な範囲に丸める
// settingNum：設定の数字を、安全な範囲に収めて取り出す関数。

// JavaScriptとしては：
// 関数は「名前のついた命令のまとまり」。() の中に入れるものを
// 「引数（ひきすう）」といい、仕事の材料になる。
// return で返ってくるものを「戻り値（もどりち）」という。
// ここでは key・def・min・max の4つの引数を受け取り、
// 丸めた数字を戻り値として返す。
// Number(...) は文字を数字に変える関数。数字にできないものは
// NaN（数字ではない、という特別な値）になる。
// Number.isFinite は「ちゃんとした数字かどうか」を調べる関数で、
// 答えは true（本当）か false（うそ）のどちらかになる。
//? と: は三項演算子。「条件? 本当のとき: うそのとき」と書き、
// どちらか一方を選ぶ。Scratchの「もし〜なら、でなければ」と同じ。
// Math.min は小さい方、Math.max は大きい方を選ぶ関数。

// このゲームでは：
// 子供が極端な数字（99999や-5や文字）に書きかえても、
// ゲームが壊れないように守っている。
function settingNum(key, def, min, max) {
  const n = Number(SETTINGS[key]);
  return Number.isFinite(n) ? Math.min(Math.max(n, min), max) : def;
}

// JavaScriptとしては：
// "solo" のように " " で囲んだものは「文字」のデータ（文字列）。
// 数字の 3 と、文字の "3" は別物だよ。3 + 1 は 4 になるけれど、
// "3" + 1 は "31" という文字のつながりになってしまう。
// true と false は「本当」と「うそ」という値の種類で、
// それ自体はオン・オフという意味ではない。

// このゲームでは：
// MODE の文字を見て一人用か対戦かを決め、BOSS_ON が true（本当）
// のときだけ「ボスを出す」という約束にして使っている。
// つまりオン・オフは、このゲームでの使い方にすぎないんだ。
const MODE = "solo";

    // "solo"＝一人用、"versus"＝二人対戦（ミッション12で変える）
const BOSS_ON = true;

  // trueにするとボスが出る（ミッション11で変える）
// ----------------------------------------------------------------
// つぎにやりたくなったら：ステージを増やす
// つぎにやりたくなったら：ボスを変える
// 設定その2：STAGES（ステージごとの数字と背景の色）

// JavaScriptとしては：
// 配列の中にオブジェクトが3枚。STAGES[0] がステージ1のカード。
// カードの中の bg もオブジェクトで、オブジェクトの中に
// オブジェクトが入っている（入れ子）。
// bg.sky の [] も配列で、空の色が上から順に4つ並んでいる。

// このゲームでは：
// ステージを増やしたいときは、このカードを1枚増やすのが入口。
// ただし今は「ステージは3つ」という前提の判定が他にもあるので、
// 増やすときは stageCfg と advanceStage も一緒に見よう。

// bossKind・bossName・
// bossHp・bossSpeed がボスの設定。動きそのものは update の中。
// ----------------------------------------------------------------
// ===== ステージの設定（チューニングはここ！）=====
// ステージは3つ。背景・敵の強さ・ボス・曲がステージごとに変わる。
// 数字を変えると難しさが変わるよ。変えたら保存して再読み込み！
const STAGES = [
  { name: "草原", bossKind: "boss", bossName: "王冠スライム", bgm: "field",
    need: 30,         // ボスが出るまでに倒す数。大きくするとボスまでが長くなる
    hpMul: 1.0,       // 敵の体力の倍率。大きくすると倒すのに何回も斬る必要がある
    speedMul: 0.9,    // 敵の速さの倍率。大きくすると敵が速く迫ってくる
    spawnInterval: 1.8, // 敵が出てくる間隔（秒）。小さくすると次々出てくる
    fastRate: 0.15,   // はやいスライムの割合（0〜1）。大きくすると速い敵が増える
    bossHp: 1100,     // ボスの体力。大きくするとボス戦が長くなる
    bossSpeed: 0.5,   // ボスの速さの倍率。大きくするとボスが速く動く
    bg: { sky: ["#8fd0f5", "#c4e9fb", "#e6f7e4", "#f4fbe9"], sun: "#ffdf4d",
          sunX: 862, sunY: 74, sunR: 36, cloud: "rgba(255,255,255,.95)",
          cloudShadow: "rgba(190,216,238,.85)", mountain: "#a8c8dc",
          mountainShade: "rgba(120,160,190,.35)", hillFar: "#9fd4a8",
          treeFar: "#7dbd8d", hillNear: "#6fbc7e", treeNear: "#4e9e57",
          treeLight: "#67b96f", trunk: "#7a5230",
          dirt: ["#96683c", "#7d522c", "#5f3d20"], grass: ["#74c95f", "#4c9a44"],
          grassTop: "#8ede72", blade: ["#3f8f3a", "#57ab4b"] } },

  { name: "夕焼けの丘", bossKind: "boss2", bossName: "炎の角スライム", bgm: "field2",
    need: 40,         // ボスが出るまでに倒す数
    hpMul: 1.15,      // 敵の体力の倍率
    speedMul: 0.95,   // 敵の速さの倍率
    spawnInterval: 1.65, // 敵が出てくる間隔（秒）
    fastRate: 0.28,   // はやいスライムの割合（0〜1）
    bossHp: 1600,     // ボスの体力
    bossSpeed: 0.7,   // ボスの速さの倍率
    bg: { sky: ["#5a4a9e", "#c95a7e", "#f58a4c", "#ffd98a"], sun: "#ff9a3c",
          sunX: 480, sunY: 300, sunR: 62, cloud: "rgba(255,205,170,.9)",
          cloudShadow: "rgba(190,110,140,.8)", mountain: "#7e5a9e",
          mountainShade: "rgba(90,60,130,.4)", hillFar: "#b87a5e",
          treeFar: "#9e5a44", hillNear: "#a86a3e", treeNear: "#c95a2e",
          treeLight: "#e88a3c", trunk: "#5e3a26",
          dirt: ["#7d4a30", "#63381f", "#472814"], grass: ["#d9a84c", "#a87a2e"],
          grassTop: "#f0c96a", blade: ["#b8862e", "#d9a84c"] } },

  { name: "夜の魔王城", bossKind: "boss3", bossName: "魔王スライム", bgm: "field3",
    need: 50,         // ボスが出るまでに倒す数
    hpMul: 1.35,       // 敵の体力の倍率
    speedMul: 1.05,    // 敵の速さの倍率
    spawnInterval: 1.5, // 敵が出てくる間隔（秒）
    fastRate: 0.4,    // はやいスライムの割合（0〜1）
    bossHp: 5000,     // ボスの体力
    bossSpeed: 0.45,  // ボスの速さの倍率
    bg: { sky: ["#0d1430", "#1c2a52", "#2e3a66", "#3e4470"], sun: "#f4ecd8",
          sunX: 862, sunY: 74, sunR: 32, cloud: "rgba(120,135,180,.55)",
          cloudShadow: "rgba(60,72,120,.7)", mountain: "#2c3860",
          mountainShade: "rgba(16,22,48,.5)", hillFar: "#33406e",
          treeFar: "#26335c", hillNear: "#2e4a4a", treeNear: "#1f3d38",
          treeLight: "#2c5548", trunk: "#33261e",
          dirt: ["#4a3a34", "#3a2c28", "#281e1c"], grass: ["#3d6e52", "#2a5238"],
          grassTop: "#4c8a64", blade: ["#2a5238", "#3d6e52"] } },
];

// stageCfg：今のステージの設定カードを取り出し、数字を安全に丸める関数。

// JavaScriptとしては：
// game.stage は1から数えるけれど、配列の番号は0から数える。
// だから STAGES[game.stage - 1] と、1を引いて合わせている。
// || は「または」。左が空っぽ（undefinedなど）や false なら、
// 右側を使う。ここではカードが見つからないときの保険だよ。
// Object.assign は、オブジェクト同士を重ねて新しいものを作る関数。
// 元のカードは変えずに、丸めた数字だけを上書きした写しを返す。
// const num = (v,...) => {...} は、関数を箱に入れる書き方。
// => は「この材料で、この仕事をする」という矢印だよ。

// このゲームでは：
// どこからでも stageCfg() と呼べば、今のステージの数字が手に入る。
function stageCfg() {
  // 極端な数字に書きかえても壊れないように、安全な範囲に丸める
  const c = STAGES[Math.min(Math.max(game.stage || 1, 1), 3) - 1] || STAGES[0];
  const num = (v, def, min, max) => {
    const n = Number(v);
    return Number.isFinite(n) ? Math.min(Math.max(n, min), max) : def;
  };

  return Object.assign({}, c, {
    need: Math.round(num(c.need, 8, 1, 999)),
    hpMul: num(c.hpMul, 1, 0.1, 20),
    speedMul: num(c.speedMul, 1, 0.1, 5),
    spawnInterval: num(c.spawnInterval, 1.5, 0.2, 10),
    fastRate: num(c.fastRate, 0.35, 0, 1),
    bossHp: Math.round(num(c.bossHp, 1100, 1, 99999)),
    bossSpeed: num(c.bossSpeed, 0.55, 0.05, 3),
  });
}

// currentBgmMode：今かけるべき曲の名前を返す関数。

// JavaScriptとしては：
// && は「そして」。両方とも本当のときだけ全体が本当になる。
//! は「逆にする」。!game.bossDefeated は「倒していない」という意味。
// 三項演算子で、ボス戦なら "boss"、そうでなければステージの曲、
// と選んでいる。
function currentBgmMode() {
  return game.bossSpawned && !game.bossDefeated ? "boss" : stageCfg().bgm;
}

// ----------------------------------------------------------------
// 設定その3：HERO と HERO2（主人公と2Pの見た目の設定）

// JavaScriptとしては：どちらもオブジェクトで、name・mainColor などが
// プロパティ。色の "#3a7bd5" は文字のデータで、コンピューターへの
// 色の伝え方（赤・緑・青の強さを16進数で書いたもの）。

// このゲームでは：
// コードで描く絵のときに使う色と名前。スプライト画像を使うときは
// 名前だけが使われる。hat は "bandana"（はちまき）・"crown"（王冠）・
// "none"（なし）の文字で帽子を選ぶ約束になっている。
// ----------------------------------------------------------------
// ===== ミッション10で変える場所（自分のキャラクターにしよう！）=====
const HERO = {
  name: "カイト",        // 主人公の 名前
  mainColor: "#3a7bd5",   // 服の色
  capeColor: "#e74c3c",   // マントの色
  hairColor: "#5b3a1e",   // 髪の色
  hat: "bandana",         // ぼうし："bandana"＝はちまき、"crown"＝王冠、"none"＝なし
};

const HERO2 = {
  name: "ライバル",
  mainColor: "#8e44ad",
  capeColor: "#2c3e50",
  hairColor: "#222222",
  hat: "none",
};

// ===== スプライト（画像のキャラクター）の設定 =====

// JavaScriptとしては：false は「うそ」という値。true は「本当」。

// このゲームでは：USE_SPRITE が true のときだけ、sprites フォルダの
// 画像でキャラクターを描く、という約束にしてある。
// 絵の差し替えは
// sprites フォルダのファイル名を合わせるだけ。読み込みは loadSprite。
// つぎにやりたくなったら：自分のスプライト
const USE_SPRITE = true;

 // trueにすると画像のキャラクターになる（ミッション2で変える）
// ===== ここから下はゲームの仕組み（読むだけでも楽しいよ）=====
// ----------------------------------------------------------------
// ここから下はゲームの仕組み。読むだけでも楽しいよ。
// W・H は画面の広さ（横960・縦540）、GROUND_Y は地面の高さ。
// つぎにやりたくなったら：地形

// JavaScriptとしては：const W = 960, H = 540; のように、カンマで
// 区切って複数の箱を1行で用意することもできる。

// このゲームでは：座標は左上が (0,0) で、右へ行くほど x が増え、
// 下へ行くほど y が増える。算数のグラフとは上下が逆だよ。
// 足場や落とし穴を作るなら、
// 地面の高さ GROUND_Y と、主人公の着地判定（updateHero）が入口。
// ----------------------------------------------------------------
const W = 960, H = 540, GROUND_Y = 462;
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

// fitStage：画面の大きさに合わせて、ゲーム画面を拡大・縮小する関数。

// JavaScriptとしては：
// document.getElementById は、HTMLの中から id の名前で部品を探す関数。
// window.innerWidth は、今の画面の横幅を教えてくれる値。
// Math.min で「横に合わせた倍率」と「縦に合わせた倍率」の
// 小さい方を選ぶので、画面からはみ出さない。

// このゲームでは：iPhoneでもパソコンでも、全体が見える大きさになる。
function fitStage() {
  // スマホ縦持ちでは、ゲーム画面の下に操作デッキ
  // （ボタンの置き場）の高さ168pxを足す。
  // ボタンがゲーム画面に重ならないための工夫だよ。
  // 横持ちやパソコンでは、画面いっぱいに広げる。
  const portrait = window.innerHeight > window.innerWidth;
  const deck = portrait ? 168 : 0;
  const scale = Math.min(window.innerWidth / W,
                         (window.innerHeight - deck) / H);
  canvas.style.width = (W * scale) + "px";
  canvas.style.height = (H * scale) + "px";
  document.getElementById("stage").style.width = (W * scale) + "px";
  document.getElementById("stage").style.height =
    (H * scale + deck) + "px";
}

// JavaScriptとしては：addEventListener は「出来事が起きたら、
// この命令を実行して」と予約する仕組み。これをイベントという。
// ここでは画面の大きさが変わった（resize）ときに fitStage を呼ぶ。
// 関数名だけを渡して、() は付けないのが約束。付けると今すぐ
// 実行されてしまうからだよ。
window.addEventListener("resize", fitStage);
fitStage();

// ================================================================
// 音の担当：BGMと効果音を、音源ファイルなしでコードから作る。

// JavaScriptとしては：ブラウザが用意した AudioContext という道具を
// 使う。音は「波」を作って流すことで鳴る。

// このゲームでは：
// 効果音の種類は
// playSound の中、曲は SONGS の中。数字を変えると音が変わるよ。
// ================================================================
// ---------- 音（Web Audioで合成するBGMと効果音）----------
// 音源ファイルとは、音そのものを入れたファイルのこと。
// 普通のゲームは、音楽や効果音をそういうファイルで用意して、
// 読み込んで鳴らす。このゲームでは使わない。
// 音は全部コードで作るので、インターネットにつながって
// いないとき（オフライン）でも鳴るし、ファイルも増えない。
// ブラウザの決まりで、音は最初のタップ／キー入力のあとでないと出せない。
// そのため AudioContext は最初の操作のときに作って開始する。

// JavaScriptとしては：let は、後から中身を入れ替えられる箱。
// const との違いはそこ。音の道具は最初の操作のときに作るので、
// 最初は null（何も入っていない、という値）を入れておく。
let audioCtx = null, masterGain = null, musicGain = null, sfxGain = null;
let noiseBuffer = null;
let soundOn = true;

// localStorage は、ブラウザの中に小さなメモを残す仕組みだよ。
// "kenshi-sound-v2" は、そのメモに付ける名前（保存キーという）。
// 名前の最後の v2 は「2代目」という意味。昔の名前のメモに
// 「音はOFF」と残っていても、新しい名前では読まないので、
// 音が出ないままにならない。Scratchでいうと、作品を閉じても
// 残る変数のようなものだよ（ただし残るのは文字だけ）。
try {
  soundOn = localStorage.getItem("kenshi-sound-v2") !== "off";
} catch (e) { /* 保存できなくても続く */ }

// ensureAudio：音の道具を用意して、鳴らせる状態にする関数。

// JavaScriptとしては：
// try {...} catch (e) {...} は「失敗しても止まらず、
// 代わりの処理をする」書き方。音が出なくてもゲームは続く。
// if (!audioCtx) は「まだ作られていないなら」という判定。
//! は逆にする記号なので、!audioCtx は「中身が空っぽなら本当」。

// このゲームでは：ブラウザの決まりで、音は最初のタップやキーの
// 後でないと出せない。だから操作のたびにここを呼んで確かめる。
function ensureAudio() {
  try {
    // iPhoneの消音スイッチ（本体の横にある、音を消す小さな
    // スイッチ）が入っていると、ゲームの音まで止まることがある。
    // navigator.audioSession は、ブラウザに「この音はどんな
    // 種類の音か」を伝えるための窓口。"playback"（プレイバック＝
    // 再生用）と伝えると、動画や音楽と同じ扱いになって、
    // 消音スイッチに止められにくくなる。
    // JavaScriptとしては：if (navigator.audioSession) は
    // 「その窓口が用意されているブラウザなら」という判定。
    // 無いブラウザでは何もしないので、エラーにならない。
    // Scratchには無い仕組みで、ブラウザ側の約束だよ。
    try { if (navigator.audioSession) navigator.audioSession.type = "playback"; } catch (e) {}
    if (!audioCtx) {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)();

      // 全部の音を1つの出口に集める。重なっても割れないように圧縮をかける。
      const comp = audioCtx.createDynamicsCompressor();
      comp.threshold.value = -18;
      comp.ratio.value = 6;
      comp.attack.value = 0.004;
      comp.release.value = 0.18;
      masterGain = audioCtx.createGain();
      masterGain.gain.value = soundOn ? 0.9 : 0;
      masterGain.connect(comp).connect(audioCtx.destination);
      musicGain = audioCtx.createGain();
      musicGain.gain.value = 0.5;
      musicGain.connect(masterGain);
      sfxGain = audioCtx.createGain();
      sfxGain.gain.value = 0.9;
      sfxGain.connect(masterGain);

      // ノイズ（剣の風切り・雷・打撃に使う）を1回だけ作って使い回す
      noiseBuffer = audioCtx.createBuffer(1, audioCtx.sampleRate, audioCtx.sampleRate);
      const d = noiseBuffer.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }

    if (audioCtx.state !== "running") {
      const resumed = audioCtx.resume();
      if (resumed && resumed.catch) resumed.catch(() => {});
    }
    // 無音バッファ：聞こえない、とても短い音の入れ物のこと。
    // バッファは「音のデータを入れておく箱」という意味だよ。
    // iPhoneでは、指で触ったその瞬間に何か音を流すと、
    // ブラウザが「このページは音を出してよい」と認めてくれる。
    // そこで、聞こえない短い音を1回だけ流して、音の解禁
    // （出してよいという許可）を確実にしている。
    if (audioCtx.state !== "running" && !audioCtx.__unlockTried) {
      audioCtx.__unlockTried = true;
      const src = audioCtx.createBufferSource();
      src.buffer = audioCtx.createBuffer(1, 1, audioCtx.sampleRate);
      src.connect(audioCtx.destination);
      src.start(0);
    }
  } catch (e) { /* 音が出なくてもゲームは続く */ }
  return !!audioCtx;
}

// 最初のタップ／キーで音を開始する（iPhoneの自動再生制限への対応）
// unlockAudio：最初の操作で音を解禁し、遊んでいる途中なら曲を始める。

// JavaScriptとしては：typeof game!== "undefined" は
// 「game という箱がもう用意されているか」を調べる判定。
//!== は「同じではない」という比べ方。=== は「同じかどうか」を
// 比べる記号で、=（入れる）とはまったくの別物だよ。
function unlockAudio() {
  if (ensureAudio() && audioCtx && !audioCtx.__stateWatch) {
    audioCtx.__stateWatch = true;
    audioCtx.addEventListener("statechange", () => {
      // interrupted（インタラプテッド）は「途中で止められた」
      // という意味の英語。電話がかかってきたり、別のアプリに
      // 移ったりすると、音の道具が止められてしまうことがある。
      // statechange は「音の状態が変わった」という出来事
      // （イベント）。その合図を受けたら、もう一度 resume
      // （レジューム＝再開する）して音を戻そうとしている。
      // Scratchでいう『○○のとき』のブロックに近い考え方だよ。
      if (audioCtx.state !== "running" && soundOn && !document.hidden) {
        const r = audioCtx.resume();
        if (r && r.catch) r.catch(() => {});
      }
    });
  }
  if (ensureAudio() && soundOn
      && typeof game !== "undefined"
      && game.state === "play" && !bgm.playing) {
    startBgm(currentBgmMode());
  }
}

window.addEventListener("pointerdown", unlockAudio);
window.addEventListener("touchend", unlockAudio);
window.addEventListener("click", unlockAudio);
window.addEventListener("keydown", unlockAudio);
window.addEventListener("pageshow", unlockAudio);
window.addEventListener("focus", unlockAudio);

// タブを離れて戻ってきたとき、音を再開するためのイベント予約。
document.addEventListener("visibilitychange", () => {
  if (!document.hidden && soundOn) unlockAudio();
});

// 音のオン／オフボタン
// 音のオン／オフボタン。JavaScriptとしては：
// localStorage は、ブラウザに小さなメモを残す仕組み。
// 次に開いたときも、音の設定を覚えていられる。
// 三項演算子で、soundOn が本当なら "♪ おと ON" の文字を選ぶ。
const soundBtn = document.getElementById("btnSound");

function refreshSoundBtn() {
  soundBtn.textContent = soundOn ? "♪ おと ON" : "♪ おと OFF";
  soundBtn.setAttribute("aria-pressed", soundOn ? "true" : "false");
  soundBtn.classList.toggle("off", !soundOn);
}

soundBtn.addEventListener("click", e => {
  e.preventDefault();
  soundOn = !soundOn;

  try {
    localStorage.setItem("kenshi-sound-v2", soundOn ? "on" : "off");
  } catch (err) { /* 続く */ }
  refreshSoundBtn();

  if (soundOn) {
    ensureAudio();
    if (masterGain) masterGain.gain.setTargetAtTime(0.9, audioCtx.currentTime, 0.03);

    if (game.state === "play" && !bgm.playing) {
      startBgm(currentBgmMode());
    }

    playSound("jump");
  } else if (masterGain) {
    masterGain.gain.setTargetAtTime(0, audioCtx.currentTime, 0.03);
    stopBgm();
  }
});
refreshSoundBtn();

// --- 音を作る部品 ---
// tone：1つの音（波）を作って鳴らす部品の関数。
// 引数は、音の高さ・終わりの高さ・長さ・波の形・大きさ・鳴らす時刻など。

// JavaScriptとしては：
// 引数に何も渡されなかったときは undefined になるので、
// when || audioCtx.currentTime のように || で代わりを用意する。
// 関数の中で作った箱（const osc など）は、その関数の中だけで使える。

// このゲームでは：剣の音もジャンプの音も、全部この部品の組み合わせ。
function tone(freq, freqEnd, dur, type, vol, when, dest, filterFreq) {
  if (!audioCtx) return;
  const t = when || audioCtx.currentTime;
  const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
  osc.type = type || "sine";
  osc.frequency.setValueAtTime(Math.max(freq, 1), t);

  if (freqEnd && freqEnd !== freq) {
    osc.frequency.exponentialRampToValueAtTime(Math.max(freqEnd, 1), t + dur);
  }

  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(vol, t + 0.008);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);

  if (filterFreq) {
    const f = audioCtx.createBiquadFilter();
    f.type = "lowpass";
    f.frequency.value = filterFreq;
    osc.connect(f).connect(g);
  } else {
    osc.connect(g);
  }

  g.connect(dest || sfxGain);
  osc.start(t);
  osc.stop(t + dur + 0.05);
}

// noiseHit：ざーっというノイズの音を作る部品。
// 剣の風切り・打撃・雷のような、音程のはっきりしない音に使う。

// JavaScriptとしては：for 文は繰り返しの命令。
// for (let i = 0; i < d.length; i++) は、i を0から1ずつ増やしながら、
// 配列の長さ（length）に届くまで中身を繰り返す、という意味。
// i++ は「i に1を足す」の短い書き方。
function noiseHit(dur, vol, when, filterType, freqFrom, freqTo, q) {
  if (!audioCtx || !noiseBuffer) return;
  const t = when || audioCtx.currentTime;
  const src = audioCtx.createBufferSource();
  src.buffer = noiseBuffer;
  src.loop = true;
  src.playbackRate.value = 0.85 + Math.random() * 0.3;
  const f = audioCtx.createBiquadFilter();
  f.type = filterType || "bandpass";
  f.frequency.setValueAtTime(freqFrom, t);

  if (freqTo && freqTo !== freqFrom) {
    f.frequency.exponentialRampToValueAtTime(Math.max(freqTo, 20), t + dur);
  }

  f.Q.value = q || 1;
  const g = audioCtx.createGain();
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(vol, t + 0.006);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  src.connect(f).connect(g).connect(sfxGain);
  src.start(t, Math.random() * 0.5);
  src.stop(t + dur + 0.05);
}

// midiHz：音の高さの番号（MIDI番号）を、実際の周波数に変える関数。

// JavaScriptとしては：引数が1つで戻り値も1つの短い関数は、
// const 名前 = 引数 => 計算; と1行で書ける（アロー関数）。
// Math.pow は「何乗か」を計算する関数。
const midiHz = m => 440 * Math.pow(2, (m - 69) / 12);

// noteSeq：音の並びを順番に鳴らす関数。ファンファーレなどに使う。

// JavaScriptとしては：notes.forEach は、配列の中身1つ1つについて
// 順番に命令を実行する仕組み。for 文の仲間だよ。
// (m, i) は「中身」と「番号」の2つの引数を受け取るという意味。
function noteSeq(notes, step, type, vol, durMul) {
  if (!audioCtx) return;
  const t0 = audioCtx.currentTime;
  notes.forEach((m, i) => {
    if (m) tone(midiHz(m), midiHz(m), step * (durMul || 1.6), type, vol, t0 + i * step);
  });
}

// --- 効果音 ---
// playSound：効果音を鳴らす関数。引数 kind の文字で音の種類を選ぶ。

// JavaScriptとしては：
// switch は、値によって行き先を分ける命令。case "swing": は
// 「kind が "swing" と同じならここから」という意味で、
// break でその分かれ道を終わらせる。if をたくさん並べる代わりだよ。
// if (!soundOn ||!ensureAudio()) return; は、音がオフか、
// 音の道具が作れないときは、何もせずに帰る、という判定。
// return は「ここで関数を終わらせる」命令でもある。

// このゲームでは：

// case を1つ増やせば、新しい効果音の種類を増やせる。
// つぎにやりたくなったら：音を自分のものにする
// Scratchでいう『音を鳴らす』：ただし音のファイルではなく、コードで音を作っている。
function playSound(kind) {
  if (!soundOn || !ensureAudio()) return;

  try {
    const t = audioCtx.currentTime;
    const vary = 0.94 + Math.random() * 0.12;

    // 毎回少しだけ高さを変えて単調さを消す
    switch (kind) {
      case "swing": // 剣の風切り：ノイズの帯域を上から下へ
        noiseHit(0.16, 0.16, t, "bandpass", 2600 * vary, 480, 1.4);
        tone(880 * vary, 300, 0.12, "triangle", 0.03, t);
        break;

      case "hit": // 命中：打撃の芯＋斬撃のノイズ
        tone(190 * vary, 70, 0.11, "square", 0.14, t, sfxGain, 900);
        noiseHit(0.09, 0.13, t, "bandpass", 1500 * vary, 500, 0.9);
        break;

      case "crit": // クリティカル：命中＋きらめく金属音
        tone(220, 80, 0.13, "square", 0.16, t, sfxGain, 1100);
        noiseHit(0.12, 0.15, t, "bandpass", 2200, 700, 1);
        [1568, 2093, 2637].forEach((f, i) =>
          tone(f, f, 0.22, "sine", 0.07, t + i * 0.045));
        break;

      case "kill": // 撃破：ぽんっと弾けて上がる
        tone(420 * vary, 90, 0.16, "sine", 0.2, t);
        noiseHit(0.18, 0.1, t, "lowpass", 1600, 300, 0.7);
        noteSeq([72, 76, 79], 0.055, "triangle", 0.07, 2.2);
        break;

      case "jump":
        tone(320, 720, 0.16, "sine", 0.1, t);
        tone(640, 1440, 0.14, "triangle", 0.035, t);
        break;

      case "hurt": // 被ダメージ：下がる音＋打撃
        tone(300, 110, 0.22, "square", 0.13, t, sfxGain, 1000);
        noiseHit(0.14, 0.1, t, "lowpass", 900, 200, 0.8);
        break;

      case "magic": // 雷：バリッという放電＋低い轟き
        noiseHit(0.5, 0.22, t, "highpass", 2400, 900, 0.6);
        noiseHit(0.85, 0.2, t + 0.03, "lowpass", 700, 60, 0.6);
        tone(1400, 90, 0.55, "sawtooth", 0.07, t, sfxGain, 2600);
        tone(70, 38, 0.8, "sine", 0.22, t + 0.02);
        break;

      case "fire": // 炎：燃え上がるノイズ＋低い唸り
        noiseHit(0.55, 0.2, t, "lowpass", 1800, 240, 0.7);
        tone(160, 60, 0.5, "sawtooth", 0.09, t, sfxGain, 600);
        tone(520, 180, 0.35, "triangle", 0.06, t + 0.05);
        break;

      case "ice": // 氷：きらきらした高い音が凍っていく
        [2093, 2637, 3136, 4186].forEach((f, i) =>
          tone(f, f * 0.82, 0.34, "sine", 0.075, t + i * 0.07));
        noiseHit(0.4, 0.07, t, "highpass", 5200, 3400, 0.8);
        break;

      case "heal": // 回復：やさしく上がる3音
        noteSeq([72, 76, 79], 0.09, "sine", 0.09, 2.4);
        break;

      case "boss": // ボス出現：低い金管風の2音＋太鼓
        [38, 38, 45].forEach((m, i) => {
          tone(midiHz(m), midiHz(m), 0.42, "sawtooth", 0.13, t + i * 0.24, sfxGain, 750);
          tone(midiHz(m + 12), midiHz(m + 12), 0.42, "square", 0.04, t + i * 0.24, sfxGain, 900);
        });
        tone(90, 42, 0.5, "sine", 0.26, t);
        tone(90, 42, 0.6, "sine", 0.26, t + 0.48);
        break;

      case "clear": // クリアのファンファーレ
        noteSeq([72, 76, 79, 84, 79, 84], 0.13, "triangle", 0.12, 2.4);
        [60, 64, 67].forEach(m => tone(midiHz(m), midiHz(m), 0.9, "triangle", 0.05, t + 0.65));
        break;

      case "gameover": // ゲームオーバー：沈んでいく4音
        noteSeq([67, 64, 60, 55], 0.26, "triangle", 0.11, 1.9);
        tone(98, 49, 1.2, "sine", 0.1, t + 0.5);
        break;
    }
  } catch (e) { /* 音が出なくてもゲームは続く */ }
}

// --- BGM（ステップシーケンサー）---
// 8分音符64個＝8小節のループ。タイマーは「少し先まで予約する」役だけにして、
// 実際の発音時刻は音の時計（currentTime）で決めるのでリズムがずれない。
// SONGS：曲のデータ。オブジェクトの中に、曲ごとのオブジェクトが入っている。

// JavaScriptとしては：melody の配列は、8分音符64個分の音の番号。
// 0 は「休み」という、このゲームでの約束。roots はベースの音、
// chords は和音の音の並び。bpm は曲の速さ（1分間の拍の数）。

// このゲームでは：数字を変えるとメロディが変わる。作曲の入口だよ。
const SONGS = {
  field2: { // ステージ2（夕焼け）：少し速く、調を上げて音色を変える
    bpm: 140, transpose: 2, melodyType: "square", melodyVol: 0.045, bassType: "triangle",
    roots: [48, 43, 45, 41, 48, 43, 41, 43],
    chords: [[60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65],
             [60, 64, 67], [59, 62, 67], [57, 60, 65], [59, 62, 67]],
    melody: [76,0,79,0,84,0,79,76, 74,0,71,0,74,0,79,0,
             76,0,81,0,79,76,74,0, 77,0,76,74,72,0,0,0,
             76,0,79,0,84,0,86,84, 83,0,79,0,81,79,76,74,
             77,0,81,0,79,77,76,74, 79,0,74,0,71,0,0,0],
    drums: "march",
  },

  field3: { // ステージ3（夜の城）：さらに速く、調を下げて緊張感を出す
    bpm: 148, transpose: -3, melodyType: "sawtooth", melodyVol: 0.04, bassType: "square",
    roots: [48, 43, 45, 41, 48, 43, 41, 43],
    chords: [[60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65],
             [60, 64, 67], [59, 62, 67], [57, 60, 65], [59, 62, 67]],
    melody: [76,0,79,0,84,0,79,76, 74,0,71,0,74,0,79,0,
             76,0,81,0,79,76,74,0, 77,0,76,74,72,0,0,0,
             76,0,79,0,84,0,86,84, 83,0,79,0,81,79,76,74,
             77,0,81,0,79,77,76,74, 79,0,74,0,71,0,0,0],
    drums: "drive",
  },

  field: { // 冒険の曲：明るい長調、C→G→Am→F の循環
    bpm: 132, melodyType: "triangle", melodyVol: 0.11, bassType: "triangle",
    roots: [48, 43, 45, 41, 48, 43, 41, 43],
    chords: [[60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65],
             [60, 64, 67], [59, 62, 67], [57, 60, 65], [59, 62, 67]],
    melody: [76,0,79,0,84,0,79,76, 74,0,71,0,74,0,79,0,
             76,0,81,0,79,76,74,0, 77,0,76,74,72,0,0,0,
             76,0,79,0,84,0,86,84, 83,0,79,0,81,79,76,74,
             77,0,81,0,79,77,76,74, 79,0,74,0,71,0,0,0],
    drums: "march",
  },

  boss: { // ボスの曲：短調で速く、ベースが刻む
    bpm: 156, melodyType: "sawtooth", melodyVol: 0.055, bassType: "square",
    roots: [38, 38, 46, 45, 38, 38, 46, 45],
    chords: [[62, 65, 69], [62, 65, 69], [58, 62, 65], [57, 61, 64],
             [62, 65, 69], [62, 65, 69], [58, 62, 65], [57, 61, 64]],
    melody: [74,0,74,77,76,74,73,74, 74,0,74,77,81,79,77,76,
             77,0,77,81,79,77,76,74, 76,0,73,0,69,0,73,0,
             74,0,74,77,76,74,73,74, 86,0,84,81,79,77,76,74,
             77,0,81,0,79,77,76,74, 73,0,76,0,74,0,0,0],
    drums: "drive",
  },
};

const bgm = {
  playing: false, mode: "field", step: 0, nextTime: 0, timer: null };

// scheduleStep：曲の1ステップ（8分音符1個分）の音を予約する関数。

// JavaScriptとしては：
// step % 8 の % は「割った余り」。64ステップの中で、今が小節の
// 何番目かを求めている。Math.floor は小数点以下を切り捨てる関数。
// inBar % 2 === 0 は「偶数かどうか」の判定。=== は比べる記号。

// このゲームでは：メロディ・ベース・和音・リズムを重ねて曲にする。
function scheduleStep(step, t) {
  const song = SONGS[bgm.mode];
  const bar = Math.floor(step / 8), inBar = step % 8;
  const stepDur = 60 / song.bpm / 2;
  const tr = song.transpose || 0;
  const mel = song.melody[step];

  if (mel) {
    tone(midiHz(mel + tr), midiHz(mel + tr), stepDur * 1.7, song.melodyType,
         song.melodyVol, t, musicGain, bgm.mode === "boss" ? 2400 : 5200);
  }

  // ベース：小節の頭と裏で根音と5度を交互に（ボスは8分で刻む）
  const root = song.roots[bar] + tr;

  if (bgm.mode === "boss") {
    const m = root + (inBar % 2 ? 12 : 0);
    tone(midiHz(m), midiHz(m), stepDur * 0.92, song.bassType, 0.055, t, musicGain, 700);
  } else if (inBar % 2 === 0) {
    const m = root + [0, 7, 12, 7][inBar / 2];
    tone(midiHz(m), midiHz(m), stepDur * 1.8, song.bassType, 0.1, t, musicGain, 900);
  }

  // 和音のアルペジオ（裏拍で小さく）
  if (inBar % 2 === 1) {
    const chord = song.chords[bar];
    const m = chord[Math.floor(inBar / 2) % chord.length] + tr;
    tone(midiHz(m), midiHz(m), stepDur * 1.4, "triangle", 0.032, t, musicGain, 3200);
  }

  // リズム：キック／スネア／ハットを合成
  if (inBar === 0 || inBar === 4) tone(130, 45, 0.13, "sine", 0.16, t, musicGain);

  if (inBar === 2 || inBar === 6) {
    // スネアはノイズだが、音楽側の出口へ流すため専用に作る
    const src = audioCtx.createBufferSource();
    src.buffer = noiseBuffer;
    src.loop = true;
    const f = audioCtx.createBiquadFilter();
    f.type = "bandpass";
    f.frequency.value = 1800;
    f.Q.value = 0.8;
    const g = audioCtx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(song.drums === "drive" ? 0.075 : 0.045, t + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.11);
    src.connect(f).connect(g).connect(musicGain);
    src.start(t, Math.random() * 0.5);
    src.stop(t + 0.16);
  }

  if (inBar % 2 === 1) {
    const src = audioCtx.createBufferSource();
    src.buffer = noiseBuffer;
    src.loop = true;
    const f = audioCtx.createBiquadFilter();
    f.type = "highpass";
    f.frequency.value = 7000;
    const g = audioCtx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.018, t + 0.003);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.045);
    src.connect(f).connect(g).connect(musicGain);
    src.start(t, Math.random() * 0.5);
    src.stop(t + 0.08);
  }
}

// bgmScheduler：少し先までの音を、まとめて予約する係。

// JavaScriptとしては：while は「条件が本当の間、繰り返す」命令。
// for と違い、回数が決まっていない繰り返しに使う。

// このゲームでは：タイマーの少しの遅れでリズムがずれないように、
// 音の時計（currentTime）を基準にしている。
function bgmScheduler() {
  if (!bgm.playing || !audioCtx) return;

  // タブを離れて戻ったとき、過去の音を一気に鳴らさない
  if (bgm.nextTime < audioCtx.currentTime - 0.1) bgm.nextTime = audioCtx.currentTime + 0.05;

  while (bgm.nextTime < audioCtx.currentTime + 0.14) {
    scheduleStep(bgm.step, bgm.nextTime);
    bgm.nextTime += 60 / SONGS[bgm.mode].bpm / 2;
    bgm.step = (bgm.step + 1) % 64;
  }
}

// startBgm：曲を始める関数。すでに鳴っていたら何もしない判定がある。

// JavaScriptとしては：setInterval は「決まった間隔で繰り返し呼ぶ」
// 予約。1000分の25秒ごとに bgmScheduler を呼んでいる。
function startBgm(mode) {
  if (!soundOn || !ensureAudio()) return;
  bgm.mode = mode || "field";
  if (bgm.playing) return;
  bgm.playing = true;
  bgm.step = 0;
  bgm.nextTime = audioCtx.currentTime + 0.06;
  if (musicGain) musicGain.gain.setTargetAtTime(0.5, audioCtx.currentTime, 0.05);
  bgmScheduler();
  bgm.timer = setInterval(bgmScheduler, 25);
}

// setBgmMode：曲調を切り替える関数。同じ曲なら何もしない。

// このゲームでは：ボスが出たときにボスの曲へ切り替える。
function setBgmMode(mode) { // ボス出現などで曲調を切り替える
  if (bgm.mode === mode) return;
  bgm.mode = mode;
  bgm.step = 0;
  if (bgm.playing && audioCtx) bgm.nextTime = Math.max(bgm.nextTime, audioCtx.currentTime + 0.03);
}

// stopBgm：曲を止める関数。JavaScriptとしては：clearInterval で
// 繰り返しの予約を取り消す。予約を消し忘れると、止めたはずの
// 命令が動き続けてしまうので、大事な後片付けだよ。
function stopBgm() {
  bgm.playing = false;

  if (bgm.timer) {
    clearInterval(bgm.timer);
  bgm.timer = null;
  }

  if (musicGain && audioCtx) musicGain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.04);
}

// audioState：音の今の状態をオブジェクトで返す関数。動作確認用。

// JavaScriptとしては：{ on: soundOn,...} のように、その場で
// オブジェクトを作って return できる。
function audioState() { // テスト用の入口
  return { on: soundOn, ctx: audioCtx ? audioCtx.state : "none",
           bgm: bgm.playing, mode: bgm.mode, step: bgm.step,
           master: masterGain ? masterGain.gain.value : null,
           session: (navigator.audioSession && navigator.audioSession.type) || "none" };
}

// ================================================================
// つぎにやりたくなったら：武器と動き
// 入力の担当：キーとボタンの状態を、keys というオブジェクトに集める。

// JavaScriptとしては：
// keys.left のように、プロパティで「左が押されているか」を覚える。
// 値は true（本当＝押されている）か false（うそ＝押されていない）。
// これは「本当／うそ」という値の種類を、押されているかどうかの
// 表現に使っている、というこのゲームでの使い方だよ。

// このゲームでは：
// 新しいボタンやキーを
// 足すなら、keys・keyMap・bindButton の3か所が入口。
// ================================================================
// ---------- 入力 ----------
const keys = { left:false, right:false, jump:false, atk:false,
               p2left:false, p2right:false, p2jump:false, p2atk:false };

// 素早く押して離しても反応するように、押した瞬間を覚えておく
// queued：素早く押して離しても反応するように、「押した瞬間」を覚える箱。
// 押されている間ずっと本当になる keys とは、役割が違うよ。
const queued = {
  jump:false, atk:false, p2jump:false, p2atk:false };

// keyMap：キーの名前と、keys のプロパティ名の対応表（オブジェクト）。

// JavaScriptとしては：keyMap[e.key] のように、[] の中に文字を入れて
// プロパティを取り出すこともできる。名前が決まっていないときに使う。
const keyMap = { ArrowLeft:"left", ArrowRight:"right", ArrowUp:"jump", " ":"atk",
                 a:"p2left", A:"p2left", d:"p2right", D:"p2right",
                 w:"p2jump", W:"p2jump", f:"p2atk", F:"p2atk" };

// キーが押されたときのイベント。JavaScriptとしては：
// e は「起きた出来事の情報」が入ったオブジェクトで、e.key が
// 押されたキーの名前。e.repeat は押しっぱなしの繰り返しかどうか。
// e.preventDefault() は、ブラウザのいつもの動き（画面のスクロール等）
// を止める命令。

// このゲームでは：Z・X・C・Vキー（1・2・3・4キーでも同じ）で、
// 雷・火・氷・回復の魔法をそのまま使う。選んでから使う形ではない。
// Scratchでいう『○○キーが押されたとき』：出来事（イベント）を予約しておく書き方。
window.addEventListener("keydown", e => {
  const k = e.key.toLowerCase();
  if (k === "z" || e.key === "1") castMagicIndex(0);       // Z / 1：雷
  else if (k === "x" || e.key === "2") castMagicIndex(1);  // X / 2：火
  else if (k === "c" || e.key === "3") castMagicIndex(2);  // C / 3：氷
  else if (k === "v" || e.key === "4") castMagicIndex(3);  // V / 4：回復
  if (keyMap[e.key]) {
    keys[keyMap[e.key]] = true;
    if (!e.repeat && queued[keyMap[e.key]] !== undefined) queued[keyMap[e.key]] = true;
    e.preventDefault();
  }
});

// キーが離されたときのイベント。keys の値を false に戻す。
// これを忘れると、離したのに動き続けてしまう。
window.addEventListener("keyup", e => {
  if (keyMap[e.key]) {
    keys[keyMap[e.key]] = false;
  e.preventDefault();
  }
});

// スマホで横ボタンを押しながら攻撃しても、画面が拡大しないようにする。
// iPhoneのSafariは viewport の user-scalable=no を無視することがあるため、
// CSSの touch-action: none に加えて、ピンチの合図（gesturestart等）と
// ダブルタップ（dblclick）もここで止める。2本指の同時押し自体は止めない。
for (const ev of ["gesturestart", "gesturechange", "gestureend"]) {
  document.addEventListener(ev, e => e.preventDefault(), { passive: false });
}
document.addEventListener("dblclick", e => e.preventDefault(), { passive: false });
document.addEventListener("touchmove", e => e.preventDefault(), { passive: false });

// bindButton：画面のボタンと keys をつなぐ関数。

// JavaScriptとしては：
// const on = e => {...}; のように、関数を箱に入れておいて、
// addEventListener で「触られたらこの関数」と予約できる。
// pointerdown は触れた瞬間、pointerup は離した瞬間、
// pointerleave は指がボタンの外へ出た瞬間、pointercancel は
// 触る操作が取り消された瞬間。全部に備えると押しっぱなしにならない。
function bindButton(id, key) {
  const el = document.getElementById(id);
  const on = e => {
    keys[key] = true;
                    if (queued[key] !== undefined) queued[key] = true;
                    el.classList.add("on");
                    e.preventDefault();
                    };

  const off = e => {
    keys[key] = false;
  el.classList.remove("on");
  e.preventDefault();
  };

  el.addEventListener("pointerdown", on);
  el.addEventListener("pointerup", off);
  el.addEventListener("pointerleave", off);
  el.addEventListener("pointercancel", off);
}

bindButton("btnLeft","left");
bindButton("btnRight","right");
bindButton("btnJump","jump");
bindButton("btnAtk","atk");
bindButton("btnP2Left","p2left");
bindButton("btnP2Right","p2right");
bindButton("btnP2Jump","p2jump");
bindButton("btnP2Atk","p2atk");

// 魔法の絵のボタン4つに、同じ予約を繰り返し付ける。押すとその魔法が出る。

// JavaScriptとしては：let i は後から増やしていくので let を使う。
// const では増やせない。ここが const と let の使い分けだよ。
for (let i = 0; i < MAGICS.length; i++) {
  const el = document.getElementById("btnSel" + ["Thunder", "Fire", "Ice", "Heal"][i]);
  el.addEventListener("pointerdown", e => {
    castMagicIndex(i);
  e.preventDefault();
  });
}

if (MODE === "versus") {
  // 対戦モードのときだけ、2Pのボタンを出し、魔法のボタンを隠す判定。

  // JavaScriptとしては：querySelectorAll は、条件に合う部品を全部集める
  // 関数。forEach で1つ1つに同じ命令をする。
  document.querySelectorAll(".p2btn").forEach(el => el.style.display = "flex");
  document.querySelectorAll(".magicSel").forEach(el => el.style.display = "none");
}

// ================================================================
// つぎにやりたくなったら：自分のスプライト
// スプライトの担当：sprites フォルダの絵を読み込む。

// JavaScriptとしては：new Image() で絵の入れ物を作り、src に
// ファイル名を入れると、ブラウザがそのファイルを読みに行く。
// 読み込みには時間がかかるので、終わるまではコードの絵が出る。

// このゲームでは：
// 同じファイル名で
// 自分の絵を置けば、ここが読みに行って差し替わる。
// ================================================================
// ---------- スプライト画像の読み込み ----------
// spritesフォルダの画像を使う。読み込めるまではコードで描いた絵が出る。
// 主人公のポーズ名の配列。この名前とファイル名が対応している。
// 例："idle" → sprites/hero-idle.png
const SPRITE_POSES = ["idle", "run1", "run2", "jump", "attack", "attack2", "attack3", "hurt", "magic"];
const spriteImages = {};

// loadSprite：絵を1枚読みに行く関数。引数は、覚える名前とファイル名。

// JavaScriptとしては：spriteImages[key] = img; で、オブジェクトに
// 後からプロパティを足している。const の箱でも中身は足せる例だよ。
function loadSprite(key, src) {
  const img = new Image();
  img.src = src;
  spriteImages[key] = img;
}

for (const pose of SPRITE_POSES) loadSprite("hero-" + pose, "sprites/hero-" + pose + ".png");
loadSprite("slime", "sprites/slime.png");
loadSprite("fast", "sprites/fast-slime.png");
loadSprite("boss", "sprites/boss.png");
loadSprite("boss2", "sprites/boss2.png");
loadSprite("boss3", "sprites/boss3.png");

// 魔法エフェクトの絵（任意）：sprites/magic-thunder.png 等を置くと魔法にその絵が使われる。
// 絵が無ければ読み込めないだけで、今までのエフェクトのまま壊れない。
loadSprite("magic-thunder", "sprites/magic-thunder.png");
loadSprite("magic-fire", "sprites/magic-fire.png");
loadSprite("magic-ice", "sprites/magic-ice.png");

// drawMagicSprite：魔法の絵があれば描く関数。描けたら true を返す。

// JavaScriptとしては：戻り値が true / false の関数は、
// 「できたかどうか」を呼び出し側に伝えるのによく使われる。
function drawMagicSprite(id, x, y, size) {
  if (!spriteReady(id)) return false;
  ctx.drawImage(spriteImages[id], x - size / 2, y - size / 2, size, size);
  game.magicSpriteDrawn = (game.magicSpriteDrawn || 0) + 1;
  return true;
}

// spriteReady：絵が読み込み終わって使えるかどうかを判定する関数。

// JavaScriptとしては：
// && は「そして」。全部が本当のときだけ本当になる。
//!! は、値を true / false のどちらかにそろえる書き方。
// img.complete は読み込みが終わったか、naturalWidth は絵の横幅。
// ファイルが無いと横幅が0になるので、それで見分けている。
function spriteReady(key) {
  const img = spriteImages[key];
  return !!(img && img.complete && img.naturalWidth > 0);
}

// ================================================================
// ゲームの状態の担当：今どうなっているかを覚えておく場所。

// JavaScriptとしては：状態はオブジェクトのプロパティに集めてある。
// プロパティを書きかえることで、ゲームが進んでいく。

// このゲームでは：
// 新しい敵は、まず
// ENEMY_TYPES にカードを1枚足すところから。動きは update の中。
// 点数やタイムを覚える
// プロパティを game に足し、drawHUD で表示するのが入口。
// ================================================================
// ---------- ゲームの状態 ----------
// ENEMY_TYPES：敵の種類ごとの設定カード。
// hp は体力、speedMul は速さの倍率、scale は大きさ、
// color と dark はコードで描くときの色、touch は触れたときのダメージ。

// JavaScriptとしては：オブジェクトの中にオブジェクトが並んでいる。
// ENEMY_TYPES.slime.hp のように、点をたどって取り出す。
// つぎにやりたくなったら：敵の種類を増やす
const ENEMY_TYPES = {
  slime: { hp: 90,  speedMul: 1.0, scale: 0.78, color: "#57cc5e", dark: "#2e8b3a", touch: 9 },
  fast:  { hp: 50,  speedMul: 1.5, scale: 0.58, color: "#ff9f2e", dark: "#c96a00", touch: 8 },
  boss:  { hp: 1100, speedMul: 0.5, scale: 2.05, color: "#b04df0", dark: "#6d1fa8", touch: 18 },
  boss2: { hp: 1600, speedMul: 0.7,  scale: 2.05, color: "#ee5428", dark: "#a02414", touch: 20 },
  boss3: { hp: 5000, speedMul: 0.45, scale: 2.35, color: "#604e96", dark: "#302058", touch: 22 },
};

// isBoss：敵がボスかどうかを判定する関数。

// JavaScriptとしては：|| は「または」。どれか1つでも本当なら本当。
// e.kind === "boss" は「種類の文字が boss と同じかどうか」の判定。
// =（入れる）ではなく ===（比べる）を使っていることに注目。
const isBoss = e => e.kind === "boss" || e.kind === "boss2" || e.kind === "boss3";

// makeHero：主人公1人分の状態オブジェクトを作って返す関数。

// JavaScriptとしては：return {...} で、その場で作った
// オブジェクトを戻り値として返している。
// look のように、名前だけ書くと look: look と同じ意味になる
// （短い書き方）。

// このゲームでは：1Pと2Pで同じ関数を使い回す。対戦モードの秘密はこれ。
// hp と maxHp を分けてあるのは、減った体力と満タンを比べるため。
// swing は剣を振っている残り時間、cooldown は次に振れるまでの待ち時間、
// invuln は当たった直後の無敵時間、hurt はやられポーズの残り時間。
function makeHero(look, x, dir) {
  const hp = Math.round(settingNum("heroHp", 100, 1, 9999));
  return { look, x, y: GROUND_Y, vx: 0, vy: 0, dir, hp, maxHp: hp, magicPose: 0,
           onGround: true, swing: 0, swingId: 0, cooldown: 0, hurt: 0, invuln: 0,
           runTime: 0, dead: false, jumpHeld: false, atkHeld: false, jumpCount: 0,
           atkStep: 0, atkStepTimer: 0, swingDur: 0.22, lunge: 0 };
}

// game：ゲーム全体の今の状態。ここが一番大事な覚え場所だよ。
// state は "title"（タイトル）・"play"（遊んでいる）・
// "over"（ゲームオーバー）・"clear"（クリア）の文字で表す約束。
// enemies・particles・dmgTexts・clouds・projectiles は配列で、
// 敵・粒・ダメージの数字・雲・魔法の弾が、それぞれ並んで入る。
// kills は今のステージで倒した数、totalKills は全部の合計、
// combo は連続で倒した数、magic は魔法ゲージ（0〜100）。
// lightning・flame・iceFx は、魔法のエフェクトが残っている時間。
// bossSpawned はボスが出たか、bossDefeated は倒したか、
// stageClearing は次のステージへ移る途中かどうか。
// message と messageTimer は、画面の真ん中に出る言葉とその残り時間。
// shake は画面の揺れの強さ、winner は対戦の勝者の名前。
// つぎにやりたくなったら：スコアと記録
const game = {
  state: "title", // title / play / over / clear
  time: 0, hero: makeHero(HERO, 300, 1), hero2: makeHero(HERO2, 660, -1),
  enemies: [], particles: [], dmgTexts: [], clouds: [],
  kills: 0, combo: 0, comboTimer: 0,
  magic: 0, lightning: 0, magicIndex: 0,
  flame: 0, flameDir: 1, flameSize: 1, flameRange: 300,
  iceFx: 0, boltCount: 3, healFx: 0, pendingMagic: null,
  spawnTimer: 0, bossSpawned: false, bossDefeated: false,
  stage: 1, totalKills: 0, stageClearing: false, projectiles: [],
  message: "", messageTimer: 0, shake: 0, winner: "",
};

// 雲を7つ、ランダムな場所に作って配列に入れる繰り返し。

// JavaScriptとしては：配列の push は、最後にものを足す命令。
// Math.random() は0以上1未満の数を返すので、× W で画面の横幅の
// 中のどこか、という場所になる。
for (let i = 0; i < 7; i++) {
  game.clouds.push({
    x: Math.random() * W,
    y: 30 + Math.random() * 110,
    s: 0.6 + Math.random() * 0.9,
  });
}

// 最初に雷（番号0）を選んだ状態にしておく。関数の呼び出しは、
// 名前に () を付け、引数を中に入れる。
selectMagic(0);

// 最初の魔法（雷）を選んだ状態にする
// showMessage：画面の真ん中に言葉を出す関数。
// 引数は、出したい文字と、出しておく秒数。

// JavaScriptとしては：sec || 1.6 は、秒数が渡されなかったときに
// 1.6秒を代わりに使う、という || の使い方。
function showMessage(text, sec) {
  game.message = text;
  game.messageTimer = sec || 1.6;
}

// startGame：ゲームを最初（または指定のステージ）から始める関数。

// JavaScriptとしては：
// Math.min(Math.max(...)) で、ステージ番号を1〜3の範囲に収める。
// 配列やオブジェクトを空っぽの [] や新しいものに替えることで、
// 前のゲームの残りを消している。

// このゲームでは：体力・敵・ゲージなどを全部初期値に戻す。
// ステージの始まりにセリフを
// 出すなら、ここで showMessage を呼ぶのが入口。
// つぎにやりたくなったら：物語
function startGame(fromStage) {
  game.stage = Math.min(Math.max(fromStage || 1, 1), 3);
  if (game.stage === 1) game.totalKills = 0;
  game.state = "play";
  game.time = 0;
  game.hero = makeHero(HERO, 300, 1);
  game.hero2 = makeHero(HERO2, 660, -1);
  game.enemies = [];
  game.particles = [];
  game.dmgTexts = [];
  game.kills = 0;
  game.combo = 0;
  game.comboTimer = 0;
  game.magic = 0;
  game.lightning = 0;
  game.flame = 0;
  game.iceFx = 0;
  game.healFx = 0;
  game.pendingMagic = null;
  game.spawnTimer = 0.4;
  game.bossSpawned = false;
  game.bossDefeated = false;
  game.stageClearing = false;
  game.projectiles = [];
  game.message = "";
  game.messageTimer = 0;
  game.shake = 0;
  game.winner = "";
  document.getElementById("overlay").classList.add("hidden");
  startBgm(stageCfg().bgm);
  if (MODE === "versus") showMessage(HERO.name + " VS " + HERO2.name + "！", 2);
  else showMessage("ステージ" + game.stage + "「" + stageCfg().name + "」", 2.2);
}

// ステージクリア → 次のステージへ（最後なら全クリア）
// advanceStage：ステージクリア後に、次のステージへ進む関数。

// JavaScriptとしては：
// if (game.state!== "play" || game.stageClearing) return; は、
// 遊んでいる最中でないときや、すでに移動中のときは帰る、という判定。
// 二重に進んでしまわないための守りだよ。
// setTimeout は「何ミリ秒か待ってから、この命令を実行して」という予約。
// 待っている間に状態が変わるかもしれないので、中でもう一度判定する。

// このゲームでは：最後のステージなら全クリア画面、そうでなければ
// クリア画面で止まって、「つぎのステージへ」ボタンを押したら進む。
// 魔法ゲージだけは持ち越す約束になっている。
function advanceStage() {
  if (game.state !== "play" || game.stageClearing) return;
  game.stageClearing = true;
  const cleared = game.stage;
  setTimeout(() => {
    if (game.state !== "play") return;

    if (cleared >= 3) {
      endGame(true, "魔王スライムを たおした！ " + HERO.name + " の 全クリアだ！🎉<br>" +
        "3つのステージを ぜんぶ制覇！　たおした数：合計" + game.totalKills + "体");
      return;
    }

    // すぐ次のステージを始めず、クリア画面で止まる。
    // 「つぎのステージへ」ボタンを押したら進むよ。
    // 魔法ゲージは持ち越すので、覚えておく。
    game.state = "stageclear";
    game.pendingStage = cleared + 1;
    game.keepMagic = game.magic;
    const next = STAGES[cleared];
    const ov = document.getElementById("overlay");
    // タイトル画面だけの部品（操作説明・ダウンロード）は隠す。
    // classList.add("hidden") は「隠す」という名前札を付ける命令。
    document.getElementById("howTo").classList.add("hidden");
    document.getElementById("stageNote").classList.add("hidden");
    document.getElementById("downloadLinks").classList.add("hidden");
    ov.querySelector("h1").classList.remove("titleLogo");
    ov.querySelector("h1").textContent =
      "🎉 ステージ" + cleared + " クリア！";
    document.getElementById("overlayText").innerHTML =
      stageCfg().bossName + "を たおした！<br>" +
      "つぎは ステージ" + (cleared + 1) + "「" + next.name + "」だよ。" +
      "体力は全回復するよ。";
    document.getElementById("startBtn").textContent =
      "▶ つぎのステージへ";
    ov.classList.remove("hidden");
    stopBgm();
    playSound("clear");
  }, 1100);
}

// スタートボタンが押されたときのイベント。
// ゲームオーバーの後は同じステージから、それ以外は最初から始める判定。

// JavaScriptとしては：三項演算子で、始めるステージ番号を選んでいる。
document.getElementById("startBtn").addEventListener("click", () => {
  ensureAudio();

  if (game.state === "stageclear") {
    // クリア画面の「つぎのステージへ」：次のステージを始めて、
    // 覚えておいた魔法ゲージを戻す。
    const keepMagic = game.keepMagic || 0;
    startGame(game.pendingStage || game.stage + 1);
    game.magic = keepMagic;
    playSound("clear");
    return;
  }

  startGame(game.state === "over" ? game.stage : 1);
});

// endGame：クリア／ゲームオーバーの画面を出す関数。
// 引数 clear は true（クリア）か false（ゲームオーバー）。

// JavaScriptとしては：三項演算子で、見出しやボタンの文字を選ぶ。
// classList.remove("hidden") で、隠していた覆いを表示する。

// このゲームでは：
// エンディングを作り込むならここ。
// 記録の表示もここが入口。
// つぎにやりたくなったら：物語
function endGame(clear, text) {
  game.state = clear ? "clear" : "over";
  const ov = document.getElementById("overlay");
  // タイトル画面だけの部品（操作説明・ダウンロード）は隠す。
  document.getElementById("howTo").classList.add("hidden");
  document.getElementById("stageNote").classList.add("hidden");
  document.getElementById("downloadLinks").classList.add("hidden");
  ov.querySelector("h1").classList.remove("titleLogo");
  ov.querySelector("h1").textContent = clear ? "🎉 クリア！" : "💀 やられてしまった…";
  document.getElementById("overlayText").innerHTML = text;
  document.getElementById("startBtn").textContent =
    clear ? "▶ もう一度"
          : "▶ ステージ" + game.stage + "から再挑戦";
  ov.classList.remove("hidden");
  stopBgm();
  playSound(clear ? "clear" : "gameover");
}

// ================================================================
// 敵の担当：敵を出す・ダメージを与える・倒れたときの処理。
// ボスの動きの違いは
// update の中の判定で作ってある。ここは「出す」ところ。
// ================================================================
// ---------- てき ----------
// spawnEnemy：敵を1体作って、enemies 配列に足す関数。
// 引数 forceKind は「この種類を出して」という指定。指定が無ければ
// undefined になる。

// JavaScriptとしては：
// forceKind || "slime" は、左が空っぽ（undefined）や false なら
// 右側を使う、という || の働き。指定があればそれを優先し、
// 無ければスライムになる、という意味だよ。
// ミッション11でここを書きかえると、指定が無いときに
// Math.random() の答えで種類を選ぶようになる。

// このゲームでは：
// はやいスライムの割合は、ステージ設定の fastRate に寄せる判定が
// 下にある。敵は全員、画面の外から歩いて入ってくる。
// x が -80 や W + 80（ボスは W + 140）なのは、体の半分より外に
// 出しておいて、入ってくる姿が見えるようにするため。画面の端に
// 主人公がいても、突然同じ場所に現れてぶつかることはない。
// hop は跳ねる動きの位相、flash は当たったときの光の残り時間、
// lastSwing は「同じ剣の振りで二重に当たらない」ための覚え書き、
// freeze は凍っている残り時間、kx は吹き飛ぶ速さ。
// ボスの技は、どのボスも同じ3つの入れ物で管理している。
// actionTimer は「次の技まであと何秒か」、action は
// 「今どの技を出しているか」（charge＝突進、shoot＝弾、
// jump＝大ジャンプ、approach＝近づく）、actionTime は
// 「その技があと何秒続くか」。actionDir は技の向き、
// lastBossAction は前に出した技の覚え書きだよ。
// JavaScriptとしては：オブジェクトの中に、数字も文字も
// 同じようにプロパティとして並べられる。
// Scratchでいう『クローンを作る』：敵のオブジェクトを作って enemies 配列に足す（push）。
function spawnEnemy(forceKind) {
  // ★ミッション11：下の1行を書きかえると「はやいスライム」が出るようになる
  const kind = forceKind || (Math.random() < 0.35 ? "fast" : "slime");

  // ステージごとに、はやいスライムの出る割合を変える
  // （はやいスライム自体はミッション11で出るようになる）
  let ekind = kind;

  if (!forceKind && BOSS_ON) {
    // 元の割合（0.35）から、ステージ設定の割合に寄せる
    const rate = stageCfg().fastRate;
    if (ekind === "fast" && rate < 0.35 && Math.random() < 1 - rate / 0.35) ekind = "slime";
    if (ekind === "slime" && rate > 0.35 && Math.random() < (rate - 0.35) / 0.65) ekind = "fast";
  }

  const type = ENEMY_TYPES[ekind];
  const fromLeft = Math.random() < 0.5;
  const cfg = stageCfg();
  const boss = isBoss({
    kind: ekind });
  const hp = boss ? cfg.bossHp : Math.round(type.hp * cfg.hpMul);
  const e = {
    kind: ekind, type, hp, maxHp: hp,
    speedMul: boss ? cfg.bossSpeed : type.speedMul * cfg.speedMul,
    x: isBoss({ kind: ekind }) ? W + 140 : (fromLeft ? -80 : W + 80),
    y: GROUND_Y, vx: 0, vy: 0, hop: Math.random() * Math.PI * 2,
    flash: 0, lastSwing: -1, dead: false, freeze: 0,
    kx: 0, actionTimer: 1.4, action: "approach", actionTime: 0,
    actionDir: -1, lastBossAction: "",
  };

  game.enemies.push(e);
  return e;
}

// burst：粒（パーティクル）を n 個まき散らす関数。爆発や火花の表現。

// JavaScriptとしては：for 文で n 回繰り返し、毎回ランダムな向きと
// 速さの粒を配列に push する。Math.cos と Math.sin は、角度から
// 横と縦の向きを求める関数。Scratchの「○度に向ける」に近い考え方。

// このゲームでは：倒したとき・当たったとき・着地したときに使う。
function burst(x, y, color, n, power) {
  for (let i = 0; i < n; i++) {
    const a = Math.random() * Math.PI * 2, sp = (0.3 + Math.random()) * (power || 260);
    game.particles.push({ x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 160,
                          life: 0.55 + Math.random() * 0.4, maxLife: 0.95,
                          size: 3 + Math.random() * 6, color });
  }
}

// damageEnemy：敵にダメージを与える関数。
// 引数は、敵・ダメージの量・魔法によるものかどうか。

// JavaScriptとしては：
// if (e.dead) return; は、もう倒れている敵には何もしない判定。
//!byMagic は「魔法ではない」という意味。剣の命中でだけ
// 魔法ゲージが少し溜まる、というこのゲームの約束を表している。
// Math.min(100,...) で、ゲージが100を超えないようにしている。
// クリティカルは Math.random() < 0.15、つまり約15%の確率の判定。
// 三項演算子で、クリティカルならダメージを1.8倍にして表示する。
// e.hp <= 0 の判定で、体力が0以下になったら killEnemy を呼ぶ。

// このゲームでは：ダメージの数字・粒・音もここで出している。
function damageEnemy(e, dmg, byMagic, knockMul) {
  if (e.dead) return;
  if (!byMagic && !STEP.enemyAttack) return;

  // ミッション6までは剣が当たっても効かない
  // 剣が当たるたびに魔法ゲージが少し溜まる（魔法の命中では溜まらない）
  if (!byMagic) game.magic = Math.min(100, game.magic + 3);
  if (STEP.enemyHp) e.hp -= dmg;

  // ノックバック：ボスじゃない敵は、攻撃を受けた向きへ吹き飛ぶ。
  // kx は横向きの速さで、update の中で少しずつ弱まっていく。
  // JavaScriptとしては：三項演算子で、主人公より右にいる敵は右へ、
  // 左にいる敵は左へ、と向きの符号（プラス／マイナス）を選んでいる。
  if (!isBoss(e)) {
    const away = e.x >= game.hero.x ? 1 : -1;
    e.kx = away * settingNum("knockback", 300, 0, 1200) * (byMagic ? 0.6 : 1) * (knockMul || 1);
  }

  // ミッション7までは当たっても体力は減らない
  e.flash = 0.12;
  const crit = Math.random() < 0.15;
  const shown = crit ? Math.round(dmg * 1.8) : dmg;
  if (crit && STEP.enemyHp) e.hp -= (shown - dmg);
  if (!STEP.repeat && e.hp < 1) e.hp = 1;

  // ミッション8までは倒しきれない
  game.dmgTexts.push({ x: e.x + (Math.random() * 30 - 15), y: e.y - 70 * e.type.scale,
                       vy: -95, life: 0.85, text: String(shown), crit, byMagic: !!byMagic });
  burst(e.x, e.y - 30 * e.type.scale, e.type.color, crit ? 16 : 8, 220);
  playSound(crit ? "crit" : "hit");
  if (e.hp <= 0) killEnemy(e);
}

// killEnemy：敵が倒れたときの処理をする関数。

// JavaScriptとしては：
// game.kills++ は「倒した数に1を足す」。++ は1を足す短い書き方。
// isBoss(e) の判定で、ボスかどうかで処理を分けている。
// else if は「そうでなくて、もし〜なら」という判定のつなぎ方。

// このゲームでは：
// コンボと魔法ゲージが増え、画面が揺れ、粒が弾ける。
// ボスなら次のステージへ。ボスが出ない段階では、決まった数を
// 倒したら次のステージへ進む判定になっている。
// 敵が倒れたときに
// 回復アイテムを落とすなら、ここが入口。
// つぎにやりたくなったら：アイテムと成長
function killEnemy(e) {
  e.dead = true;
  game.kills++;
  game.totalKills++;
  game.combo++;
  game.comboTimer = 2.5;
  game.magic = Math.min(100, game.magic + 20);
  game.shake = Math.max(game.shake, isBoss(e) ? 14 : 5);
  burst(e.x, e.y - 34 * e.type.scale, e.type.color, isBoss(e) ? 90 : 30, isBoss(e) ? 460 : 320);
  burst(e.x, e.y - 34 * e.type.scale, "#ffffff", 12, 260);
  burst(e.x, e.y - 34 * e.type.scale, "#ffd23f", 12, 300);
  playSound("kill");

  if (isBoss(e)) {
    game.bossDefeated = true;
    showMessage(stageCfg().bossName + "を たおした！", 2);
    advanceStage();
  } else if (!BOSS_ON && game.kills >= stageCfg().need) {
    // ボスがまだ出ない段階（ミッション11の前）は、規定数で次のステージへ
    showMessage("ステージ" + game.stage + " クリア！", 2);
    advanceStage();
  }
}

// ================================================================
// 魔法の担当：選ぶ・使う・効果を出す。
// 強さは MAGICS の数字、
// 効果の出方は castSelectedMagic の中。両方を見よう。
// ================================================================
// ---------- まほう（雷・火・氷・回復の4種類）----------
// magicCfg：選んでいる魔法の設定カードを、安全に丸めて返す関数。

// JavaScriptとしては：MAGICS[game.magicIndex] で、番号を使って
// 配列からカードを取り出す。番号は0から数える約束だったね。
// 戻り値は、その場で作ったオブジェクト。
// num という小さな関数の中で、=>（アロー）で関数を作っている。
// 「数字にできない文字が入っていたら、代わりの数字（def）を使う」
// という判定で、設定を壊してもゲームが止まらないようにしている。

// このゲームでは：代わりの数字は、今の魔法の強さに合わせてある。
// 雷の威力220、火320、氷70、回復は威力0で回復量60。
// MAGICS の数字を文字などに書きかえてしまっても、
// その魔法らしい強さで出るようになっているよ。
function magicCfg() {
  const m = MAGICS[game.magicIndex] || MAGICS[0];
  const num = (v, def, min, max) => Number.isFinite(Number(v))
    ? Math.min(Math.max(Number(v), min), max) : def;
  const fallbackDamage = { thunder: 220, fire: 320, ice: 70, heal: 0 }[m.id] ?? 220;
  return { id: m.id, name: m.name, icon: m.icon,
           cost: num(m.cost, 100, 1, 100), damage: num(m.damage, fallbackDamage, 0, 99999),
           range: num(m.range, 300, 40, 1200), freeze: num(m.freeze, 3, 0, 30),
           heal: num(m.heal, 60, 0, 9999), castTime: num(m.castTime, 0.85, 0.2, 3),
           size: num(m.size, 1, 0.2, 5) };
}

// selectMagic：魔法を選ぶ関数。引数は魔法の番号（0・1・2・3）。

// JavaScriptとしては：
// ((i % MAGICS.length) + MAGICS.length) % MAGICS.length は、
// 番号が範囲の外に出ても、ぐるっと回って戻ってくる計算。
// % は余りを求める記号。-1 の次が最後になるように工夫してある。
// classList.toggle は、印を付けたり外したりする命令。
// 第2引数が本当のときだけ付ける、という判定付きの使い方。

// このゲームでは：選ばれた魔法の絵のまわりを光らせて、
// 「どの魔法を使うか」が見て分かるようにする。画面に
// 「まほう」という名前のボタンは無く、魔法の絵そのものを
// 押すか、Z・X・C・Vキーで、そのまま魔法が出る形だよ。
function selectMagic(i) {
  game.magicIndex = ((i % MAGICS.length) + MAGICS.length) % MAGICS.length;
  const m = magicCfg();
  ["Thunder", "Fire", "Ice", "Heal"].forEach((n, k) =>
    document.getElementById("btnSel" + n).classList.toggle("sel", k === game.magicIndex));
  if (game.state === "play") showMessage(m.icon + " " + m.name + "の まほう（ゲージ" + m.cost + "）", 0.9);
}

// castSelectedMagic：魔法を使う合図を受けて、詠唱を始める関数。
// 実際に魔法の効果が出るのは、少し待ってから unleashMagic が
// 呼ばれる時だよ。2つの役割分担は unleashMagic の説明を見よう。

// JavaScriptとしては：
// if / else if / else で、魔法の id の文字によって処理を分ける。
// [...game.enemies] は、配列の写しを作る書き方。倒れた敵が
// 配列から消える途中でも、繰り返しが壊れないための工夫だよ。
// for (const e of...) は、配列の中身を1つずつ取り出す繰り返し。

// このゲームでは：
// 雷は敵全員、火は前方の範囲（dx が -30 より大きく range より
// 小さい敵だけ）、氷は敵全員を凍らせる。ボスは凍る時間が半分。
// ゲージは cost の分だけ減り、主人公は詠唱ポーズになる。
// つぎにやりたくなったら：大魔法
function castSelectedMagic() {
  // 詠唱：少しためてから魔法が出る。前の短い間と、後の余韻を長くして気持ちよくする。
  const m0 = magicCfg();
  if (game.pendingMagic) return;
  game.hero.magicPose = m0.castTime;
  game.pendingMagic = { timer: 0.32, index: game.magicIndex };
  burst(game.hero.x, game.hero.y - 62, "#ffd23f", 18, 190);
  burst(game.hero.x, game.hero.y - 34, "#aee6ff", 12, 150);
}

// unleashMagic：詠唱の待ち時間が終わって、魔法の効果を出す関数。
// unleash（アンリーシュ）は「解き放つ」という意味の英語だよ。

// JavaScriptとしては：if / else if / else で、魔法の id の文字に
// よって処理を分ける。[...game.enemies] は配列の写しを作る書き方で、
// 倒れた敵が配列から消える途中でも繰り返しが壊れない工夫だよ。

// このゲームでは：castSelectedMagic が「ためる」係、
// この unleashMagic が「出す」係。ゲージを減らすのもここ。
// 雷は敵全員、火は前方の範囲、氷は敵全員を凍らせ、
// 回復は自分の体力を戻す。ボスは凍る時間が半分になる。
// Scratchでいうと、「○秒待つ」のあとに魔法のブロックが
// 動く形に近いよ。
function unleashMagic() {
  const m = magicCfg();
  game.magic = Math.max(0, game.magic - m.cost);
  game.hero.magicPose = Math.max(game.hero.magicPose || 0, m.castTime);

  // 詠唱ポーズ
  if (m.id === "thunder") {
    game.lightning = 0.8 * m.size;
    game.boltCount = Math.max(1, Math.min(15, Math.round(m.size * 3)));
    for (const e of [...game.enemies]) damageEnemy(e, m.damage, true);
    playSound("magic");
    showMessage("⚡ かみなりの まほう！ ⚡", 1.4);
  } else if (m.id === "fire") {
    game.flame = 0.9 * Math.min(m.size, 2.5);
    game.flameDir = game.hero.dir;
    game.flameSize = m.size;
    game.flameRange = m.range;

    for (const e of [...game.enemies]) {
      const dx = (e.x - game.hero.x) * game.hero.dir;

      if (dx > -30 && dx < m.range) {
        burst(e.x, e.y - 34 * e.type.scale, "#ff8a3c", 22, 340);
        damageEnemy(e, m.damage, true);
      }
    }

    playSound("fire");
    showMessage("🔥 ほのおの まほう！ 🔥", 1.4);
  } else if (m.id === "heal") {
    // 回復魔法：体力を heal の分だけ戻す。満タンよりは増えない。
    const before = game.hero.hp;
    game.hero.hp = Math.min(game.hero.maxHp, game.hero.hp + m.heal);
    game.healFx = 1.15 * m.size;
    burst(game.hero.x, game.hero.y - 60, "#7be495", 26, 220);
    game.dmgTexts.push({ x: game.hero.x, y: game.hero.y - 110, vy: -80,
                         life: 1, text: "+" + (game.hero.hp - before),
                         crit: false, byMagic: true });
    playSound("heal");
    showMessage("💚 かいふくの まほう！ 💚", 1.4);
  } else {
    game.iceFx = 1.0 * m.size;

    for (const e of [...game.enemies]) {
      e.freeze = Math.max(e.freeze || 0, isBoss(e) ? m.freeze / 2 : m.freeze);
      burst(e.x, e.y - 34 * e.type.scale, "#aee6ff", 16, 240);
      damageEnemy(e, m.damage, true);
    }

    playSound("ice");
    showMessage("❄ こおりの まほう！ ❄", 1.4);
  }
}

// castMagic：魔法の絵やキーが押されたときに呼ばれる関数。

// JavaScriptとしては：
// MODE === "versus" || game.state!== "play" の判定で、
// 対戦中や遊んでいないときは何もしない。
// game.magic < m.cost の判定で、ゲージが足りないときは使えない。

// このゲームでは：ミッション11で最後の1行を書きかえると、
// 「まだ覚えていない」という表示の代わりに魔法が出るようになる。
function castMagic() {
  if (MODE === "versus" || game.state !== "play") return;
  const m = magicCfg();

  if (m.id === "heal" && game.hero.hp >= game.hero.maxHp) {
    showMessage("たいりょくは まんたんだよ！", 0.9);
    return;
  }

  if (game.magic < m.cost) {
    if (game.magic > 0) showMessage("まほうゲージが たまっていない！（" + m.name + "は" + m.cost + "）", 0.9);
    return;
  }

  // ★ミッション11：ここから下の1行を、本のコードに書きかえる
  castSelectedMagic();

  // ★ここまで
}


// castMagicIndex：番号で指定した魔法を、そのまま使う関数。
// 絵のボタンを押したときと、Z・X・C・Vキー（1・2・3・4でも同じ）を押したときに呼ばれる。

// JavaScriptとしては：関数の中で別の関数を呼ぶことができる。
// selectMagic で選んでから castMagic で使う、という2つの仕事を
// 1つの名前にまとめている。ミッション11の前は castMagic の中身が
// 「まだ覚えていない」なので、絵を押しても魔法は出ない。
function castMagicIndex(i) {
  selectMagic(i);
  castMagic();
}

// ================================================================
// 主人公の担当：歩く・跳ぶ・斬る・当たる。
// 二段ジャンプやダッシュは
// updateHero、弓矢やブーメランは swordHitbox と update の判定が入口。
// ================================================================
// ---------- 主人公の動き ----------
// updateHero：主人公1人分の動きを、少しの時間（dt秒）だけ進める関数。
// 引数は、主人公・入力の状態・進める時間。

// JavaScriptとしては：
// Math.max(0, h.cooldown - dt) は、待ち時間を減らしていく計算。
// 0より小さくならないようにしている。
// (input.right? 1: 0) - (input.left? 1: 0) は、右が押されていれば
// 1、左が押されていれば -1、両方なら0、という向きの計算。
// 三項演算子を2つ使って、数字で向きを表している。
// h.x = Math.max(34, Math.min(W - 34, h.x)); は、画面の端より
// 外へ出ないように挟む判定。

// このゲームでは：
// ジャンプは「押した瞬間」だけ効く。押しっぱなしで何度も跳ばない
// ように jumpHeld で前の状態を覚えている。空中では重力（1650）が
// 下向きの速さ vy を増やし、地面 GROUND_Y に届いたら着地する。
// 剣は cooldown が0のときだけ振れる。swingId は振るたびに増える
// 番号で、同じ振りで敵に二重に当たらないための目印だよ。
// つぎにやりたくなったら：武器と動き
// Scratch対応：『x座標を○ずつ変える』は h.x += 速さ * dt。ジャンプと重力はこの関数の中。
function updateHero(h, input, dt) {
  if (h.dead) return;
  h.prevX = h.x;
  h.cooldown = Math.max(0, h.cooldown - dt);
  h.swing = Math.max(0, h.swing - dt);
  h.hurt = Math.max(0, h.hurt - dt);
  h.magicPose = Math.max(0, (h.magicPose || 0) - dt);
  h.atkStepTimer = Math.max(0, (h.atkStepTimer || 0) - dt);
  if (h.atkStepTimer <= 0) h.atkStep = 0;
  h.lunge = Math.max(0, (h.lunge || 0) - dt);
  h.invuln = Math.max(0, h.invuln - dt);
  const move = STEP.move ? (input.right ? 1 : 0) - (input.left ? 1 : 0) : 0;
  // 攻撃中は足が止まり気味になる。横を押しながらでも速くならないので、
  // 敵をすり抜けて反対側へ出てしまうことがない。
  const moveFactor = h.swing > 0 ? 0.22 : 1;
  h.vx = move * settingNum("heroSpeed", 260, 10, 1200) * moveFactor;

  if (move !== 0) {
    h.dir = move;
  h.runTime += dt;
  }

  h.x += h.vx * dt;
  if (h.lunge > 0) h.x += h.dir * (h.atkStep === 3 ? 150 : 105) * dt; // 連続攻撃の踏み込み（移動速度には上乗せしすぎない）
  h.x = Math.max(34, Math.min(W - 34, h.x));

  // ジャンプと二段ジャンプ：地面から跳ぶのが1回目、空中でもう一度
  // 押すと2回目が跳べる。jumpCount は「今までに何回跳んだか」を覚える。
  // JavaScriptとしては：if / else if で、1回目と2回目を分けている。
  // 着地したら jumpCount を0に戻すので、また2回跳べるようになる。
  if (STEP.jump && input.jump && !h.jumpHeld && h.onGround) {
    h.vy = -settingNum("jumpPower", 640, 50, 2000);
    h.onGround = false;
    h.jumpCount = 1;
    playSound("jump");
    burst(h.x, GROUND_Y + 4, "#d9c9a3", 6, 120);
  } else if (STEP.jump && input.jump && !h.jumpHeld && !h.onGround &&
             h.jumpCount < 2) {
    h.vy = -settingNum("jumpPower", 640, 50, 2000) * 0.88;
    h.jumpCount = 2;
    playSound("jump");
    burst(h.x, h.y + 4, "#aee6ff", 12, 180);
  }

  h.jumpHeld = input.jump;

  // Scratch対応：落ちてくる計算はここ。重力が下向きの速さ vy を少しずつ増やす。
  h.vy += 1650 * dt;
  h.y += h.vy * dt;

  if (h.y >= GROUND_Y) {
    if (!h.onGround && h.vy > 500) burst(h.x, GROUND_Y + 4, "#d9c9a3", 8, 140);
    h.y = GROUND_Y;
    h.vy = 0;
    h.onGround = true;
    h.jumpCount = 0;
  }

  if (STEP.sword && input.atk && h.cooldown <= 0) { // 押しっぱなしでも、待ち時間が終われば次の斬りが出る
    // 連続攻撃：時間内に続けて押すと 1回目→2回目（払い切り）→3回目（跳んで斬る）
    h.atkStep = h.atkStepTimer > 0 ? (h.atkStep % 3) + 1 : 1;
    h.atkStepTimer = settingNum("comboWindow", 1.0, 0.2, 3);
    h.swingDur = [0, 0.22, 0.25, 0.34][h.atkStep];
    h.swing = h.swingDur;
    h.swingId++;
    h.cooldown = [0, 0.34, 0.36, 0.5][h.atkStep];
    h.lunge = h.atkStep === 3 ? 0.22 : 0.13;
    if (h.atkStep === 3 && h.onGround) {
      h.vy = -360; h.onGround = false; h.jumpCount = Math.max(h.jumpCount, 1);
      burst(h.x, GROUND_Y + 4, "#ffd23f", 12, 170);
    }
    if (h.atkStep === 2) burst(h.x + h.dir * 48, h.y - 34, "#aee6ff", 8, 150);
    playSound("swing");
  }

  h.atkHeld = input.atk;
}

// swordDamageFor：連続攻撃の何回目かでダメージを変える関数。
function swordDamageFor(h) {
  const base = settingNum("swordDamage", 30, 1, 9999);
  const mul = h.atkStep === 2 ? settingNum("combo2Damage", 1.25, 0.1, 10)
            : h.atkStep === 3 ? settingNum("combo3Damage", 1.7, 0.1, 10) : 1;
  return Math.round(base * mul);
}
// swordKnockFor：連続攻撃の何回目かで、敵を吹き飛ばす強さの
// 倍率を返す関数。knock（ノック）は「はじく」という意味。

// JavaScriptとしては：三項演算子（条件? 本当のとき: うそのとき）を
// 2つつないで、3回目・2回目・1回目で答えを分けている。

// このゲームでは：1回目は等倍（1）、2回目の払い切りは1.25倍、
// 3回目は SETTINGS の combo3Knockback（最初は2.4倍）。
// 2回目の1.25だけ設定にしていないのは、2回目は「少しだけ
// 強く吹き飛ばす」固定の味付けで、変える楽しみは
// ダメージ側（combo2Damage）に置いているためだよ。
function swordKnockFor(h) {
  return h.atkStep === 3 ? settingNum("combo3Knockback", 2.4, 0, 10) : h.atkStep === 2 ? 1.25 : 1;
}

// swordHitbox：剣が届く範囲（当たり判定の四角）を返す関数。

// JavaScriptとしては：
// 剣を振っていないときは null（何もない）を返す。呼び出し側は
// if (hb &&...) のように、null でないことを確かめてから使う。
// 三項演算子で、向いている方向によって四角の左右を替えている。

// このゲームでは：見た目の剣より少し広い範囲にして、当てやすくしてある。
// 武器の届く範囲はここ。
// つぎにやりたくなったら：武器と動き
// Scratchでいう『○○に触れた』：ここでは剣の四角の範囲を作り、重なりを数字で比べる。
function swordHitbox(h) {
  if (h.swing <= 0) return null;
  const reach = [0, 92, 112, 118][h.atkStep || 1];
  const top = [0, 86, 72, 104][h.atkStep || 1];
  return { x1: h.dir > 0 ? h.x + 8 : h.x - reach, x2: h.dir > 0 ? h.x + reach : h.x - 8,
           y1: h.y - top, y2: h.y + 8 };
}

// hurtHero：主人公がダメージを受けたときの処理をする関数。

// JavaScriptとしては：
// if (h.dead || h.invuln > 0) return; は、倒れているときと
// 無敵時間の間はダメージを受けない、という判定。
// h.x < fromX? -34: 34 は、相手と反対側へはじかれる向きの計算。
// setTimeout で、少し待ってから勝敗の画面を出す予約をしている。

// このゲームでは：体力が0以下になったら倒れる。対戦なら相手の勝ち、
// 一人用ならゲームオーバー。判定は MODE の文字で分けている。
function hurtHero(h, dmg, fromX) {
  if (h.dead || h.invuln > 0) return;
  if (MODE === "solo" && !STEP.enemyAttack) return;

  // ミッション6までは敵の攻撃も効かない
  h.hp -= dmg;
  h.hurt = 0.3;
  h.atkStep = 0; h.atkStepTimer = 0;
  h.invuln = settingNum("invulnTime", 1.8, 0, 10);
  h.x += (h.x < fromX ? -56 : 56);
  game.shake = Math.max(game.shake, 6);
  game.dmgTexts.push({ x: h.x, y: h.y - 96, vy: -80, life: 0.85,
                       text: "-" + dmg, crit: false, hero: true });
  playSound("hurt");

  if (h.hp <= 0) {
    h.hp = 0;
    h.dead = true;
    burst(h.x, h.y - 40, "#ffffff", 30, 320);

    if (MODE === "versus") {
      const winner = h === game.hero ? HERO2.name : HERO.name;
      game.winner = winner;
      setTimeout(() => { if (game.state === "play") endGame(true,
        winner + " の かち！<br>もう一度 たたかう？");
        }, 900);
    } else {
      setTimeout(() => { if (game.state === "play") endGame(false,
        HERO.name + " は たおれてしまった…<br>ステージ"
        + game.stage + "「" + stageCfg().name
        + "」から もう一度 チャレンジ！");
        }, 900);
    }
  }
}

// ================================================================
// 更新の担当：update 関数が、ゲームの判定の中心。
// 1秒に何十回も呼ばれ、そのたびに少しだけ時間を進める。
// ================================================================
// ---------- 更新 ----------

// touchDistance：敵と主人公が触れたと判定する中心同士の距離。
// 見た目の半分の幅（主人公約30＋敵約40×大きさ）に合わせる。
// 押し合いの距離より大きくしておくことが大事で、逆だと
// 触れる前に押し返されてしまい、立っていても当たらなくなる。
function touchDistance(e) { return 30 + 38 * e.type.scale; }

// bodyDistance：体同士が深く重なったと判定する中心同士の距離。
// touchDistance（触れたと判定する距離）より小さくしてある。
// 先に「触れたら当たる」判定をして、それでも重なった分だけを
// 位置で分け合って離すための距離だよ。大きくすると、敵と
// 主人公が離れて立ち、小さくすると深く重なって見える。
// 押し合いの強さという数字は無く、重なった分だけを分けるので、
// 近づいてくる敵の速さを止めてしまうことがない。
function bodyDistance(e) { return 24 + 28 * e.type.scale; }

// updateBoss：ボス1体の動きを進める関数。技は3通りをランダムに出す。
// ①突進（ためてから速く進む）②弾を撃つ
// ③大ジャンプ（跳んで主人公の近くに落ちる）。技と技の間は近づいてくる。
// 技にはボスごとに名前が付いていて、出すときに画面に表示される。

// JavaScriptとしては：
// Math.random() は0以上1未満の数を返す。Math.floor(... * 3) で
// 0・1・2 のどれかになり、配列から技の名前を1つ選べる。
// actionTimer が0になったら次の技を選び、actionTime の間だけ
// その技の動きをする。「残り時間を減らして判定する」形は、
// このゲームのタイマー全部に共通する書き方だよ。

// このゲームでは：
// どのボスも同じ3つの技を使う。速さはステージ設定の bossSpeed で
// 変わる。新しい技を足すなら、配列に名前を足して判定を1つ増やそう。
// つぎにやりたくなったら：ボスを変える
function updateBoss(e, dirToHero, sp, dt) {
  // 画面の外から入ってくる間は、技を出さずに近づくだけ。
  // 姿が見える前に攻撃が始まらないようにするため。
  if (e.x > W + 40 || e.x < -40) {
    e.x += dirToHero * sp * dt;
    return;
  }

  e.actionTimer -= dt;

  if (e.actionTime > 0) {
    e.actionTime -= dt;

    if (e.action === "charge") {
      // 突進：最初の少しの間はためて、それから速く進む
      if (e.actionTime < 0.55) {
        e.x += e.actionDir * 400 * dt;
        burst(e.x, e.y - 30, "#ffb03c", 2, 140);
      }
    } else if (e.action === "jump") {
      // 大ジャンプ：主人公の方へ跳び、重力で落ちてくる
      e.x += e.actionDir * 240 * dt;
      e.vy += 1500 * dt;
      e.y += e.vy * dt;

      if (e.y >= GROUND_Y) {
        e.y = GROUND_Y;
        e.vy = 0;
        e.actionTime = 0;
        game.shake = Math.max(game.shake, 10);
        burst(e.x, GROUND_Y + 4, "#d9c9a3", 18, 260);
        playSound("hit");
      }
    }
    // 飛び道具の技は、撃ったあとはその場で少し待つ
    return;
  }

  if (e.actionTimer <= 0) {
    const moves = ["charge", "shoot", "jump"];
    e.action = moves[Math.floor(Math.random() * moves.length)];
    e.lastBossAction = e.action;
    const moveNames = {
      boss:  { charge: "ロイヤルチャージ", shoot: "クラウンショット", jump: "ロイヤルプレス" },
      boss2: { charge: "フレイムチャージ", shoot: "フレイムブラスト", jump: "バーニングプレス" },
      boss3: { charge: "ダークネスチャージ", shoot: "デーモンブラスト", jump: "メテオプレス" },
    };
    e.lastBossMoveName = (moveNames[e.kind] || moveNames.boss)[e.action];
    e.actionDir = dirToHero;
    e.actionTimer = settingNum("bossWait", 2.4, 0.3, 10) + Math.random() * 1.2;

    if (e.action === "charge") {
      e.actionTime = 1.0;
      showMessage("⚠ " + e.lastBossMoveName + "！ ⚠", 1.1);
      playSound("swing");
    } else if (e.action === "shoot") {
      e.actionTime = 0.6;
      const dx = game.hero.x - e.x;
      const dy = (game.hero.y - 50) - (e.y - 90);
      const len = Math.hypot(dx, dy) || 1;
      game.projectiles.push({ x: e.x, y: e.y - 90,
        vx: dx / len * 270, vy: dy / len * 270, life: 3.2 });
      showMessage("⚠ " + e.lastBossMoveName + "！ ⚠", 1.1);
      playSound("magic");
    } else {
      e.actionTime = 1.2;
      e.vy = -640;
      showMessage("⚠ " + e.lastBossMoveName + "！ ⚠", 1.1);
      playSound("jump");
    }

    return;
  }

  // 技の合間は、跳ねながら主人公へ近づく
  e.x += dirToHero * sp * (1 + Math.abs(Math.sin(e.hop)) * 0.7) * dt;
}

// update：dt秒だけ、ゲーム全体を進める関数。

// JavaScriptとしては：
// 残り時間を dt ずつ減らしていくのが、時間の進め方の基本。
// 配列の filter は、条件に合うものだけを残した新しい配列を作る命令。
// 例：game.particles.filter(p => p.life > 0) は、生きている粒だけ残す。
// some は「1つでも条件に合うものがあるか」を調べる命令。

// このゲームでは：
// まずタイマーと雲を進め、遊んでいる最中でなければここで帰る。
// 主人公を動かし、対戦なら2Pとの当たり判定、
// 一人用なら敵を出して動かし、剣と体の当たり判定をする。
// 最後に粒とダメージの数字を進めて、終わったものを消す。
function update(dt) {
  game.time += dt;
  game.shake = Math.max(0, game.shake - dt * 34);
  game.lightning = Math.max(0, game.lightning - dt);
  game.flame = Math.max(0, game.flame - dt);
  game.iceFx = Math.max(0, game.iceFx - dt);
  game.healFx = Math.max(0, (game.healFx || 0) - dt);
  game.messageTimer = Math.max(0, game.messageTimer - dt);
  game.comboTimer = Math.max(0, game.comboTimer - dt);
  if (game.comboTimer <= 0) game.combo = 0;
  if (game.pendingMagic && game.state === "play") {
    game.pendingMagic.timer -= dt;
    if (Math.random() < 0.55) burst(game.hero.x + (Math.random() * 54 - 27), game.hero.y - 24 - Math.random() * 70, "#ffe98a", 1, 80);
    if (game.pendingMagic.timer <= 0) {
      game.magicIndex = game.pendingMagic.index;
      game.pendingMagic = null;
      unleashMagic();
    }
  }
  for (const c of game.clouds) { c.x -= dt * 12 * c.s; if (c.x < -140) c.x = W + 60;
}

  if (game.state !== "play") return;
  updateHero(game.hero,
    { left: keys.left, right: keys.right,
      jump: keys.jump || queued.jump, atk: keys.atk || queued.atk }, dt);
  queued.jump = false;
  queued.atk = false;

  if (MODE === "versus") {
    // 対戦モードの判定：2Pを動かし、お互いの剣の当たりを調べる。
    // 判定の中身は「相手が剣の四角の中にいるか」と
    // 「同じ振りでまだ当たっていないか」の2つ。&& で両方を確かめる。
    updateHero(game.hero2,
      { left: keys.p2left, right: keys.p2right,
        jump: keys.p2jump || queued.p2jump, atk: keys.p2atk || queued.p2atk }, dt);
    queued.p2jump = false;
    queued.p2atk = false;
    const hb1 = swordHitbox(game.hero), hb2 = swordHitbox(game.hero2);
    if (hb1 && game.hero2.x > hb1.x1 && game.hero2.x < hb1.x2 &&
        game.hero2.y > hb1.y1 && game.hero2.y - 60 < hb1.y2 &&
        game.hero2.lastHitSwing !== game.hero.swingId) {
      game.hero2.lastHitSwing = game.hero.swingId;
      hurtHero(game.hero2, swordDamageFor(game.hero), game.hero.x);
    }

    if (hb2 && game.hero.x > hb2.x1 && game.hero.x < hb2.x2 &&
        game.hero.y > hb2.y1 && game.hero.y - 60 < hb2.y2 &&
        game.hero.lastHitSwing !== game.hero2.swingId) {
      game.hero.lastHitSwing = game.hero2.swingId;
      hurtHero(game.hero, swordDamageFor(game.hero2), game.hero2.x);
    }
  } else {
    // 一人用モードの判定：ボスを出すか、普通の敵を出すか。
    // BOSS_ON が本当で、まだボスが出ていなくて、倒した数が
    // need 以上になったら、ボスを出す。それ以外のときは、
    // spawnTimer が0以下で、生きている敵が enemyMax より少ない
    // ときだけ新しい敵を出す。倒すほど spawnTimer が短くなり、
    // 敵が次々出てくるようになる計算もここにある。
    // てきを出す
    const bossAlive = game.enemies.some(e => isBoss(e) && !e.dead);

    if (BOSS_ON && !game.bossSpawned && game.kills >= stageCfg().need) {
      game.bossSpawned = true;
      spawnEnemy(stageCfg().bossKind);
      showMessage("⚠ " + stageCfg().bossName + "が あらわれた！ ⚠", 2.2);
      game.shake = 12;
      playSound("boss");
      setBgmMode("boss");
    } else if (!bossAlive && !game.bossDefeated && !game.stageClearing &&
               (BOSS_ON || game.kills < stageCfg().need)) {
      game.spawnTimer -= dt;
      const alive = game.enemies.filter(e => !e.dead).length;
      const maxAlive = STEP.repeat ? settingNum("enemyMax", 3, 1, 30) : 1;

      if (STEP.enemy && game.spawnTimer <= 0 && alive < maxAlive) {
        spawnEnemy();
        game.spawnTimer = Math.max(0.3, stageCfg().spawnInterval - game.kills * 0.04);
      }
    }

    // 敵1体ずつの繰り返し。for (const e of game.enemies) は、
    // 配列の中身を順番に取り出す繰り返しだよ。
    // 凍っている敵は動かないが、剣は当たる。continue は
    // 「この敵の処理はここで終わりにして、次の敵へ」という命令。
    const hb = swordHitbox(game.hero);

    for (const e of game.enemies) {
      if (e.dead) continue;
      e.flash = Math.max(0, e.flash - dt);

      // ノックバックで吹き飛ぶ速さ kx を足し、少しずつ弱める
      if (e.kx) {
        e.x += e.kx * dt;
        e.kx *= Math.max(0, 1 - dt * 7);
        if (Math.abs(e.kx) < 4) e.kx = 0;
      }

      if (e.freeze > 0) { // 凍っている間は動かない（剣は当たる）
        e.freeze -= dt;
        const hbF = swordHitbox(game.hero);
        if (hbF && e.lastSwing !== game.hero.swingId &&
            e.x + 30 * e.type.scale > hbF.x1 && e.x - 30 * e.type.scale < hbF.x2 &&
            e.y > hbF.y1 && e.y - 56 * e.type.scale < hbF.y2) {
          e.lastSwing = game.hero.swingId;
          damageEnemy(e, swordDamageFor(game.hero), false, swordKnockFor(game.hero));
        }

        if (!e.dead && Math.abs(e.x - game.hero.x) < touchDistance(e) &&
            Math.abs(e.y - game.hero.y) < 58) {
          hurtHero(game.hero, e.type.touch, e.x);
        }
        continue;
      }

      // Scratch対応：スライムの跳ねる速さの波は Math.sin で作る（滑らかな上下）。
      e.hop += dt * (e.kind === "fast" ? 11 : 7);
      const dirToHero = game.hero.x > e.x ? 1 : -1;
      const sp = settingNum("enemySpeed", 48, 1, 600) * (e.speedMul || e.type.speedMul);

      if (isBoss(e)) {
        updateBoss(e, dirToHero, sp, dt);
      } else {
        e.x += dirToHero * sp * dt;
      }


      // 画面の外から入ってくる途中なので、画面の端で止めない。
      // ここで x を画面の中に丸めると、出現した瞬間に端へ
      // 引き戻されて、突然現れたように見えてしまう。
      e.x = Math.max(-160, Math.min(W + 180, e.x));

      // 剣の当たり判定：敵の左右の端が剣の四角と重なっていて、
      // 上下も重なっていて、同じ振りでまだ当たっていないときだけ当たる。
      // 当たったら敵を少し押し戻し、ダメージを与える。
      // けんが当たった？
      if (hb && e.lastSwing !== game.hero.swingId &&
          e.x + 30 * e.type.scale > hb.x1 && e.x - 30 * e.type.scale < hb.x2 &&
          e.y > hb.y1 && e.y - 56 * e.type.scale < hb.y2) {
        e.lastSwing = game.hero.swingId;
        game.hero.lunge = 0; // 当たったら踏み込みを止め、敵を追い越さない
        damageEnemy(e, swordDamageFor(game.hero), false, swordKnockFor(game.hero));
      }

      // 体の当たり判定を先にする。見た目が触れたら当たる。
      // 以前は押し合い（46×大きさ）が接触（42×大きさ）より広く、
      // 触れる前に敵が押し返されて、立っていても当たらなかった。
      // 主人公に当たった？
      if (!e.dead && Math.abs(e.x - game.hero.x) < touchDistance(e) &&
          Math.abs(e.y - game.hero.y) < 58) {
        hurtHero(game.hero, e.type.touch, e.x);
      }

      // 重なり回避：体同士が深く重なったときだけ、位置を分けて離す。
      // 速度で押し返す形だと、近づいてくる敵の速さ（約54）より
      // 押し返し（128）が強く、敵が止まったり後退して見えた。
      // ここでは重なった分だけを分け合うので、接近そのものは止めない。
      // 攻撃中は敵の反対側へすり抜けないよう、主人公側を多めに戻す。
      if (!e.dead && Math.abs(e.y - game.hero.y) < 58 &&
          (game.hero.invuln <= 0 || game.hero.swing > 0 || game.hero.atkStepTimer > 0)) {
        const minDist = bodyDistance(e);
        const dx = game.hero.x - e.x;
        if (Math.abs(dx) < minDist) {
          // 中心を越えてしまったら、越える前の側へ戻す。
          // 今の位置だけで向きを決めると、越えた瞬間に押し方向が
          // 逆転して、さらに反対側へ押し出されてしまう。
          const prevDx = (game.hero.prevX ?? game.hero.x) - e.x;
          const dir = (game.hero.swing > 0 || game.hero.atkStepTimer > 0)
            ? (prevDx >= 0 ? 1 : -1) : (dx >= 0 ? 1 : -1);
          const overlap = minDist - Math.abs(dx);
          const heroShare = isBoss(e) ? 1 : (game.hero.swing > 0 ? 0.85 : 0.55);
          game.hero.x = Math.max(34, Math.min(W - 34,
            game.hero.x + dir * overlap * heroShare));
          if (!isBoss(e)) {
            e.x = Math.max(-160, Math.min(W + 180,
              e.x - dir * overlap * (1 - heroShare)));
          }
          if (game.hero.swing > 0) game.hero.lunge = 0;
        }
      }
    }

    game.enemies = game.enemies.filter(e => !e.dead);

    for (const pr of game.projectiles) {
      // ボスの弾を進める繰り返し。主人公に近づいたら当たる。
      // 弾の寿命 life が尽きるか、画面の外へ出たら消える。
      pr.life -= dt;
      pr.x += pr.vx * dt;
      pr.y += pr.vy * dt;

      if (Math.abs(pr.x - game.hero.x) < 34 && Math.abs(pr.y - (game.hero.y - 50)) < 52) {
        pr.life = 0;
        hurtHero(game.hero, 12, pr.x - pr.vx);
      }
    }

    game.projectiles = game.projectiles.filter(pr => pr.life > 0 && pr.x > -40 && pr.x < W + 40);
  }

  for (const p of game.particles) {
    p.life -= dt;
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.vy += 900 * dt;
  }

  game.particles = game.particles.filter(p => p.life > 0);

  // Scratch対応：ダメージ数字がゆっくり止まるのは、速さに0.92を掛け続けるイージング。
  for (const d of game.dmgTexts) { d.life -= dt; d.y += d.vy * dt; d.vy *= 0.92;
}

  game.dmgTexts = game.dmgTexts.filter(d => d.life > 0);
}

// ================================================================
// 絵を描く担当：状態を見て、画面に絵を描く。ここでは状態を変えない。

// JavaScriptとしては：canvas の ctx が「絵筆」の道具。
// fillRect は四角、arc は円、beginPath から fill までが1つの形。
// save と restore は、絵筆の設定を覚えて元に戻す命令。
// translate は描く場所の原点を移し、scale は拡大と反転、
// rotate は回転。主人公が左を向くのは scale(-1, 1) の反転だよ。
// ================================================================
// ---------- 絵を描く ----------
// roundRect：角の丸い四角の形を作る関数。バーやボタンの下地に使う。

// JavaScriptとしては：arcTo は、角を丸く曲げるための命令。
function roundRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

// drawBackground：空・太陽や月・雲・山・丘・木・地面を描く関数。

// JavaScriptとしては：
// createLinearGradient は、色が少しずつ変わる塗り方を作る関数。
// 主人公の位置で少しずらすことで、遠くのものはゆっくり、
// 近くのものは速く動くように見せている。これを視差スクロールというよ。
// 大事なのは、石や花や木の場所を「画面の何番目か」ではなく
// 「世界の何番目か（worldTiles の n）」で決めること。画面の番号で
// 決めると、模様が折り返すたびに石や花が入れ替わって、位置が
// ころころ変わって見える。世界の番号なら、同じ石はずっと同じ石で、
// 地面と一緒に少しずつ動くよ。
// rnd は、同じ番号には毎回同じ答えを返す疑似乱数。Math.random を
// 使うと毎フレーム配置が変わってちらつくので、こちらを使っている。

// このゲームでは：
// 色は STAGES の bg から取るので、ステージごとに景色が変わる。
// 背景の絵と、実際に乗れる足場は
// 別物。足場は updateHero の着地判定とセットで作ろう。
// つぎにやりたくなったら：地形

// worldTiles：地面や木を置く「世界のマス」を並べる関数。
// scroll は今どれだけずれているか、tileWidth はマスの横幅、
// margin は画面の外に余分に用意する幅。
// 返ってくる n は世界の番号で、主人公が動いても変わらない。
// x は画面での位置で、scroll の分だけ少しずつ動く。
// だから同じ番号の石や花は、地面と一緒に動いて、途中で
// 別の石や花に入れ替わったりしない。
// JavaScriptとしては：Math.floor は小数点以下を切り捨てる関数。
// 配列にオブジェクトを push（追加）して、まとめて返している。
function worldTiles(scroll, tileWidth, margin) {
  const tiles = [];
  const first = Math.floor((scroll - margin) / tileWidth);
  const last = Math.floor((scroll + W + margin) / tileWidth);

  for (let n = first; n <= last; n++) {
    tiles.push({ n: n, x: n * tileWidth - scroll });
  }

  return tiles;
}

function drawBackground() {
  const bg = stageCfg().bg;
  const night = game.stage === 3;

  // 空（ステージごとの色。前景より彩度を落として分離する）
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, bg.sky[0]);
  sky.addColorStop(0.45, bg.sky[1]);
  sky.addColorStop(0.78, bg.sky[2]);
  sky.addColorStop(1, bg.sky[3]);
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  if (night) { // 星空
    ctx.fillStyle = "rgba(255,255,255,.85)";

    for (let i = 0; i < 90; i++) {
      const sx = (i * 173 + 40) % W, sy = (i * 97 + 20) % 300;
      const tw = 0.5 + 0.5 * Math.sin(game.time * 2 + i * 1.3);
      ctx.globalAlpha = 0.35 + tw * 0.6;
      ctx.beginPath();
      ctx.arc(sx, sy, i % 5 === 0 ? 2.2 : 1.3, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.globalAlpha = 1;
  }

  // 太陽（夕焼けは大きく低く）／月（夜）
  const sun = ctx.createRadialGradient(bg.sunX, bg.sunY, 8, bg.sunX, bg.sunY, bg.sunR * 3);
  sun.addColorStop(0, night ? "rgba(244,236,216,.5)" : "rgba(255,244,180,.95)");
  sun.addColorStop(0.35, night ? "rgba(200,205,235,.25)" : "rgba(255,170,80,.5)");
  sun.addColorStop(1, "rgba(255,217,59,0)");
  ctx.fillStyle = sun;
  ctx.fillRect(bg.sunX - bg.sunR * 3, bg.sunY - bg.sunR * 3, bg.sunR * 6, bg.sunR * 6);
  ctx.fillStyle = bg.sun;
  ctx.beginPath();
  ctx.arc(bg.sunX, bg.sunY, bg.sunR, 0, Math.PI * 2);
  ctx.fill();

  if (night) { // 月の模様
    ctx.fillStyle = "rgba(190,185,165,.6)";

    for (const [ox, oy, r] of [[-10, -6, 7], [12, 8, 5], [4, -16, 4]]) {
      ctx.beginPath();
      ctx.arc(bg.sunX + ox, bg.sunY + oy, r, 0, Math.PI * 2);
      ctx.fill();
    }
  } else {
    ctx.fillStyle = "rgba(255,243,176,.9)";
    ctx.beginPath();
    ctx.arc(bg.sunX - bg.sunR * 0.33, bg.sunY - bg.sunR * 0.33, bg.sunR * 0.66, 0, Math.PI * 2);
    ctx.fill();
  }

  // 鳥（遠くを横切る小さな影）
  ctx.strokeStyle = night ? "rgba(160,170,215,.5)" : "rgba(70,100,140,.55)";
  ctx.lineWidth = 2.4;
  ctx.lineCap = "round";

  for (let i = 0; i < 5; i++) {
    const bx = ((i * 230 + 90 - game.hero.x * 0.05) % (W + 160) + W + 160) % (W + 160) - 80;
    const by = 58 + (i % 3) * 34 + Math.sin(game.time * 2 + i * 1.7) * 4;
    const flap = Math.sin(game.time * 7 + i * 2.1) * 5;
    ctx.beginPath();
    ctx.moveTo(bx - 11, by + flap);
    ctx.quadraticCurveTo(bx - 4, by - 5, bx, by);
    ctx.quadraticCurveTo(bx + 4, by - 5, bx + 11, by + flap);
    ctx.stroke();
  }

  // 雲（下側に影、上側に光）
  for (const c of game.clouds) {
    ctx.fillStyle = bg.cloudShadow;
    ctx.beginPath();
    ctx.ellipse(c.x, c.y + 8 * c.s, 52 * c.s, 19 * c.s, 0, 0, Math.PI * 2);
    ctx.ellipse(c.x - 34 * c.s, c.y + 13 * c.s, 34 * c.s, 14 * c.s, 0, 0, Math.PI * 2);
    ctx.ellipse(c.x + 36 * c.s, c.y + 13 * c.s, 36 * c.s, 15 * c.s, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = bg.cloud;
    ctx.beginPath();
    ctx.ellipse(c.x, c.y, 52 * c.s, 20 * c.s, 0, 0, Math.PI * 2);
    ctx.ellipse(c.x - 34 * c.s, c.y + 6 * c.s, 34 * c.s, 15 * c.s, 0, 0, Math.PI * 2);
    ctx.ellipse(c.x + 36 * c.s, c.y + 6 * c.s, 36 * c.s, 16 * c.s, 0, 0, Math.PI * 2);
    ctx.ellipse(c.x - 8 * c.s, c.y - 12 * c.s, 30 * c.s, 16 * c.s, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // 決定的な疑似乱数（毎フレーム同じ配置にする）
  const rnd = n => {
    const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
  };

  // 遠景の山（淡い青緑、雪の頂）。形は世界の番号で決めるので、
  // 移動しても同じ山の形が変わらない。
  for (const tile of worldTiles(game.hero.x * 0.06, 560, 140)) {
    const mx = tile.x, peak = 150 + rnd(tile.n + 40) * 60;
    ctx.fillStyle = bg.mountain;
    ctx.beginPath();
    ctx.moveTo(mx - 60, GROUND_Y + 10);
    ctx.lineTo(mx + 190, GROUND_Y - peak);
    ctx.lineTo(mx + 330, GROUND_Y - peak * 0.55);
    ctx.lineTo(mx + 500, GROUND_Y + 10);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = night ? "rgba(220,228,250,.35)" : "rgba(255,255,255,.85)";
    ctx.beginPath();
    ctx.moveTo(mx + 190, GROUND_Y - peak);
    ctx.lineTo(mx + 222, GROUND_Y - peak + 34);
    ctx.lineTo(mx + 204, GROUND_Y - peak + 26);
    ctx.lineTo(mx + 190, GROUND_Y - peak + 40);
    ctx.lineTo(mx + 174, GROUND_Y - peak + 27);
    ctx.lineTo(mx + 160, GROUND_Y - peak + 35);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = bg.mountainShade;
    ctx.beginPath();
    ctx.moveTo(mx + 190, GROUND_Y - peak);
    ctx.lineTo(mx + 330, GROUND_Y - peak * 0.55);
    ctx.lineTo(mx + 500, GROUND_Y + 10);
    ctx.lineTo(mx + 250, GROUND_Y + 10);
    ctx.closePath();
    ctx.fill();
  }

  // 遠くの丘と木立（淡い緑）
  ctx.fillStyle = bg.hillFar;

  for (const tile of worldTiles(game.hero.x * 0.12, 480, 120)) {
    ctx.beginPath();
    ctx.ellipse(tile.x + 240, GROUND_Y + 30, 310, 122, 0, Math.PI, Math.PI * 2);
    ctx.fill();
  }

  ctx.fillStyle = bg.treeFar;

  for (const tile of worldTiles(game.hero.x * 0.12, 173, 100)) {
    const tx = tile.x + 40;
    const ty = GROUND_Y - 34 - rnd(tile.n + 7) * 62, ts = 0.7 + rnd(tile.n + 21) * 0.8;
    ctx.fillRect(tx - 2.5 * ts, ty, 5 * ts, 16 * ts);
    ctx.beginPath();
    ctx.moveTo(tx, ty - 34 * ts);
    ctx.lineTo(tx + 15 * ts, ty + 2 * ts);
    ctx.lineTo(tx - 15 * ts, ty + 2 * ts);
    ctx.closePath();
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(tx, ty - 46 * ts);
    ctx.lineTo(tx + 11 * ts, ty - 16 * ts);
    ctx.lineTo(tx - 11 * ts, ty - 16 * ts);
    ctx.closePath();
    ctx.fill();
  }

  if (night) { // 魔王城のシルエットと窓の明かり
    ctx.fillStyle = "#1a2244";
    const cx0 = 680 - game.hero.x * 0.08; // 剰余で折り返すと城が跳ぶので、なめらかにずらすだけにする
    ctx.fillRect(cx0, GROUND_Y - 190, 220, 200);

    for (const [tx, tw, th] of [[cx0 - 46, 56, 280], [cx0 + 210, 56, 280], [cx0 + 78, 64, 340]]) {
      ctx.fillRect(tx, GROUND_Y - th, tw, th + 10);
      ctx.beginPath();
      ctx.moveTo(tx - 8, GROUND_Y - th);
      ctx.lineTo(tx + tw / 2, GROUND_Y - th - 64);
      ctx.lineTo(tx + tw + 8, GROUND_Y - th);
      ctx.closePath();
      ctx.fill();
    }

    ctx.fillStyle = "#ffd76a";

    for (let i = 0; i < 14; i++) {
      const wx = cx0 - 30 + (i * 67) % 280, wy = GROUND_Y - 60 - (i * 53) % 230;
      if (Math.sin(game.time * 1.7 + i * 2.3) > -0.75) ctx.fillRect(wx, wy, 9, 13);
    }
  }

  // 近くの丘（少し濃いが前景より淡く）
  ctx.fillStyle = bg.hillNear;

  for (const tile of worldTiles(game.hero.x * 0.3, 360, 120)) {
    ctx.beginPath();
    ctx.ellipse(tile.x + 180, GROUND_Y + 38, 238, 80, 0, Math.PI, Math.PI * 2);
    ctx.fill();
  }

  // 近くの木と茂み。大きさは世界の番号で決めるので、同じ木は
  // 移動しても大きさが変わらない。
  for (const tile of worldTiles(game.hero.x * 0.3, 331, 180)) {
    const tx = tile.x + 120;
    const ts = 0.85 + rnd(tile.n + 55) * 0.6, ty = GROUND_Y + 6;
    ctx.fillStyle = bg.trunk;
    ctx.beginPath();
    ctx.moveTo(tx - 7 * ts, ty);
    ctx.quadraticCurveTo(tx - 3 * ts, ty - 44 * ts, tx - 14 * ts, ty - 66 * ts);
    ctx.lineTo(tx - 4 * ts, ty - 70 * ts);
    ctx.quadraticCurveTo(tx, ty - 50 * ts, tx + 8 * ts, ty - 68 * ts);
    ctx.lineTo(tx + 15 * ts, ty - 62 * ts);
    ctx.quadraticCurveTo(tx + 6 * ts, ty - 40 * ts, tx + 8 * ts, ty);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = bg.treeNear;
    const blobs = [
      [-26, -78, 30], [0, -98, 38], [28, -76, 30],
      [-8, -66, 28], [16, -60, 24],
    ];

    for (const [ox, oy, r] of blobs) {
      ctx.beginPath();
      ctx.arc(tx + ox * ts, ty + oy * ts, r * ts, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.fillStyle = bg.treeLight;

    for (const [ox, oy, r] of [[-16, -92, 22], [12, -104, 24], [26, -84, 18]]) {
      ctx.beginPath();
      ctx.arc(tx + ox * ts, ty + oy * ts, r * ts, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.fillStyle = "rgba(255,255,255,.20)";
    ctx.beginPath();
    ctx.arc(tx - 14 * ts, ty - 104 * ts, 16 * ts, 0, Math.PI * 2);
    ctx.fill();
  }

  // 地面：土の層と石、草の層
  const dirt = ctx.createLinearGradient(0, GROUND_Y, 0, H);
  dirt.addColorStop(0, bg.dirt[0]);
  dirt.addColorStop(0.4, bg.dirt[1]);
  dirt.addColorStop(1, bg.dirt[2]);
  ctx.fillStyle = dirt;
  ctx.fillRect(0, GROUND_Y, W, H - GROUND_Y);
  // 地面の模様と石は、世界の番号で置く。主人公が動くと地面と
  // 一緒に少しずつ動き、同じ石はずっと同じ場所から動いていく。
  // 画面の番号で置くと、模様が折り返すたびに石が入れ替わって
  // 位置がころころ変わって見えるので、そうしない。
  const groundScroll = game.hero.x * 0.85;

  for (const tile of worldTiles(groundScroll, 64, 90)) {
    const x = tile.x, i = tile.n;
    ctx.fillStyle = "rgba(0,0,0,.16)";
    ctx.beginPath();
    ctx.ellipse(x + 18 + rnd(i + 90) * 24,
                GROUND_Y + 44 + rnd(i + 3) * 30,
                15, 5, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255,230,190,.20)";
    ctx.beginPath();
    ctx.ellipse(x + 12 + rnd(i + 31) * 30,
                GROUND_Y + 30 + rnd(i + 17) * 34,
                9, 3.6, 0, 0, Math.PI * 2);
    ctx.fill();

    if (rnd(i + 61) > 0.55) {  // 石
      ctx.fillStyle = "#9aa3ab";
      ctx.beginPath();
      ctx.ellipse(x + 40, GROUND_Y + 58 + rnd(i + 5) * 18, 11, 7, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#c3ccd4";
      ctx.beginPath();
      ctx.ellipse(x + 36, GROUND_Y + 54 + rnd(i + 5) * 18, 6, 3.6, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  const grass = ctx.createLinearGradient(0, GROUND_Y - 4, 0, GROUND_Y + 24);
  grass.addColorStop(0, bg.grass[0]);
  grass.addColorStop(1, bg.grass[1]);
  ctx.fillStyle = grass;
  ctx.fillRect(0, GROUND_Y, W, 22);
  ctx.fillStyle = bg.grassTop;
  for (const tile of worldTiles(groundScroll, 64, 90)) {
    ctx.fillRect(tile.x, GROUND_Y, 30, 6);
  }

  // 草の葉と花（前景の地面際）
  ctx.lineCap = "round";

  // 草と花も世界の番号で置く。左の花へ走っていくと、花は地面と
  // 一緒に近づいてきて、やがて通り過ぎる。画面の番号で置くと
  // 花がその場で揺れるだけで、近づいてこない。
  for (const tile of worldTiles(groundScroll, 26, 60)) {
    const x = tile.x, i = tile.n;
    const sway = Math.sin(game.time * 2.4 + i) * 2;
    ctx.strokeStyle = ((i % 2) + 2) % 2 ? bg.blade[0] : bg.blade[1];
    ctx.lineWidth = 2.6;

    for (const [dx, hgt] of [[0, 13], [6, 17], [12, 11]]) {
      ctx.beginPath();
      ctx.moveTo(x + dx, GROUND_Y + 4);
      ctx.quadraticCurveTo(x + dx + sway,
                           GROUND_Y - hgt * 0.6,
                           x + dx + sway * 1.8,
                           GROUND_Y - hgt);
      ctx.stroke();
    }

    if (rnd(i + 140) > 0.78) {  // 小さな花
      const fx = x + 9, fy = GROUND_Y - 12;
      ctx.fillStyle = ["#ff8fb2", "#ffd23f", "#ffffff"][((i % 3) + 3) % 3];

      for (let k = 0; k < 5; k++) {
        const a = k * Math.PI * 2 / 5;
        ctx.beginPath();
        ctx.arc(fx + Math.cos(a) * 4, fy + Math.sin(a) * 4, 3.2, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.fillStyle = "#ff9f2e";
      ctx.beginPath();
      ctx.arc(fx, fy, 2.6, 0, Math.PI * 2);
      ctx.fill();
    }
  }
}

// heroPose：主人公の今の姿（ポーズ名）を判定して返す関数。

// JavaScriptとしては：if を上から順に調べ、最初に当たったものを
// return する。だから順番が大事で、魔法・やられ・攻撃・ジャンプ・
// 走る・待つ、の優先順位になっている。
// Math.floor(h.runTime * 9) % 2 は、走る絵を2枚交互に替える計算。

// このゲームでは：返ってきた名前で、スプライトの絵を選ぶ。
// Scratchでいう『コスチュームを○○にする』：状態を判定して、絵の名前を返す。
function heroPose(h) {
  if (h.magicPose > 0) return "magic";
  if (h.dead || h.hurt > 0) return "hurt";
  if (h.swing > 0) return h.atkStep === 2 ? "attack2" : h.atkStep === 3 ? "attack3" : "attack";
  if (!h.onGround) return "jump";
  if (Math.abs(h.vx) > 10) return Math.floor(h.runTime * 9) % 2 === 0 ? "run1" : "run2";
  return "idle";
}

// drawHero：主人公を描く関数。スプライト画像があればそれを使い、
// 無ければコードで描く（予備の絵）。index.html だけを単体で開くと
// sprites フォルダの絵が読み込めないので、この予備の絵が出るよ。
// フォルダごと開けば、いつものスプライトの絵になる。JavaScriptとしては：
// if (USE_SPRITE) の判定で描き方を分け、絵がまだ読み込めていない
// ときは下のコード描画に落ちる作りになっている。
// ctx.filter は色を変える命令で、2Pを色違いにするために使う。
// 無敵時間の間は、globalAlpha（透明度）を点滅させている。
function drawHero(h) {
  const look = h.look;

  if (USE_SPRITE) {
    const key = "hero-" + heroPose(h);

    // 主人公は1種類。2Pは色違いで表示
    if (spriteReady(key)) {
      ctx.save();
      ctx.translate(h.x, h.y);
      // 影は足元（地面）に置く。跳んでいる間は地面に残し、小さく薄くする。
      const airH = Math.max(0, GROUND_Y - h.y);
      ctx.fillStyle = "rgba(0,0,0," + Math.max(0.1, 0.34 - airH * 0.0012) + ")";
      ctx.beginPath();
      ctx.ellipse(0, GROUND_Y - h.y + 3, Math.max(16, 34 - airH * 0.07), 7, 0, 0, Math.PI * 2);
      ctx.fill();
      if (h.dead) ctx.rotate(h.dir * -1.35);
      // 2回目は体をひねって横に払い、3回目は敵の方へ前傾して切りかかる。
      // 体を空へ向けないよう、回転は小さく前向きだけにする。
      if (h.swing > 0 && h.atkStep === 2) { ctx.translate(h.dir * 3, 2); ctx.rotate(h.dir * 0.06); }
      if (h.swing > 0 && h.atkStep === 3) { ctx.translate(h.dir * 6, 0); ctx.rotate(h.dir * 0.1); }
      ctx.scale(h.dir, 1);
      if (h.invuln > 0 && Math.floor(game.time * 14) % 2 === 0) ctx.globalAlpha = 0.45;
      if (h !== game.hero) ctx.filter = "hue-rotate(150deg) saturate(1.5)";

      // 2Pは色違い
      // 絵の下端が地面より少し下に来るように描く。ぴったりだと
      // 足元に隙間が見えて、浮いているように見えるため。
      ctx.drawImage(spriteImages[key], -58, -104, 116, 116);
      ctx.filter = "none";
      if (h.swing > 0) {
        // 剣の軌跡（きせき＝剣が通った跡の光）。
        // p は「振りがどれくらい進んだか」の割合で、0から1へ増える。
        // swing は残り時間なので、1から引くと進み具合になる。
        // arc（アーク）は円弧（円の一部）を描く命令で、角度は
        // ラジアンという単位で書く。Math.PI（円周率）で半周。
        // 角度の始まりと終わりに p を足すと、振るにつれて
        // 光の帯が回っていく。2回目は ellipse（楕円＝横に長い円）で
        // 横払いらしく、3回目は大きな円弧で跳んで斬る形にしている。
        // Scratchでいう「○度回す」を少しずつ進めるのと同じ考え方。
        const p = 1 - h.swing / (h.swingDur || 0.22);
        const cols = ["", "rgba(255,255,255,.8)", "rgba(140,220,255,.9)", "rgba(255,210,63,.95)"];
        ctx.strokeStyle = cols[h.atkStep || 1];
        ctx.lineWidth = h.atkStep === 3 ? 18 : 12;
        ctx.lineCap = "round";
        ctx.beginPath();
        if (h.atkStep === 2) { ctx.ellipse(24, -40, 72, 24, 0, -0.25 + p * 0.7, 0.55 + p * 0.7); }
        else if (h.atkStep === 3) ctx.arc(14, -62, 76, -1.15 + p * 1.35, 0.05 + p * 1.35);
        else ctx.arc(12, -52, 60, -1.25 + p * 1.5, -0.1 + p * 1.5);
        ctx.stroke();
      }
      ctx.restore();
      ctx.fillStyle = "rgba(255,255,255,.95)";
      ctx.font = "bold 15px sans-serif";
      ctx.textAlign = "center";
      ctx.strokeStyle = "rgba(0,0,0,.45)";
      ctx.lineWidth = 3;
      ctx.strokeText(look.name, h.x, h.y - 118);
      ctx.fillText(look.name, h.x, h.y - 118);
      return;
    }
  }

  ctx.save();
  ctx.translate(h.x, h.y);

  // 影
  ctx.fillStyle = "rgba(0,0,0,.32)";
  ctx.beginPath();
  ctx.ellipse(0, GROUND_Y - h.y + 3, 32, 7, 0, 0, Math.PI * 2);
  ctx.fill();
  if (h.dead) ctx.rotate(h.dir * -1.35);
  ctx.scale(h.dir, 1);
  const blink = h.invuln > 0 && Math.floor(game.time * 14) % 2 === 0;
  if (blink) ctx.globalAlpha = 0.45;
  const running = Math.abs(h.vx) > 10 && h.onGround;
  const bob = running ? Math.abs(Math.sin(h.runTime * 13)) * -2 : 0;
  ctx.translate(0, bob);

  // マント
  const flutter = Math.sin(game.time * 9 + h.x * 0.05) * 5 - Math.abs(h.vx) * 0.05;
  ctx.fillStyle = look.capeColor;
  ctx.beginPath();
  ctx.moveTo(-6, -52);
  ctx.lineTo(-30 + flutter, -14 + flutter * 0.4);
  ctx.lineTo(-16, -6);
  ctx.lineTo(2, -30);
  ctx.closePath();
  ctx.fill();

  // 足
  ctx.strokeStyle = "#34495e";
  ctx.lineWidth = 9;
  ctx.lineCap = "round";
  const legSwing = running ? Math.sin(h.runTime * 13) * 15 : 0;
  ctx.beginPath();

  if (!h.onGround) {
    ctx.moveTo(0, -26);
  ctx.lineTo(13, -10);
  ctx.moveTo(0, -26);
  ctx.lineTo(-11, -14);
  }
  else {
    ctx.moveTo(0, -26);
  ctx.lineTo(legSwing, -1);
  ctx.moveTo(0, -26);
  ctx.lineTo(-legSwing, -1);
  }

  ctx.stroke();

  // 体（服）
  ctx.fillStyle = h.hurt > 0 ? "#ff6b5e" : look.mainColor;
  roundRect(-14, -56, 28, 34, 9);
  ctx.fill();
  ctx.fillStyle = "#f4c542";
  ctx.fillRect(-14, -30, 28, 6);

  // ベルト
  // 腕と剣
  const swingP = h.swing > 0 ? 1 - h.swing / (h.swingDur || 0.22) : 0;
  const armAngle = h.swing > 0
    ? (h.atkStep === 2 ? (-0.35 + swingP * 0.85)
       : h.atkStep === 3 ? (-1.5 + swingP * 2.1)
       : (-2.1 + swingP * 2.9))
    : (running ? Math.sin(h.runTime * 13) * 0.5 - 0.25
               : -0.25);
  const handX = 12 + Math.cos(armAngle) * 17, handY = -48 + Math.sin(armAngle) * 17;
  ctx.strokeStyle = "#f2c79b";
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.moveTo(10, -50);
  ctx.lineTo(handX, handY);
  ctx.stroke();

  // 剣の軌跡。swingP は振りの進み具合（0から1）、
  // armAngle は腕の角度（ラジアン）。進むほど角度が増えて、
  // 腕と剣と光の帯が一緒に回る。2回目は角度の動きを小さくして
  // 横払いに、3回目は大きく回して切りかかる形にしている。
  if (h.swing > 0) {
    ctx.strokeStyle = "rgba(255,255,255,.75)";
    ctx.lineWidth = 13;
    ctx.beginPath();
    ctx.arc(12, -48, 56, armAngle - 0.95, armAngle + 0.15);
    ctx.stroke();
    ctx.strokeStyle = "rgba(140,220,255,.55)";
    ctx.lineWidth = 22;
    ctx.beginPath();
    ctx.arc(12, -48, 56, armAngle - 0.8, armAngle);
    ctx.stroke();
  }

  // 剣
  ctx.save();
  ctx.translate(handX, handY);
  ctx.rotate(armAngle + 0.5);
  ctx.fillStyle = "#e8f2f8";
  ctx.fillRect(0, -3.5, 46, 7);
  ctx.beginPath();
  ctx.moveTo(46, -3.5);
  ctx.lineTo(58, 0);
  ctx.lineTo(46, 3.5);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#f4c542";
  ctx.fillRect(-3, -8, 6, 16);
  ctx.fillStyle = "#7a4a21";
  ctx.fillRect(-13, -3, 10, 6);
  ctx.restore();

  // 頭（絵が読み込めないときの予備の絵。スプライトと同じく、
  // 頭が大きく、顔は縦長の目だけ。口や鼻は描かない）
  ctx.fillStyle = "#f8d3a5";
  ctx.beginPath();
  ctx.arc(2, -70, 23, 0, Math.PI * 2);
  ctx.fill();

  // 髪（とがった房の塊で、シルエットで分かるように）
  ctx.fillStyle = look.hairColor;
  ctx.beginPath();
  ctx.moveTo(-21, -78);
  ctx.lineTo(-18, -100);
  ctx.lineTo(-8, -88);
  ctx.lineTo(-2, -104);
  ctx.lineTo(5, -89);
  ctx.lineTo(14, -102);
  ctx.lineTo(19, -86);
  ctx.lineTo(24, -94);
  ctx.lineTo(23, -74);
  ctx.lineTo(14, -82);
  ctx.lineTo(6, -75);
  ctx.lineTo(-2, -83);
  ctx.lineTo(-11, -75);
  ctx.lineTo(-19, -82);
  ctx.closePath();
  ctx.fill();

  // ぼうし
  if (look.hat === "bandana") {
    // はちまき：頭の丸みに沿う帯と、結び目の垂れ
    ctx.strokeStyle = "#e74c3c";
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.arc(2, -70, 22, Math.PI * 1.08, Math.PI * 1.92);
    ctx.stroke();
    ctx.fillStyle = "#e74c3c";
    ctx.beginPath();
    ctx.moveTo(-19, -82);
    ctx.lineTo(-32, -64 + flutter * 0.5);
    ctx.lineTo(-24, -62 + flutter * 0.5);
    ctx.lineTo(-16, -74);
    ctx.closePath();
    ctx.fill();
  } else if (look.hat === "crown") {
    ctx.fillStyle = "#ffd23f";
    ctx.beginPath();
    ctx.moveTo(-14, -88);
    ctx.lineTo(-14, -104);
    ctx.lineTo(-6, -94);
    ctx.lineTo(2, -107);
    ctx.lineTo(9, -94);
    ctx.lineTo(16, -104);
    ctx.lineTo(16, -88);
    ctx.closePath();
    ctx.fill();
  }

  // 顔：縦長の目2つだけ（白い上部＋色の部分＋光の点）
  if (h.dead || h.hurt > 0) {
    ctx.strokeStyle = "#222";
    ctx.lineWidth = 2.6;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(2, -66);
    ctx.lineTo(9, -60);
    ctx.moveTo(13, -66);
    ctx.lineTo(20, -60);
    ctx.stroke();
  } else {
    for (const ex of [6, 17]) {
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.ellipse(ex, -66, 3.8, 8, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#2b6cb0";
      ctx.beginPath();
      ctx.ellipse(ex, -63, 3, 4.6, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(ex - 1, -66, 1.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.restore();

  // 名前
  ctx.fillStyle = "rgba(255,255,255,.95)";
  ctx.font = "bold 15px sans-serif";
  ctx.textAlign = "center";
  ctx.strokeStyle = "rgba(0,0,0,.45)";
  ctx.lineWidth = 3;
  ctx.strokeText(look.name, h.x, h.y - 112);
  ctx.fillText(look.name, h.x, h.y - 112);
}

// drawEnemy：敵を描く関数。跳ねる動きは hop の値で作る。

// JavaScriptとしては：Math.sin は波の値を返す関数で、
// 時間とともに滑らかに上下する動きを作るのに使う。
// 潰れと伸び（squash）は、横と縦の倍率を逆に変えることで表す。

// このゲームでは：当たった瞬間は白く光り、凍っているときは
// 青白くなって氷の結晶が出る。体力バーは減ったときだけ出る。
function drawEnemy(e) {
  const s = e.type.scale;

  if (USE_SPRITE && spriteReady(e.kind)) {
    const squash = 1 + Math.sin(e.hop) * 0.09;
    const hopY = Math.abs(Math.sin(e.hop)) * -6 * s;
    const w = 104 * s, hgt = 104 * s;
    ctx.save();
    ctx.translate(e.x, e.y);
    // 影は地面の上に広く置く。体の下端は地面より下まで沈めて、
    // 足元から向こうの背景が見えないようにする（浮いて見える原因）。
    ctx.fillStyle = "rgba(0,0,0,.38)";
    ctx.beginPath();
    ctx.ellipse(0, GROUND_Y - e.y + 5, 42 * s, 8 * s, 0, 0, Math.PI * 2);
    ctx.fill();
    const sink = Math.min(16, 13 * s);
    ctx.translate(0, hopY + sink);
    ctx.scale(squash, 2 - squash);
    if (e.flash > 0) ctx.globalAlpha = 0.55;
    if (e.freeze > 0) ctx.filter = "hue-rotate(160deg) brightness(1.25) saturate(0.7)";
    ctx.drawImage(spriteImages[e.kind], -w / 2, -hgt + 2, w, hgt);
    ctx.filter = "none";

    if (e.freeze > 0) { // 氷の結晶
      ctx.fillStyle = "rgba(170,225,255,.75)";
      ctx.beginPath();
      ctx.moveTo(-w * 0.42, 4);
      ctx.lineTo(-w * 0.3, -hgt * 0.72);
      ctx.lineTo(0, -hgt * 0.95);
      ctx.lineTo(w * 0.3, -hgt * 0.72);
      ctx.lineTo(w * 0.42, 4);
      ctx.closePath();
      ctx.fill();
    }

    ctx.restore();

    if (e.hp < e.maxHp && !isBoss(e)) {
      const bw = 58 * s;
      ctx.fillStyle = "rgba(0,0,0,.45)";
      roundRect(e.x - bw / 2, e.y - 104 * s + hopY, bw, 8, 4);
      ctx.fill();
      ctx.fillStyle = "#ff5252";
      roundRect(e.x - bw / 2 + 1.5,
                e.y - 104 * s + hopY + 1.5,
                (bw - 3) * Math.max(e.hp, 0) / e.maxHp,
                5, 2.5);
      ctx.fill();
    }

    return;
  }

  const squash = 1 + Math.sin(e.hop) * 0.09;
  const hopY = Math.abs(Math.sin(e.hop)) * -6 * s;
  ctx.save();
  ctx.translate(e.x, e.y);
  ctx.fillStyle = "rgba(0,0,0,.38)";
  ctx.beginPath();
  ctx.ellipse(0, GROUND_Y - e.y + 5, 40 * s, 8 * s, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.translate(0, hopY + Math.min(12, 9 * s));
  ctx.scale(squash * s, (2 - squash) * s);
  const body = e.flash > 0 ? "#ffffff" : e.type.color;
  const grad = ctx.createLinearGradient(0, -62, 0, 0);
  grad.addColorStop(0, body);
  grad.addColorStop(1, e.type.dark);
  ctx.fillStyle = e.flash > 0 ? "#ffffff" : grad;
  // 地面側も丸い体（下が平らな半円にしない）
  ctx.beginPath();
  ctx.moveTo(-34, -8);
  ctx.bezierCurveTo(-37, -36, -20, -60, 0, -60);
  ctx.bezierCurveTo(20, -60, 37, -36, 34, -8);
  ctx.bezierCurveTo(28, 3, 14, 6, 0, 6);
  ctx.bezierCurveTo(-14, 6, -28, 3, -34, -8);
  ctx.closePath();
  ctx.fill();

  // つや
  ctx.fillStyle = "rgba(255,255,255,.5)";
  ctx.beginPath();
  ctx.ellipse(-13, -40, 9, 14, -0.5, 0, Math.PI * 2);
  ctx.fill();

  // 目：縦長の目2つだけ（スプライトと同じ約束。口や眉は描かない）
  const lookDir = game.hero.x > e.x ? 1.6 : -1.6;
  for (const ex of [-11, 11]) {
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.ellipse(ex, -30, 4.6, 9, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#1c2733";
    ctx.beginPath();
    ctx.ellipse(ex + lookDir, -27, 3.8, 6, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(ex + lookDir - 1.2, -30, 1.4, 0, Math.PI * 2);
    ctx.fill();
  }

  if (isBoss(e)) { // 王冠
    ctx.fillStyle = "#ffd23f";
    ctx.beginPath();
    ctx.moveTo(-17, -54);
    ctx.lineTo(-17, -72);
    ctx.lineTo(-8, -60);
    ctx.lineTo(0, -76);
    ctx.lineTo(8, -60);
    ctx.lineTo(17, -72);
    ctx.lineTo(17, -54);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = "#e74c3c";
    ctx.beginPath();
    ctx.arc(0, -58, 4, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.restore();

  // HPバー
  if (e.hp < e.maxHp && !isBoss(e)) {
    const w = 58 * s;
    ctx.fillStyle = "rgba(0,0,0,.45)";
    roundRect(e.x - w / 2, e.y - 78 * s + hopY, w, 8, 4);
    ctx.fill();
    ctx.fillStyle = "#ff5252";
    roundRect(e.x - w / 2 + 1.5,
              e.y - 78 * s + hopY + 1.5,
              (w - 3) * Math.max(e.hp, 0) / e.maxHp,
              5, 2.5);
    ctx.fill();
  }
}

// drawBar：体力バーやゲージを描く関数。ratio は0〜1の割合。

// JavaScriptとしては：引数が多い関数は、呼ぶときに順番を
// 間違えないことが大事。ここでは場所・大きさ・割合・色・文字の順。

// このゲームでは：主人公・2P・魔法ゲージ・ボスの体力に使い回す。
function drawBar(x, y, w, h, ratio, color, label) {
  ctx.fillStyle = "rgba(0,0,0,.5)";
  roundRect(x - 2, y - 2, w + 4, h + 4, 8);
  ctx.fill();
  ctx.fillStyle = "#3a4356";
  roundRect(x, y, w, h, 6);
  ctx.fill();
  ctx.fillStyle = color;

  if (ratio > 0) {
    roundRect(x, y, Math.max(w * ratio, 10), h, 6);
  ctx.fill();
  }

  if (label) {
    ctx.fillStyle = "#fff";
    ctx.font = "bold 14px sans-serif";
    ctx.textAlign = "left";
    ctx.fillText(label, x + 8, y + h - 4);
  }
}

// drawHUD：画面の上の表示（体力・ゲージ・ステージ・倒した数）を描く関数。

// JavaScriptとしては：
// "ステージ" + game.stage + "「" +... の + は、文字をつなぐ働き。
// 数字も文字に変えられてつながる。算数の足し算とは別物だよ。
// find は、配列の中で条件に合う最初のものを探す命令。

// このゲームでは：
// 点数やタイムの表示はここ。
// つぎにやりたくなったら：スコアと記録
function drawHUD() {
  drawBar(18, 16, 240, 20, game.hero.hp / game.hero.maxHp, "#ff5252",
          "❤ " + HERO.name + " " + Math.max(game.hero.hp, 0));

  if (MODE === "versus") {
    drawBar(W - 258, 16, 240, 20, game.hero2.hp / game.hero2.maxHp, "#b04df0",
            "❤ " + HERO2.name + " " + Math.max(game.hero2.hp, 0));
  } else {
    const mSel = magicCfg();
    const ready = game.magic >= mSel.cost;
    drawBar(18, 44, 240, 16, game.magic / 100, ready ? "#ffd23f" : "#9b59b6",
            mSel.icon + " " + mSel.name
            + (ready ? " OK！（絵をタップ／キー）"
                     : " ゲージ" + Math.floor(game.magic)
                       + "/" + mSel.cost));
    ctx.fillStyle = "#fff";
    ctx.font = "bold 21px sans-serif";
    ctx.textAlign = "right";
    ctx.strokeStyle = "rgba(0,0,0,.5)";
    ctx.lineWidth = 4;
    const stageLabel = "ステージ" + game.stage + "「" + stageCfg().name + "」";
    ctx.strokeText(stageLabel, W - 18, 36);
    ctx.fillText(stageLabel, W - 18, 36);
    const score = "たおした数 " + game.kills + " / " + stageCfg().need;
    ctx.strokeText(score, W - 18, 64);
    ctx.fillText(score, W - 18, 64);

    if (game.combo >= 2) {
      ctx.font = "bold 27px sans-serif";
      ctx.fillStyle = "#ffd23f";
      const combo = game.combo + " コンボ！";
      ctx.strokeText(combo, W - 18, 98);
      ctx.fillText(combo, W - 18, 98);
    }

    const boss = game.enemies.find(e => isBoss(e) && !e.dead);

    if (boss) {
      drawBar(W / 2 - 220, 16, 440, 22, boss.hp / boss.maxHp, "#b04df0",
              "👑 " + stageCfg().bossName + " " + Math.max(boss.hp, 0));
    }
  }

  if (game.messageTimer > 0 && game.message) {
    ctx.font = "bold 34px sans-serif";
    ctx.textAlign = "center";
    ctx.globalAlpha = Math.min(1, game.messageTimer);
    ctx.strokeStyle = "rgba(0,0,0,.6)";
    ctx.lineWidth = 7;
    ctx.strokeText(game.message, W / 2, 128);
    ctx.fillStyle = "#fff";
    ctx.fillText(game.message, W / 2, 128);
    ctx.globalAlpha = 1;
  }
}

// drawLightning：雷の魔法のエフェクトを描く関数。

// JavaScriptとしては：while 文で、稲妻の線を少しずつ下へ伸ばしながら
// 横にランダムにずらす。だから毎回違う形の雷になる。

// このゲームでは：魔法の size が大きいほど雷の本数が増える。
function drawLightning() {
  if (game.lightning <= 0) return;
  ctx.fillStyle = "rgba(190,160,255," + (game.lightning * 0.55) + ")";
  ctx.fillRect(0, 0, W, H);

  for (const e of game.enemies) {
    if (e.dead) continue;

    for (let b = 0; b < (game.boltCount || 3); b++) { // sizeで雷の本数が増える
      ctx.strokeStyle = "#ffe95e";
      ctx.lineWidth = 5;
      ctx.lineJoin = "round";
      ctx.beginPath();
      let x = e.x + (Math.random() * 90 - 45), y = 0;
      ctx.moveTo(x, y);

      while (y < e.y - 50) {
        y += 46;
      x += Math.random() * 44 - 22;
      ctx.lineTo(x, y);
      }

      ctx.lineTo(e.x, e.y - 40);
      ctx.stroke();
      ctx.strokeStyle = "rgba(255,255,255,.9)";
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    drawMagicSprite("magic-thunder", e.x, e.y - 70, 130 * Math.max(0.6, (game.boltCount || 3) / 3));
  }
}

// draw：画面全体を1回描く関数。描く順番が、そのまま重なり順になる。
// 背景 → 敵 → 弾 → 主人公 → 魔法のエフェクト → 粒 → 雷 →
// ダメージの数字 → 上の表示、の順だよ。

// JavaScriptとしては：
// 画面の揺れは、全体をランダムに少しずらして描くことで表す。
// save と restore で、ずらした設定を元に戻している。
// 三項演算子で、ダメージの数字の色を種類ごとに選んでいる。
function draw() {
  ctx.save();

  if (game.shake > 0) {
    ctx.translate(Math.random() * game.shake - game.shake / 2,
                  Math.random() * game.shake - game.shake / 2);
  }

  drawBackground();
  for (const e of game.enemies) drawEnemy(e);

  for (const pr of game.projectiles) { // 魔王の魔法の弾
    const g = ctx.createRadialGradient(pr.x, pr.y, 2, pr.x, pr.y, 22);
    g.addColorStop(0, "rgba(255,255,255,.95)");
    g.addColorStop(0.35, "rgba(200,120,255,.9)");
    g.addColorStop(1, "rgba(140,60,220,0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(pr.x, pr.y, 22, 0, Math.PI * 2);
    ctx.fill();
  }

  if (STEP.hero) drawHero(game.hero);
  if (MODE === "versus") drawHero(game.hero2);

  if (game.flame > 0) { // 炎の魔法：前方へ大きな炎
    const fx = game.hero.x + game.flameDir * 60, fy = game.hero.y - 52;

    for (let i = 0; i < 26; i++) {
      const t2 = i / 26, r = 46 * game.flameSize * (1 - t2 * 0.55) *
            Math.min(game.flame / 0.4, 1.6);
      const g = ctx.createRadialGradient(fx + game.flameDir * t2 * game.flameRange, fy - t2 * 26, 2,
        fx + game.flameDir * t2 * game.flameRange,
        fy - t2 * 26, r);
      g.addColorStop(0, "rgba(255,240,170,.9)");
      g.addColorStop(0.45, "rgba(255,140,40,.75)");
      g.addColorStop(1, "rgba(220,60,20,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(fx + game.flameDir * t2 * game.flameRange, fy - t2 * 26, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  if (game.flame > 0) { // 自作の炎の絵があれば重ねて描く
    const fx2 = game.hero.x + game.flameDir * 60, fy2 = game.hero.y - 52;

    for (let i = 0; i < 3; i++) {
      const t3 = 0.25 + i * 0.3;
      ctx.save();

      if (game.flameDir < 0) {
        ctx.translate(fx2 + game.flameDir * t3 * game.flameRange, 0);
      ctx.scale(-1, 1);
      ctx.translate(-(fx2 + game.flameDir * t3 * game.flameRange), 0);
      }

      drawMagicSprite("magic-fire", fx2 + game.flameDir * t3 * game.flameRange, fy2 - t3 * 26,
                      150 * game.flameSize * (1 - t3 * 0.3));
      ctx.restore();
    }
  }

  if (game.healFx > 0) { // 回復の魔法：主人公のまわりが緑に光る
    const g2 = ctx.createRadialGradient(game.hero.x, game.hero.y - 55, 4,
                                        game.hero.x, game.hero.y - 55, 95);
    g2.addColorStop(0, "rgba(190,255,205,.85)");
    g2.addColorStop(1, "rgba(90,220,140,0)");
    ctx.fillStyle = g2;
    ctx.beginPath();
    ctx.arc(game.hero.x, game.hero.y - 55, 95, 0, Math.PI * 2);
    ctx.fill();
  }

  if (game.iceFx > 0) { // 氷の魔法：画面が青白く光る
    ctx.fillStyle = "rgba(160,220,255," + (game.iceFx * 0.4) + ")";
    ctx.fillRect(0, 0, W, H);
    for (const e of game.enemies) if (!e.dead)
      drawMagicSprite("magic-ice", e.x, e.y - 55, 120);
  }

  for (const p of game.particles) {
    ctx.globalAlpha = Math.max(p.life / p.maxLife, 0);
    ctx.fillStyle = p.color;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.globalAlpha = 1;
  drawLightning();

  for (const d of game.dmgTexts) {
    ctx.globalAlpha = Math.min(d.life / 0.4, 1);
    ctx.font = "bold " + (d.crit ? 40 : 29) + "px sans-serif";
    ctx.textAlign = "center";
    ctx.strokeStyle = "rgba(0,0,0,.65)";
    ctx.lineWidth = 6;
    const label = d.crit ? d.text + "！" : d.text;
    ctx.strokeText(label, d.x, d.y);
    ctx.fillStyle = d.hero ? "#ff6b5e" : d.byMagic ? "#d9a5ff" : d.crit ? "#ffd23f" : "#ffffff";
    ctx.fillText(label, d.x, d.y);
  }

  ctx.globalAlpha = 1;
  ctx.restore();
  drawHUD();
}

// ================================================================
// メインループ：update（進める）と draw（描く）を繰り返す。
// ================================================================
// ---------- メインループ ----------

// JavaScriptとしては：performance.now() は、今の時刻を細かく教えてくれる。
// 前回との差が dt（進める時間）になる。Math.min で上限を付けるのは、
// タブを離れていたときに一気に進みすぎないためだよ。
// requestAnimationFrame は「次の画面の描き替えのときに呼んで」という
// 予約。loop の中で自分自身を予約し直すことで、繰り返しになる。
// これがゲームループで、プログラムが動き続ける仕組みだよ。
let lastTime = performance.now();

// Scratchでいう『ずっと』：loop が自分を予約し直して、update と draw を繰り返す。
function loop(now) {
  const dt = Math.min((now - lastTime) / 1000, 0.05);
  lastTime = now;
  update(dt);
  draw();
  requestAnimationFrame(loop);
}

requestAnimationFrame(loop);

// PWA：インターネットにつながっていないとき（オフライン）でも
// 遊べるようにする仕組み。https（安全な住所）か localhost
// （自分のコンピューターの中）のときだけ動く。
// sw.js という係に、ゲームのファイルを覚えておくよう予約する。

// JavaScriptとしては："serviceWorker" in navigator は、その道具が
// ブラウザにあるかどうかを調べる判定。無い環境では何もしない。
// catch は、失敗しても止まらないための受け止めだよ。
if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}

// テスト用の入口（本には出てこない）
// window.GAME は、動作確認のために中身を外から見られるようにする入口。
// 遊ぶときには使わない。オブジェクトに、状態と関数をまとめて入れている。
window.GAME = { game, SETTINGS, STEP, HERO, HERO2, MODE, BOSS_ON, keys,
                startGame, spawnEnemy, castMagic,
                castSelectedMagic, selectMagic, magicCfg, castMagicIndex,
                MAGICS, heroPose, spriteReady, spriteImages, swordDamageFor, swordKnockFor, unleashMagic,
                damageEnemy, hurtHero, spriteReady, USE_SPRITE, touchDistance, bodyDistance, update,
                playSound, audioState, STAGES, stageCfg, advanceStage, worldTiles };
