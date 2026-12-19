#!/usr/bin/env python3
"""スターターにミッションを順に適用して段階ファイルと完成版を作る。
冊子に載せる書き換え（missions.json）と同一データを使うため、
冊子の手順どおりに実行した結果そのものが検証対象になる。
ゲームは index.html（土台）／style.css（見た目）／game.js（動き）の3ファイル。
ミッションごとに書き換え対象ファイル（file）を持ち、対象ごとに累積適用する。
サンプルページ「はじめて.html」はHTML/CSS体験用に同梱する。"""
import json, shutil, sys
from pathlib import Path

BASE = Path.home() / "workspace/goals/5-pwa"
SRC = BASE / "hidden_files/src/starter"
VERIFY = BASE / "hidden_files/verify"
FILES = BASE / "files"
ASSETS = ["manifest.webmanifest", "icon-192.png", "icon-512.png", "sw.js"]
GAME_FILES = ["index.html", "style.css", "game.js", "はじめて.html"]

missions = json.loads((BASE / "hidden_files/missions.json").read_text(encoding="utf-8"))["missions"]
cur = {f: (SRC / f).read_text(encoding="utf-8") for f in GAME_FILES}

def apply_patches(text, patches, label):
    for p in patches:
        count = text.count(p["find"])
        if count != 1:
            sys.exit(f"NG {label}: find が {count} 件（1件でなければならない）: {p['find']!r}")
        text = text.replace(p["find"], p["replace"], 1)
        print(f"OK {label}: {p['find'][:40]} -> {p['replace'][:40]}")
    return text

def emit(dest, texts):
    dest.mkdir(parents=True, exist_ok=True)
    for f, t in texts.items():
        (dest / f).write_text(t, encoding="utf-8")
    for a in ASSETS:
        shutil.copy(SRC / a, dest / a)
    shutil.copytree(SRC / "sprites", dest / "sprites", dirs_exist_ok=True)
    print(f"emit {dest}")

# stage0 = スターターそのまま
emit(VERIFY / "stage0", cur)
emit(FILES / "スターター", cur)

# ミッションを累積適用（対象ファイルごとに進める）
for m in missions:
    target = m.get("file", "game.js")
    if target not in cur:
        sys.exit(f"NG mission{m['id']}: 対象ファイル {target} が無い")
    cur[target] = apply_patches(cur[target], m["patches"], f"mission{m['id']}({target})")
    emit(VERIFY / f"stage{m['id']}", cur)
    if m["id"] == 11:
        # 完成版 = ミッション11まで適用した状態（対戦は含めない）
        emit(FILES / "完成版", cur)
        emit(VERIFY / "complete", cur)

print("build done")
