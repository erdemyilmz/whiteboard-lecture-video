import math, random, json, os, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
from dsl import INK, RED, BLUE, GREEN, ORANGE, GRAY, PURPLE

W_, H_ = 1920, 1080
FPS = 30
ASSETS = os.path.expanduser(os.environ.get("LV_ASSETS", "~/lecture-video-assets"))
FONTS = {
    "hand": f"{ASSETS}/fonts/node_modules/@fontsource/patrick-hand/files/patrick-hand-latin-400-normal.woff",
    "bold": f"{ASSETS}/fonts/node_modules/@fontsource/kalam/files/kalam-latin-700-normal.woff",
}
HEADER = os.environ.get("LV_HEADER", "")
_fc = {}


def font(name, size):
    k = (name, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS[name], int(size))
    return _fc[k]


PAPER = (251, 248, 241)


def make_paper():
    rng = np.random.default_rng(7)
    base = np.ones((H_, W_, 3), np.float32) * np.array(PAPER, np.float32)
    noise = rng.normal(0, 2.2, (H_ // 4, W_ // 4)).astype(np.float32)
    noise = np.array(Image.fromarray(noise).resize((W_, H_), Image.BILINEAR))
    base += noise[..., None]
    yy, xx = np.mgrid[0:H_, 0:W_]
    vig = ((xx - W_ / 2) / (W_ / 2)) ** 2 + ((yy - H_ / 2) / (H_ / 2)) ** 2
    base *= (1 - 0.035 * vig)[..., None]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for x in range(60, W_, 60):
        for y in range(60, H_, 60):
            d.point((x, y), fill=(225, 220, 208))
    if HEADER:
        d.text((W_ - 40, 22), HEADER, font=font("hand", 30), fill=(160, 160, 170), anchor="ra")
    return img


# ───────────────────────── pen sprite ─────────────────────────
_pen = {}


def pen_sprite(color):
    if color in _pen:
        return _pen[color]
    S = 3
    size = 420
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    th = math.radians(52)
    ux, uy = math.cos(th), math.sin(th)
    px, py = -uy, ux
    ox, oy = 20, 20

    def P(a, b):  # a along axis, b across
        return ((ox + a * ux + b * px) * S, (oy + a * uy + b * py) * S)

    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sh = [(x + 26 * S, y + 30 * S) for x, y in [P(20, -8), P(20, 8), P(60, 23), P(330, 23), P(330, -23), P(60, -23)]]
    sd.polygon(sh, fill=(0, 0, 0, 55))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9 * S))
    im = Image.alpha_composite(im, shadow)
    d = ImageDraw.Draw(im)
    d.polygon([P(0, -3), P(0, 3), P(16, 8), P(16, -8)], fill=color + (255,))
    d.polygon([P(14, -9), P(14, 9), P(62, 23), P(62, -23)], fill=(200, 200, 206, 255), outline=(110, 110, 120, 255), width=2 * S)
    d.polygon([P(62, -24), P(62, 24), P(86, 24), P(86, -24)], fill=color + (255,))
    d.polygon([P(86, -24), P(86, 24), P(300, 24), P(300, -24)], fill=(246, 246, 248, 255), outline=(120, 120, 130, 255), width=2 * S)
    d.polygon([P(110, -24), P(110, -14), P(280, -14), P(280, -24)], fill=(225, 225, 232, 255))
    d.polygon([P(300, -26), P(300, 26), P(340, 26), P(340, -26)], fill=color + (255,))
    d.ellipse([P(330, 0)[0] - 26 * S, P(330, 0)[1] - 26 * S, P(330, 0)[0] + 26 * S, P(330, 0)[1] + 26 * S], fill=color + (255,))
    im = im.reduce(S)
    _pen[color] = (im, (ox, oy))
    return _pen[color]


def paste_pen(img, pos, color):
    if pos is None:
        return
    spr, (ox, oy) = pen_sprite(color)
    img.paste(spr, (int(pos[0] - ox), int(pos[1] - oy)), spr)


