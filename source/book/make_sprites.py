#!/usr/bin/env python3
"""スプライト例を生成する（透明PNG）。
主人公3セット（hero/knight/rival）×6ポーズ、スライム、はやいスライム、ボス。
子供はこれをそのまま使うだけでよく、自作は発展ミッション。

設計方針（sprite-redesign-plan.md 参照）:
- シルエットでポーズが読めるよう誇張する（前傾・脚の開き・剣の軌跡）
- 輪郭線＋左上光源の3階調陰影、マント／はちまきのフォロースルー
- 4倍で描いて縮小し、滑らかな線にする
"""
from PIL import Image, ImageDraw
import math
from pathlib import Path

OUT = Path.home() / "workspace/goals/5-pwa/hidden_files/src/starter/sprites"
OUT.mkdir(parents=True, exist_ok=True)
SS = 4  # スーパーサンプリング倍率
OUTLINE = (38, 32, 52, 255)

def shade(c, f):
    """色を明るく(f>1)／暗く(f<1)する"""
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)

SETS = {
    "hero": dict(
        main=(52, 116, 214), cape=(222, 62, 48), hair=(96, 56, 28),
        hat="bandana", skin=(246, 188, 134), pants=(46, 64, 92),
        boot=(110, 66, 34), emblem=(255, 209, 63), eye=(36, 104, 222),
        face="hot"),
}

class C:
    """256座標系で描くキャンバス（内部はSS倍）"""
    def __init__(self, size=256):
        self.size = size
        self.img = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def _p(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def poly(self, pts, fill, outline=True, ow=3.2):
        self.d.polygon(self._p(pts), fill=fill)
        if outline:
            self.d.line(self._p(pts + [pts[0]]), fill=OUTLINE,
                        width=int(ow * SS), joint="curve")
            for x, y in pts:
                r = ow * SS / 2
                self.d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r],
                               fill=OUTLINE)

    def ellipse(self, box, fill, outline=True, ow=3.2):
        b = [v * SS for v in box]
        self.d.ellipse(b, fill=fill)
        if outline:
            self.d.ellipse(b, outline=OUTLINE, width=int(ow * SS))

    def line(self, pts, fill, w, outline=False):
        if outline:  # 輪郭付きの太線（手足用）
            self.line(pts, OUTLINE, w + 5)
        self.d.line(self._p(pts), fill=fill, width=int(w * SS), joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = w * SS / 2
            self.d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=fill)

    def arc(self, box, a0, a1, fill, w):
        self.d.arc([v * SS for v in box], a0, a1, fill=fill, width=int(w * SS))

    def pieslice(self, box, a0, a1, fill):
        self.d.pieslice([v * SS for v in box], a0, a1, fill=fill)

    def finish(self):
        return self.img.resize((self.size, self.size), Image.LANCZOS)

def boot(c, ankle, direction, color):
    """方向を向いたブーツ（direction: 1=前, -1=後ろ, 0=下）"""
    x, y = ankle
    if direction == 0:
        pts = [(x - 8, y - 12), (x + 9, y - 12), (x + 11, y + 4), (x + 16, y + 10),
               (x - 6, y + 10)]
    else:
        d = direction
        pts = [(x - 8, y - 13), (x + 8, y - 13), (x + 9 * d, y + 2),
               (x + 22 * d, y + 6), (x + 22 * d, y + 11), (x - 8, y + 11)]
    c.poly(pts, color)
    c.poly([(px, py) for px, py in pts[:2]] +
           [(pts[1][0], pts[1][1] + 6), (pts[0][0], pts[0][1] + 6)],
           shade(color, 1.35), outline=False)
    # 履き口の折り返し（縁取り線）と爪先の光
    c.line([(pts[0][0], pts[0][1] + 6), (pts[1][0], pts[1][1] + 6)],
           shade(color, 0.62), 2.6)
    c.ellipse([x + 2, y + 1, x + 15, y + 8], (255, 255, 255, 70), outline=False)

def sword(c, hand, ang, length=112, glow=False):
    """大きな剣。ang: ラジアン（0=右, 正=下向き）"""
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx  # 垂直方向
    grip_end = (hx - dx * 20, hy - dy * 20)
    c.line([grip_end, (hx + dx * 6, hy + dy * 6)], (104, 62, 30, 255), 11, outline=True)
    for i in range(4):  # 柄の革巻き（斜め線）
        t = -16 + i * 6
        wx, wy = hx + dx * t, hy + dy * t
        c.line([(wx + px * 5 - dx * 3, wy + py * 5 - dy * 3),
                (wx - px * 5 + dx * 3, wy - py * 5 + dy * 3)], (70, 40, 20, 255), 2.6)
    # 鍔
    gx, gy = hx + dx * 10, hy + dy * 10
    c.line([(gx + px * 19, gy + py * 19), (gx - px * 19, gy - py * 19)],
           (245, 190, 52, 255), 10, outline=True)
    c.ellipse([grip_end[0] - 8, grip_end[1] - 8, grip_end[0] + 8, grip_end[1] + 8],
              (245, 190, 52, 255))
    c.ellipse([grip_end[0] - 4, grip_end[1] - 4, grip_end[0] + 4, grip_end[1] + 4],
              (226, 52, 68, 255), ow=1.8)  # 柄頭の宝石
    c.ellipse([gx - 5, gy - 5, gx + 5, gy + 5], (64, 170, 255, 255), ow=1.8)  # 鍔の宝石
    # 刃（根元から先細り）
    bx, by = hx + dx * 14, hy + dy * 14
    tip = (hx + dx * length, hy + dy * length)
    mid = (hx + dx * (length - 26), hy + dy * (length - 26))
    blade = [(bx + px * 8, by + py * 8), (mid[0] + px * 6.5, mid[1] + py * 6.5), tip,
             (mid[0] - px * 6.5, mid[1] - py * 6.5), (bx - px * 8, by - py * 8)]
    c.poly(blade, (186, 212, 236, 255))
    # 刃のハイライト（左上光源）と血溝
    hl = [(bx + px * 8, by + py * 8), (mid[0] + px * 6.5, mid[1] + py * 6.5), tip,
          (hx + dx * (length - 8), hy + dy * (length - 8)),
          (bx + px * 1, by + py * 1)]
    c.poly(hl, (238, 248, 255, 255), outline=False)
    c.line([(bx, by), (hx + dx * (length - 30), hy + dy * (length - 30))],
           (130, 162, 196, 255), 3)
    if glow:
        c.ellipse([tip[0] - 10, tip[1] - 10, tip[0] + 10, tip[1] + 10],
                  (255, 255, 255, 140), outline=False)

