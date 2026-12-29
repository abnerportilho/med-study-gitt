"""Base visual: paleta, fontes, personagens vetoriais, balões e efeitos de HQ."""
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
FPS = 24

YEL = (233, 185, 52)
RED = (185, 44, 53)
BLU = (36, 94, 141)
BLK = (25, 25, 25)
PAP = (241, 228, 203)
MAG = (193, 54, 128)
WHT = (255, 255, 255)


@lru_cache(None)
def F(size, kind="bang"):
    name = "Bangers-Regular.ttf" if kind == "bang" else "ComicNeue-Bold.ttf"
    return ImageFont.truetype(os.path.join(HERE, name), size)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


def back(x):
    """ease-out com overshoot (pop de HQ)."""
    x = clamp(x)
    c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def mix(c1, c2, x):
    return tuple(int(lerp(a, b, x)) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- texturas
@lru_cache(None)
def halftone(w, h, color, spacing=22, r=6, angle=0):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for j in range(-2, h // spacing + 3):
        for i in range(-2, w // spacing + 3):
            x = i * spacing + (j % 2) * spacing / 2
            y = j * spacing
            d.ellipse((x - r, y - r, x + r, y + r), fill=color + (255,))
    return img


@lru_cache(None)
def halftone_grad(w, h, color, spacing=24, rmax=9, vertical=True, invert=False):
    """retícula com pontos que crescem num gradiente."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for j in range(-1, h // spacing + 2):
        for i in range(-1, w // spacing + 2):
            x = i * spacing + (j % 2) * spacing / 2
            y = j * spacing
            k = (y / h) if vertical else (x / w)
            if invert:
                k = 1 - k
            r = rmax * clamp(k)
            if r > 0.6:
                d.ellipse((x - r, y - r, x + r, y + r), fill=color + (255,))
    return img


@lru_cache(None)
def paper():
    rnd = random.Random(7)
    base = Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).filter(ImageFilter.GaussianBlur(1))
    base = base.point(lambda v: 236 + (v - 128) * 0.12)
    tint = Image.merge("RGB", [base.point(lambda v: min(255, v + 12)), base.point(lambda v: min(255, v + 6)), base])
    d = ImageDraw.Draw(tint)
    for _ in range(260):  # fibras / manchas de impressão
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.randint(1, 3)
        d.ellipse((x, y, x + r, y + r), fill=(215, 205, 190))
    return tint


def finish(img):
    """textura de papel impresso sobre o quadro."""
    return ImageChops.multiply(img.convert("RGB"), paper())


def grad_bg(c1, c2, w=W, h=H):
    img = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(img)
    for y in range(0, h, 4):
        d.rectangle((0, y, w, y + 4), fill=mix(c1, c2, y / h))
    return img


def rays_bg(c1, c2, cx, cy, n=18, rot=0, w=W, h=H):
    img = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(img)
    R = 3000
    for i in range(n):
        a0 = rot + i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2)
    return img


def overlay_ht(img, color, alpha=90, spacing=22, r=6, box=None, grad=False, invert=False):
    box = box or (0, 0, img.width, img.height)
    w, h = box[2] - box[0], box[3] - box[1]
    ht = halftone_grad(w, h, color, spacing, r, True, invert) if grad else halftone(w, h, color, spacing, r)
    if alpha < 255:
        a = ht.getchannel("A").point(lambda v: v * alpha // 255)
        ht = ht.copy()
        ht.putalpha(a)
    img.paste(ht, box[:2], ht)


def frame_border(img, wd=14):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, img.width - 1, img.height - 1), outline=BLK, width=wd)


def speed_lines(img, cx, cy, n=60, color=BLK, seed=1, inner=420):
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(n):
        a = rnd.random() * 2 * math.pi
        r0 = inner + rnd.random() * 200
        w = rnd.randint(3, 10)
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + 2200 * math.cos(a), cy + 2200 * math.sin(a)), fill=color, width=w)


# ---------------------------------------------------------------- texto
def wrap(text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if font.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_c(d, xy, s, font, fill=BLK, stroke=0, sfill=BLK, spacing=6):
    """texto centralizado (multilinha)."""
    lines = s.split("\n")
    lh = font.size + spacing
    y = xy[1] - lh * len(lines) / 2
    for ln in lines:
        wl = font.getlength(ln)
        d.text((xy[0] - wl / 2, y), ln, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill)
        y += lh


@lru_cache(512)
def balloon_tile(text, style, maxw, fsize, tail):
    """gera o balão como imagem RGBA; tail = (dx,dy) relativo ao centro."""
    font = F(fsize, "comic")
    lines = wrap(text, font, maxw)
    lh = int(fsize * 1.18)
    tw = max(font.getlength(l) for l in lines)
    th = lh * len(lines)
    padx, pady = 46, 34
    bw, bh = int(tw + padx * 2), int(th + pady * 2)
    if style == "caption":
        padx, pady = 30, 22
        bw, bh = int(tw + padx * 2), int(th + pady * 2)
    tx, ty = tail
    m = 30
    left = min(0, tx + bw // 2) - m
    top = min(0, ty + bh // 2) - m
    right = max(bw, tx + bw // 2) + m
    bottom = max(bh, ty + bh // 2) + m
    TW, TH = int(right - left), int(bottom - top)
    img = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox, oy = -left, -top
    box = (ox, oy, ox + bw, oy + bh)
    cx, cy = ox + bw / 2, oy + bh / 2
    fill = WHT
    if style == "caption":
        fill = YEL
        d.rectangle((box[0] + 8, box[1] + 8, box[2] + 8, box[3] + 8), fill=BLK)
        d.rectangle(box, fill=fill, outline=BLK, width=6)
    elif style == "phone":
        # balão eletrônico serrilhado
        pts = []
        n = 28
        for i in range(n):
            a = i * 2 * math.pi / n
            rr = 1.0 if i % 2 == 0 else 0.92
            pts.append((cx + (bw / 2 * 1.22) * rr * math.cos(a), cy + (bh / 2 * 1.3) * rr * math.sin(a)))
        if tail != (0, 0):
            d.line([(cx, cy), (cx + tx * 0.4 + 30, cy + ty * 0.4), (cx + tx * 0.7 - 30, cy + ty * 0.7), (cx + tx, cy + ty)], fill=BLK, width=16)
            d.line([(cx, cy), (cx + tx * 0.4 + 30, cy + ty * 0.4), (cx + tx * 0.7 - 30, cy + ty * 0.7), (cx + tx, cy + ty)], fill=(200, 235, 255), width=7)
        d.polygon(pts, fill=(200, 235, 255), outline=BLK, width=6)
    elif style == "shout":
        pts = []
        n = 22
        rnd = random.Random(len(text))
        for i in range(n):
            a = i * 2 * math.pi / n
            rr = 1.08 if i % 2 == 0 else 0.86 + rnd.random() * 0.05
            pts.append((cx + (bw / 2 + 30) * rr * math.cos(a), cy + (bh / 2 + 30) * rr * math.sin(a)))
        if tail != (0, 0):
            _tail(d, cx, cy, tx, ty, bw, WHT)
        d.polygon(pts, fill=WHT, outline=BLK, width=7)
    else:
        if tail != (0, 0):
            _tail(d, cx, cy, tx, ty, bw, WHT)
        d.rounded_rectangle(box, radius=min(bh // 2, 70), fill=WHT, outline=BLK, width=6)
        if tail != (0, 0):  # apaga a linha onde o rabo encontra o balão
            _tail(d, cx, cy, tx * 0.999, ty * 0.999, bw, WHT, inner=True)
    y = cy - th / 2 + 2
    for l in lines:
        wl = font.getlength(l)
        d.text((cx - wl / 2, y), l, font=font, fill=BLK)
        y += lh
    return img, (ox + bw / 2, oy + bh / 2)


def _tail(d, cx, cy, tx, ty, bw, fill, inner=False):
    ang = math.atan2(ty, tx)
    px, py = -math.sin(ang), math.cos(ang)
    wb = 34
    base1 = (cx + px * wb, cy + py * wb)
    base2 = (cx - px * wb, cy - py * wb)
    tip = (cx + tx, cy + ty)
    if inner:
        s = 0.92
        tip2 = (cx + tx * s, cy + ty * s)
        d.polygon([(cx + px * (wb - 7), cy + py * (wb - 7)), (cx - px * (wb - 7), cy - py * (wb - 7)), tip2], fill=fill)
    else:
        d.polygon([base1, base2, tip], fill=fill, outline=BLK, width=6)


def balloon(img, t, b):
    """b: dict(t0,t1,text,x,y,tail,style,maxw,fs)"""
    if not (b["t0"] <= t < b["t1"]):
        return
    k = back((t - b["t0"]) / 0.22)
    out = clamp((b["t1"] - t) / 0.12)
    s = max(0.05, min(k, 1.15)) * (0.6 + 0.4 * out)
    tile, (ax, ay) = balloon_tile(b["text"], b.get("style", "speech"), b.get("maxw", 700), b.get("fs", 54), tuple(b.get("tail", (0, 0))))
    if abs(s - 1) > 0.01:
        tile = tile.resize((max(1, int(tile.width * s)), max(1, int(tile.height * s))), Image.BILINEAR)
        ax, ay = ax * s, ay * s
    if out < 1:
        a = tile.getchannel("A").point(lambda v: int(v * out))
        tile = tile.copy()
        tile.putalpha(a)
    img.paste(tile, (int(b["x"] - ax), int(b["y"] - ay)), tile)


def sfx_text(img, text, x, y, size, t, t0, fill=YEL, rot=-8, stroke=10, dur=0.7):
    if not (t0 <= t < t0 + dur):
        return
    k = back((t - t0) / 0.18)
    fade = clamp((t0 + dur - t) / 0.15)
    f = F(int(size * max(0.1, k)))
    tw = int(f.getlength(text)) + 80
    th = int(f.size * 1.4) + 60
    tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.text((40 + 8, 30 + 10), text, font=f, fill=BLK, stroke_width=stroke, stroke_fill=BLK)
    d.text((40, 30), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=BLK)
    tile = tile.rotate(rot, expand=True, resample=Image.BICUBIC)
    if fade < 1:
        tile.putalpha(tile.getchannel("A").point(lambda v: int(v * fade)))
    img.paste(tile, (int(x - tile.width / 2), int(y - tile.height / 2)), tile)


def puf(img, t, t0, x, y, scale=1.0, word="PUF!"):
    """assinatura do teletransporte: explosão azul, fumaça, raios e PUF!"""
    dt = t - t0
    if not (0 <= dt < 0.75):
        return
    d = ImageDraw.Draw(img, "RGBA")
    k = ease(dt / 0.35)
    fade = clamp((0.75 - dt) / 0.35)
    R = (120 + 380 * k) * scale
    # anel de energia
    d.ellipse((x - R, y - R, x + R, y + R), fill=(90, 170, 255, int(170 * fade)), outline=BLK + (int(255 * fade),), width=8)
    r2 = R * 0.62
    d.ellipse((x - r2, y - r2, x + r2, y + r2), fill=(200, 235, 255, int(220 * fade)))
    # raios amarelos desenhados à mão
    rnd = random.Random(int(t0 * 100))
    for i in range(10):
        a = i * 2 * math.pi / 10 + rnd.random() * 0.3
        pts = []
        for j in range(5):
            rr = (0.3 + j * 0.25) * R * 1.2
            off = (rnd.random() - 0.5) * 0.35
            pts.append((x + rr * math.cos(a + off), y + rr * math.sin(a + off)))
        d.line(pts, fill=BLK + (int(255 * fade),), width=int(16 * scale))
        d.line(pts, fill=YEL + (int(255 * fade),), width=int(8 * scale))
    # fumaça
    for i in range(9):
        a = i * 2 * math.pi / 9 + 0.4
        rr = R * (0.7 + 0.25 * k)
        sr = (50 + 40 * k) * scale
        sx, sy = x + rr * math.cos(a), y + rr * math.sin(a)
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(225, 225, 235, int(230 * fade)), outline=BLK + (int(200 * fade),), width=5)
    sfx_text(img, word, x, y - 20 * scale, int(230 * scale), t, t0, dur=0.75)


def fizzle(img, t, t0, x, y):
    """faísca de isqueiro falhando."""
    dt = t - t0
    if not (0 <= dt < 0.45):
        return
    d = ImageDraw.Draw(img)
    rnd = random.Random(int(t0 * 1000))
    for i in range(7):
        a = rnd.random() * 2 * math.pi
        r0, r1 = 10, 40 + rnd.random() * 50
        d.line((x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a)), fill=YEL, width=6)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 250, 200))
    sfx_text(img, "tsc...", x + 120, y - 60, 70, t, t0, fill=WHT, rot=6, stroke=6, dur=0.45)


def place(img, layer, x, y, s=1.0, sx=None, sy=None, anchor="feet", flip=False, alpha=1.0):
    """cola camada de personagem; (x,y) = pés (ou centro)."""
    sx = s if sx is None else sx
    sy = s if sy is None else sy
    if flip:
        layer = ImageOps.mirror(layer)
    nw, nh = max(1, int(layer.width * sx)), max(1, int(layer.height * sy))
    if (nw, nh) != layer.size:
        layer = layer.resize((nw, nh), Image.BILINEAR)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    if anchor == "feet":
        px, py = x - nw / 2, y - nh * 0.98
    else:
        px, py = x - nw / 2, y - nh / 2
    img.paste(layer, (int(px), int(py)), layer)


def camera(img, z=1.0, cx=W / 2, cy=H / 2, shake=0.0, t=0.0, rot=0.0):
    """zoom/pan simples recortando o quadro."""
    if shake:
        cx += math.sin(t * 91) * shake
        cy += math.cos(t * 77) * shake
    if z == 1 and cx == W / 2 and cy == H / 2 and not rot:
        return img
    w, h = W / z, H / z
    x0, y0 = cx - w / 2, cy - h / 2
    out = img.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BILINEAR, fillcolor=BLK)
    if rot:
        out = out.rotate(rot, resample=Image.BILINEAR, fillcolor=BLK)
    return out


# ---------------------------------------------------------------- personagens
SK_ED = (190, 133, 92)
SK_EM = (226, 172, 128)
SK_LI = (150, 98, 66)

STY = {
    "ed": dict(body="m", skin=SK_ED, top=(70, 120, 165), bottom=(50, 92, 135), sleeve="long", hair="messy", hc=BLK,
               cape=True, emblem=True, belly=True, stubble=True, feet="chinelo", feetc=YEL, belt=YEL),
    "ed_suit": dict(body="m", skin=SK_ED, top=(45, 45, 55), bottom=(40, 40, 50), sleeve="long", hair="slick", hc=BLK,
                    cape=False, emblem=False, belly=True, stubble=True, feet="chinelo", feetc=YEL, tie=RED, shades=True),
    "emilia": dict(body="f", skin=SK_EM, top=YEL, bottom=(70, 110, 175), sleeve="short", hair="bob", hc=(110, 66, 38),
                   earrings=True, shorts=True, feet="sandal", feetc=(150, 90, 50), lips=(170, 60, 60)),
    "lilly": dict(body="f", skin=SK_LI, top=(236, 112, 170), bottom=(236, 112, 170), sleeve="none", hair="long", hc=BLK,
                  dress=True, feet="heel", feetc=MAG, lips=MAG, lashes=True, shadow=(140, 60, 160), gold=True, tall=True),
    "atendente": dict(body="f", skin=(205, 150, 110), top=WHT, bottom=(60, 60, 70), sleeve="short", hair="cap", hc=(60, 35, 20),
                      apron=RED, feet="shoe", feetc=BLK, lips=(160, 70, 70)),
    "senhora": dict(body="f", skin=(222, 170, 130), top=(140, 170, 90), bottom=(110, 80, 120), sleeve="short", hair="bun",
                    hc=(200, 200, 205), glasses=True, flowers=True, feet="shoe", feetc=(90, 60, 40), lips=(170, 80, 90)),
    "cliente": dict(body="m", skin=(235, 190, 150), top=(60, 70, 95), bottom=(50, 55, 75), sleeve="long", hair="short",
                    hc=(70, 50, 30), tie=BLU, feet="shoe", feetc=BLK),
}

ARMS = {
    "down": (((180, 545), (182, 675)), ((420, 545), (418, 675))),
    "hips": (((130, 505), (215, 612)), ((470, 505), (385, 612))),
    "up": (((180, 545), (182, 675)), ((480, 300), (450, 140))),
    "up2": (((120, 300), (150, 140)), ((480, 300), (450, 140))),
    "phone": (((180, 545), (182, 675)), ((470, 470), (370, 300))),
    "phonefront": (((180, 545), (182, 675)), ((450, 560), (350, 470))),
    "point": (((130, 505), (215, 612)), ((480, 390), (590, 330))),
    "hold": (((180, 545), (182, 675)), ((470, 520), (520, 430))),
    "give": (((180, 545), (182, 675)), ((470, 470), (590, 470))),
    "shrug": (((120, 430), (95, 330)), ((480, 430), (505, 330))),
    "nails": (((210, 560), (270, 610)), ((390, 560), (330, 610))),
    "cross": (((180, 520), (390, 560)), ((420, 520), (210, 560))),
    "face": (((130, 420), (235, 300)), ((470, 420), (365, 300))),
    "strain": (((120, 420), (205, 270)), ((480, 420), (395, 270))),
}


def limb(d, pts, w, col):
    d.line(pts, fill=BLK, width=w + 12, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - (w + 12) / 2, p[1] - (w + 12) / 2, p[0] + (w + 12) / 2, p[1] + (w + 12) / 2), fill=BLK)
    d.line(pts, fill=col, width=w, joint="curve")
    for p in pts:
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)


def register(cid, spec):
    """registra personagem vindo do roteiro (cores em listas viram tuplas)."""
    st = {}
    for k, v in spec.items():
        st[k] = tuple(v) if isinstance(v, list) else v
    base = dict(body="m", skin=SK_ED, top=BLU, bottom=(60, 60, 70), sleeve="short", hair="short", hc=BLK, feet="shoe", feetc=BLK)
    base.update(st)
    STY[cid] = base


def human(kind, expr="normal", pose="down", talk=False, t=0.0, look=0, sweat=False, tear=0.0):
    st = STY[kind]
    L = Image.new("RGBA", (600, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    male = st["body"] == "m"
    skin = st["skin"]
    oy = 150 if pose == "kneel" else 0
    ow = 7

    # capa (atrás)
    if st.get("cape"):
        wv = math.sin(t * 5.5) * 26
        wv2 = math.sin(t * 5.5 + 1.3) * 18
        CAPE = tuple(st.get("cape_color", RED))
        cape = [(212, 395 + oy), (388, 395 + oy), (478 + wv, 900), (300, 930 + wv2), (122 - wv, 900)]
        d.polygon(cape, fill=CAPE, outline=BLK, width=ow)
        d.line([(260, 420 + oy), (200 - wv * 0.6, 880)], fill=(140, 28, 36), width=8)
        d.line([(340, 420 + oy), (400 + wv * 0.6, 880)], fill=(140, 28, 36), width=8)
        # bainha de cortina (argolas)
        for i in range(5):
            x = 222 + i * 39
            d.ellipse((x - 9, 380 + oy, x + 9, 398 + oy), outline=(190, 190, 190), width=4)
    # cabelo longo atrás
    if st["hair"] == "long":
        d.polygon([(185, 220), (415, 220), (450, 700), (380, 730), (300, 700), (220, 730), (150, 700)], fill=st["hc"], outline=BLK, width=ow)
    if st["hair"] == "bob":
        d.ellipse((168, 115, 432, 395), fill=st["hc"], outline=BLK, width=ow)

    # pernas / pés
    if pose == "kneel":
        d.polygon([(205, 830), (395, 830), (410, 905), (190, 905)], fill=st["bottom"], outline=BLK, width=ow)
        d.rounded_rectangle((180, 900, 420, 960), radius=20, fill=st["bottom"], outline=BLK, width=ow)
        d.ellipse((150, 930, 230, 975), fill=st["feetc"], outline=BLK, width=6)
        d.ellipse((370, 930, 450, 975), fill=st["feetc"], outline=BLK, width=6)
    else:
        if st.get("dress"):
            for x0 in (248, 312):
                d.rectangle((x0, 840, x0 + 40, 945), fill=skin, outline=BLK, width=ow)
        elif st.get("shorts"):
            for x0 in (238, 312):
                d.rectangle((x0, 740, x0 + 50, 945), fill=skin, outline=BLK, width=ow)
        else:
            d.rectangle((222, 680, 292, 945), fill=st["bottom"], outline=BLK, width=ow)
            d.rectangle((308, 680, 378, 945), fill=st["bottom"], outline=BLK, width=ow)
        fc = st["feetc"]
        for cx in (258, 342):
            if st["feet"] in ("chinelo", "sandal"):
                d.ellipse((cx - 52, 935, cx + 52, 975), fill=fc, outline=BLK, width=6)
                d.ellipse((cx - 30, 925, cx + 30, 955), fill=skin, outline=BLK, width=5)
                d.line([(cx - 28, 948), (cx, 930), (cx + 28, 948)], fill=(40, 120, 60) if st["feet"] == "chinelo" else BLK, width=7)
            elif st["feet"] == "heel":
                d.polygon([(cx - 30, 935), (cx + 34, 945), (cx + 30, 972), (cx - 34, 972)], fill=fc, outline=BLK, width=6)
            else:
                d.rounded_rectangle((cx - 48, 935, cx + 48, 975), radius=18, fill=fc, outline=BLK, width=6)

    # tronco
    if male:
        d.polygon([(205, 390 + oy), (395, 390 + oy), (408, 690 + oy), (192, 690 + oy)], fill=st["top"], outline=BLK, width=ow)
        if st.get("belly"):
            d.ellipse((196, 480 + oy, 404, 708 + oy), fill=st["top"], outline=BLK, width=ow)
            d.rectangle((215, 470 + oy, 385, 600 + oy), fill=st["top"])
        if st.get("belt"):
            d.rectangle((200, 652 + oy, 400, 684 + oy), fill=st["belt"], outline=BLK, width=6)
        if st.get("tie"):
            d.polygon([(285, 395 + oy), (315, 395 + oy), (322, 600 + oy), (300, 640 + oy), (278, 600 + oy)], fill=st["tie"], outline=BLK, width=5)
            d.polygon([(260, 392 + oy), (300, 450 + oy), (340, 392 + oy)], fill=WHT, outline=BLK, width=5)
        if st.get("emblem"):
            et = st.get("emblem_text", "JF")
            d.ellipse((242, 415 + oy, 358, 531 + oy), fill=tuple(st.get("emblem_color", YEL)), outline=BLK, width=7)
            f = F(78 if len(et) <= 2 else 54)
            d.text((300 - f.getlength(et) / 2, 432 + oy + (0 if len(et) <= 2 else 14)), et, font=f, fill=tuple(st.get("emblem_ink", RED)), stroke_width=3, stroke_fill=BLK)
            # desbotado / remendo
            d.rectangle((350, 600 + oy, 385, 630 + oy), fill=(95, 140, 180), outline=BLK, width=3)
    else:
        if st.get("dress"):
            d.polygon([(228, 390), (372, 390), (358, 560), (430, 855), (170, 855), (242, 560)], fill=st["top"], outline=BLK, width=ow)
            d.line([(242, 560), (358, 560)], fill=BLK, width=5)
            d.line([(240, 600), (210, 840)], fill=(210, 80, 140), width=6)
            d.line([(360, 600), (390, 840)], fill=(210, 80, 140), width=6)
        else:
            if st.get("shorts"):
                d.polygon([(232, 640), (368, 640), (380, 765), (306, 765), (300, 705), (294, 765), (220, 765)], fill=st["bottom"], outline=BLK, width=ow)
            else:
                d.polygon([(232, 640), (368, 640), (390, 860), (210, 860)], fill=st["bottom"], outline=BLK, width=ow)
            d.polygon([(222, 390), (378, 390), (372, 560), (366, 665), (234, 665), (228, 560)], fill=st["top"], outline=BLK, width=ow)
            if st.get("apron"):
                d.polygon([(245, 470), (355, 470), (370, 720), (230, 720)], fill=st["apron"], outline=BLK, width=6)
            if st.get("flowers"):
                rnd = random.Random(3)
                for _ in range(9):
                    x, y = rnd.randint(240, 360), rnd.randint(410, 640)
                    d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(240, 120, 150), outline=BLK, width=2)

    # braços
    sh = ((205, 405 + oy), (395, 405 + oy)) if male else ((228, 405), (372, 405))
    arms = ARMS.get(pose if pose != "kneel" else "down")
    if pose == "kneel":
        arms = (((175, 560 + oy), (210, 700 + oy)), ((425, 560 + oy), (390, 700 + oy)))
    aw = 46 if male else 36
    for side in (0, 1):
        (ex, ey), (hx, hy) = arms[side]
        pts = [sh[side], (ex, ey), (hx, hy)]
        if st["sleeve"] == "long":
            limb(d, pts, aw, st["top"])
        elif st["sleeve"] == "short":
            limb(d, pts, aw, skin)
            sx, sy = sh[side]
            mx, my = lerp(sx, ex, 0.45), lerp(sy, ey, 0.45)
            limb(d, [sh[side], (mx, my)], aw + 8, st["top"])
        else:
            limb(d, pts, aw, skin)
        hr = aw * 0.62
        d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=skin, outline=BLK, width=6)
        if st.get("gold"):
            mx, my = lerp(ex, hx, 0.8), lerp(ey, hy, 0.8)
            d.ellipse((mx - 22, my - 22, mx + 22, my + 22), outline=YEL, width=7)
            for k in range(3):  # unhas impecáveis
                a = -0.6 + k * 0.6
                nx, ny = hx + hr * 0.9 * math.cos(a - 1.57), hy + hr * 0.9 * math.sin(a - 1.57)
                d.ellipse((nx - 6, ny - 6, nx + 6, ny + 6), fill=MAG)
        if pose in ("phone", "phonefront") and side == 1:
            d.rounded_rectangle((hx - 32, hy - 62, hx + 32, hy + 52), radius=10, fill=(40, 40, 50), outline=BLK, width=5)
            d.line([(hx - 20, hy - 40), (hx + 6, hy + 10), (hx - 4, hy + 30)], fill=(200, 200, 210), width=3)
        if pose == "point" and side == 1:
            d.line([(hx, hy), (hx + 55, hy - 18)], fill=BLK, width=24)
            d.line([(hx, hy), (hx + 55, hy - 18)], fill=skin, width=13)

    # pescoço e cabeça
    hy0 = oy
    if st.get("gold"):
        d.arc((240, 330, 360, 440), 20, 160, fill=YEL, width=8)
    d.rectangle((268, 340 + hy0, 332, 405 + hy0), fill=skin, outline=BLK, width=ow)
    hb = (195, 128, 405, 372) if male else (205, 140, 395, 368)
    hb = (hb[0], hb[1] + hy0, hb[2], hb[3] + hy0)
    # orelhas
    d.ellipse((hb[0] - 22, 235 + hy0, hb[0] + 22, 290 + hy0), fill=skin, outline=BLK, width=6)
    d.ellipse((hb[2] - 22, 235 + hy0, hb[2] + 22, 290 + hy0), fill=skin, outline=BLK, width=6)
    if st.get("earrings"):
        for ex_ in (hb[0], hb[2]):
            d.ellipse((ex_ - 26, 280 + hy0, ex_ + 26, 345 + hy0), outline=YEL, width=8)
    if st.get("gold") and not st.get("earrings"):
        for ex_ in (hb[0], hb[2]):
            d.ellipse((ex_ - 12, 290 + hy0, ex_ + 12, 314 + hy0), fill=YEL, outline=BLK, width=3)
    d.ellipse(hb, fill=skin, outline=BLK, width=ow)
    if st.get("stubble"):
        rnd = random.Random(11)
        for _ in range(120):
            a = rnd.uniform(0.15, 2.99)
            rr = rnd.uniform(0.55, 0.95)
            x = 300 + 100 * rr * math.cos(a)
            y = 250 + hy0 + 115 * rr * math.sin(a)
            if y > 300 + hy0:
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(60, 40, 30))

    # cabelos frontais
    hc = st["hc"]
    hr_ = st["hair"]
    if hr_ == "messy":
        pts = [(190, 250 + hy0), (185, 170 + hy0), (215, 175 + hy0), (205, 120 + hy0), (250, 140 + hy0), (255, 95 + hy0), (300, 128 + hy0),
               (330, 85 + hy0), (350, 135 + hy0), (395, 110 + hy0), (385, 165 + hy0), (420, 170 + hy0), (410, 250 + hy0), (390, 195 + hy0),
               (340, 175 + hy0), (300, 195 + hy0), (250, 172 + hy0), (215, 200 + hy0)]
        d.polygon(pts, fill=hc, outline=BLK, width=5)
    elif hr_ == "slick":
        d.chord((192, 118 + hy0, 408, 300 + hy0), 180, 360, fill=hc, outline=BLK, width=5)
        d.line([(230, 170 + hy0), (370, 150 + hy0)], fill=(90, 90, 110), width=5)
    elif hr_ == "bob":
        d.polygon([(200, 230), (215, 150), (300, 120), (385, 150), (402, 230), (360, 175), (300, 195), (240, 178)], fill=hc, outline=BLK, width=5)
    elif hr_ == "long":
        d.polygon([(200, 260), (210, 160), (300, 118), (392, 160), (400, 260), (370, 185), (320, 170), (245, 205)], fill=hc, outline=BLK, width=5)
    elif hr_ == "bun":
        d.ellipse((250, 60, 350, 150), fill=hc, outline=BLK, width=6)
        d.chord((205, 135, 395, 290), 180, 360, fill=hc, outline=BLK, width=5)
    elif hr_ == "cap":
        d.chord((198, 120, 402, 290), 180, 360, fill=RED, outline=BLK, width=6)
        d.polygon([(200, 205), (430, 205), (440, 222), (200, 222)], fill=RED, outline=BLK, width=5)
    elif hr_ == "short":
        d.chord((195, 120, 405, 280), 180, 360, fill=hc, outline=BLK, width=5)

    face(d, st, expr, talk, t, look, hy0, male)
    if sweat:
        for (x, y) in ((190, 190), (415, 210), (200, 300)):
            y += hy0 + (t * 120 % 40)
            d.polygon([(x, y - 22), (x + 13, y + 6), (x - 13, y + 6)], fill=(160, 210, 255), outline=BLK, width=3)
            d.ellipse((x - 14, y - 4, x + 14, y + 22), fill=(160, 210, 255), outline=BLK, width=3)
    if tear > 0:
        y = 270 + hy0 + tear * 140
        d.line([(258, 262 + hy0), (258, y)], fill=(120, 190, 255), width=14)
        d.ellipse((244, y - 6, 272, y + 30), fill=(120, 190, 255), outline=BLK, width=4)
    return L


def face(d, st, expr, talk, t, look, oy, male):
    skin = st["skin"]
    lx, rx, ey = 255, 345, 245 + oy
    if not male:
        ey += 6
    flap = talk and (int(t * 9) % 2 == 0)
    E = {
        "normal": ("open", "flat", "smile"), "smug": ("half", "up", "smirk"), "shock": ("wide", "high", "O"),
        "happy": ("happy", "high", "grin"), "sad": ("open", "sad", "frown"), "cry": ("closed", "sad", "frown"),
        "angry": ("open", "angry", "grit"), "closed": ("closed", "angry", "line"), "panic": ("wide", "sad", "wavy"),
        "suspicious": ("half", "one", "line"), "sly": ("half", "up", "smile"), "strain": ("closed", "angry", "grit"),
        "starry": ("star", "high", "grin"), "deflated": ("half", "sad", "line"), "furious": ("open", "angry", "shout"),
    }
    eyes, brows, mouth = E.get(expr, E["normal"])
    if st.get("shadow"):
        for x in (lx, rx):
            d.ellipse((x - 30, ey - 34, x + 30, ey + 8), fill=st["shadow"])
    for i, x in enumerate((lx, rx)):
        if eyes in ("open", "wide", "half"):
            ew, eh = (22, 26) if eyes != "wide" else (32, 36)
            d.ellipse((x - ew, ey - eh, x + ew, ey + eh), fill=WHT, outline=BLK, width=5)
            pr = 10 if eyes != "wide" else 6
            px = x + look * 9
            d.ellipse((px - pr, ey - pr + 3, px + pr, ey + pr + 3), fill=BLK)
            if eyes == "half":
                d.chord((x - ew - 3, ey - eh - 3, x + ew + 3, ey + eh + 3), 180, 360, fill=skin, outline=BLK, width=5)
            if st.get("lashes"):
                for k in range(3):
                    d.line([(x - 18 + k * 18, ey - eh + 2), (x - 26 + k * 22, ey - eh - 16)], fill=BLK, width=5)
        elif eyes == "closed":
            d.arc((x - 24, ey - 16, x + 24, ey + 18), 200, 340, fill=BLK, width=7)
        elif eyes == "happy":
            d.arc((x - 24, ey - 8, x + 24, ey + 30), 200, 340, fill=BLK, width=8)
        elif eyes == "star":
            pts = []
            for k in range(10):
                a = -math.pi / 2 + k * math.pi / 5
                rr = 30 if k % 2 == 0 else 13
                pts.append((x + rr * math.cos(a), ey + rr * math.sin(a)))
            d.polygon(pts, fill=YEL, outline=BLK, width=4)
        # sobrancelhas
        sgn = -1 if i == 0 else 1
        by = ey - 46
        if brows == "flat":
            d.line([(x - 24, by), (x + 24, by)], fill=BLK, width=10)
        elif brows == "high":
            d.arc((x - 26, by - 22, x + 26, by + 14), 200, 340, fill=BLK, width=10)
        elif brows == "up":
            d.line([(x - 24, by + (6 if i == 0 else -8)), (x + 24, by + (-8 if i == 0 else 6))], fill=BLK, width=10)
        elif brows == "sad":
            d.line([(x - 24, by + (8 * -sgn) + 6), (x + 24, by - (8 * -sgn) + 6)], fill=BLK, width=10)
        elif brows == "angry":
            d.line([(x - 24, by - 10 * sgn * -1 + (0 if i else 0)), (x + 24, by + 10 * -sgn)], fill=BLK, width=11)
        elif brows == "one":
            if i == 0:
                d.line([(x - 24, by + 8), (x + 24, by + 10)], fill=BLK, width=10)
            else:
                d.arc((x - 26, by - 28, x + 26, by + 8), 200, 340, fill=BLK, width=10)
    # nariz
    d.arc((280, 268 + oy, 320, 305 + oy), 20, 160, fill=BLK, width=5)
    my = 325 + oy
    lips = st.get("lips")
    if flap or mouth == "shout":
        d.ellipse((262, my - 18, 338, my + 30), fill=(90, 20, 25), outline=lips or BLK, width=7)
        d.ellipse((282, my + 8, 318, my + 26), fill=(220, 90, 100))
    elif mouth == "smile":
        d.arc((262, my - 30, 338, my + 14), 20, 160, fill=lips or BLK, width=7)
    elif mouth == "smirk":
        d.line([(268, my), (305, my + 4), (338, my - 14)], fill=lips or BLK, width=7, joint="curve")
    elif mouth == "O":
        d.ellipse((282, my - 16, 318, my + 26), fill=(90, 20, 25), outline=BLK, width=6)
    elif mouth == "grin":
        d.chord((255, my - 30, 345, my + 30), 0, 180, fill=WHT, outline=BLK, width=6)
        d.line([(258, my), (342, my)], fill=BLK, width=4)
    elif mouth == "frown":
        d.arc((265, my - 2, 335, my + 40), 200, 340, fill=lips or BLK, width=7)
    elif mouth == "grit":
        d.rounded_rectangle((262, my - 14, 338, my + 16), radius=6, fill=WHT, outline=BLK, width=5)
        for x in (281, 300, 319):
            d.line([(x, my - 14), (x, my + 16)], fill=BLK, width=3)
    elif mouth == "wavy":
        d.line([(262, my), (278, my - 10), (292, my + 6), (308, my - 10), (322, my + 6), (338, my - 6)], fill=BLK, width=6)
    else:
        d.line([(272, my), (328, my)], fill=lips or BLK, width=7)
    if st.get("glasses"):
        for x in (lx, rx):
            d.ellipse((x - 32, ey - 32, x + 32, ey + 32), outline=BLK, width=6)
        d.line([(lx + 32, ey), (rx - 32, ey)], fill=BLK, width=6)
    if st.get("shades"):
        d.rounded_rectangle((lx - 40, ey - 26, rx + 40, ey + 24), radius=16, fill=BLK)
        d.line([(lx - 20, ey - 14), (lx, ey - 14)], fill=WHT, width=5)