# ───────────────────────── primitives ─────────────────────────
class Write:
    kind = "write"

    def __init__(self, segs, color, dur):
        # segs: list of (x, y, text, fontname, size, color)
        self.segs = segs
        self.color = color
        self.dur = dur
        bbs = []
        for x, y, t, fn, sz, c in segs:
            f = font(fn, sz)
            l, tp, r, b = f.getbbox(t, anchor="la")
            bbs.append((x + l, y + tp, x + r, y + b))
        self.x0 = int(min(b[0] for b in bbs)) - 6
        self.y0 = int(min(b[1] for b in bbs)) - 6
        self.x1 = int(max(b[2] for b in bbs)) + 6
        self.y1 = int(max(b[3] for b in bbs)) + 6
        self.layer = Image.new("RGBA", (self.x1 - self.x0, self.y1 - self.y0), (0, 0, 0, 0))
        d = ImageDraw.Draw(self.layer)
        for x, y, t, fn, sz, c in segs:
            d.text((x - self.x0, y - self.y0), t, font=font(fn, sz), fill=c + (255,), anchor="la")
        self.nch = sum(len(s[2]) for s in segs)
        self.size = max(s[4] for s in segs)

    def start(self):
        return (self.x0 + 6, self.y0 + (self.y1 - self.y0) * 0.6)

    def pen(self, p):
        x = self.x0 + p * (self.x1 - self.x0)
        h = self.y1 - self.y0
        y = self.y0 + h * 0.55 + math.sin(p * self.nch * math.pi) * self.size * 0.16
        return (x, y)

    def render(self, img, p):
        w = int((self.x1 - self.x0) * p)
        if w <= 0:
            return
        crop = self.layer.crop((0, 0, w, self.layer.height))
        img.paste(crop, (self.x0, self.y0), crop)


def _plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


class Stroke:
    kind = "stroke"

    def __init__(self, polys, color, width, dur):
        self.polys = [p for p in polys if len(p) >= 2]
        self.color = color
        self.width = width
        self.dur = dur
        self.lens = [_plen(p) for p in self.polys]
        self.total = sum(self.lens) or 1

    def _partial(self, p):
        target = self.total * p
        out = []
        for poly, L in zip(self.polys, self.lens):
            if target <= 0:
                break
            if target >= L:
                out.append(poly)
                target -= L
                continue
            acc = 0
            pts = [poly[0]]
            for i in range(len(poly) - 1):
                seg = math.dist(poly[i], poly[i + 1])
                if acc + seg >= target:
                    t = (target - acc) / seg if seg else 0
                    pts.append((poly[i][0] + (poly[i + 1][0] - poly[i][0]) * t, poly[i][1] + (poly[i + 1][1] - poly[i][1]) * t))
                    break
                acc += seg
                pts.append(poly[i + 1])
            out.append(pts)
            target = 0
        return out

    def start(self):
        return self.polys[0][0]

    def pen(self, p):
        part = self._partial(max(p, 1e-4))
        return part[-1][-1] if part else self.start()

    def render(self, img, p):
        polys = self._partial(p)
        if not polys:
            return
        S = 2
        w = self.width
        xs = [x for pl in polys for x, y in pl]
        ys = [y for pl in polys for x, y in pl]
        bx, by = int(min(xs) - w - 2), int(min(ys) - w - 2)
        bw, bh = int(max(xs) + w + 2) - bx, int(max(ys) + w + 2) - by
        mask = Image.new("L", (bw * S, bh * S), 0)
        d = ImageDraw.Draw(mask)
        for pl in polys:
            pts = [((x - bx) * S, (y - by) * S) for x, y in pl]
            if len(pts) >= 2:
                d.line(pts, fill=255, width=int(w * S), joint="curve")
            r = w * S / 2
            for (x, y) in (pts[0], pts[-1]):
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        mask = mask.reduce(S)
        img.paste(self.color, (bx, by, bx + bw, by + bh), mask)


