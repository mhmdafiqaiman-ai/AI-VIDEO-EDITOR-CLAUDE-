#!/usr/bin/env python3
"""
Program MEKAR Komuniti, SKS City Mall Bandar Penawar -- corporate highlight video.

Renders the full 1080x1920 / 30 fps / 106 s timeline frame by frame
(motion graphics drawn with Pillow, footage decoded with FFmpeg) and pipes
it into an H.264 encoder together with a synthesised sound-effects track.
The original camera audio is never used.

Usage
  python3 build.py --src SKS_MALL.mov --work WORKDIR --scale 0.5 --out preview.mp4
  python3 build.py --src SKS_MALL.mov --work WORKDIR --scale 1.0 --out final.mp4 --final
  python3 build.py ... --stills 1.5,9,45     # QA frames only
"""
import argparse, math, os, subprocess, sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
sys.path.insert(0, HERE)
import sfx  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--work", required=True)
ap.add_argument("--scale", type=float, default=0.5)
ap.add_argument("--out", default=None)
ap.add_argument("--final", action="store_true")
ap.add_argument("--stills", default=None)
ap.add_argument("--start", type=float, default=0.0)
ap.add_argument("--end", type=float, default=None)
ap.add_argument("--thumbnail", default=None, help="write cover image (PNG) to this path")
ARGS = ap.parse_args()

FPS = 30
DUR = 106.0
S = ARGS.scale
W, H = int(round(1080 * S)) // 2 * 2, int(round(1920 * S)) // 2 * 2
os.makedirs(ARGS.work, exist_ok=True)


def si(v):
    return int(round(v * S))


# ---------------------------------------------------------------- palette
NAVY = (11, 31, 66)
NAVY_D = (6, 19, 44)
GOLD = (203, 163, 76)
WHITE = (255, 255, 255)
PAPER = (246, 244, 239)
RED = (196, 32, 46)