def grip_hand(c, hand, ang, skin):
    """柄を巻く4本の指と親指。angは剣の方向"""
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    # 手の甲（柄の後ろ側）
    c.ellipse([hx - 13, hy - 13, hx + 13, hy + 13], skin)
    # 4本の指：柄に沿って並び、柄を横切る丸い節として描く
    for i in range(4):
        t = -9 + i * 6.5
        fx, fy = hx + dx * t, hy + dy * t
        c.line([(fx + px * 8, fy + py * 8), (fx - px * 8, fy - py * 8)],
               skin, 9, outline=True)
        # 指先の丸みと爪の光
        tx, ty = fx - px * 8, fy - py * 8
        c.ellipse([tx - 4.5, ty - 4.5, tx + 4.5, ty + 4.5], skin, ow=2)
        c.ellipse([tx - 2, ty - 3, tx + 2, ty + 1], (255, 235, 220, 200), outline=False)
        # 指の節の影線
        c.line([(fx + px * 3, fy + py * 3), (fx - px * 3, fy - py * 3)],
               shade(skin, 0.78), 2)
    # 親指（反対側から回す）
    tx, ty = hx + dx * 8 + px * 9, hy + dy * 8 + py * 9
    c.line([(hx + px * 6, hy + py * 6), (tx, ty)], skin, 9, outline=True)
    c.ellipse([tx - 5, ty - 5, tx + 5, ty + 5], skin, ow=2)

POSES = {
    "idle": dict(lean=3, bob=0,
                 legs=[((-14, -24), (-20, -8), 1), ((16, -23), (26, -8), 1)],
                 hand=(50, -76), sword_ang=-0.62, shield=(-42, -70), wind=0.25),
    "run1": dict(lean=16, bob=-3,
                 legs=[((28, -26), (50, -9), 1), ((-28, -32), (-54, -22), -1)],
                 hand=(38, -60), sword_ang=0.85, shield=(-36, -66), wind=1.0),
    "run2": dict(lean=13, bob=-14,
                 legs=[((22, -22), (6, -10), 1), ((-12, -19), (-34, -30), -1)],
                 hand=(54, -84), sword_ang=-0.25, shield=(-40, -76), wind=0.9),
    "jump": dict(lean=6, bob=-24,
                 legs=[((24, -25), (12, -9), 0), ((-17, -20), (-28, -4), 0)],
                 hand=(58, -106), sword_ang=-1.15, shield=(-46, -80), wind=0.55),
    "attack": dict(lean=20, bob=2,
                   legs=[((32, -22), (54, -8), 1), ((-25, -27), (-50, -9), -1)],
                   hand=(60, -66), sword_ang=0.42, shield=(-38, -62), wind=0.7),
    # 2回目：払い切り。剣を横に寝かせ、体をひねって横へ払う
    "attack2": dict(lean=10, bob=4,
                   legs=[((30, -20), (56, -8), 1), ((-28, -24), (-52, -10), -1)],
                   hand=(66, -72), sword_ang=0.08, shield=(-44, -58), wind=0.9),
    # 3回目：跳んで敵の方へ切りかかる。前傾し、剣は前下向き、脚は前へ
    "attack3": dict(lean=30, bob=-18,
                   legs=[((36, -30), (58, -18), 1), ((-24, -34), (-48, -26), -1)],
                   hand=(68, -88), sword_ang=0.72, shield=(-34, -66), wind=1.1),
    "magic": dict(lean=-4, bob=-6,
                 legs=[((-16, -24), (-24, -8), 1), ((18, -23), (30, -8), 1)],
                 hand=(46, -132), sword_ang=-1.45, shield=(-48, -58), wind=0.8),
    "hurt": dict(lean=-14, bob=3,
                 legs=[((-17, -24), (-29, -8), 1), ((12, -22), (29, -9), 1)],
                 hand=(52, -114), sword_ang=-1.95, shield=(-50, -54), wind=-0.3),
}

def draw_eye(c, ex, ey, look, pose_name, side=1):
    """縦長の目だけ。白目（上）＋色の虹彩（下）＋ハイライト1点。
    眉・鼻・口・頬は描かない（参考の省略の水準）。"""
    col = look["eye"] + (255,)
    if pose_name == "hurt":
        # 閉じた目（への字の線だけ。内側が下がる）
        c.line([(ex - 9, ey - 7), (ex - 2 * side, ey + 3), (ex + 9, ey - 7)],
               OUTLINE, 5.5)
        return
    if pose_name.startswith("attack") or pose_name == "magic":
        # 決意の目：縦長の目の上部を、鼻側（内側）へ下がる斜めに切り落とす。
        # 左右で角度を揃え（鏡像）、上辺だけ太くして気合を出す。眉は描かない。
        w, h = 6.4, 15.5
        outer_top = (ex + side * w, ey - h)          # 外側は高い
        inner_top = (ex - side * w, ey - h + 7.5)    # 内側は低い（切り落とし）
        inner_bot = (ex - side * (w - 1.2), ey + h - 3)
        bot_mid = (ex, ey + h + 0.5)
        outer_bot = (ex + side * (w - 1.2), ey + h - 3)
        pts = [outer_top, inner_top, inner_bot, bot_mid, outer_bot]
        c.poly(pts, (255, 252, 246, 255), ow=2.6)
        # 虹彩（下2/3。切り落とした上辺の下に収める）
        iris = [(ex + side * (w - 1.4), ey - h + 9), (ex - side * (w - 1.4), ey - h + 13),
                inner_bot, bot_mid, outer_bot]
        c.poly(iris, col, outline=False)
        c.poly([(x, y + 6) for x, y in iris[:2]] + iris[2:], shade(col, 1.3),
               outline=False)
        c.line(pts + [pts[0]], OUTLINE, 2.6)
        c.line([outer_top, inner_top], OUTLINE, 5)  # 太い上辺＝気合
        # ハイライトは内側・上寄りに小さく1点
        hx2 = ex - side * 1.8
        c.ellipse([hx2 - 2, ey - 2, hx2 + 2.4, ey + 4], (255, 255, 255, 255),
                  outline=False)
        return
    w = 6.0 if look["face"] == "noble" else 6.8
    h = 17 if pose_name == "jump" else 15.5
    if look["face"] == "smirk":  # rivalは少し切れ長
        w, h = 6.0, 16.5
    # 白目
    c.ellipse([ex - w, ey - h, ex + w, ey + h], (255, 252, 246, 255), ow=2.6)
    # 虹彩（下2/3）
    c.ellipse([ex - w + 1.5, ey - h * 0.25, ex + w - 1.5, ey + h - 1.5],
              col, outline=False)
    c.ellipse([ex - w + 3, ey + h * 0.35, ex + w - 3, ey + h - 2],
              shade(col, 1.35), outline=False)
    # 輪郭を戻す
    c.arc([ex - w, ey - h, ex + w, ey + h], 0, 360, OUTLINE, 2.6)
    # ハイライト1点
    c.ellipse([ex - 3, ey - h * 0.45, ex + 1.5, ey - h * 0.45 + 6],
              (255, 255, 255, 255), outline=False)