class Highlight:
    kind = "hl"

    def __init__(self, bbox, dur, rng):
        x0, y0, x1, y1 = bbox
        h = y1 - y0
        self.box = (int(x0 - 8), int(y0 + h * 0.05), int(x1 + 8), int(y1 + 6))
        self.dur = dur
        self.color = (255, 214, 60)

    def start(self):
        return (self.box[0], (self.box[1] + self.box[3]) / 2)

    def pen(self, p):
        return (self.box[0] + p * (self.box[2] - self.box[0]), (self.box[1] + self.box[3]) / 2)

    def render(self, img, p):
        x0, y0, x1, y1 = self.box
        xe = int(x0 + (x1 - x0) * p)
        if xe <= x0:
            return
        reg = img.crop((x0, y0, xe, y1))
        tint = Image.new("RGB", reg.size, (255, 236, 140))
        img.paste(ImageChops.multiply(reg, tint), (x0, y0))


class Pause:
    kind = "pause"

    def __init__(self, dur):
        self.dur = dur

    def start(self):
        return None

    def pen(self, p):
        return None

    def render(self, img, p):
        pass


# ───────────────────────── shape builders ─────────────────────────
def jit(rng, a):
    return rng.uniform(-a, a)


def underline_polys(bb, rng, double):
    x0, y0, x1, y1 = bb
    y = y1 + 8
    n = 18
    a = jit(rng, 3)
    p1 = [(x0 - 10 + (x1 - x0 + 20) * i / (n - 1), y + math.sin(i / (n - 1) * math.pi) * a - 4 * i / (n - 1) + jit(rng, 0.8)) for i in range(n)]
    polys = [p1]
    if double:
        y2 = y + 13
        p2 = [(x0 + 4 + (x1 - x0 - 4) * i / (n - 1), y2 + jit(rng, 0.8) - 3 * i / (n - 1)) for i in range(n)]
        polys.append(p2)
    return polys


def ellipse_polys(bb, rng, pad):
    x0, y0, x1, y1 = bb
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx = ((x1 - x0) / 2 + pad + 2) * 1.04
    ry = ((y1 - y0) / 2 + pad * 0.6 + 4) * 1.08
    a0 = rng.uniform(-2.7, -2.2)
    turns = rng.uniform(1.06, 1.12)
    n = 80
    pts = []
    ph = rng.uniform(0, 6)
    for i in range(n):
        t = i / (n - 1)
        a = a0 + t * turns * 2 * math.pi
        k = 1 + 0.035 * math.sin(3 * a + ph) + 0.05 * t
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return [pts]


def box_polys(bb, rng, pad):
    x0, y0, x1, y1 = bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad
    c = [(x0 + jit(rng, 3), y0 + jit(rng, 3)), (x1 + jit(rng, 3), y0 + jit(rng, 3)), (x1 + jit(rng, 3), y1 + jit(rng, 3)),
         (x0 + jit(rng, 3), y1 + jit(rng, 3)), (x0 + jit(rng, 3) + 6, y0 - 4 + jit(rng, 2)), (x0 + 30, y0 - 3)]
    pts = []
    for i in range(len(c) - 1):
        for k in range(8):
            t = k / 8
            pts.append((c[i][0] + (c[i + 1][0] - c[i][0]) * t + jit(rng, 0.7), c[i][1] + (c[i + 1][1] - c[i][1]) * t + jit(rng, 0.7)))
    pts.append(c[-1])
    return [pts]


def strike_polys(bb, rng):
    x0, y0, x1, y1 = bb
    ym = (y0 + y1) / 2
    p1 = [(x0 - 8, ym + 6 + jit(rng, 2)), ((x0 + x1) / 2, ym + jit(rng, 2)), (x1 + 8, ym - 6 + jit(rng, 2))]
    p2 = [(x1 + 6, ym + 4 + jit(rng, 2)), ((x0 + x1) / 2, ym + 10 + jit(rng, 2)), (x0 - 4, ym + 12 + jit(rng, 2))]
    return [p1, p2]


def check_polys(bb, rng):
    x1, ym = bb[2] + 30, (bb[1] + bb[3]) / 2
    s = max(22, min(40, (bb[3] - bb[1]) * 0.55))
    return [[(x1, ym), (x1 + s * 0.45, ym + s * 0.55), (x1 + s * 1.3, ym - s * 0.8)]]