FONT_FILES = {
    "xb": "Montserrat-ExtraBold.ttf",
    "b": "Montserrat-Bold.ttf",
    "sb": "Montserrat-SemiBold.ttf",
    "ir": "Inter-Regular.otf",
    "im": "Inter-Medium.otf",
    "is": "Inter-SemiBold.otf",
}


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def eo3(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def eo5(x):
    x = clamp(x)
    return 1 - (1 - x) ** 5


def ei3(x):
    x = clamp(x)
    return x ** 3


def eio3(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def prog(t, t0, d):
    return clamp((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)


def lerp(a, b, p):
    return a + (b - a) * p


# ---------------------------------------------------------------- text
@lru_cache(maxsize=None)
def font(key, size):
    return ImageFont.truetype(os.path.join(ASSETS, FONT_FILES[key]),
                              max(1, int(round(size * S))),
                              layout_engine=ImageFont.Layout.RAQM)


@lru_cache(maxsize=6000)
def T(txt, fk, size, color=WHITE, tracking=0.0, tnum=False):
    """Render text to a tight RGBA image. info['pad'] = pixel padding,
    info['w'] = advance width in design units."""
    f = font(fk, size)
    feats = ["tnum"] if tnum else None
    asc, desc = f.getmetrics()
    tr = tracking * S
    if tr == 0:
        w = f.getlength(txt, features=feats)
    else:
        w = sum(f.getlength(c, features=feats) for c in txt) + tr * (len(txt) - 1)
    pad = int(2 + size * S * 0.08)
    im = Image.new("RGBA", (int(math.ceil(w)) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = tuple(color) if len(color) == 4 else tuple(color) + (255,)
    if tr == 0:
        d.text((pad, pad), txt, font=f, fill=col, features=feats)
    else:
        x = pad
        for c in txt:
            d.text((x, pad), c, font=f, fill=col, features=feats)
            x += f.getlength(c, features=feats) + tr
    im.info["pad"] = pad
    im.info["w"] = w / S
    return im


def fit(txt, fk, size, maxw, tracking=0.0):
    while size > 10 and T(txt, fk, size, WHITE, tracking).info["w"] > maxw:
        size -= 1
    return size


def wrap(txt, fk, size, maxw):
    words, lines, cur = txt.split(), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if cur and T(cand, fk, size).info["w"] > maxw:
            lines.append(cur)
            cur = w_
        else:
            cur = cand
    lines.append(cur)
    return lines


# ---------------------------------------------------------------- compositing
def comp_px(cv, im, px, py):
    x0, y0 = max(px, 0), max(py, 0)
    x1, y1 = min(px + im.width, cv.width), min(py + im.height, cv.height)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (px, py, px + im.width, py + im.height):
        im = im.crop((x0 - px, y0 - py, x1 - px, y1 - py))
    cv.alpha_composite(im, (x0, y0))


def with_alpha(im, a):
    if a >= 0.999:
        return im
    out = im.copy()
    out.putalpha(out.getchannel("A").point(lambda v: int(v * a + 0.5)))
    out.info.update(im.info)
    return out


def comp(cv, im, x, y, alpha=1.0):
    """Composite im with its text origin at design coords (x, y)."""
    if im is None or alpha <= 0.002:
        return
    p = im.info.get("pad", 0)
    comp_px(cv, with_alpha(im, alpha), si(x) - p, si(y) - p)


def reveal(im, p, mode="up"):
    """Masked reveal inside the element's own bounding box."""
    if im is None or p <= 0:
        return None
    if p >= 1:
        return im
    w, h = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if mode == "up":
        dy = int(round((1 - p) * h))
        if h - dy > 0:
            out.paste(im.crop((0, 0, w, h - dy)), (0, dy))
    elif mode == "out":  # content leaves upward
        dy = int(round(p * h))
        if h - dy > 0:
            out.paste(im.crop((0, dy, w, h)), (0, 0))
        out.info.update(im.info)
        return out
    elif mode == "right":
        ww = int(round(p * w))
        if ww > 0:
            out.paste(im.crop((0, 0, ww, h)), (0, 0))
    elif mode == "left":
        ww = int(round(p * w))
        if ww > 0:
            out.paste(im.crop((w - ww, 0, w, h)), (w - ww, 0))
    elif mode == "down":
        hh = int(round(p * h))
        if hh > 0:
            out.paste(im.crop((0, 0, w, hh)), (0, 0))
    out.info.update(im.info)
    return out


def soft_shadow(im, strength=0.5):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, si(7))))
    sh = Image.new("RGBA", im.size, (0, 8, 24, 0))
    sh.putalpha(a.point(lambda v: int(v * strength)))
    sh.info.update(im.info)
    return sh


def text_anim(cv, im, x, y, t, tin, tout=None, din=0.7, dout=0.45, mode="up", shadow=False):
    """Typography masking reveal (and masked exit)."""
    if t < tin:
        return
    p = eo5(prog(t, tin, din))
    img = reveal(im, p, mode)
    alpha = clamp(p * 1.6)
    if tout is not None and t >= tout:
        q = ei3(prog(t, tout, dout))
        if q >= 1:
            return
        img = reveal(img, q, "out")
        alpha *= 1 - q * 0.6
    if shadow and img is not None:
        comp(cv, soft_shadow(img), x, y + 3, alpha)
    comp(cv, img, x, y, alpha)


def rect(cv, x, y, w, h, color, alpha=1.0):
    pw, ph = si(w), si(h)
    if pw <= 0 or ph <= 0 or alpha <= 0.002:
        return
    im = Image.new("RGBA", (pw, ph), tuple(color[:3]) + (int(255 * clamp(alpha)),))
    comp_px(cv, im, si(x), si(y))


def hline(cv, x, y, w, th, color, p, alpha=1.0, anchor="left"):
    if p <= 0:
        return
    ww = w * p
    if anchor == "center":
        x = x + (w - ww) / 2
    elif anchor == "right":
        x = x + w - ww
    rect(cv, x, y, ww, max(th, 1 / S), color, alpha)


@lru_cache(maxsize=64)
def vgrad(w, h, color, a0, a1, power=1.0):
    pw, ph = si(w), si(h)
    a = np.linspace(0, 1, ph) ** power
    arr = np.zeros((ph, pw, 4), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = ((a0 + (a1 - a0) * a) * 255).astype(np.uint8)[:, None]
    return Image.fromarray(arr, "RGBA")


def grad(cv, x, y, w, h, color, a0, a1, power=1.0, alpha=1.0):
    g = vgrad(w, h, color, a0, a1, power)
    comp_px(cv, with_alpha(g, alpha), si(x), si(y))


def solid(color):
    return Image.new("RGBA", (W, H), tuple(color) + (255,))


# ---------------------------------------------------------------- icons
@lru_cache(maxsize=256)
def icon(name, size, color=GOLD, stroke=3.2):
    px = max(4, si(size))
    K = 4
    N = px * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = N / 100.0
    sw = max(1, int(round(stroke * u)))
    col = tuple(color) + (255,)

    def P(pts):
        return [(x * u, y * u) for x, y in pts]

    def L(*pts):
        d.line(P(pts), fill=col, width=sw, joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = sw / 2
            d.ellipse([x * u - r, y * u - r, x * u + r, y * u + r], fill=col)

    def R(x0, y0, x1, y1, r, fill=None):
        d.rounded_rectangle([x0 * u, y0 * u, x1 * u, y1 * u], radius=r * u, outline=col, width=sw, fill=fill)

    def C(cx, cy, r, filled=False):
        bb = [(cx - r) * u, (cy - r) * u, (cx + r) * u, (cy + r) * u]
        if filled:
            d.ellipse(bb, fill=col)
        else:
            d.ellipse(bb, outline=col, width=sw)

    def TX(txt, cx, cy, sz, fk="b"):
        f = ImageFont.truetype(os.path.join(ASSETS, FONT_FILES[fk]), int(sz * u))
        d.text((cx * u, cy * u), txt, font=f, fill=col, anchor="mm")

    if name.startswith("card"):
        R(10, 24, 90, 76, 9)
        if name == "card_rosak":
            R(18, 34, 38, 58, 3)
            L((46, 38), (60, 38))
            L((46, 50), (56, 50))
            L((70, 24), (62, 40), (74, 52), (64, 66), (70, 76))
        elif name == "card_hilang":
            R(18, 34, 38, 58, 3)
            TX("?", 64, 50, 34)
        elif name == "card_12":
            R(18, 34, 38, 58, 3)
            TX("12", 64, 50, 26)
        else:
            R(18, 34, 38, 58, 3)
            L((46, 38), (80, 38))
            L((46, 50), (80, 50))
            L((46, 62), (70, 62))
    elif name.startswith("doc"):
        d.line(P([(26, 10), (62, 10), (76, 24), (76, 90), (26, 90), (26, 10)]), fill=col, width=sw, joint="curve")
        L((62, 10), (62, 24), (76, 24))
        L((36, 40), (66, 40))
        L((36, 52), (66, 52))
        L((36, 64), (54, 64))
        if name == "doc_plus":
            d.ellipse([58 * u, 62 * u, 92 * u, 96 * u], fill=(0, 0, 0, 0))
            C(75, 79, 15)
            L((75, 71), (75, 87))
            L((67, 79), (83, 79))
    elif name == "mykid":
        R(10, 24, 90, 76, 9)
        C(32, 42, 8)
        d.arc([18 * u, 52 * u, 46 * u, 80 * u], 200, 340, fill=col, width=sw)
        L((54, 40), (80, 40))
        L((54, 52), (74, 52))
    elif name == "pin":
        d.ellipse([24 * u, 12 * u, 76 * u, 64 * u], outline=col, width=sw)
        d.polygon(P([(30, 52), (50, 90), (70, 52)]), fill=(0, 0, 0, 0))
        L((29, 50), (50, 88), (71, 50))
        C(50, 38, 9)
    elif name == "cal":
        R(14, 20, 86, 86, 9)
        L((14, 40), (86, 40))
        L((34, 10), (34, 28))
        L((66, 10), (66, 28))
        for gx in (32, 50, 68):
            for gy in (55, 71):
                C(gx, gy, 3.6, filled=True)
    elif name == "mail":
        R(10, 24, 90, 76, 7)
        L((14, 30), (50, 56), (86, 30))
    elif name == "phone":
        # minimal handset: thick C-arc with ear/mouth pieces, rotated
        tmp = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        td.arc([22 * u, 14 * u, 78 * u, 86 * u], 112, 248, fill=col, width=int(12 * u))
        for (cx, cy) in ((40, 18), (40, 82)):
            td.rounded_rectangle([(cx - 4) * u, (cy - 9) * u, (cx + 18) * u, (cy + 9) * u], radius=6 * u, fill=col)
        tmp = tmp.rotate(-35, resample=Image.BICUBIC, center=(N / 2, N / 2))
        im.alpha_composite(tmp)
    elif name == "at":
        TX("@", 50, 48, 64, "sb")
    elif name == "fb":
        R(8, 8, 92, 92, 22)
        TX("f", 52, 54, 62, "b")
    elif name == "ig":
        R(8, 8, 92, 92, 26)
        C(50, 50, 18)
        C(71, 29, 4.5, filled=True)
    elif name == "tt":
        d.ellipse([22 * u, 56 * u, 50 * u, 84 * u], outline=col, width=sw)
        L((50, 70), (50, 12))
        d.arc([50 * u, -6 * u, 86 * u, 32 * u], 90, 180, fill=col, width=sw)
        L((50, 12), (52, 14))
    out = im.resize((px, px), Image.LANCZOS)
    out.info["pad"] = 0
    return out


@lru_cache(maxsize=64)
def ring(size, color=WHITE, alpha=0.28, stroke=2.0):
    px = max(4, si(size))
    K = 4
    N = px * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw = max(1, int(round(stroke * S * K)))
    d.ellipse([sw, sw, N - sw, N - sw], outline=tuple(color) + (int(255 * alpha),), width=sw)
    out = im.resize((px, px), Image.LANCZOS)
    out.info["pad"] = 0
    return out


def icon_badge(cv, name, x, y, t, tin, size=96, tout=None, icol=GOLD):
    """Line icon inside a thin circle; fades + settles upward."""
    if t < tin:
        return
    p = eo3(prog(t, tin, 0.6))
    a = p
    if tout is not None and t >= tout:
        a *= 1 - eo3(prog(t, tout, 0.35))
    dy = (1 - p) * 14
    comp(cv, ring(size), x, y + dy, a)
    isz = size * 0.62
    comp(cv, icon(name, isz, icol), x + (size - isz) / 2, y + (size - isz) / 2 + dy, a)


# ---------------------------------------------------------------- media
GRADE_VIDEO = ("eq=contrast=1.045:brightness=-0.008:saturation=1.05:gamma=0.985,"
               "unsharp=5:5:0.30:5:5:0.0")
GRADE_PHOTO = ("curves=all='0/0 0.25/0.235 0.55/0.53 0.8/0.76 1/0.94',"
               "eq=contrast=1.04:saturation=1.05,unsharp=5:5:0.35:5:5:0.0")

# Landscape photographs embedded (letter-boxed, 3 s each) at the end of the
# delivered source file. Rows found by scanning for the non-black band.
PHOTO_BANDS = {i: ((656, 1264) if i <= 5 else (555, 1367)) for i in range(11)}


def prepare_photos():
    out = {}
    for i in range(11):
        dst = os.path.join(ARGS.work, f"p{i:02d}_graded.png")
        if not os.path.exists(dst):
            y0, y1 = PHOTO_BANDS[i]
            t = 72.97 + 3 * i + 1.5
            subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", ARGS.src, "-frames:v", "1",
                            "-vf", f"crop=1080:{y1 - y0}:0:{y0},{GRADE_PHOTO}", "-y", dst], check=True)
        out[f"p{i:02d}"] = Image.open(dst).convert("RGB")
    return out


PH = prepare_photos()
JATA = Image.open(os.path.join(ASSETS, "jata.png")).convert("RGBA")


@lru_cache(maxsize=32)
def jata_img(wd):
    pw = max(2, si(wd))
    ph = int(round(JATA.height * pw / JATA.width))
    im = JATA.resize((pw, ph), Image.LANCZOS)
    im.info["pad"] = 0
    return im


def photo_box(name, bw, bh, z=1.0, px=0.0, py=0.0):
    src = PH[name]
    sw, sh = src.size
    ar = bw / bh
    if sw / sh > ar:
        ch, cw = sh, sh * ar
    else:
        cw, ch = sw, sw / ar
    z = max(z, 1.0)
    px, py = clamp(px, -1, 1), clamp(py, -1, 1)
    cw /= z
    ch /= z
    cx = sw / 2 + px * (sw - cw) / 2
    cy = sh / 2 + py * (sh - ch) / 2
    im = src.resize((max(1, si(bw)), max(1, si(bh))), Image.BICUBIC,
                    box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")
    im.info["pad"] = 0
    return im


class Clip:
    """Sequential reader of a graded, re-timed section of the source video."""

    def __init__(self, t0, dur, speed=1.0):
        self.t0, self.dur, self.speed = t0, dur, speed
        self.proc, self.idx, self.last = None, -1, None

    def _open(self):
        vf = (f"setpts=(PTS-STARTPTS)/{self.speed},fps={FPS},"
              f"scale={W}:{H}:flags=lanczos,{GRADE_VIDEO},format=rgb24")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{self.t0:.3f}", "-t", f"{(self.dur + 1.6) * self.speed:.3f}",
               "-i", ARGS.src, "-an", "-vf", vf, "-f", "rawvideo", "-"]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)

    def frame(self, tl):
        i = max(0, int(round(tl * FPS)))
        if self.proc is None:
            self._open()
        n = W * H * 3
        while self.idx < i:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                break
            self.last = buf
            self.idx += 1
        return Image.frombuffer("RGB", (W, H), self.last, "raw", "RGB", 0, 1)

    def close(self):
        if self.proc:
            self.proc.kill()
            self.proc = None


def zoomed(img, z, cx=0.5, cy=0.5):
    if abs(z - 1) < 1e-4:
        return img
    cw, ch = W / z, H / z
    x0 = clamp(cx * W - cw / 2, 0, W - cw)
    y0 = clamp(cy * H - ch / 2, 0, H - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def video_bg(clip, tl, dur, z0, z1, cx=0.5, cy=0.5):
    fr = clip.frame(tl)
    z = lerp(z0, z1, eio3(clamp(tl / dur)) * 0.6 + clamp(tl / dur) * 0.4)
    return zoomed(fr, z, cx, cy).convert("RGBA")


def photo_reveal(cv, im, x, y, p, frm="left"):
    """Directional mask reveal of a photo panel."""
    if p <= 0:
        return
    mode = {"left": "right", "right": "left", "top": "down", "bottom": "up"}[frm]
    if frm == "bottom":
        w, h = im.size
        hh = int(round(p * h))
        if hh <= 0:
            return
        comp_px(cv, im.crop((0, h - hh, w, h)), si(x), si(y) + h - hh)
        return
    comp(cv, reveal(im, p, mode), x, y)


# ---------------------------------------------------------------- shared UI pieces
def kicker(cv, txt, x, y, t, tin, tout=None, color=GOLD, size=26, center=False):
    im = T(txt, "is", size, color, tracking=5)
    if center:
        x = 540 - im.info["w"] / 2
        hline(cv, 540 - 28, y - 22, 56, 4, color, eo3(prog(t, tin - 0.15, 0.5)) *
              (1 - (eo3(prog(t, tout, 0.3)) if tout is not None else 0)), anchor="center")
    else:
        hline(cv, x, y + size * 0.32, 40, 4, color, eo3(prog(t, tin - 0.15, 0.5)) *
              (1 - (eo3(prog(t, tout, 0.3)) if tout is not None else 0)))
        x = x + 56
    text_anim(cv, im, x, y, t, tin, tout, din=0.6)


def chip(cv, txt, x, y, t, tin, tout):
    if t < tin or t > tout + 0.4:
        return
    im = T(txt, "is", 24, WHITE, tracking=4)
    w = im.info["w"] + 64
    p = eo5(prog(t, tin, 0.6))
    q = eo3(prog(t, tout, 0.4))
    a = 1 - q
    rect(cv, x, y, w * p, 52, NAVY, 0.86 * a)
    rect(cv, x + 18, y + 22, 8 * p, 8, RED, a)
    if p > 0.3:
        comp(cv, reveal(im, eo5(prog(t, tin + 0.15, 0.5)), "up"), x + 38, y + 11, a)


def caption(cv, txt, t, tin, tout, y=1376):
    if t < tin or t > tout + 0.45:
        return
    im = T(txt, "is", 36, WHITE)
    w = im.info["w"] + 76
    p = eo5(prog(t, tin, 0.55))
    q = ei3(prog(t, tout, 0.4))
    x = 90
    rect(cv, x, y, w * p * (1 - q * 0.15), 78, NAVY, 0.9 * (1 - q))
    rect(cv, x, y, 6, 78 * p, GOLD, 1 - q)
    if t >= tin + 0.15:
        img = reveal(im, eo5(prog(t, tin + 0.15, 0.6)), "up")
        if q > 0:
            img = reveal(img, q, "out")
        comp(cv, img, x + 38, y + 17, 1 - q)


def bignum(val, size, color=WHITE, fk="xb"):
    return T(str(val), fk, size, color, tnum=True)


def count(t, t0, d, target):
    if t < t0:
        return 0
    return int(round(target * eo3(prog(t, t0, d))))


# ---------------------------------------------------------------- transitions
def motion_blur(im, dx, dy, taps=4):
    if abs(dx) < 1 and abs(dy) < 1:
        return im
    a = np.asarray(im).astype(np.float32)
    acc = np.zeros_like(a)
    for k in range(taps):
        f = (k / (taps - 1) - 0.5)
        sx, sy = int(round(dx * f)), int(round(dy * f))
        acc += np.roll(np.roll(a, sy, axis=0), sx, axis=1)
    return Image.fromarray((acc / taps).astype(np.uint8), im.mode)


def transition(kind, a, b, p):
    e = eio3(p)
    vel = 6 * p * (1 - p)  # derivative-ish of the ease, for blur
    if kind == "fade":
        return Image.blend(a, b, e)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if kind == "push_up":
        ya = -int(e * H * 0.35)
        yb = int((1 - e) * H)
        comp_px(out, motion_blur(a, 0, vel * 6 * S), 0, ya)
        dim = Image.new("RGBA", (W, H), (0, 0, 0, int(110 * e)))
        comp_px(out, dim, 0, ya)
        comp_px(out, motion_blur(b, 0, vel * 10 * S), 0, yb)
    elif kind == "push_l":
        xa = -int(e * W * 0.35)
        xb = int((1 - e) * W)
        comp_px(out, motion_blur(a, vel * 6 * S, 0), xa, 0)
        comp_px(out, Image.new("RGBA", (W, H), (0, 0, 0, int(110 * e))), xa, 0)
        comp_px(out, motion_blur(b, vel * 10 * S, 0), xb, 0)
    elif kind == "wipe_l":
        edge = int(round((1 - e) * W))
        xa = -int(e * W * 0.12)
        comp_px(out, a, xa, 0)
        shift = int((1 - e) * W * 0.18)
        # incoming frame slides a little while the mask edge travels
        src_x0 = max(0, edge - shift)
        region = b.crop((src_x0, 0, src_x0 + (W - edge), H))
        comp_px(out, region, edge, 0)
    elif kind == "mask_up":
        top = int(round((1 - e) * H))
        out.alpha_composite(a)
        if H - top > 0:
            comp_px(out, b.crop((0, top, W, H)), 0, top)
    return out


# ---------------------------------------------------------------- scenes
# Highlight section (00:17-00:43) scene starts. The queue shot (J) is held
# for 6 s so the crowd waiting in line is clearly visible.
HS = dict(E=17.0, F=19.8, split=22.4, G=25.7, grid=28.6, square=31.9, I=34.9, J=37.0, end=43.0)


def hdur(k):
    keys = list(HS)
    return HS[keys[keys.index(k) + 1]] - HS[k]


CLIPS = {
    "A": Clip(0.30, 7.0),            # bridge drive
    "C": Clip(16.30, 4.6),           # Bandar Penawar sign
    "D": Clip(25.60, 5.4),           # SKS City Mall
    "E": Clip(31.55, hdur("E")),     # outdoor counter
    "F": Clip(36.00, hdur("F")),     # waiting area
    "G": Clip(42.60, hdur("G")),     # IC photo capture
    "I": Clip(52.60, hdur("I")),     # counter with printer
    "J": Clip(60.00, hdur("J")),     # MEKAR bunting -> crowd queueing
}


def sc_A(t):
    return video_bg(CLIPS["A"], t - 0.0, 7.0, 1.0, 1.075, 0.5, 0.45)


def sc_C(t):
    return video_bg(CLIPS["C"], t - 7.0, 4.6, 1.045, 1.0)


def sc_D(t):
    return video_bg(CLIPS["D"], t - 11.6, 5.4, 1.0, 1.06, 0.5, 0.42)


def sc_E(t):
    return video_bg(CLIPS["E"], t - HS["E"], hdur("E"), 1.0, 1.05)


def sc_F(t):
    return video_bg(CLIPS["F"], t - HS["F"], hdur("F"), 1.06, 1.0)


def sc_split(t):
    tl = t - HS["split"]
    cv = solid(PAPER)
    # faint editorial grid
    for gx in (60, 540, 1020):
        rect(cv, gx, 0, 1, 1920, NAVY, 0.06)
    hline(cv, 60, 318, 300, 3, GOLD, eo3(prog(tl, 0.1, 0.8)))
    a = photo_box("p01", 880, 495, z=lerp(1.0, 1.07, tl / 3.8), px=lerp(-0.4, 0.3, tl / 3.8))
    photo_reveal(cv, a, 60, 334, eo5(prog(tl, 0.05, 0.7)), "left")
    b = photo_box("p03", 880, 495, z=lerp(1.07, 1.0, tl / 3.8), px=lerp(0.3, -0.3, tl / 3.8))
    photo_reveal(cv, b, 140, 852, eo5(prog(tl, 0.3, 0.7)), "right")
    hline(cv, 720, 1364, 300, 3, GOLD, eo3(prog(tl, 0.6, 0.8)), anchor="right")
    return cv


def sc_G(t):
    return video_bg(CLIPS["G"], t - HS["G"], hdur("G"), 1.0, 1.06, 0.45, 0.5)


def sc_grid(t):
    tl = t - HS["grid"]
    cv = solid(NAVY_D)
    big = photo_box("p09", 960, 690, z=lerp(1.0, 1.06, tl / 3.8), py=-0.1)
    photo_reveal(cv, big, 60, 300, eo5(prog(tl, 0.10, 0.7)), "top")
    s1 = photo_box("p08", 470, 330, z=lerp(1.06, 1.0, tl / 3.8), px=lerp(0.2, -0.2, tl / 3.8))
    photo_reveal(cv, s1, 60, 1010, eo5(prog(tl, 0.32, 0.7)), "left")
    s2 = photo_box("p10", 470, 330, z=lerp(1.0, 1.06, tl / 3.8), px=lerp(-0.2, 0.2, tl / 3.8))
    photo_reveal(cv, s2, 550, 1010, eo5(prog(tl, 0.48, 0.7)), "right")
    return cv


def sc_square(t):
    tl = t - HS["square"]
    cv = solid(NAVY_D)
    im = photo_box("p07", 1080, 1010, z=1.04, px=lerp(-0.85, 0.85, eio3(tl / 3.4) * 0.5 + clamp(tl / 3.4) * 0.5))
    comp_px(cv, im, 0, si(310))
    grad(cv, 0, 1150, 1080, 170, NAVY_D, 0.0, 0.85, 1.4)
    return cv


def sc_I(t):
    return video_bg(CLIPS["I"], t - HS["I"], hdur("I"), 1.05, 1.0, 0.5, 0.55)


def sc_J(t):
    return video_bg(CLIPS["J"], t - HS["J"], hdur("J"), 1.0, 1.04, 0.5, 0.5)


# ---- statistics -------------------------------------------------------------
STAT_GROUPS = [
    (43.0, "p05", [("card", 26, "Gantian Biasa\nKad Pengenalan\n(Rosak/Tukar Alamat)"),
                   ("card_hilang", 2, "Gantian Hilang\nKali Pertama")]),
    (51.3, "p04", [("card_12", 18, "Kad Pengenalan\n12 Tahun"),
                   ("doc", 2, "Cabutan Sijil\nKelahiran")]),
    (59.6, "p06", [("doc_plus", 2, "Daftar Lahir"),
                   ("mykid", 1, "Gantian MyKid")]),
]
STATS_END = 68.0
ROW_Y0, ROW_H = 1100, 214


def stat_row_times(gi, ri):
    g0 = STAT_GROUPS[gi][0]
    tin = g0 + (1.05 if gi == 0 else 0.55) + ri * 0.7
    nxt = STAT_GROUPS[gi + 1][0] if gi + 1 < len(STAT_GROUPS) else STATS_END
    tout = nxt - 0.55 + ri * 0.08
    return tin, tout


def sc_stats(t):
    cv = solid(NAVY)
    band_h = 870
    # photo band with directional slide between groups
    gi = max(i for i, g in enumerate(STAT_GROUPS) if t >= g[0] - 0.0001) if t >= STAT_GROUPS[0][0] else 0
    g0, pname, rows = STAT_GROUPS[gi]
    nxt = STAT_GROUPS[gi + 1][0] if gi + 1 < len(STAT_GROUPS) else STATS_END + 1
    span = nxt - g0 + 0.7
    cur = photo_box(pname, 1080, band_h, z=lerp(1.0, 1.06, (t - g0) / span), px=0.0)
    if gi > 0 and t < g0 + 0.7:
        p = eio3(prog(t, g0, 0.7))
        pg0, ppname, _ = STAT_GROUPS[gi - 1]
        prev = photo_box(ppname, 1080, band_h, z=lerp(1.0, 1.06, (t - pg0) / (g0 - pg0 + 0.7)))
        comp_px(cv, prev, -int(p * W * 0.35), 0)
        comp_px(cv, Image.new("RGBA", prev.size, (0, 0, 0, int(110 * p))), -int(p * W * 0.35), 0)
        comp_px(cv, cur, int((1 - p) * W), 0)
    else:
        comp_px(cv, cur, 0, 0)
    grad(cv, 0, 560, 1080, 312, NAVY, 0.0, 1.0, 1.6)
    rect(cv, 0, 871, 1080, 1050, NAVY)

    # heading
    kicker(cv, "PROGRAM MEKAR KOMUNITI", 90, 912, t, 43.45, STATS_END - 0.5)
    title = T("STATISTIK PERMOHONAN", "xb", fit("STATISTIK PERMOHONAN", "xb", 64, 820), WHITE)
    text_anim(cv, title, 90, 954, t, 43.6, STATS_END - 0.45)
    # group index 01/03
    gtxt = T(f"0{gi + 1} / 03", "is", 24, WHITE, tracking=3)
    tin_g = g0 + (0.9 if gi == 0 else 0.4)
    tout_g = nxt - 0.6 if gi + 1 < len(STAT_GROUPS) else STATS_END - 0.5
    text_anim(cv, gtxt, 930 - gtxt.info["w"], 922, t, tin_g, tout_g, din=0.5)

    for ri, (ic, val, label) in enumerate(rows):
        tin, tout = stat_row_times(gi, ri)
        y = ROW_Y0 + ri * ROW_H
        lp = eo3(prog(t, tin - 0.2, 0.7)) * (1 - eo3(prog(t, tout, 0.4)))
        hline(cv, 90, y, 840, 1.5, WHITE, lp, alpha=0.16)
        if ri == len(rows) - 1:
            hline(cv, 90, y + ROW_H, 840, 1.5, WHITE, lp, alpha=0.16)
        icon_badge(cv, ic, 90, y + 55, t, tin, 104, tout)
        n = count(t, tin + 0.15, 0.6 + 0.03 * val ** 0.5 * 3, val)
        text_anim(cv, bignum(n, 128), 226, y + 22, t, tin + 0.05, tout, din=0.6)
        lines = label.split("\n")
        lh = 52
        ly = y + ROW_H / 2 - len(lines) * lh / 2 - 4
        for k, ln in enumerate(lines):
            text_anim(cv, T(ln, "im", 40, (226, 232, 243)), 450, ly + k * lh, t,
                      tin + 0.18 + k * 0.08, tout, din=0.6)
    return cv


# ---- impact -----------------------------------------------------------------
def sc_impact(t):
    tl = t
    cv = solid(NAVY)
    ph = photo_box("p02", 1080, 760, z=lerp(1.0, 1.05, (t - 68) / 14))
    comp_px(cv, with_alpha(ph, 0.16), 0, 0)
    grad(cv, 0, 300, 1080, 462, NAVY, 0.0, 1.0, 1.3)
    rect(cv, 0, 760, 1080, 1160, NAVY)
    for gx in (90, 540, 990):
        hline(cv, gx, 0, 1, 1920, WHITE, 1, alpha=0.05 * eo3(prog(tl, 68.1, 1.0)))

    kicker(cv, "IMPAK PROGRAM", 90, 430, t, 68.45, 73.5)

    # phase 1: 51 and 70
    merge = eio3(prog(t, 73.7, 0.75))
    for k, (val, label, x0, tin) in enumerate([(51, "Jumlah Permohonan", 90, 68.9),
                                               (70, "Khidmat Nasihat", 590, 69.55)]):
        if t < tin or merge >= 1:
            continue
        n = count(t, tin + 0.1, 1.15, val)
        num = bignum(n, 200)
        nw = bignum(val, 200).info["w"]
        # converge toward the centre while fading
        cx_target = 540 - nw / 2
        x = lerp(x0, cx_target, merge)
        y = lerp(560, 690, merge)
        a = 1 - clamp((merge - 0.35) / 0.65)
        p = eo5(prog(t, tin, 0.7))
        comp(cv, reveal(num, p, "up"), x, y, a * clamp(p * 1.6))
        lab = T(label, "im", 38, (226, 232, 243))
        text_anim(cv, lab, x0 + 6, 820, t, tin + 0.25, 73.55, din=0.6)
    vlp = eo3(prog(t, 69.3, 0.6)) * (1 - eo3(prog(t, 73.5, 0.3)))
    if vlp > 0:
        rect(cv, 539, 590, 1.5, 300 * vlp, WHITE, 0.22)

    # phase 2: 121
    t121 = 74.25
    if t >= t121:
        n = count(t, t121, 1.6, 121)
        sz = 330
        num = bignum(n, sz)
        full_w = bignum(121, sz).info["w"]
        land = t121 + 1.6
        s_in = lerp(0.9, 1.0, eo3(prog(t, t121, 1.6)))
        pulse = 1 + 0.03 * math.sin(math.pi * prog(t, land, 0.35)) if t >= land else 1.0
        sc_ = s_in * pulse
        img = num
        if abs(sc_ - 1) > 1e-3:
            img = num.resize((max(1, int(num.width * sc_)), max(1, int(num.height * sc_))), Image.BICUBIC)
            img.info["pad"] = int(num.info["pad"] * sc_)
        x = 540 - full_w * sc_ / 2 + (full_w - num.info["w"]) * sc_ / 2
        y = 700 + (1 - sc_) * sz * 0.6
        comp(cv, img, x, y, clamp(prog(t, t121, 0.35)))
        hline(cv, 120, 1118, 840, 5, GOLD, eo5(prog(t, land - 0.05, 0.7)), anchor="center")
        lab = T("JUMLAH KESELURUHAN", "b", fit("JUMLAH KESELURUHAN", "b", 50, 860, 8), GOLD, tracking=8)
        text_anim(cv, lab, 540 - lab.info["w"] / 2, 1150, t, land + 0.15, din=0.7)
        eq = T("51 Permohonan  +  70 Khidmat Nasihat", "im", 32, (200, 210, 228))
        text_anim(cv, eq, 540 - eq.info["w"] / 2, 1240, t, land + 0.6, din=0.7)
    return cv


# ---- team -------------------------------------------------------------------
TEAM = [("Petugas UMK (termasuk MySTEP)", "4"), ("Petugas IT", "1"), ("Pemandu", "1")]
TAG_T = 87.75


def sc_team(t):
    cv = solid(NAVY)
    fade = 1 - eo3(prog(t, TAG_T - 0.45, 0.6))
    if fade > 0:
        ph = photo_box("p03", 1080, 780, z=lerp(1.02, 1.09, (t - 82) / 6.0), px=-0.1)
        comp_px(cv, with_alpha(ph, fade), 0, 0)
        grad(cv, 0, 500, 1080, 282, NAVY, 0.0, 1.0, 1.5)
    tout = TAG_T - 0.5
    kicker(cv, "PROGRAM MEKAR KOMUNITI", 90, 800, t, 82.45, tout)
    title = T("PASUKAN PELAKSANA", "xb", fit("PASUKAN PELAKSANA", "xb", 66, 840), WHITE)
    text_anim(cv, title, 90, 842, t, 82.6, tout)
    for i, (lab, n) in enumerate(TEAM):
        y = 972 + i * 92
        tin = 83.1 + i * 0.3
        lp = eo3(prog(t, tin - 0.1, 0.6)) * (1 - eo3(prog(t, tout, 0.35)))
        hline(cv, 90, y - 16, 830, 1.5, WHITE, lp, alpha=0.14)
        text_anim(cv, T(lab, "im", 38, (226, 232, 243)), 90, y, t, tin, tout)
        num = T(n, "b", 50, WHITE, tnum=True)
        text_anim(cv, num, 920 - num.info["w"], y - 6, t, tin + 0.1, tout)
    hline(cv, 90, 1252, 830, 4, GOLD, eo5(prog(t, 84.2, 0.7)) * (1 - eo3(prog(t, tout, 0.35))))
    six = T("6", "xb", 128, GOLD, tnum=True)
    text_anim(cv, six, 90, 1270, t, 84.45, tout)
    pet = T("Petugas", "b", 56, WHITE)
    text_anim(cv, pet, 90 + six.info["w"] + 22, 1328, t, 84.6, tout)

    # tagline
    if t >= TAG_T:
        l1 = T("RAKYAT DI HATI", "xb", 86, WHITE)
        l2 = T("JPN", "xb", 150, GOLD)
        hline(cv, 540 - 30, 800, 60, 5, GOLD, eo5(prog(t, TAG_T, 0.6)), anchor="center")
        text_anim(cv, l1, 540 - l1.info["w"] / 2, 840, t, TAG_T + 0.1, din=0.75)
        text_anim(cv, l2, 540 - l2.info["w"] / 2, 950, t, TAG_T + 0.35, din=0.8)
    return cv


# ---- outro: identity + contact -------------------------------------------------
ID_OUT = 96.55
NAVY_IN = 96.8
CY = 110  # vertical offset of the contact card


def sc_outro(t):
    cv = solid(WHITE)
    # identity block (white)
    if t < NAVY_IN + 0.8:
        ji = eo3(prog(t, 90.5, 0.9))
        jw = 400
        tid = ID_OUT
        kd = T("KEMENTERIAN DALAM NEGERI", "is", 30, NAVY, tracking=6)
        text_anim(cv, kd, 540 - kd.info["w"] / 2, 846, t, 91.3, tid + 0.15, din=0.7)
        jpn = T("JABATAN PENDAFTARAN NEGARA", "xb", fit("JABATAN PENDAFTARAN NEGARA", "xb", 56, 900), NAVY)
        text_anim(cv, jpn, 540 - jpn.info["w"] / 2, 896, t, 91.75, tid + 0.1, din=0.75)
        nj = T("NEGERI JOHOR", "b", 44, GOLD, tracking=10)
        text_anim(cv, nj, 540 - nj.info["w"] / 2, 980, t, 92.2, tid + 0.05, din=0.7)
        lp = eo5(prog(t, 92.7, 0.7)) * (1 - eo3(prog(t, tid, 0.3)))
        hline(cv, 480, 1080, 120, 4, GOLD, lp, anchor="center")
        if lp > 0.5:
            rect(cv, 536, 1078, 8, 8, RED, clamp((lp - 0.5) * 2))
        um = T("UNIT MEKAR DAN KORPORAT", "is", 28, NAVY, tracking=6)
        text_anim(cv, um, 540 - um.info["w"] / 2, 1112, t, 93.0, tid, din=0.7)

    # navy panel rises for the contact card
    if t >= NAVY_IN:
        e = eio3(prog(t, NAVY_IN, 0.75))
        top = (1 - e) * 1920
        rect(cv, 0, top, 1080, 1920 - top + 2, NAVY)

    # Jata Negara: centre (identity) -> small lock-up (contact)
    m = eio3(prog(t, NAVY_IN + 0.05, 0.8))
    jw = lerp(400, 150, m)
    jx = lerp(540 - 200, 90, m)
    jy = lerp(470, 300 + CY, m)
    a = eo3(prog(t, 90.5, 0.9))
    comp(cv, jata_img(round(jw, 1)), jx, jy + (1 - eo3(prog(t, 90.5, 0.9))) * 30, a)

    # contact card
    c0 = NAVY_IN + 0.75
    if t >= c0 - 0.1:
        l1 = T("JABATAN PENDAFTARAN NEGARA", "b", 30, WHITE)
        text_anim(cv, l1, 268, 318 + CY, t, c0, din=0.6)
        l2 = T("NEGERI JOHOR", "is", 24, GOLD, tracking=5)
        text_anim(cv, l2, 268, 362 + CY, t, c0 + 0.12, din=0.6)
        hline(cv, 90, 472 + CY, 840, 1.5, WHITE, eo3(prog(t, c0 + 0.2, 0.7)), alpha=0.16)
        hline(cv, 90, 530 + CY, 56, 5, GOLD, eo5(prog(t, c0 + 0.3, 0.5)))
        hk = T("HUBUNGI KAMI", "xb", 76, WHITE)
        text_anim(cv, hk, 90, 556 + CY, t, c0 + 0.4, din=0.7)

        rows = [
            ("phone", "Telefon", "07 234 1690 / 07 234 1691", None),
            ("at", "Facebook  |  Instagram  |  TikTok", "@jpnjohor.official", ["fb", "ig", "tt"]),
            ("mail", "Emel", "pppjb@jpn.gov.my", None),
        ]
        for i, (ic, lab, val, brands) in enumerate(rows):
            y = 712 + CY + i * 178
            tin = c0 + 0.75 + i * 0.32
            icon_badge(cv, ic, 90, y, t, tin, 92)
            lx = 214
            if brands:
                for k, b in enumerate(brands):
                    bp = eo3(prog(t, tin + 0.08 + k * 0.06, 0.5))
                    comp(cv, icon(b, 34, WHITE, 6.0), lx + k * 48, y + 6 + (1 - bp) * 8, bp)
                lx2 = lx + 3 * 48 + 8
            else:
                lx2 = lx
            text_anim(cv, T(lab, "is", 27, GOLD, tracking=1), lx2, y + 6, t, tin + 0.05, din=0.6)
            text_anim(cv, T(val, "is", 42, WHITE), lx, y + 44, t, tin + 0.15, din=0.65)
        hline(cv, 90, 1268 + CY, 840, 1.5, WHITE, eo3(prog(t, c0 + 1.8, 0.7)), alpha=0.16)
        ft = T("UNIT MEKAR DAN KORPORAT", "is", 25, (214, 222, 236), tracking=5)
        text_anim(cv, ft, 90, 1300 + CY, t, c0 + 1.95, din=0.6)
        rect(cv, 90 + ft.info["w"] + 22, 1310 + CY, 8, 8, RED, eo3(prog(t, c0 + 2.2, 0.4)))
    return cv


# ---------------------------------------------------------------- timeline
# (start, end, renderer, entrance transition, entrance duration)
SCENES = [
    (0.0, 7.0, sc_A, None, 0),
    (7.0, 11.6, sc_C, "wipe_l", 0.6),
    (11.6, 17.0, sc_D, "wipe_l", 0.55),
    (HS["E"], HS["F"], sc_E, "push_up", 0.6),
    (HS["F"], HS["split"], sc_F, None, 0),
    (HS["split"], HS["G"], sc_split, "push_l", 0.6),
    (HS["G"], HS["grid"], sc_G, "wipe_l", 0.55),
    (HS["grid"], HS["square"], sc_grid, "push_up", 0.6),
    (HS["square"], HS["I"], sc_square, "push_l", 0.6),
    (HS["I"], HS["J"], sc_I, "wipe_l", 0.55),
    (HS["J"], HS["end"], sc_J, None, 0),
    (43.0, 68.0, sc_stats, "push_up", 0.7),
    (68.0, 82.0, sc_impact, "mask_up", 0.7),
    (82.0, 90.0, sc_team, "push_up", 0.7),
    (90.0, 106.0, sc_outro, "mask_up", 0.7),
]

CAPTIONS = [
    (HS["E"] + 0.45, HS["F"] - 0.25, "Perkhidmatan kepada masyarakat"),
    (HS["F"] + 0.3, HS["split"] - 0.25, "Suasana pelaksanaan program"),
    (HS["split"] + 0.6, HS["G"] - 0.35, "Interaksi petugas bersama pelanggan"),
    (HS["G"] + 0.45, HS["square"] - 0.4, "Urusan permohonan kad pengenalan"),
    (HS["square"] + 0.55, HS["I"] - 0.35, "Khidmat nasihat"),
]


def overlays(cv, t):
    # 00:00-00:07 opening title
    if t < 7.0:
        grad(cv, 0, 560, 1080, 1360, NAVY_D, 0.0, 0.9, 0.85, alpha=eo3(prog(t, 0.2, 1.0)) * (1 - eo3(prog(t, 6.5, 0.5))))
        size = fit("PERKHIDMATAN", "xb", 100, 860)
        hline(cv, 90, 1032, 64, 5, GOLD, eo5(prog(t, 0.85, 0.6)) * (1 - eo3(prog(t, 6.3, 0.35))))
        for k, (txt, col) in enumerate([("PERKHIDMATAN", WHITE), ("LEBIH DEKAT", WHITE), ("DENGAN RAKYAT", GOLD)]):
            text_anim(cv, T(txt, "xb", size, col), 90, 1062 + k * 112, t, 1.0 + k * 0.16, 6.15 + k * 0.08, din=0.8,
                      shadow=True)
    # 00:07-00:17 programme introduction
    if 7.0 <= t < 17.6:
        grad(cv, 0, 520, 1080, 1400, NAVY_D, 0.0, 0.93, 0.8, alpha=eo3(prog(t, 7.1, 0.8)) * (1 - eo3(prog(t, 16.8, 0.5))))
        tout = 16.3
        hline(cv, 90, 978, 64, 5, GOLD, eo5(prog(t, 7.5, 0.6)) * (1 - eo3(prog(t, tout, 0.35))))
        rect(cv, 162, 976, 9, 9, RED, eo3(prog(t, 7.8, 0.4)) * (1 - eo3(prog(t, tout, 0.35))))
        sz = fit("PROGRAM MEKAR", "xb", 96, 860)
        text_anim(cv, T("PROGRAM MEKAR", "xb", sz, WHITE), 90, 1004, t, 7.6, tout, din=0.8, shadow=True)
        text_anim(cv, T("KOMUNITI", "xb", sz, WHITE), 90, 1106, t, 7.76, tout + 0.06, din=0.8, shadow=True)
        m1 = T("SKS CITY MALL BANDAR PENAWAR", "sb", fit("SKS CITY MALL BANDAR PENAWAR", "sb", 42, 860, 2), GOLD,
               tracking=2)
        text_anim(cv, m1, 90, 1218, t, 8.1, tout + 0.12, din=0.75, shadow=True)
        hline(cv, 90, 1296, 840, 2, WHITE, eo5(prog(t, 8.45, 0.9)) * (1 - eo3(prog(t, tout + 0.1, 0.4))), alpha=0.45)
        for k, (ic, txt) in enumerate([("cal", "7 Disember 2026  |  Isnin")]):
            y = 1330 + k * 66
            tin = 11.85 + k * 0.22
            if t >= tin:
                p = eo3(prog(t, tin, 0.5)) * (1 - eo3(prog(t, tout + 0.15, 0.35)))
                comp(cv, icon(ic, 40, GOLD, 6.5), 90, y + 4 + (1 - p) * 10, p)
            text_anim(cv, T(txt, "im", 36, WHITE), 148, y, t, tin + 0.05, tout + 0.18, din=0.65, shadow=True)
    # 00:17-00:43 highlights: section chip + captions
    if 17.0 <= t < 43.2:
        chip(cv, "SOROTAN PROGRAM", 90, 252, t, 17.35, 42.6)
        for tin, tout, txt in CAPTIONS:
            caption(cv, txt, t, tin, tout)
    # opening fade from black / closing fade to black
    if t < 0.35:
        rect(cv, 0, 0, 1080, 1920, (0, 0, 0), 1 - eo3(t / 0.35))
    if t > DUR - 0.8:
        rect(cv, 0, 0, 1080, 1920, (0, 0, 0), eio3(prog(t, DUR - 0.8, 0.8)))


def render(t):
    idx = max(i for i, s in enumerate(SCENES) if t >= s[0] - 1e-9)
    st, en, fn, kind, d = SCENES[idx]
    cur = fn(t)
    if kind and idx > 0 and t < st + d:
        prev = SCENES[idx - 1][2](t)
        cur = transition(kind, prev, cur, (t - st) / d)
    cv = cur if cur.mode == "RGBA" else cur.convert("RGBA")
    overlays(cv, t)
    return cv.convert("RGB")


# ---------------------------------------------------------------- sound design
def sound_events():
    ev = []

    def add(t, kind, db=0.0, **kw):
        ev.append(dict(t=t, kind=kind, db=db, **kw))

    # transitions
    for st, en, fn, kind, d in SCENES:
        if kind in ("wipe_l", "push_l", "push_up"):
            add(st - 0.22, "whoosh", -3.0, dur=0.75, pan=(-0.4, 0.4) if kind != "push_up" else (0, 0))
        elif kind == "mask_up":
            add(st - 0.2, "whoosh", -5.0, dur=0.85, pan=(0, 0), low=True)
    # opening + intro typography
    add(0.95, "reveal", -6)
    add(6.1, "swish", -12)
    add(7.55, "reveal", -6)
    add(8.45, "click", -10)
    add(11.82, "click", -8)
    add(16.25, "swish", -12)
    # highlights
    add(17.32, "click", -9)
    for tin, tout, _ in CAPTIONS:
        add(tin, "click", -9)
    add(HS["split"] + 0.05, "swish", -11)
    add(HS["split"] + 0.3, "swish", -12)
    add(HS["grid"] + 0.1, "swish", -11)
    add(HS["grid"] + 0.32, "swish", -12)
    add(HS["grid"] + 0.48, "swish", -13)
    # statistics
    add(43.45, "reveal", -6)
    for gi, (g0, _, rows) in enumerate(STAT_GROUPS):
        if gi > 0:
            add(g0 - 0.15, "whoosh", -9, dur=0.6, pan=(0.5, -0.5))
        for ri, (_, val, _) in enumerate(rows):
            tin, _ = stat_row_times(gi, ri)
            add(tin, "click", -8)
            d = 0.6 + 0.03 * val ** 0.5 * 3
            for k in range(1, val + 1):
                # tick at the moment the counter reaches k (inverse of ease-out cubic)
                tk = tin + 0.15 + d * (1 - (1 - k / val) ** (1 / 3)) if k < val else tin + 0.15 + d
                add(tk, "tick", -15 if k < val else -10)
    add(67.5, "swish", -12)
    # impact
    add(68.45, "reveal", -6)
    for tin, val in ((68.9, 51), (69.55, 70)):
        add(tin, "click", -8)
        d = 1.15
        last = -1
        for k in range(1, val + 1):
            tk = tin + 0.1 + d * (1 - (1 - k / val) ** (1 / 3))
            if tk - last > 0.045:
                add(tk, "tick", -16)
                last = tk
    add(73.65, "swish", -9, dur=0.7)
    last = -1
    for k in range(1, 122):
        tk = 74.25 + 1.6 * (1 - (1 - k / 121) ** (1 / 3))
        if tk - last > 0.05 and k < 121:
            add(tk, "tick", -15)
            last = tk
    add(74.25 + 1.6, "impact", -2)
    add(74.25 + 1.75, "reveal", -9)
    # team
    add(82.6, "reveal", -7)
    for i in range(3):
        add(83.1 + i * 0.3, "click", -10)
    add(84.2, "swish", -13)
    add(84.45, "click", -7)
    add(TAG_T - 0.5, "swish", -12)
    add(TAG_T + 0.1, "reveal", -5)
    # outro
    add(90.45, "chime", -6)
    for tt in (91.3, 91.75, 92.2, 93.0):
        add(tt, "click", -14)
    add(NAVY_IN - 0.15, "whoosh", -6, dur=0.9, pan=(0, 0), low=True)
    c0 = NAVY_IN + 0.75
    add(c0 + 0.4, "reveal", -8)
    for i in range(3):
        add(c0 + 0.75 + i * 0.32, "click", -9)
    add(c0 + 1.95, "click", -12)
    return ev


# ---------------------------------------------------------------- thumbnail
def make_thumbnail(path):
    """Reels/TikTok cover, 1080x1920. Key content kept inside the centre
    4:5 area (y 285-1635) so the profile-grid crop shows it all."""
    # 01:03.6 - long queue, MEKAR bunting at right, everyone at rest
    bg = Clip(63.6, 0.2).frame(0)
    cv = zoomed(bg, 1.05, 0.56, 0.5).convert("RGBA")
    grad(cv, 0, 0, 1080, 1000, NAVY_D, 0.94, 0.0, 0.9)
    grad(cv, 0, 1220, 1080, 700, NAVY_D, 0.0, 0.95, 0.5)
    big = 10_000  # all animations fully revealed

    # identity lock-up
    comp(cv, jata_img(124), 90, 300)
    comp(cv, T("JABATAN PENDAFTARAN NEGARA", "b", 30, WHITE), 238, 318)
    comp(cv, T("NEGERI JOHOR", "is", 24, GOLD, tracking=5), 238, 360)

    # title
    hline(cv, 90, 478, 64, 6, GOLD, 1)
    rect(cv, 164, 476, 10, 10, RED)
    sz = fit("PROGRAM MEKAR", "xb", 118, 900)
    for k, txt in enumerate(["PROGRAM MEKAR", "KOMUNITI"]):
        im = T(txt, "xb", sz, WHITE)
        comp(cv, soft_shadow(im, 0.55), 90, 506 + k * 122 + 4)
        comp(cv, im, 90, 506 + k * 122)
    loc = T("SKS CITY MALL BANDAR PENAWAR", "sb", fit("SKS CITY MALL BANDAR PENAWAR", "sb", 40, 840, 2), GOLD, tracking=2)
    rect(cv, 90, 760, loc.info["w"] + 64, 150, NAVY, 0.9)
    rect(cv, 90, 760, 6, 150, GOLD)
    comp(cv, loc, 122, 782)
    comp(cv, icon("cal", 34, GOLD, 6.5), 122, 846)
    comp(cv, T("7 Disember 2026  |  Isnin", "im", 34, WHITE), 172, 840)

    # headline figure
    hline(cv, 90, 1368, 900, 2, WHITE, 1, alpha=0.25)
    n = T("121", "xb", 170, WHITE, tnum=True)
    comp(cv, n, 84, 1384)
    x2 = 90 + n.info["w"] + 34
    comp(cv, T("JUMLAH", "b", 40, GOLD, tracking=6), x2, 1424)
    comp(cv, T("KESELURUHAN", "b", 40, GOLD, tracking=6), x2, 1474)
    comp(cv, T("51 Permohonan  +  70 Khidmat Nasihat", "im", 29, (214, 222, 236)), x2, 1536)
    hline(cv, 90, 1606, 900, 2, WHITE, 1, alpha=0.25)
    comp(cv, T("RAKYAT DI HATI JPN", "is", 24, WHITE, tracking=6), 90, 1640)
    del big
    out = cv.convert("RGB")
    out.save(path)
    out.save(os.path.splitext(path)[0] + ".jpg", quality=95)
    out.crop((0, si(285), W, si(1635))).save(os.path.splitext(path)[0] + "_4x5.jpg", quality=95)
    return path


# ---------------------------------------------------------------- main
def main():
    if ARGS.thumbnail:
        print("thumbnail:", make_thumbnail(ARGS.thumbnail))
        return
    if ARGS.stills:
        os.makedirs(os.path.join(ARGS.work, "stills"), exist_ok=True)
        times = [float(x) for x in ARGS.stills.split(",")]
        # stills are rendered in order so the sequential clip readers work
        for t in sorted(times):
            render(t).save(os.path.join(ARGS.work, "stills", f"s_{t:07.2f}.png"))
        return

    wav = os.path.join(ARGS.work, "sfx.wav")
    sfx.render(sound_events(), DUR, wav)

    start, end = ARGS.start, ARGS.end or DUR
    nframes = int(round((end - start) * FPS))
    if ARGS.final:
        venc = ["-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high",
                "-level", "4.2", "-maxrate", "20M", "-bufsize", "30M"]
    else:
        venc = ["-c:v", "libx264", "-preset", "medium", "-crf", "22"]
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{start}", "-i", wav,
           *venc, "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-t", f"{end - start}", "-movflags", "+faststart", ARGS.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(nframes):
        t = start + i / FPS
        enc.stdin.write(render(t).tobytes())
        if i % 150 == 0:
            print(f"  frame {i}/{nframes}  t={t:6.2f}s", flush=True)
    enc.stdin.close()
    enc.wait()
    for c in CLIPS.values():
        c.close()
    print("done:", ARGS.out)


if __name__ == "__main__":
    main()