def hero(look, pose_name):
    """ちび比率：頭が全体の半分近く。顔は縦長の目2つだけ。
    髪の塊と衣装の色・シルエットでキャラクターが分かる形にする。"""
    p = POSES[pose_name]
    c = C(256)
    cx, ground = 110, 240 + p["bob"]
    lean = p["lean"]
    hip = (cx, ground - 50)
    shoulder = (cx + lean, ground - 88)
    head = (cx + lean * 1.3, ground - 146)
    wind = p["wind"]

    if pose_name == "attack":
        c.arc([cx - 26, ground - 214, cx + 166, ground - 2], -72, 58,
              (120, 205, 255, 165), 44)
        c.arc([cx - 26, ground - 214, cx + 166, ground - 2], -66, 52,
              (255, 255, 255, 200), 19)
        for sx, sy, ln in [(148, -188, 32), (176, -144, 38), (184, -90, 32)]:
            c.line([(cx + sx, ground + sy), (cx + sx + ln, ground + sy + 12)],
                   (255, 255, 255, 190), 5)
    if pose_name == "attack2":
        # 横に長い払い切りの軌跡（縦の弧にしない）
        c.arc([cx - 70, ground - 150, cx + 190, ground - 34], -28, 34,
              (120, 220, 255, 165), 40)
        c.arc([cx - 70, ground - 150, cx + 190, ground - 34], -22, 28,
              (255, 255, 255, 200), 17)
        for sx, sy, ln in [(120, -104, 54), (150, -82, 46), (132, -60, 40)]:
            c.line([(cx + sx, ground + sy), (cx + sx + ln, ground + sy + 4)],
                   (255, 255, 255, 190), 5)
    if pose_name == "attack3":
        # 敵の方（前下）へ切りかかる斜めの軌跡
        c.arc([cx - 30, ground - 226, cx + 180, ground - 16], -64, 42,
              (255, 205, 70, 175), 46)
        c.arc([cx - 30, ground - 226, cx + 180, ground - 16], -58, 36,
              (255, 255, 255, 205), 19)
        for sx, sy, ln in [(128, -176, 34), (158, -126, 38), (168, -76, 32)]:
            c.line([(cx + sx, ground + sy), (cx + sx + ln, ground + sy + 22)],
                   (255, 240, 190, 195), 5)

    # --- マント ---
    sx, sy = shoulder
    reach = 46 + wind * 48
    lift = wind * 30
    cape = [(sx - 6, sy - 10),
            (sx - reach * 0.75, sy + 2 - lift * 0.7),
            (sx - reach, sy + 34 - lift),
            (sx - reach * 0.7, sy + 42 - lift * 0.85),
            (sx - reach * 0.8, sy + 62 - lift * 0.6),
            (sx - reach * 0.42, sy + 68 - lift * 0.45),
            (hip[0] - 4, hip[1] + 14),
            (hip[0] + 12, hip[1] - 14)]
    if look["hat"] == "none":
        cape[3] = (cape[3][0] + 9, cape[3][1] - 10)
        cape[5] = (cape[5][0] + 11, cape[5][1] - 12)
    c.poly(cape, look["cape"])
    c.poly([(sx - 6, sy - 10), (sx - reach * 0.68, sy + 10 - lift * 0.6),
            (sx - reach * 0.4, sy + 54 - lift * 0.4), (hip[0] + 2, hip[1] - 4)],
           shade(look["cape"], 0.72), outline=False)

    # --- 脚（短く太く） ---
    for i, (knee, ankle, bdir) in enumerate(p["legs"]):
        col = look["pants"] if i == 1 else shade(look["pants"], 0.78)
        k = (hip[0] + knee[0], ground + knee[1])
        a = (hip[0] + ankle[0], ground + ankle[1])
        start = (hip[0] + (7 if i else -7), hip[1] + 2)
        c.line([start, k], col, 20, outline=True)
        c.line([k, a], col, 16, outline=True)
        boot(c, a, bdir, look["boot"] if i == 1 else shade(look["boot"], 0.8))

    # 盾の位置と角度はポーズごとに変える（貼り付けに見せない）
    shx = cx + p["shield"][0] + lean * 0.5 - (4 if pose_name == "hurt" else 14)
    shy = ground + p["shield"][1]
    shield_ang = {"idle": -6, "run1": 11, "run2": -13, "jump": 15,
                  "attack": -19, "attack2": -8, "attack3": -24,
                  "hurt": 21, "magic": -27}[pose_name]

    # --- 胴体（短い台形） ---
    torso = [(sx - 29, sy - 12), (sx + 31, sy - 10), (hip[0] + 27, hip[1] + 6),
             (hip[0] - 27, hip[1] + 6)]
    c.poly(torso, look["main"])
    c.poly([(sx + 13, sy - 11), (sx + 31, sy - 10), (hip[0] + 27, hip[1] + 6),
            (hip[0] + 11, hip[1] + 6)], shade(look["main"], 0.78), outline=False)
    c.poly([(sx - 29, sy - 12), (sx - 12, sy - 12), (hip[0] - 12, hip[1] + 6),
            (hip[0] - 27, hip[1] + 6)], shade(look["main"], 1.16), outline=False)
    if "armor" in look:
        plate = [(sx - 24, sy - 10), (sx + 26, sy - 9), (sx + 18, sy + 22),
                 (sx + 1, sy + 32), (sx - 18, sy + 22)]
        c.poly(plate, look["armor"], ow=2.6)
        c.ellipse([sx - 6, sy + 0, sx + 8, sy + 14], look["emblem"], ow=2.2)
    else:
        c.ellipse([sx - 3, sy - 1, sx + 15, sy + 17], look["emblem"], ow=2.2)
    # 肩当て（重ね板）
    pauldron = look.get("armor", shade(look["main"], 1.12))
    for i, (ox, oy, w2) in enumerate([(29, -11, 18), (31, -2, 16), (33, 6, 14)]):
        c.ellipse([sx + ox - w2, sy + oy - 12, sx + ox + w2, sy + oy + 12],
                  shade(pauldron, 1.0 - i * 0.13))
    c.ellipse([sx - 22, sy - 20, sx - 4, sy - 2], (245, 190, 52, 255), ow=2.4)
    c.ellipse([sx - 17, sy - 15, sx - 9, sy - 7], look["emblem"], ow=1.6)
    c.line([(sx - 15, sy - 11), (sx + 2, sy + 2), (sx + 19, sy - 10)],
           look["emblem"], 4)
    # ベルト
    belt_y = hip[1] - 10
    c.poly([(hip[0] - 28, belt_y), (hip[0] + 28, belt_y), (hip[0] + 27, belt_y + 14),
            (hip[0] - 27, belt_y + 14)], (122, 76, 36, 255), ow=2.6)
    c.poly([(hip[0] - 2, belt_y + 1), (hip[0] + 15, belt_y + 1),
            (hip[0] + 15, belt_y + 13), (hip[0] - 2, belt_y + 13)],
           (245, 190, 52, 255), ow=2.2)
    c.poly([(hip[0] + 3, belt_y + 4), (hip[0] + 10, belt_y + 4),
            (hip[0] + 10, belt_y + 10), (hip[0] + 3, belt_y + 10)],
           (122, 76, 36, 255), outline=False)

    # --- 盾を持つ腕と盾 ---
    # 腕は体から盾の裏へつながり、手は盾の裏で握る（表側に指先を並べない）
    grip = (shx + 16, shy + 2)
    s_elbow = (sx - 42, sy + 30 + (8 if pose_name == "attack" else 0)
               - (6 if pose_name == "jump" else 0))
    c.line([(sx - 22, sy + 2), s_elbow], shade(look["main"], 0.82), 17,
           outline=True)
    c.line([s_elbow, grip], look["skin"], 14, outline=True)
    gx1 = s_elbow[0] + (grip[0] - s_elbow[0]) * 0.3
    gy1 = s_elbow[1] + (grip[1] - s_elbow[1]) * 0.3
    gx2 = s_elbow[0] + (grip[0] - s_elbow[0]) * 0.78
    gy2 = s_elbow[1] + (grip[1] - s_elbow[1]) * 0.78
    c.line([(gx1, gy1), (gx2, gy2)],
           look.get("armor", shade(look["main"], 1.05)), 17, outline=True)
    c.ellipse([grip[0] - 9, grip[1] - 9, grip[0] + 9, grip[1] + 9],
              look["skin"])  # 盾の裏の手（盾に覆われる）
    # 盾本体（ポーズごとの角度で回す）
    th = math.radians(shield_ang)
    def rot(dx, dy):
        return (shx + dx * math.cos(th) - dy * math.sin(th),
                shy + dx * math.sin(th) + dy * math.cos(th))
    shield_pts = [rot(-24, -30), rot(24, -30), rot(24, 6), rot(0, 38),
                  rot(-24, 6)]
    c.poly(shield_pts, (198, 210, 224, 255))
    c.poly([rot(-24, -30), rot(-6, -30), rot(-6, 26), rot(0, 38),
            rot(-24, 6)], (232, 240, 248, 255), outline=False)
    inner_sh = [rot(-16, -22), rot(16, -22), rot(16, 5), rot(0, 28),
                rot(-16, 5)]
    c.poly(inner_sh, look["cape"])
    star = []
    for i in range(10):
        r = 12 if i % 2 == 0 else 5
        a = -math.pi / 2 + i * math.pi / 5
        star.append(rot(math.cos(a) * r, -2 + math.sin(a) * r))
    c.poly(star, look["emblem"], ow=2.2)
    gem = rot(0, -2)
    c.ellipse([gem[0] - 4.5, gem[1] - 4.5, gem[0] + 4.5, gem[1] + 4.5],
              (226, 52, 68, 255), ow=1.8)

    # --- 剣を持つ腕と剣 ---
    hand = (cx + p["hand"][0], ground + p["hand"][1])
    elbow = ((sx + 25 + hand[0]) / 2 + 9, (sy + 6 + hand[1]) / 2 + 14)
    c.line([(sx + 25, sy + 4), elbow], shade(look["main"], 0.9), 18,
           outline=True)
    c.line([elbow, hand], look["skin"], 14, outline=True)
    gx2 = elbow[0] + (hand[0] - elbow[0]) * 0.38
    gy2 = elbow[1] + (hand[1] - elbow[1]) * 0.38
    c.line([(gx2, gy2), (hand[0] - (hand[0] - elbow[0]) * 0.3,
                         hand[1] - (hand[1] - elbow[1]) * 0.3)],
           look.get("armor", shade(look["main"], 1.05)), 16, outline=True)
    sword(c, hand, p["sword_ang"], length=104, glow=pose_name.startswith("attack"))
    grip_hand(c, hand, p["sword_ang"], look["skin"])

    # --- 頭（全体の半分近く） ---
    hx, hy = head
    if pose_name == "hurt":
        hx -= 7; hy -= 3
    skin = look["skin"]
    hair = look["hair"]
    # 髪の塊：大きく逆立つ頂＋顔の両側を囲む房（シルエットで分かる）
    if look["face"] == "smirk":      # rival：鋭く高い逆立ち
        spikes = [(-52, 34), (-58, -18), (-46, -44), (-52, -78), (-26, -56),
                  (-20, -90), (-2, -62), (10, -92), (20, -60), (42, -84),
                  (44, -48), (56, -62), (54, -16), (50, 30), (38, 44),
                  (34, 8), (-36, 10), (-42, 44)]
    elif look["face"] == "noble":    # knight：整った丸い髪
        spikes = [(-50, 36), (-56, -14), (-50, -50), (-30, -66), (-12, -58),
                  (2, -72), (18, -60), (38, -68), (50, -44), (54, -10),
                  (50, 32), (38, 44), (34, 8), (-36, 10), (-42, 44)]
    else:                            # hero：元気な逆立ち
        spikes = [(-52, 34), (-58, -16), (-44, -42), (-48, -72), (-24, -52),
                  (-14, -84), (2, -58), (16, -86), (24, -54), (46, -72),
                  (46, -40), (56, -50), (54, -12), (50, 32), (38, 44),
                  (34, 8), (-36, 10), (-42, 44)]
    back_hair = [(hx + dx, hy + dy) for dx, dy in spikes]
    c.poly(back_hair, hair)
    # 髪の光（左上の一塊だけ）
    c.poly([(hx - 44, hy - 42), (hx - 24, hy - 52), (hx - 14, hy - 72),
            (hx - 2, hy - 50), (hx - 16, hy - 38), (hx - 34, hy - 34)],
           shade(hair, 1.45), outline=False)
    # 顔（丸く、顎は小さく）
    face = [(hx - 42, hy - 34), (hx - 46, hy - 6), (hx - 42, hy + 24),
            (hx - 28, hy + 42), (hx - 8, hy + 50), (hx + 14, hy + 50),
            (hx + 32, hy + 42), (hx + 44, hy + 24), (hx + 47, hy - 4),
            (hx + 44, hy - 30), (hx + 30, hy - 44), (hx + 4, hy - 50),
            (hx - 24, hy - 46)]
    c.poly(face, skin)
    # 顔の右側に薄い影だけ（頬の赤み・鼻筋は描かない）
    c.poly([(hx + 28, hy - 44), (hx + 44, hy - 30), (hx + 47, hy - 4),
            (hx + 44, hy + 24), (hx + 32, hy + 42), (hx + 22, hy + 34),
            (hx + 28, hy + 0), (hx + 24, hy - 30)], shade(skin, 0.93), outline=False)
    c.line(face + [face[0]], OUTLINE, 3.2)
    # 前髪（尖った房3つ。おでこが広く見えないよう、房の先を目の上近くまで下ろす。
    # 目は hy+18 中心・上端 hy+2 前後なので、房の先 hy-3 前後で露出は数pxだけ）
    if look["hat"] == "bandana":
        fringe = [(hx - 44, hy - 18), (hx - 24, hy - 2), (hx - 14, hy - 20),
                  (hx + 2, hy - 1), (hx + 14, hy - 20), (hx + 28, hy - 3),
                  (hx + 44, hy - 16), (hx + 42, hy - 44), (hx - 40, hy - 46)]
    else:
        fringe = [(hx - 45, hy - 22), (hx - 26, hy - 3), (hx - 15, hy - 25),
                  (hx + 1, hy - 2), (hx + 13, hy - 25), (hx + 27, hy - 4),
                  (hx + 45, hy - 20), (hx + 42, hy - 50), (hx - 38, hy - 52)]
    c.poly(fringe, hair)
    c.poly([(hx - 15, hy - 25), (hx + 1, hy - 2), (hx + 13, hy - 25),
            (hx + 3, hy - 31)], shade(hair, 1.4), outline=False)
    # 両側の房（顎の横まで）
    c.poly([(hx - 47, hy - 26), (hx - 35, hy - 18), (hx - 36, hy + 26),
            (hx - 44, hy + 42), (hx - 50, hy + 10)], hair)
    c.poly([(hx + 47, hy - 26), (hx + 36, hy - 17), (hx + 37, hy + 24),
            (hx + 45, hy + 38), (hx + 50, hy + 8)], hair)

    # --- 頭の装飾：頭の上に乗せず、髪に沿わせて食い込ませ一体化させる ---
    def hair_tufts(pts_list):
        """装飾の縁に髪の房を重ね、境目を消して一体化させる"""
        for pts in pts_list:
            c.poly([(hx + dx, hy + dy) for dx, dy in pts], hair, ow=2.4)

    if look["hat"] == "bandana":
        # 垂れ（結び目から後ろへ流れる2本。先は二股に割る）
        tail = 30 + wind * 40
        c.poly([(hx - 46, hy - 38), (hx - 46 - tail, hy - 52 - wind * 16),
                (hx - 34 - tail * 0.82, hy - 34 - wind * 10),
                (hx - 40 - tail * 0.7, hy - 22 - wind * 8), (hx - 42, hy - 24)],
               (226, 52, 44, 255))
        c.poly([(hx - 44, hy - 26), (hx - 36 - tail * 0.78, hy - 16 - wind * 12),
                (hx - 28 - tail * 0.6, hy - 2 - wind * 8),
                (hx - 34 - tail * 0.5, hy + 6 - wind * 6), (hx - 40, hy - 10)],
               shade((226, 52, 44), 0.8))
        # 帯：髪の丸みに沿う曲線（両端が下がり、中央が持ち上がる）
        band = [(hx - 53, hy - 30), (hx - 40, hy - 46), (hx - 16, hy - 54),
                (hx + 10, hy - 55), (hx + 34, hy - 49), (hx + 51, hy - 34),
                (hx + 52, hy - 18), (hx + 36, hy - 30), (hx + 12, hy - 36),
                (hx - 14, hy - 35), (hx - 38, hy - 28), (hx - 52, hy - 14)]
        c.poly(band, (226, 52, 44, 255))
        # 上側の光と下側の影（巻き付いた布の丸み）
        c.poly([(hx - 40, hy - 46), (hx - 16, hy - 54), (hx + 10, hy - 55),
                (hx + 34, hy - 49), (hx + 30, hy - 42), (hx + 8, hy - 47),
                (hx - 16, hy - 46), (hx - 36, hy - 39)], (248, 100, 80, 255),
               outline=False)
        c.poly([(hx - 52, hy - 14), (hx - 38, hy - 28), (hx - 14, hy - 35),
                (hx + 12, hy - 36), (hx + 36, hy - 30), (hx + 52, hy - 18),
                (hx + 50, hy - 12), (hx + 34, hy - 23), (hx + 10, hy - 28),
                (hx - 16, hy - 27), (hx - 38, hy - 21), (hx - 50, hy - 8)],
               shade((226, 52, 44), 0.78), outline=False)
        # 結び目（左側、髪に埋まる）
        c.ellipse([hx - 58, hy - 42, hx - 38, hy - 20], (198, 38, 34, 255))
        c.ellipse([hx - 53, hy - 38, hx - 44, hy - 29], (240, 90, 70, 255), outline=False)
        # 帯の上に髪の房を重ねて境目を消す
        hair_tufts([
            [(-38, -50), (-24, -62), (-18, -44), (-28, -40)],
            [(-6, -55), (4, -68), (12, -50), (0, -46)],
            [(24, -52), (38, -62), (40, -42), (28, -40)],
            [(-52, -34), (-58, -18), (-46, -16), (-44, -30)],
            [(48, -38), (56, -22), (46, -18), (42, -32)],
        ])
    elif look["hat"] == "crown":
        # 王冠：土台の輪を髪に食い込ませ、尖りは髪の間から出す
        crown = [(hx - 42, hy - 30), (hx - 46, hy - 68), (hx - 28, hy - 46),
                 (hx - 16, hy - 78), (hx - 2, hy - 50), (hx + 12, hy - 80),
                 (hx + 24, hy - 48), (hx + 40, hy - 66), (hx + 42, hy - 32),
                 (hx + 30, hy - 24), (hx + 0, hy - 20), (hx - 30, hy - 24)]
        c.poly(crown, (255, 205, 58, 255))
        c.poly([(hx - 42, hy - 30), (hx - 46, hy - 68), (hx - 28, hy - 46),
                (hx - 24, hy - 26)], (255, 228, 130, 255), outline=False)
        # 土台の輪（髪の丸みに沿う帯）
        c.poly([(hx - 42, hy - 34), (hx - 20, hy - 28), (hx + 4, hy - 27),
                (hx + 28, hy - 29), (hx + 42, hy - 36), (hx + 40, hy - 22),
                (hx + 24, hy - 16), (hx - 2, hy - 15), (hx - 26, hy - 17),
                (hx - 40, hy - 22)], shade((255, 205, 58), 0.88))
        for gx, gy, col in [(-24, -24, (64, 170, 255, 255)), (0, -22, (226, 52, 68, 255)),
                            (24, -24, (64, 200, 130, 255))]:
            c.ellipse([hx + gx - 5.5, hy + gy - 5.5, hx + gx + 5.5, hy + gy + 5.5], col, ow=2)
        # 髪の房を土台と尖りの根元に重ねる
        hair_tufts([
            [(-44, -40), (-52, -20), (-38, -16), (-36, -34)],
            [(40, -42), (50, -22), (38, -16), (34, -34)],
            [(-30, -44), (-24, -58), (-14, -44), (-22, -36)],
            [(16, -46), (24, -60), (32, -44), (22, -36)],
            [(-8, -48), (0, -62), (8, -48), (0, -40)],
        ])
    else:
        # rival：黒い金属の輪飾り。髪に食い込み、中央に赤い宝石
        circlet = [(hx - 50, hy - 26), (hx - 38, hy - 42), (hx - 14, hy - 49),
                   (hx + 12, hy - 49), (hx + 36, hy - 43), (hx + 50, hy - 28),
                   (hx + 49, hy - 16), (hx + 34, hy - 29), (hx + 10, hy - 34),
                   (hx - 14, hy - 34), (hx - 37, hy - 28), (hx - 49, hy - 14)]
        c.poly(circlet, (62, 58, 84, 255))
        c.poly([(hx - 38, hy - 42), (hx - 14, hy - 49), (hx + 12, hy - 49),
                (hx + 36, hy - 43), (hx + 32, hy - 37), (hx + 10, hy - 42),
                (hx - 14, hy - 42), (hx - 34, hy - 36)], (120, 114, 150, 255),
               outline=False)
        # 中央の尖りと宝石（前髪の上に重なる）
        c.poly([(hx - 9, hy - 34), (hx, hy - 18), (hx + 9, hy - 34),
                (hx, hy - 40)], (62, 58, 84, 255), ow=2.4)
        c.ellipse([hx - 5, hy - 36, hx + 5, hy - 24], (226, 40, 60, 255), ow=2)
        c.ellipse([hx - 2.5, hy - 33, hx + 0.5, hy - 29], (255, 255, 255, 220),
                  outline=False)
        hair_tufts([
            [(-36, -46), (-26, -60), (-18, -42), (-28, -38)],
            [(20, -48), (32, -60), (36, -40), (26, -38)],
            [(-50, -30), (-56, -14), (-44, -12), (-42, -26)],
            [(46, -32), (54, -16), (44, -12), (40, -28)],
        ])

    # --- 顔：縦長の目2つだけ ---
    draw_eye(c, hx - 19, hy + 18, look, pose_name, side=-1)
    draw_eye(c, hx + 23, hy + 18, look, pose_name, side=1)
    if pose_name == "hurt":  # 汗のしずく1つだけ
        c.poly([(hx + 52, hy - 26), (hx + 61, hy - 8), (hx + 52, hy + 1),
                (hx + 43, hy - 8)], (140, 210, 255, 230), ow=2)

    if pose_name == "magic":
        tip = (hand[0] + math.cos(p["sword_ang"]) * 104,
               hand[1] + math.sin(p["sword_ang"]) * 104)
        for dx, dy, r, col in [(0, 0, 13, (255, 240, 170, 200)),
                               (-22, 16, 7, (170, 220, 255, 210)),
                               (20, 22, 6, (255, 190, 120, 210)),
                               (-12, -18, 5, (255, 255, 255, 230)),
                               (24, -8, 5, (190, 170, 255, 210))]:
            c.ellipse([tip[0] + dx - r, tip[1] + dy - r,
                       tip[0] + dx + r, tip[1] + dy + r], col, outline=False)
            c.line([(tip[0] + dx - r * 1.7, tip[1] + dy),
                    (tip[0] + dx + r * 1.7, tip[1] + dy)], col, 3)
            c.line([(tip[0] + dx, tip[1] + dy - r * 1.7),
                    (tip[0] + dx, tip[1] + dy + r * 1.7)], col, 3)
    img = c.finish()
    if pose_name == "hurt":
        alpha = img.split()[3]
        red = Image.new("RGBA", img.size, (255, 60, 40, 255))
        red.putalpha(alpha.point(lambda a: int(a * 0.28)))
        img.alpha_composite(red)
    return img