def arrow_polys(p1, p2, rng, curve):
    (x1, y1), (x2, y2) = p1, p2
    L = math.dist(p1, p2) or 1
    nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    cx, cy = (x1 + x2) / 2 + nx * curve * L, (y1 + y2) / 2 + ny * curve * L
    n = 24
    shaft = []
    for i in range(n):
        t = i / (n - 1)
        x = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t * t * x2
        y = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t * t * y2
        shaft.append((x + jit(rng, 0.6), y + jit(rng, 0.6)))
    ex, ey = shaft[-1]
    px, py = shaft[-4]
    ang = math.atan2(ey - py, ex - px)
    hl = 26
    h1 = [(ex + hl * math.cos(ang + math.pi - 0.5), ey + hl * math.sin(ang + math.pi - 0.5)), (ex, ey),
          (ex + hl * math.cos(ang + math.pi + 0.5), ey + hl * math.sin(ang + math.pi + 0.5))]
    return [shaft, h1]


# ───────────────────────── planner ─────────────────────────
class Reg:
    def __init__(self):
        self.d = {}

    def put(self, id, bbox, **kw):
        if id:
            self.d[id] = dict(bbox=bbox, **kw)

    def bbox(self, tgt):
        if isinstance(tgt, tuple):
            return tgt
        if "/" in tgt:
            id, sub = tgt.split("/", 1)
            e = self.d[id]
            t = e["text"]
            i = t.find(sub)
            if i < 0:
                raise KeyError(f"substring {sub!r} not in {t!r}")
            f = font(e["font"], e["size"])
            x = e["x"]
            return (x + f.getlength(t[:i]), e["bbox"][1], x + f.getlength(t[:i + len(sub)]), e["bbox"][3])
        return self.d[tgt]["bbox"]

    def anchor(self, a):
        if isinstance(a[0], (int, float)):
            return a
        x0, y0, x1, y1 = self.bbox(a[0])
        g = 14
        return {"l": (x0 - g, (y0 + y1) / 2), "r": (x1 + g, (y0 + y1) / 2), "t": ((x0 + x1) / 2, y0 - g),
                "b": ((x0 + x1) / 2, y1 + g), "c": ((x0 + x1) / 2, (y0 + y1) / 2)}[a[1]]


def wdur(nch, speed=1.0, size=54):
    d = 0.055 * nch / speed + 0.2
    if size >= 80:
        d *= 1.15
    return max(0.3 if speed > 1.5 else 0.4, min(3.0, d))


def text_seg(text, x, y, size, fname, color, align="left", maxw=None):
    f = font(fname, size)
    w = f.getlength(text)
    lim = maxw or (1800 if align == "center" else 1860 - (x if isinstance(x, (int, float)) else 0))
    while w > lim and size > 24:
        size -= 2
        f = font(fname, size)
        w = f.getlength(text)
    if align == "center":
        x = x - w / 2
    elif align == "right":
        x = x - w
    return (x, y, text, fname, size, color), w


