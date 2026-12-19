#!/usr/bin/env python3
"""意味のまとまりごとに空行を入れて、塊として読める形にする。

対象は正本 src/starter の index.html / style.css / game.js / はじめて.html。
コードそのもの（命令・コメントの文面）は変えず、空行の挿入だけを行う。
冪等：すでに空行がある場所には重ねて入れない。
"""
import re
from pathlib import Path

SRC = Path.home() / "workspace/goals/5-pwa/hidden_files/src/starter"

SUBHEAD = re.compile(r"^(\s*)//\s*(JavaScriptとしては|このゲームでは|Scratchでは|Scratchでいうと)[：:]")
CONTROL = re.compile(r"^(\s*)(if|for|while|switch|try)\b.*\{\s*(//.*)?$")
FUNC = re.compile(r"^function\s")
TOPDECL = re.compile(r"^(const|let|var)\s")
CARD = re.compile(r"^\s*\{\s*name:")
CASE = re.compile(r"^\s*(case\b|default:)")


def strip_code(line, in_block):
    """文字列とコメントを除いたコード部分を返す（括弧の深さ計算用）。"""
    out = []
    i = 0
    while i < len(line):
        if in_block:
            end = line.find("*/", i)
            if end < 0:
                return "".join(out), True
            i = end + 2
            in_block = False
            continue
        if line.startswith("//", i):
            break
        if line.startswith("/*", i):
            in_block = True
            i += 2
            continue
        c = line[i]
        if c in "\"'":
            j = i + 1
            while j < len(line):
                if line[j] == "\\":
                    j += 2
                    continue
                if line[j] == c:
                    break
                j += 1
            i = j + 1
            out.append('""')
            continue
        out.append(c)
        i += 1
    return "".join(out), in_block


def is_comment(line, in_block_before):
    s = line.strip()
    return in_block_before or s.startswith("//") or s.startswith("/*") or s.startswith("*")


def format_js(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    depth = 0
    in_block = False
    prev = None          # 直前の非空行
    prev_code = ""       # 直前の非空行のコード部分
    prev_was_comment = False
    prev_depth_after = 0

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            if out and out[-1] != "":
                out.append("")
            continue
        # コメントだけの区切り行（// だけ）は本物の空行にする
        if line.strip() == "//":
            if out and out[-1] != "":
                out.append("")
            continue

        code, in_block_after = strip_code(line, in_block)
        comment = is_comment(line, in_block)
        indent = len(line) - len(line.lstrip())
        stripped = line.strip()

        blank = False
        if prev is not None and out and out[-1] != "":
            prev_stripped = prev.strip()
            # 1) コードの直後に来るコメントの塊の前（説明と対象を1塊に）
            if comment and not prev_was_comment:
                # 開き括弧の直後や case の直後のコメントは塊の中なので入れない
                if not prev_code.rstrip().endswith(("{", "(", "[", ",")) \
                        and not CASE.match(prev):
                    blank = True
            # 2) コメント内の小見出しの前
            if comment and prev_was_comment and SUBHEAD.match(line):
                blank = True
            # 3) トップレベルの関数の前（コメントが無い場合）
            if not comment and indent == 0 and FUNC.match(line) and not prev_was_comment:
                blank = True
            # 4) 閉じたまとまり（}; / } / ];）の直後のトップレベル宣言
            if not comment and indent == 0 and TOPDECL.match(line) \
                    and prev_stripped in ("};", "}", "];") :
                blank = True
            # 5) 制御ブロック（if/for/while/switch/try）の前
            if not comment and CONTROL.match(line) and not prev_was_comment \
                    and not prev_code.rstrip().endswith(("{", "(", "[", ",", "else")) \
                    and not CASE.match(prev) \
                    and not prev_stripped.startswith("else"):
                blank = True
            # 6) ブロックを閉じた直後の次の文（else/catch/閉じ括弧類は除く）
            if not comment and prev_stripped in ("}", "};") \
                    and not stripped.startswith(("else", "catch", "}", ")", "]", ";", ".")) \
                    and not CASE.match(line):
                blank = True
            # 7) 配列の中のカード（ステージ設定など）の前
            if CARD.match(line) and prev_stripped.endswith("} },"):
                blank = True
            # 8) case の塊の前（直前が break; のとき）
            if CASE.match(line) and prev_stripped.startswith("break"):
                blank = True
            # 9) オブジェクトの中のカード（曲の設定など）の前
            if re.match(r"^\s{2}\w+: \{", line) and prev_stripped == "},":
                blank = True

        if blank:
            out.append("")
        out.append(line)

        depth += code.count("{") + code.count("[") + code.count("(")
        depth -= code.count("}") + code.count("]") + code.count(")")
        prev = line
        prev_code = code
        prev_was_comment = comment
        prev_depth_after = depth
        in_block = in_block_after

    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def format_css(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    prev = None
    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            if out and out[-1] != "":
                out.append("")
            continue
        # ルールの開始（セレクタ行やコメント）の前に空行
        if prev is not None and out and out[-1] != "" and prev.strip() == "}":
            out.append("")
        out.append(line)
        prev = line
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def format_html(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = []
    prev = None
    in_comment = False
    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            if out and out[-1] != "":
                out.append("")
            continue
        stripped = line.strip()
        blank = False
        if prev is not None and out and out[-1] != "" and not in_comment:
            p = prev.strip()
            # 大きな区切り：<!DOCTYPE> / <head> / <body> / </head> の前後
            if stripped.startswith("<!DOCTYPE") and p.endswith("-->"):
                blank = True
            if stripped in ("<head>", "<body>") and not p.startswith("<html"):
                blank = True
            if stripped.startswith('<link rel="manifest"') or stripped.startswith("<title>"):
                blank = True
            # コメントの塊の前（部品のグループの区切り）
            if stripped.startswith("<!--") and not p.endswith(("<!--",)) \
                    and p not in ("<body>", "<head>"):
                blank = True
            # ボタンのグループの区切り
            if 'id="btnMagic"' in stripped or 'id="btnP2Left"' in stripped \
                    or 'id="btnSelThunder"' in stripped:
                blank = True
            if stripped.startswith("<style>") or stripped.startswith("</style>"):
                blank = True
            # style の中のルールの前
            if re.match(r"^\s*(body|h1|\.btn)\s*\{", line) and prev.strip() == "}":
                blank = True
        if blank:
            out.append("")
        out.append(line)
        if "<!--" in line and "-->" not in line:
            in_comment = True
        elif "-->" in line:
            in_comment = False
        prev = line
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def main():
    jobs = [("game.js", format_js), ("style.css", format_css),
            ("index.html", format_html), ("はじめて.html", format_html)]
    for name, fn in jobs:
        path = SRC / name
        before = path.read_text(encoding="utf-8")
        after = fn(before)
        # 空行以外の行が変わっていないことを保証する
        strip = lambda t: [l.rstrip() for l in t.split("\n")
                           if l.strip() and l.strip() != "//"]
        assert strip(before) == strip(after), f"{name}: 空行以外の変更がある"
        path.write_text(after, encoding="utf-8")
        b = sum(1 for l in before.split("\n") if not l.strip())
        a = sum(1 for l in after.split("\n") if not l.strip())
        print(f"{name}: {len(before.splitlines())}行→{len(after.splitlines())}行 "
              f"空行 {b}→{a}")


if __name__ == "__main__":
    main()