def slime(color, dark, size=256, crown=False, angry=False, fast=False, variant=None):
    c = C(size)
    s = size / 256
    cx, ground = 128 * s, 242 * s
    if fast:  # 速度線
        for i, (y, ln) in enumerate([(96, 52), (140, 68), (184, 46)]):
            c.line([(14 * s, y * s), ((14 + ln) * s, y * s)],
                   (255, 255, 255, 170), 6 * s)
    # 体（下側も丸い。地面に触れる所だけ少し潰れて広がる）
    body = []
    for i in range(73):
        a = math.pi * 2 * i / 72
        # 上は高く、下は浅い丸み（平らな底にしない）
        x = cx + math.cos(a) * 106 * s * (1.06 if fast else 1.0)
        if math.sin(a) >= 0:
            y = ground - 34 * s - math.sin(a) ** 0.82 * 138 * s
        else:
            y = ground - 34 * s - math.sin(a) * 34 * s
        if fast:
            x += (ground - y) * 0.12
        body.append((x, y))
    if variant == "demon":  # 魔王の翼（体の後ろ）
        for sign in (-1, 1):
            wing = [(cx + sign * 60 * s, ground - 120 * s),
                    (cx + sign * 138 * s, ground - 196 * s),
                    (cx + sign * 122 * s, ground - 128 * s),
                    (cx + sign * 146 * s, ground - 104 * s),
                    (cx + sign * 104 * s, ground - 70 * s),
                    (cx + sign * 70 * s, ground - 66 * s)]
            c.poly(wing, (52, 36, 84, 255), ow=3.5 * s)
            c.line([(cx + sign * 66 * s, ground - 112 * s),
                    (cx + sign * 128 * s, ground - 182 * s)], (110, 80, 160, 255), 4 * s)
    c.poly(body, color + (255,))
    # 下部の影（内側）
    shadow = [(cx - 92 * s, ground - 14 * s), (cx + 92 * s, ground - 14 * s),
              (cx + 74 * s, ground - 52 * s), (cx, ground - 36 * s),
              (cx - 74 * s, ground - 52 * s)]
    c.poly(shadow, dark + (255,), outline=False)
    # 輪郭の光（左上）と右下の影
    c.arc([cx - 100 * s, ground - 166 * s, cx + 100 * s, ground + 6 * s],
          185, 285, (255, 255, 255, 170), 7 * s)
    c.arc([cx - 100 * s, ground - 166 * s, cx + 100 * s, ground + 6 * s],
          330, 30, shade(color, 0.72)[:3] + (160,), 8 * s)
    # つや
    c.ellipse([cx - 62 * s, ground - 148 * s, cx - 30 * s, ground - 118 * s],
              (255, 255, 255, 55), outline=False)
    c.ellipse([cx - 54 * s, ground - 143 * s, cx - 38 * s, ground - 129 * s],
              (255, 255, 255, 110), outline=False)
    # 目：縦長の目2つだけ（白い上部＋濃い下部＋ハイライト1点）
    for ex in (-38, 38):
        exx = cx + ex * s + (10 * s if fast else 0)
        eyy = ground - 80 * s
        ew, eh = 16 * s, 27 * s
        if angry:  # 内側へ下がる斜めの目（眉は描かない）
            sgn = 1 if ex > 0 else -1
            pts = [(exx - ew * 0.8, eyy - eh * 0.5), (exx + ew * 0.8, eyy - eh * 0.85),
                   (exx + ew * 0.7, eyy + eh * 0.8), (exx - ew * 0.7, eyy + eh * 0.9)]
            if sgn < 0:
                pts = [(2 * exx - x, y) for x, y in pts]
            c.poly(pts, (255, 255, 255, 255), ow=3 * s)
            c.poly([(x, y + eh * 0.45) for x, y in pts[:2]] + pts[2:],
                   (200, 30, 40, 255) if variant == "demon" else (28, 34, 48, 255),
                   outline=False)
            c.line(pts + [pts[0]], OUTLINE, 3 * s)
        else:
            c.ellipse([exx - ew, eyy - eh, exx + ew, eyy + eh],
                      (255, 255, 255, 255), ow=3 * s)
            c.ellipse([exx - ew + 2 * s, eyy - eh * 0.2, exx + ew - 2 * s, eyy + eh - 2 * s],
                      (200, 30, 40, 255) if variant == "demon" else (28, 34, 48, 255),
                      outline=False)
            c.arc([exx - ew, eyy - eh, exx + ew, eyy + eh], 0, 360, OUTLINE, 3 * s)
        c.ellipse([exx - 4 * s, eyy - eh * 0.5, exx + 2 * s, eyy - eh * 0.5 + 8 * s],
                  (255, 255, 255, 255), outline=False)
    if crown:
        w, y = 62 * s, ground - 158 * s
        crown_pts = [(cx - w, y), (cx - w - 6 * s, y - 58 * s), (cx - w * 0.45, y - 26 * s),
                     (cx, y - 72 * s), (cx + w * 0.45, y - 26 * s),
                     (cx + w + 6 * s, y - 58 * s), (cx + w, y)]
        c.poly(crown_pts, (255, 205, 58, 255), ow=3.5 * s)
        c.poly([(cx - w, y), (cx - w - 6 * s, y - 58 * s), (cx - w * 0.45, y - 26 * s),
                (cx - w * 0.4, y)], (255, 228, 130, 255), outline=False)
        c.poly([(cx - w, y - 16 * s), (cx + w, y - 16 * s), (cx + w, y),
                (cx - w, y)], shade((255, 205, 58), 0.86), outline=False)
        for gx, col in [(-38, (64, 170, 255, 255)), (0, (226, 52, 68, 255)),
                        (38, (64, 200, 130, 255))]:
            c.ellipse([cx + (gx - 10) * s, y - 24 * s, cx + (gx + 10) * s, y - 4 * s],
                      col, ow=2.5 * s)
            c.ellipse([cx + (gx - 4) * s, y - 20 * s, cx + (gx + 1) * s, y - 14 * s],
                      (255, 255, 255, 220), outline=False)
    if variant == "flame":  # 炎ボス：角と頭の炎
        for sign in (-1, 1):
            horn = [(cx + sign * 52 * s, ground - 148 * s),
                    (cx + sign * 96 * s, ground - 218 * s),
                    (cx + sign * 104 * s, ground - 196 * s),
                    (cx + sign * 78 * s, ground - 128 * s)]
            c.poly(horn, (240, 226, 200, 255), ow=3.5 * s)
            c.line([(cx + sign * 70 * s, ground - 160 * s),
                    (cx + sign * 92 * s, ground - 200 * s)], (196, 170, 130, 255), 4 * s)
        for fx, fh, col in [(-30, 66, (255, 110, 30, 255)), (0, 92, (255, 140, 30, 255)),
                            (30, 66, (255, 110, 30, 255)), (-14, 52, (255, 205, 60, 255)),
                            (14, 52, (255, 205, 60, 255))]:
            flame = [(cx + (fx - 17) * s, ground - 158 * s),
                     (cx + fx * s, ground - (158 + fh) * s),
                     (cx + (fx + 17) * s, ground - 158 * s)]
            c.poly(flame, col, ow=2.5 * s)
    if variant == "demon":  # 魔王：大きな黒い王冠と角
        for sign in (-1, 1):
            horn = [(cx + sign * 66 * s, ground - 140 * s),
                    (cx + sign * 118 * s, ground - 206 * s),
                    (cx + sign * 124 * s, ground - 178 * s),
                    (cx + sign * 88 * s, ground - 118 * s)]
            c.poly(horn, (40, 34, 58, 255), ow=3.5 * s)
        w, y = 70 * s, ground - 152 * s
        pts = [(cx - w, y), (cx - w - 8 * s, y - 78 * s), (cx - w * 0.5, y - 34 * s),
               (cx, y - 96 * s), (cx + w * 0.5, y - 34 * s),
               (cx + w + 8 * s, y - 78 * s), (cx + w, y)]
        c.poly(pts, (58, 44, 92, 255), ow=3.5 * s)
        c.poly([(cx - w, y - 18 * s), (cx + w, y - 18 * s), (cx + w, y), (cx - w, y)],
               (150, 40, 60, 255), outline=False)
        for gx in (-42, 0, 42):
            c.ellipse([cx + (gx - 11) * s, y - 27 * s, cx + (gx + 11) * s, y - 5 * s],
                      (226, 40, 60, 255), ow=2.5 * s)
            c.ellipse([cx + (gx - 4) * s, y - 23 * s, cx + (gx + 1) * s, y - 17 * s],
                      (255, 255, 255, 220), outline=False)
    return c.finish()