class Planner:
    def __init__(self):
        self.reg = Reg()
        self.cursor_y = 210
        self.prims = []  # list of (prim, at, beat_index)
        self.warn = []

    def add(self, prim, at=None, first=True):
        self.prims.append([prim, at if first else None])

    def expand(self, a, rng):
        k = a["k"]
        reg = self.reg
        if k == "title":
            seg, w = text_seg(a["text"], 960, 52, 78, "bold", a["color"], "center")
            wr = Write([seg], a["color"], wdur(len(a["text"]), 1.3, 78))
            reg.put("title", (wr.x0, wr.y0, wr.x1, wr.y1), text=a["text"], x=seg[0], font="bold", size=seg[4], y=52)
            self.add(wr)
            bb = (960 - min(w, 1700) / 2 * 0.6, 0, 960 + min(w, 1700) / 2 * 0.6, wr.y1 - 4)
            self.add(Stroke(underline_polys(bb, rng, False), ORANGE, 6, 0.4))
            self.cursor_y = 210
        elif k == "write":
            x = a["x"]
            y = a["y"]
            if isinstance(x, str) and x.startswith("after:"):
                e = reg.d[x[6:]]
                x = e["bbox"][2] + 28
                if y is None:
                    y = e["y"] + (e["size"] - a["size"]) * 0.75
            if x is None:
                x = 140
            if y is None:
                y = self.cursor_y
            seg, w = text_seg(a["text"], x, y, a["size"], a["font"], a["color"], a["align"])
            wr = Write([seg], a["color"], wdur(len(a["text"]), a["speed"], seg[4]))
            if wr.x1 > 1900 or wr.x0 < 10 or wr.y1 > 1075:
                self.warn.append(f"OUT OF BOUNDS {a['text']!r} {wr.x0, wr.y0, wr.x1, wr.y1}")
            reg.put(a["id"], (wr.x0 + 6, wr.y0 + 6, wr.x1 - 6, wr.y1 - 6), text=a["text"], x=seg[0], font=a["font"], size=seg[4], y=y)
            self.wboxes.append((a["text"], (wr.x0 + 6, wr.y0 + 6, wr.x1 - 6, wr.y1 - 6)))
            if a["x"] is None or a["y"] is None or a["align"] == "left":
                self.cursor_y = max(self.cursor_y, y + seg[4] * 1.45) if a["y"] is None else y + seg[4] * 1.45
            self.add(wr, a["at"])
        elif k == "underline":
            self.add(Stroke(underline_polys(reg.bbox(a["tgt"]), rng, a["double"]), a["color"], 6, 0.7 if a["double"] else 0.45), a["at"])
        elif k == "circle":
            self.add(Stroke(ellipse_polys(reg.bbox(a["tgt"]), rng, a["pad"]), a["color"], 6, 0.75), a["at"])
        elif k == "box":
            self.add(Stroke(box_polys(reg.bbox(a["tgt"]), rng, a["pad"]), a["color"], 6, 0.8), a["at"])
        elif k == "strike":
            t = a["tgt"]
            bb = reg.bbox(t + ".t") if isinstance(t, str) and t + ".t" in reg.d else reg.bbox(t)
            self.add(Stroke(strike_polys(bb, rng), a["color"], 6, 0.4), a["at"])
        elif k == "check":
            self.add(Stroke(check_polys(reg.bbox(a["tgt"]), rng), a["color"], 8, 0.35), a["at"])
        elif k == "highlight":
            self.add(Highlight(reg.bbox(a["tgt"]), 0.55, rng), a["at"])
        elif k == "arrow":
            p1, p2 = reg.anchor(a["p1"]), reg.anchor(a["p2"])
            self.add(Stroke(arrow_polys(p1, p2, rng, a["curve"]), a["color"], 6, 0.55), a["at"])
        elif k == "lines":
            L = sum(_plen(p) for p in a["points"])
            self.add(Stroke([[tuple(map(float, q)) for q in p] for p in a["points"]], a["color"], a["width"], 0.3 + L / 2600), a["at"])
        elif k == "pause":
            self.add(Pause(a["sec"]))
        elif k == "matrix":
            self.matrix(a, rng)
        elif k == "table":
            self.table(a, rng)
        else:
            raise ValueError(k)

    def matrix(self, a, rng):
        reg = self.reg
        x0, y0, cw, ch = a["x0"], a["y0"], a["cw"], a["ch"]
        nr, nc = len(a["rl"]), len(a["cl"])
        x1, y1 = x0 + cw * nc, y0 + ch * nr
        fs = a["fs"]
        lfs = max(36, int(fs * 0.85))
        first = True
        # player 2 name + col labels
        segs = []
        s, w = text_seg(a["p2"], (x0 + x1) / 2, y0 - lfs * 2.65, lfs * 1.1, "bold", a["c2"], "center")
        segs.append(s)
        wr = Write(segs, a["c2"], 0.5)
        self.add(wr, a["at"], first); first = False
        for c, lab in enumerate(a["cl"]):
            s, w = text_seg(lab, x0 + cw * c + cw / 2, y0 - lfs * 1.32, lfs, "hand", a["c2"], "center", maxw=cw - 10)
            wr = Write([s], a["c2"], wdur(len(lab), 2.2))
            reg.put(f"{a['id']}.cl{c}", (wr.x0, wr.y0, wr.x1, wr.y1))
            self.add(wr)
        # row labels + player 1 name
        maxlw = 0
        for r, lab in enumerate(a["rl"]):
            s, w = text_seg(lab, x0 - 22, y0 + ch * r + ch / 2 - lfs * 0.62, lfs, "hand", a["c1"], "right")
            maxlw = max(maxlw, w)
            wr = Write([s], a["c1"], wdur(len(lab), 2.2))
            reg.put(f"{a['id']}.rl{r}", (wr.x0, wr.y0, wr.x1, wr.y1))
            self.add(wr)
        s, w = text_seg(a["p1"], x0 - 22 - maxlw - 34, (y0 + y1) / 2 - lfs * 0.7, lfs * 1.1, "bold", a["c1"], "right")
        wr = Write([s], a["c1"], 0.5)
        if wr.x0 < 10:
            self.warn.append(f"matrix p1 name off-left {wr.x0}")
        self.add(wr)
        # grid
        polys = []
        def hline(y):
            return [(x0 + jit(rng, 2), y + jit(rng, 2)), ((x0 + x1) / 2, y + jit(rng, 2)), (x1 + jit(rng, 2), y + jit(rng, 2))]
        def vline(x):
            return [(x + jit(rng, 2), y0 + jit(rng, 2)), (x + jit(rng, 2), (y0 + y1) / 2), (x + jit(rng, 2), y1 + jit(rng, 2))]
        for r in range(nr + 1):
            polys.append(hline(y0 + ch * r))
        for c in range(nc + 1):
            polys.append(vline(x0 + cw * c))
        self.add(Stroke(polys, INK, 5, 0.9 + 0.1 * (nr + nc)))
        reg.put(a["id"], (x0, y0, x1, y1))
        for r in range(nr):
            reg.put(f"{a['id']}.r{r}", (x0, y0 + ch * r, x1, y0 + ch * (r + 1)))
        for c in range(nc):
            reg.put(f"{a['id']}.c{c}", (x0 + cw * c, y0, x0 + cw * (c + 1), y1))
        # cells
        for r in range(nr):
            for c in range(nc):
                cx0, cy0 = x0 + cw * c, y0 + ch * r
                pa, pb = a["cells"][r][c]
                cid = f"{a['id']}.r{r}c{c}"
                reg.put(cid, (cx0 + 6, cy0 + 6, cx0 + cw - 6, cy0 + ch - 6))
                if a["style"] == "diag":
                    self.add(Stroke([[(cx0 + 4, cy0 + 4), (cx0 + cw - 4, cy0 + ch - 4)]], (190, 190, 200), 3, 0.18))
                    f = font("hand", fs)
                    sb, wb = text_seg(pb, cx0 + cw - 16, cy0 + 12, fs, "hand", a["c2"], "right", maxw=cw * 0.62)
                    sa, wa = text_seg(pa, cx0 + 16, cy0 + ch - 16 - fs * 1.05, fs, "hand", a["c1"], "left", maxw=cw * 0.62)
                    segs = [sa, sb]
                else:
                    f = font("hand", fs)
                    parts = [("(", INK), (pa, a["c1"]), (", ", INK), (pb, a["c2"]), (")", INK)]
                    tot = sum(f.getlength(t) for t, _ in parts)
                    x = cx0 + cw / 2 - tot / 2
                    y = cy0 + ch * a["ty"] - fs * 0.62
                    segs = []
                    for t, col in parts:
                        segs.append((x, y, t, "hand", fs, col))
                        x += f.getlength(t)
                    sa, sb = segs[1], segs[3]
                wr = Write(segs, INK, 0.45 if a["style"] == "pair" else 0.6)
                for key, sg in (("a", sa), ("b", sb)):
                    ff = font("hand", sg[4])
                    l, t, rr, b = ff.getbbox(sg[2], anchor="la")
                    reg.put(f"{cid}.{key}", (sg[0] + l, sg[1] + t, sg[0] + rr, sg[1] + b), text=sg[2], x=sg[0], font="hand", size=sg[4], y=sg[1])
                reg.put(f"{cid}.t", (wr.x0 + 6, wr.y0 + 6, wr.x1 - 6, wr.y1 - 6))
                self.add(wr)

    def table(self, a, rng):
        reg = self.reg
        x, y, colw, rh, rows, size = a["x"], a["y"], a["colw"], a["rowh"], a["rows"], a["size"]
        nr, nc = len(rows), len(colw)
        xs = [x]
        for w in colw:
            xs.append(xs[-1] + w)
        x1 = xs[-1]
        y1 = y + rh * nr
        if x1 > 1900 or y1 > 1075:
            self.warn.append(f"table out of bounds {x1},{y1}")
        polys = []
        for r in range(nr + 1):
            yy = y + rh * r
            polys.append([(x + jit(rng, 2), yy + jit(rng, 1.5)), ((x + x1) / 2, yy + jit(rng, 1.5)), (x1 + jit(rng, 2), yy + jit(rng, 1.5))])
        for c in range(nc + 1):
            xx = xs[c]
            polys.append([(xx + jit(rng, 1.5), y + jit(rng, 2)), (xx + jit(rng, 1.5), y1 + jit(rng, 2))])
        self.add(Stroke(polys, (90, 100, 125), 4, 1.0 + 0.06 * (nr + nc)), a["at"])
        for r, row in enumerate(rows):
            segs = []
            for c, txt in enumerate(row):
                if not txt:
                    continue
                fn = "bold" if r == 0 else "hand"
                col = a["head"] if r == 0 else (INK if c > 0 else (60, 70, 100))
                sz = size * (0.92 if r == 0 else 1.0)
                if c == 0 and r > 0:
                    s, w = text_seg(txt, xs[c] + 18, y + rh * r + rh / 2 - sz * 0.62, sz, fn, col, "left", maxw=colw[c] - 26)
                else:
                    s, w = text_seg(txt, (xs[c] + xs[c + 1]) / 2, y + rh * r + rh / 2 - sz * 0.62, sz, fn, col, "center", maxw=colw[c] - 20)
                segs.append(s)
                f = font(fn, s[4])
                l, t, rr, b = f.getbbox(txt, anchor="la")
                reg.put(f"{a['id']}.r{r}c{c}", (s[0] + l, s[1] + t, s[0] + rr, s[1] + b), text=txt, x=s[0], font=fn, size=s[4], y=s[1])
            if segs:
                self.add(Write(segs, INK, max(0.5, min(1.4, 0.022 * sum(len(t) for t in row) + 0.3))))
            reg.put(f"{a['id']}.row{r}", (x, y + rh * r, x1, y + rh * (r + 1)))
        for c in range(nc):
            reg.put(f"{a['id']}.col{c}", (xs[c], y, xs[c + 1], y1))


LEAD = 0.2
GAP = 0.45
WIPE = 0.8


def fr(t):
    return int(round(t * FPS))


def plan_scene(si, beats, audio_durs):
    """Return dict with items: list of (prim, f_lead, f_start, f_end), beats audio frames, total frames."""
    rng = random.Random(1000 + si)
    pl = Planner()
    pl.wboxes = []
    t = WIPE if si > 0 else 0.6
    items = []
    beat_frames = []
    for bi, b in enumerate(beats):
        n0 = len(pl.prims)
        for a in b["acts"]:
            pl.expand(a, rng)
        prims = pl.prims[n0:]
        ad = audio_durs[bi]
        bstart = t
        beat_frames.append(fr(bstart))
        cur = bstart + 0.1
        for prim, at in prims:
            if at is not None:
                cur = max(cur, bstart + at * ad)
            lead = LEAD if prim.kind != "pause" else 0
            s = cur
            e = s + lead + prim.dur
            items.append((prim, fr(s), fr(s + lead), max(fr(e), fr(s + lead) + 1)))
            cur = e
        t = max(bstart + ad + GAP, cur + 0.3)
    t += 0.5
    # overlap warnings between write boxes
    bx = pl.wboxes
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a, b = bx[i][1], bx[j][1]
            if a[0] < b[2] - 4 and b[0] < a[2] - 4 and a[1] < b[3] - 6 and b[1] < a[3] - 6:
                pl.warn.append(f"OVERLAP {bx[i][0]!r} x {bx[j][0]!r}")
    return dict(items=items, beat_frames=beat_frames, total=fr(t), warn=pl.warn)