for name, look in SETS.items():
    for pose in ["idle", "run1", "run2", "jump", "attack", "attack2", "attack3", "hurt", "magic"]:
        hero(look, pose).save(OUT / f"{name}-{pose}.png")
slime((84, 206, 96), (42, 140, 60)).save(OUT / "slime.png")
slime((255, 158, 44), (204, 104, 0), angry=True, fast=True).save(OUT / "fast-slime.png")
slime((172, 72, 238), (104, 28, 164), size=384, crown=True, angry=True).save(OUT / "boss.png")
slime((238, 84, 40), (160, 36, 20), size=384, crown=True, angry=True, variant="flame").save(OUT / "boss2.png")
slime((96, 62, 150), (48, 30, 88), size=384, crown=True, angry=True, variant="demon").save(OUT / "boss3.png")
print("sprites:", sorted(p.name for p in OUT.glob("*.png")))


def magic_fx(kind):
    """魔法エフェクトの見本（256×256 透過）。子供の自作絵で差し替え可能。"""
    S = 256 * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    def P(x, y): return (x * SS, y * SS)
    if kind == "thunder":
        bolt = [P(150, 8), P(84, 140), P(126, 140), P(96, 248), P(186, 104), P(140, 104), P(178, 8)]
        d.polygon(bolt, fill=(255, 217, 61, 255), outline=OUTLINE, width=7 * SS)
        d.polygon([P(150, 30), P(112, 128), P(136, 128), P(122, 200), P(162, 112), P(138, 112), P(162, 30)],
                  fill=(255, 246, 170, 255))
        for x, y, r in ((52, 60, 7), (208, 170, 6), (66, 200, 5)):
            d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=(255, 233, 94, 255))
    elif kind == "fire":
        flame = [P(128, 6), P(168, 74), P(214, 104), P(206, 186), P(168, 238), P(88, 238),
                 P(50, 186), P(44, 118), P(86, 84), P(96, 44)]
        d.polygon(flame, fill=(255, 122, 26, 255), outline=OUTLINE, width=7 * SS)
        inner = [P(128, 78), P(162, 132), P(176, 182), P(152, 226), P(104, 226), P(80, 182), P(94, 128)]
        d.polygon(inner, fill=(255, 196, 61, 255))
        d.ellipse([P(106, 162), P(150, 232)], fill=(255, 246, 200, 255))
    else:  # ice
        cx, cy = 128, 128
        for ang in range(0, 360, 60):
            a = math.radians(ang)
            x2, y2 = cx + 108 * math.cos(a), cy + 108 * math.sin(a)
            d.line([P(cx, cy), P(x2, y2)], fill=(110, 200, 255, 255), width=13 * SS)
            for f in (0.55, 0.8):
                bx, by = cx + 108 * f * math.cos(a), cy + 108 * f * math.sin(a)
                for s in (-1, 1):
                    a2 = a + s * math.radians(42)
                    d.line([P(bx, by), P(bx + 34 * math.cos(a2), by + 34 * math.sin(a2))],
                           fill=(160, 226, 255, 255), width=9 * SS)
        d.ellipse([P(cx - 26, cy - 26), P(cx + 26, cy + 26)], fill=(225, 248, 255, 255),
                  outline=(70, 160, 230, 255), width=6 * SS)
    return im.resize((256, 256), Image.LANCZOS)

for _k in ("thunder", "fire", "ice"):
    magic_fx(_k).save(OUT / f"magic-{_k}.png")
print("magic fx sprites done")