def final_board(plan, paper):
    img = paper.copy()
    for prim, fl, fs, fe in plan["items"]:
        prim.render(img, 1.0)
    return img


def ease(u):
    return u * u * (3 - 2 * u)


def render_scene(si, plan, prev_board, paper, out_path, only_frames=None):
    import subprocess
    items = plan["items"]
    total = plan["total"]
    board = paper.copy()
    proc = None
    if only_frames is None:
        tmp = out_path[:-4] + ".tmp.mp4"
        proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", str(FPS),
                                 "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-g", "60", tmp],
                                stdin=subprocess.PIPE)
    committed = 0
    rest = (W_ + 150, H_ + 200)
    pen_color = INK
    last_end_pt = rest
    wipe_f = fr(WIPE) if si > 0 else 0
    eraser = None
    last_bytes = None
    last_key = None
    snaps = {}
    for f in range(total):
        # commit finished
        while committed < len(items) and items[committed][3] <= f:
            prim = items[committed][0]
            prim.render(board, 1.0)
            if prim.kind != "pause":
                last_end_pt = prim.pen(1.0)
                pen_color = prim.color if hasattr(prim, "color") and isinstance(prim.color, tuple) and len(prim.color) == 3 else pen_color
            committed += 1
        key = None
        if f < wipe_f and prev_board is not None:
            u = ease(f / wipe_f)
            sx = int(-120 + u * (W_ + 240))
            img = prev_board.copy()
            if sx > 0:
                img.paste(paper.crop((0, 0, min(sx, W_), H_)), (0, 0))
            d = ImageDraw.Draw(img)
            ey = H_ / 2 + math.sin(f * 0.9) * 260
            d.rounded_rectangle([sx - 60, ey - 150, sx + 60, ey + 150], 18, fill=(70, 75, 90))
            d.rounded_rectangle([sx - 50, ey - 140, sx + 50, ey + 140], 14, fill=(235, 225, 200))
            frame = img
        else:
            active = None
            if committed < len(items) and items[committed][1] <= f:
                active = items[committed]
            if active is None:
                key = ("idle", committed)
                pos = last_end_pt
                if pos != rest:
                    pos = (pos[0] + 24, pos[1] + 34)
                if key == last_key and last_bytes is not None:
                    if proc:
                        proc.stdin.write(last_bytes)
                    continue
                frame = board.copy()
                paste_pen(frame, pos, pen_color)
            else:
                prim, fl, fs, fe = active
                if prim.kind == "pause":
                    frame = board.copy()
                    pos = last_end_pt if last_end_pt == rest else (last_end_pt[0] + 24, last_end_pt[1] + 34)
                    paste_pen(frame, pos, pen_color)
                elif f < fs:
                    u = ease((f - fl) / max(1, fs - fl))
                    src = last_end_pt if last_end_pt == rest else (last_end_pt[0] + 24, last_end_pt[1] + 34)
                    dst = prim.start()
                    pos = (src[0] + (dst[0] - src[0]) * u, src[1] + (dst[1] - src[1]) * u - math.sin(u * math.pi) * 30)
                    frame = board.copy()
                    paste_pen(frame, pos, prim.color if isinstance(prim.color, tuple) else pen_color)
                else:
                    p = (f - fs + 1) / max(1, fe - fs)
                    p = min(1.0, p)
                    frame = board.copy()
                    prim.render(frame, p)
                    paste_pen(frame, prim.pen(p), prim.color if isinstance(prim.color, tuple) else pen_color)
        if only_frames is not None:
            if f in only_frames:
                snaps[f] = frame.copy()
            continue
        b = frame.tobytes()
        proc.stdin.write(b)
        last_bytes, last_key = b, key
    if proc:
        proc.stdin.close()
        rc = proc.wait()
        if rc == 0:
            os.replace(tmp, out_path)
        else:
            raise RuntimeError(f"ffmpeg failed scene {si}")
    return snaps, board
