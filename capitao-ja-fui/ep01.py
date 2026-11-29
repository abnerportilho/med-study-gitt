"""CAPITÃO JÁ-FUI — Capítulo 01: O poder é ilimitado. O orçamento não.
Motion comic gerado por código. Cada cena: (duração, música, função de desenho, balões, sfx)."""
import math, random
from functools import lru_cache
from lib import *

SCENES = []


def scene(dur, music):
    def deco(fn):
        SCENES.append(dict(dur=dur, music=music, draw=fn, balloons=[], sfx=[]))
        return fn
    return deco


def say(t0, t1, who, text, x, y, tail=(0, 0), style="speech", maxw=720, fs=54):
    SCENES[-1]["balloons"].append(dict(t0=t0, t1=t1, who=who, text=text, x=x, y=y, tail=tail, style=style, maxw=maxw, fs=fs))


def sfx(t, name, gain=1.0):
    SCENES[-1]["sfx"].append((t, name, gain))


import json, os
VOZ = json.load(open(os.path.join(HERE, "vozes", "index.json"))) if os.path.exists(os.path.join(HERE, "vozes", "index.json")) else {}


def speaking(bs, who, t):
    for b in bs:
        dv = b.get("vdur") or len(b["text"]) * 0.045 + 0.15
        if b["who"] == who and b["t0"] + 0.1 <= t < min(b["t1"], b["t0"] + 0.1 + dv):
            return True
    return False


def draw_balloons(img, t, bs):
    for b in bs:
        balloon(img, t, b)


# ================================================================ cenários
@lru_cache(None)
def bg_realengo():
    img = grad_bg((250, 170, 70), (193, 54, 128))
    img = Image.blend(img, grad_bg((255, 210, 90), (230, 110, 80)), 0.4)
    d = ImageDraw.Draw(img)
    d.ellipse((620, 520, 900, 800), fill=(255, 230, 120), outline=BLK, width=6)
    overlay_ht(img, (200, 60, 90), 70, 26, 8, (0, 0, W, 1100), grad=True)
    rnd = random.Random(4)
    # morro ao fundo
    d.polygon([(0, 1000), (250, 760), (520, 880), (800, 700), (1080, 900), (1080, 1300), (0, 1300)], fill=(120, 60, 110), outline=BLK, width=6)
    for _ in range(60):  # casinhas no morro
        x = rnd.randint(0, 1050)
        y = rnd.randint(900, 1150)
        w_, h_ = rnd.randint(30, 60), rnd.randint(25, 45)
        d.rectangle((x, y, x + w_, y + h_), fill=rnd.choice([(230, 150, 110), (200, 120, 100), (240, 200, 150), (170, 110, 120)]), outline=BLK, width=3)
    # casas da rua
    x = -20
    while x < W:
        w_ = rnd.randint(140, 230)
        h_ = rnd.randint(260, 480)
        y = 1480 - h_
        col = rnd.choice([(240, 160, 120), (120, 190, 200), (240, 210, 120), (200, 140, 180), (170, 200, 140), (230, 230, 220)])
        d.rectangle((x, y, x + w_, 1480), fill=col, outline=BLK, width=6)
        for wy in range(y + 40, 1440, 110):
            for wx in range(x + 25, x + w_ - 50, 80):
                d.rectangle((wx, wy, wx + 42, wy + 52), fill=(255, 230, 150) if rnd.random() < .4 else (80, 70, 100), outline=BLK, width=4)
        for k in range(rnd.randint(2, 5)):  # vergalhões na laje
            vx = x + 15 + k * 35
            d.line([(vx, y), (vx, y - 40)], fill=BLK, width=4)
        x += w_
    # fios elétricos
    for k in range(4):
        y0 = 1060 + k * 40
        d.line([(0, y0), (270, y0 + 50), (540, y0 + 20), (810, y0 + 60), (1080, y0 + 10)], fill=BLK, width=4, joint="curve")
    d.rectangle((260, 900, 285, 1480), fill=(90, 90, 90), outline=BLK, width=4)
    d.rectangle((215, 930, 330, 950), fill=(90, 90, 90), outline=BLK, width=4)
    # ônibus passando ao fundo
    d.rounded_rectangle((700, 1340, 1080, 1470), radius=20, fill=YEL, outline=BLK, width=6)
    for k in range(4):
        d.rectangle((730 + k * 85, 1360, 795 + k * 85, 1410), fill=(170, 210, 230), outline=BLK, width=4)
    # laje do herói (primeiro plano)
    d.rectangle((0, 1560, W, H), fill=(150, 150, 155), outline=BLK, width=8)
    overlay_ht(img, (90, 90, 100), 120, 20, 5, (0, 1560, W, H))
    d.rectangle((0, 1540, W, 1580), fill=(175, 175, 180), outline=BLK, width=6)
    # caixa d'água
    d.rectangle((760, 1300, 1000, 1560), fill=(60, 120, 190), outline=BLK, width=7)
    d.ellipse((760, 1270, 1000, 1330), fill=(80, 140, 210), outline=BLK, width=7)
    d.text((790, 1390), "CAIXA", font=F(60), fill=WHT, stroke_width=3, stroke_fill=BLK)
    for k in range(6):
        d.line([(60 + k * 40, 1560), (60 + k * 40, 1470)], fill=BLK, width=5)
    return img


@lru_cache(None)
def bg_room():
    img = Image.new("RGB", (W, H), (120, 170, 160))
    d = ImageDraw.Draw(img)
    overlay_ht(img, (80, 130, 120), 140, 26, 6, (0, 0, W, 1350))
    # mofo e rachadura
    d.line([(860, 0), (830, 160), (870, 300), (840, 420)], fill=BLK, width=5)
    d.ellipse((60, 90, 260, 220), fill=(100, 140, 120))
    # pôster de herói
    d.rectangle((90, 380, 380, 760), fill=YEL, outline=BLK, width=7)
    d.text((115, 400), "SALVE O\nMUNDO!", font=F(70), fill=RED, stroke_width=3, stroke_fill=BLK)
    d.ellipse((180, 570, 290, 680), fill=RED, outline=BLK, width=6)
    # janela
    d.rectangle((640, 330, 980, 700), fill=(250, 200, 120), outline=BLK, width=8)
    d.line([(810, 330), (810, 700)], fill=BLK, width=7)
    d.line([(640, 515), (980, 515)], fill=BLK, width=7)
    # chão
    d.rectangle((0, 1350, W, H), fill=(180, 120, 80), outline=BLK, width=8)
    for y in range(1400, H, 90):
        d.line([(0, y), (W, y)], fill=(140, 90, 60), width=5)
    # cama
    d.rectangle((-20, 1250, 420, 1560), fill=(190, 80, 90), outline=BLK, width=8)
    d.rectangle((-20, 1200, 160, 1290), fill=WHT, outline=BLK, width=6)
    # varal de roupas com a "capa reserva"
    d.line([(450, 220), (1080, 260)], fill=BLK, width=4)
    d.polygon([(560, 226), (640, 230), (650, 330), (550, 320)], fill=RED, outline=BLK, width=5)
    return img


@lru_cache(None)
def bg_salon():
    img = Image.new("RGB", (W, H), (245, 170, 200))
    d = ImageDraw.Draw(img)
    overlay_ht(img, (220, 110, 160), 120, 24, 6, (0, 0, W, 1350))
    # letreiro
    d.rounded_rectangle((150, 90, 930, 290), radius=40, fill=BLK, outline=YEL, width=10)
    d.text((540 - F(120).getlength("LILLY BEAUTY") / 2, 105), "LILLY BEAUTY", font=F(120), fill=(255, 140, 200), stroke_width=4, stroke_fill=WHT)
    # espelho com lâmpadas
    d.rounded_rectangle((90, 380, 520, 1000), radius=30, fill=(200, 230, 240), outline=BLK, width=8)
    d.line([(150, 450), (300, 600)], fill=WHT, width=14)
    for k in range(7):
        y = 400 + k * 90
        for x in (70, 540):
            d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(255, 245, 180), outline=BLK, width=4)
    # prateleira
    d.rectangle((620, 520, 1040, 545), fill=(150, 90, 60), outline=BLK, width=5)
    rnd = random.Random(2)
    for k in range(8):
        x = 640 + k * 50
        h_ = rnd.randint(60, 120)
        d.rounded_rectangle((x, 520 - h_, x + 38, 520), radius=8, fill=rnd.choice([MAG, YEL, (150, 220, 210), WHT, (200, 150, 240)]), outline=BLK, width=4)
    # quadro "não aceito fiado"
    d.rectangle((640, 640, 1020, 820), fill=WHT, outline=BLK, width=6)
    text_c(d, (830, 730), "FIADO SÓ\nAMANHÃ", F(64), fill=RED)
    # piso xadrez
    for j in range(8):
        for i in range(10):
            col = BLK if (i + j) % 2 else WHT
            d.rectangle((i * 120 - 60, 1350 + j * 80, i * 120 + 60, 1430 + j * 80), fill=col)
    d.line([(0, 1350), (W, 1350)], fill=BLK, width=8)
    return img


def salon_table(img, laptop=True):
    d = ImageDraw.Draw(img)
    d.rectangle((560, 1240, 1080, 1290), fill=(240, 240, 240), outline=BLK, width=7)
    d.rectangle((600, 1290, 640, 1600), fill=(200, 200, 200), outline=BLK, width=6)
    d.rectangle((1000, 1290, 1040, 1600), fill=(200, 200, 200), outline=BLK, width=6)
    for k, c in enumerate([MAG, RED, (150, 60, 200)]):  # esmaltes
        x = 600 + k * 50
        d.rounded_rectangle((x, 1185, x + 34, 1242), radius=6, fill=c, outline=BLK, width=4)
        d.rectangle((x + 8, 1160, x + 26, 1187), fill=BLK)
    if laptop:  # planilha financeira
        d.polygon([(800, 1240), (1060, 1240), (1040, 1255), (780, 1255)], fill=(150, 150, 160), outline=BLK, width=5)
        d.rectangle((820, 1050, 1050, 1240), fill=(60, 60, 70), outline=BLK, width=6)
        d.rectangle((835, 1065, 1035, 1225), fill=WHT)
        for r in range(7):
            for c in range(4):
                col = (180, 230, 180) if (r + c) % 3 == 0 else WHT
                d.rectangle((835 + c * 50, 1065 + r * 23, 885 + c * 50, 1088 + r * 23), fill=col, outline=(150, 150, 150), width=1)
        d.line([(845, 1210), (900, 1180), (950, 1190), (1020, 1120)], fill=(40, 160, 70), width=6)


@lru_cache(None)
def bg_lanches():
    img = Image.new("RGB", (W, H), (250, 220, 150))
    d = ImageDraw.Draw(img)
    overlay_ht(img, (230, 170, 90), 120, 24, 6, (0, 0, W, 1300))
    # azulejos
    for y in range(700, 1300, 70):
        for x in range(0, W, 70):
            d.rectangle((x, y, x + 70, y + 70), fill=(240, 240, 235), outline=(170, 190, 200), width=3)
    # placa
    d.rectangle((60, 120, 1020, 420), fill=RED, outline=BLK, width=9)
    text_c(d, (560, 225), "PARIS LANCHES", F(150), fill=YEL, stroke=5)
    text_c(d, (560, 350), "— REALENGO —", F(70), fill=WHT, stroke=3)
    # torre eiffel tosca
    d.line([(120, 400), (165, 150), (210, 400)], fill=YEL, width=10)
    d.line([(135, 320), (195, 320)], fill=YEL, width=8)
    d.line([(150, 240), (180, 240)], fill=YEL, width=8)
    # cardápio
    d.rectangle((640, 480, 1020, 690), fill=BLK, outline=YEL, width=6)
    d.text((665, 495), "COXINHA ... 6,00\nPASTEL ... 8,00\nCROISSANT ... 50,00", font=F(44, "comic"), fill=WHT, spacing=10)
    # balcão e estufa
    d.rectangle((0, 1300, W, 1600), fill=(200, 120, 70), outline=BLK, width=8)
    d.rectangle((0, 1600, W, H), fill=(120, 80, 60), outline=BLK, width=8)
    d.rectangle((560, 1130, 1060, 1300), fill=(220, 240, 245), outline=BLK, width=7)
    for k in range(6):
        x = 600 + k * 75
        d.polygon([(x, 1280), (x + 30, 1200), (x + 60, 1280)], fill=(230, 140, 50), outline=BLK, width=4)
    # bancos
    for x in (200,):
        d.rectangle((x - 80, 1580, x + 80, 1610), fill=RED, outline=BLK, width=6)
        d.rectangle((x - 12, 1610, x + 12, 1880), fill=(160, 160, 160), outline=BLK, width=5)
    # caderninho do fiado
    d.rectangle((60, 1330, 330, 1500), fill=WHT, outline=BLK, width=6)
    d.text((80, 1340), "FIADO:\nEDMILSON\n3 SALGADOS", font=F(40, "comic"), fill=BLK, spacing=4)
    return img


def map_land(d, ox, oy, s):
    def P(pts):
        return [(ox + x * s, oy + y * s) for x, y in pts]
    land = (120, 180, 110)
    conts = [
        [(40, 60), (120, 30), (200, 40), (230, 90), (200, 150), (160, 170), (120, 230), (90, 200), (60, 140), (30, 110)],  # N.Am
        [(150, 240), (200, 250), (230, 300), (210, 380), (180, 440), (160, 400), (150, 320)],  # S.Am
        [(300, 60), (350, 40), (380, 70), (360, 110), (320, 120), (295, 95)],  # Europa
        [(300, 140), (370, 130), (410, 190), (390, 280), (350, 330), (320, 270), (290, 200)],  # África
        [(380, 40), (520, 30), (600, 70), (590, 140), (540, 190), (470, 180), (420, 150), (390, 110)],  # Ásia
        [(530, 290), (600, 280), (620, 330), (570, 350), (530, 330)],  # Austrália
    ]
    for c in conts:
        d.polygon(P(c), fill=land, outline=BLK, width=6)


def padlock(d, x, y, s=1.0, col=RED):
    d.arc((x - 22 * s, y - 50 * s, x + 22 * s, y), 180, 360, fill=BLK, width=int(10 * s))
    d.rounded_rectangle((x - 32 * s, y - 25 * s, x + 32 * s, y + 30 * s), radius=8, fill=col, outline=BLK, width=5)
    d.ellipse((x - 7 * s, y - 5 * s, x + 7 * s, y + 9 * s), fill=BLK)


def phone_screen(img, x, y, w, h, t, content):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - 20, y - 20, x + w + 20, y + h + 20), radius=50, fill=(30, 30, 35), outline=BLK, width=8)
    d.rounded_rectangle((x, y, x + w, y + h), radius=30, fill=content.get("bg", WHT))
    content["fn"](d, x, y, w, h, t)
    # rachadura
    d.line([(x + w * 0.7, y), (x + w * 0.55, y + h * 0.2), (x + w * 0.8, y + h * 0.35), (x + w * 0.6, y + h * 0.6)], fill=(200, 200, 200), width=4)
    d.line([(x + w * 0.55, y + h * 0.2), (x + w * 0.3, y + h * 0.28)], fill=(200, 200, 200), width=3)


def hand_holding(img, x, y, skin=SK_ED):
    d = ImageDraw.Draw(img)
    d.ellipse((x - 140, y - 60, x + 40, y + 160), fill=skin, outline=BLK, width=8)
    d.rectangle((x - 120, y + 100, x + 40, H + 20), fill=(70, 120, 165), outline=BLK, width=8)
    for k in range(3):
        d.rounded_rectangle((x + 10, y - 40 + k * 55, x + 95, y + 5 + k * 55), radius=22, fill=skin, outline=BLK, width=6)


def notif(img, t, t0, title, body, y=150, color=(40, 160, 90)):
    if t < t0:
        return
    k = back((t - t0) / 0.3)
    yy = lerp(-400, y, min(1, k))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((70, yy + 10, 1030, yy + 330), radius=40, fill=BLK)
    d.rounded_rectangle((60, yy, 1020, yy + 320), radius=40, fill=WHT, outline=BLK, width=7)
    d.rounded_rectangle((95, yy + 35, 195, yy + 135), radius=24, fill=color, outline=BLK, width=5)
    d.text((118, yy + 40), "$", font=F(90), fill=WHT)
    d.text((225, yy + 40), title, font=F(70), fill=color, stroke_width=2, stroke_fill=BLK)
    lines = wrap(body, F(48, "comic"), 740)
    d.multiline_text((225, yy + 130), "\n".join(lines), font=F(48, "comic"), fill=BLK, spacing=6)


def title_card(img, t, texts):
    pass


# ================================================================ CENA 01
@scene(14.0, "epic")
def s01(t, S):
    bs = S["balloons"]
    if t < 10.0:
        img = bg_realengo().copy()
        z = lerp(1.35, 1.0, ease(t / 6.5))
        talk = speaking(bs, "ed", t)
        pose = "up" if t < 6.6 else "hips"
        expr = "smug" if t >= 6.6 else "normal"
        if t >= 6.6:
            expr = "sly"
        L = human("ed", expr, pose, talk, t, look=(1 if t > 6.6 else 0))
        place(img, L, 470, 1620, 1.0)
        img = camera(img, z, 540, lerp(1250, 960, ease(t / 6.5)))
        if 6.6 <= t < 7.2:  # corte abrupto: congela, risco de disco
            d = ImageDraw.Draw(img)
            d.line([(0, 0), (W, H)], fill=BLK, width=0)
        draw_balloons(img, t, bs)
        return img
    # título
    tt = t - 10.0
    img = rays_bg(RED, (210, 60, 70), W / 2, 820, 20, tt * 0.25)
    overlay_ht(img, (120, 20, 30), 110, 26, 8)
    d = ImageDraw.Draw(img)
    k1 = back(tt / 0.35)
    k2 = back((tt - 0.3) / 0.35)
    if tt > 0:
        f = F(int(250 * max(0.05, k1)))
        text_c(d, (W / 2 + 12, 700 + 14), "CAPITÃO", f, fill=BLK, stroke=14)
        text_c(d, (W / 2, 700), "CAPITÃO", f, fill=YEL, stroke=14)
    if tt > 0.3:
        f = F(int(330 * max(0.05, k2)))
        text_c(d, (W / 2 + 14, 980 + 16), "JÁ-FUI", f, fill=BLK, stroke=16)
        text_c(d, (W / 2, 980), "JÁ-FUI", f, fill=YEL, stroke=16)
    if tt > 1.0:
        a = clamp((tt - 1.0) / 0.3)
        d.rectangle((90, 1270, 990, 1450), fill=WHT, outline=BLK, width=8)
        text_c(d, (W / 2, 1360), "O PODER É ILIMITADO.\nO ORÇAMENTO NÃO.", F(70), fill=BLK)
    if tt > 1.6:
        text_c(d, (W / 2, 1600), "CAPÍTULO 01", F(90), fill=WHT, stroke=6)
    return img


say(0.4, 8.0, "nar", "EXISTEM HOMENS CAPAZES DE VOAR.", 540, 150, style="caption", maxw=860, fs=50)
say(2.2, 8.0, "nar", "HOMENS CAPAZES DE DESTRUIR PLANETAS.", 540, 290, style="caption", maxw=860, fs=50)
say(4.2, 8.0, "nar", "E EXISTE UM HOMEM CAPAZ DE ESTAR EM QUALQUER LUGAR DO MUNDO!", 540, 470, style="caption", maxw=860, fs=50)
say(7.0, 10.0, "ed", "QUALQUER LUGAR AÍ JÁ É FORÇAÇÃO DE BARRA, NÉ, CUMPADI?", 640, 760, tail=(-120, 220))
sfx(0.0, "epic_start")
sfx(6.8, "scratch")
sfx(10.0, "hit")
sfx(10.3, "hit")
sfx(10.0, "fanfare")


# ================================================================ CENA 02
@scene(13.0, "funk")
def s02(t, S):
    bs = S["balloons"]
    if t < 3.6:
        img = rays_bg((60, 110, 170), (80, 140, 200), W / 2, 900, 24, t * 0.3)
        overlay_ht(img, (30, 70, 120), 120, 24, 6)
        sh = math.sin(t * 60) * 10 if t < 3.0 else 0
        hand_holding(img, 380 + sh, 1150)

        def screen(d, x, y, w, h, tt):
            d.rectangle((x, y, x + w, y + h), fill=(40, 160, 90))
            text_c(d, (x + w / 2, y + 200), "CHAMADA\nURGENTE", F(80), fill=WHT, stroke=3)
            d.ellipse((x + w / 2 - 70, y + h - 230, x + w / 2 + 70, y + h - 90), fill=(60, 200, 90), outline=BLK, width=5)
            text_c(d, (x + w / 2, y + h - 160), "ATENDER", F(40), fill=WHT)
        phone_screen(img, 300 + sh, 650, 420, 760, t, dict(fn=screen))
        sfx_text(img, "TRIIIM!", 820, 560, 140, t, 0.0, fill=YEL, rot=10, dur=3.0)
        draw_balloons(img, t, bs)
        return img
    if t < 5.9:
        img = bg_room().copy()
        tt = t - 3.6
        expr = "shock" if tt < 1.0 else "strain"
        pose = "phone" if tt < 1.0 else "strain"
        if tt < 1.95:
            sx = 1.0 if tt < 1.8 else lerp(1.0, 0.1, (tt - 1.8) / 0.15)
            L = human("ed", expr, pose, speaking(bs, "ed", t), t)
            place(img, L, 540, 1750, 1.25, sx=1.25 * sx, sy=1.25 * (2 - sx))
        img = camera(img, 1.25, 540, 900 + tt * 20)
        if tt > 1.0:
            speed_lines(img, 540, 800, 50, (255, 255, 255), seed=3, inner=480)
        puf(img, t, 5.5, 540, 1000)
        draw_balloons(img, t, bs)
        return img
    img = bg_lanches().copy()
    tt = t - 5.9
    att = human("atendente", "angry" if tt > 2.2 else "suspicious", "hips" if tt > 2.2 else "down", speaking(bs, "att", t), t)
    place(img, att, 820, 1330, 0.85)
    salon = ImageDraw.Draw(img)
    salon.rectangle((560, 1130, 1060, 1300), fill=(220, 240, 245), outline=BLK, width=7)
    for k in range(6):
        x = 600 + k * 75
        salon.polygon([(x, 1280), (x + 30, 1200), (x + 60, 1280)], fill=(230, 140, 50), outline=BLK, width=4)
    if 0.0 <= tt < 5.7:
        expr = "sly" if tt < 2.3 else ("shock" if tt > 4.6 else "smug")
        L = human("ed", expr, "hips", speaking(bs, "ed", t), t, look=1)
        sx = 1.0 if tt < 5.6 else lerp(1.0, 0.1, (tt - 5.6) / 0.1)
        place(img, L, 220, 1880, 1.0, sx=sx, sy=2 - sx)
    puf(img, t, 5.9, 220, 1300)
    puf(img, t, 11.6, 220, 1300)
    draw_balloons(img, t, bs)
    return img


say(0.4, 3.6, "phone", "CAPITÃO! PRECISAMOS DE VOCÊ! PARIS ESTÁ SENDO ATACADA!", 560, 330, tail=(-40, 300), style="phone", maxw=760)
say(3.8, 5.4, "ed", "PARIS?! COÉ?", 540, 330, tail=(0, 180), style="shout", fs=80)
say(6.5, 8.4, "ed", "SERVE ESSA AQUI, MERMÃO?", 330, 820, tail=(-60, 200))
say(8.5, 11.5, "att", "AÍ, MALANDRO! VAI PAGAR OS TRÊS SALGADO QUE TU TÁ PENDURADO?", 640, 620, tail=(140, 220), maxw=700)
sfx(0.0, "ring")
sfx(4.6, "charge")
sfx(5.5, "puf")
sfx(5.9, "puf")
sfx(11.6, "puf")


# ================================================================ CENA 03
@scene(12.0, "sad")
def s03(t, S):
    bs = S["balloons"]
    if t < 5.0:
        img = Image.new("RGB", (W, H), (140, 160, 190))
        overlay_ht(img, (100, 120, 160), 120, 24, 6)
        d = ImageDraw.Draw(img)
        d.rectangle((40, 560, 1040, 1300), fill=(180, 210, 235), outline=BLK, width=10)
        overlay_ht(img, (130, 170, 210), 120, 18, 4, (50, 570, 1030, 1290))
        map_land(d, 60, 620, 1.58)
        pins = [("LONDRES", 520, 700), ("PARIS", 545, 790), ("NOVA YORK", 340, 840), ("DUBAI", 760, 880), ("TÓQUIO", 1000, 770)]
        for i, (n, x, y) in enumerate(pins):
            if t > 0.5 + i * 0.35:
                padlock(d, x - 40, y, 1.0)
                d.text((x - 40 - F(40).getlength(n) / 2, y + 35), n, font=F(40), fill=WHT, stroke_width=5, stroke_fill=BLK)
        rx, ry = 420, 1110
        pulse = 30 + 14 * math.sin(t * 8)
        d.ellipse((rx - pulse * 2, ry - pulse * 2, rx + pulse * 2, ry + pulse * 2), fill=(120, 255, 120))
        d.ellipse((rx - 22, ry - 22, rx + 22, ry + 22), fill=(40, 200, 60), outline=BLK, width=5)
        d.text((rx + 40, ry - 40), "REALENGO", font=F(56), fill=(60, 230, 80), stroke_width=6, stroke_fill=BLK)
        d.rectangle((40, 1330, 1040, 1440), fill=YEL, outline=BLK, width=6)
        text_c(d, (540, 1385), "DESTINOS DESBLOQUEADOS: 8 (TODOS EM REALENGO)", F(46), fill=BLK)
        img = camera(img, lerp(1.0, 1.12, t / 5), 540, 1000)
        draw_balloons(img, t, bs)
        return img
    if t < 8.2:
        tt = t - 5.0
        img = rays_bg((160, 30, 40), RED, W / 2, 1000, 20, tt * 0.2)
        overlay_ht(img, (100, 15, 25), 120, 24, 7)
        hand_holding(img, 380, 1200)

        def bank(d, x, y, w, h, tt_):
            d.rectangle((x, y, x + w, y + 150), fill=(120, 40, 160))
            text_c(d, (x + w / 2, y + 80), "BANCO", F(80), fill=WHT)
            text_c(d, (x + w / 2, y + 300), "SALDO\nDISPONÍVEL", F(60, "comic"), fill=(90, 90, 90))
            k = back((tt - 0.4) / 0.3)
            if tt > 0.4:
                text_c(d, (x + w / 2, y + 520), "R$ 0,37", F(int(150 * min(1.1, k))), fill=RED, stroke=3)
            d.rounded_rectangle((x + 60, y + h - 170, x + w - 60, y + h - 80), radius=30, fill=(200, 200, 200))
            text_c(d, (x + w / 2, y + h - 125), "PAGAR BOLETO", F(40, "comic"), fill=(130, 130, 130))
        phone_screen(img, 270, 640, 540, 900, t, dict(fn=bank))
        img = camera(img, lerp(1.0, 1.15, tt / 3.2), 540, 1050)
        return img
    tt = t - 8.2
    img = Image.new("RGB", (W, H), (40, 50, 90))
    overlay_ht(img, (70, 90, 150), 160, 26, 8, grad=True)
    speed_lines(img, 540, 900, 40, (70, 80, 130), seed=8, inner=600)
    L = human("ed", "cry", "down", speaking(bs, "ed", t), t, tear=clamp(tt / 2.5))
    place(img, L, 540, 2700, 2.6)
    draw_balloons(img, t, bs)
    return img


say(0.5, 5.0, "nar", "SEU PODER NÃO POSSUI LIMITES GEOGRÁFICOS. APENAS FINANCEIROS.", 540, 300, style="caption", maxw=860, fs=56)
say(8.6, 12.0, "ed", "NASCI COM PODER DE DEUS E LIMITE DE ESTAGIÁRIO, PAI. TÁ DE SACANAGEM.", 540, 260, tail=(0, 260), maxw=820, fs=58)
sfx(0.5, "lock")
sfx(0.85, "lock")
sfx(1.2, "lock")
sfx(1.55, "lock")
sfx(1.9, "lock")
sfx(5.4, "bankfail")
sfx(8.2, "violin")


# ================================================================ CENA 04
@scene(13.0, "funk")
def s04(t, S):
    bs = S["balloons"]
    img = bg_room().copy()
    ex = lerp(1300, 790, ease(t / 0.6))
    em_expr = "angry"
    if t > 10.3:
        em_expr = "furious"
    em_pose = "hold" if t < 10.3 else "shrug"
    E = human("emilia", em_expr, em_pose, speaking(bs, "em", t), t, look=-1)
    place(img, E, ex, 1820, 1.05, flip=True)
    if t < 10.25:
        ed_expr = "normal"
        if 2.9 < t < 5.2:
            ed_expr = "smug"
        elif 6.6 < t < 10.2:
            ed_expr = "shock"
        sx = 1.0 if t < 10.1 else lerp(1, 0.1, (t - 10.1) / 0.15)
        L = human("ed", ed_expr, "cross" if 2.9 < t < 5.2 else "down", speaking(bs, "ed", t), t, look=1, sweat=(t > 6.6))
        place(img, L, 290, 1830, 1.0, sx=sx, sy=2 - sx)
    if t < 5.6:  # boleto na mão dela
        d = ImageDraw.Draw(img)
        bx, by = ex - 330, 1210
        d.rectangle((bx, by, bx + 170, by + 230), fill=WHT, outline=BLK, width=5)
        d.text((bx + 14, by + 12), "LUZ", font=F(54), fill=RED)
        for k in range(10):
            d.line([(bx + 18 + k * 13, by + 160), (bx + 18 + k * 13, by + 210)], fill=BLK, width=4 if k % 2 else 7)
    z, cy = 1.0, 960
    if 5.6 <= t < 10.2:  # boleto na cara dele
        k = ease((t - 5.6) / 0.6)
        tile = Image.new("RGBA", (620, 820), (0, 0, 0, 0))
        dd = ImageDraw.Draw(tile)
        dd.rectangle((20, 20, 600, 800), fill=WHT, outline=BLK, width=10)
        dd.rectangle((20, 20, 600, 170), fill=YEL, outline=BLK, width=10)
        text_c(dd, (310, 95), "CONTA DE LUZ", F(84), fill=BLK)
        text_c(dd, (310, 300), "VENCIDA\nHÁ 3 MESES", F(78), fill=RED)
        text_c(dd, (310, 520), "AVISO DE CORTE", F(70), fill=BLK, stroke=0)
        for kk in range(28):
            dd.line([(60 + kk * 18, 640), (60 + kk * 18, 760)], fill=BLK, width=5 if kk % 3 else 10)
        s = lerp(0.3, 1.0, k)
        tile = tile.resize((int(620 * s), int(820 * s)))
        tile = tile.rotate(-6, expand=True)
        img.paste(tile, (int(lerp(600, 390, k) - tile.width / 2 + 120), int(lerp(1300, 1000, k) - tile.height / 2)), tile)
    puf(img, t, 10.15, 290, 1300)
    if t > 10.4:
        img = camera(img, 1.08, 640, 1000, shake=10, t=t)
    draw_balloons(img, t, bs)
    return img


say(0.6, 2.9, "em", "Ô EDMILSON! TU NÃO TAVA DE CAÔ QUE IA SALVAR O MUNDO?", 660, 330, tail=(80, 360), maxw=760)
say(2.9, 5.3, "ed", "TÔ NO AGUARDO DE UMA PARADA INTERNACIONAL, MOZÃO.", 400, 500, tail=(-80, 300), maxw=700)
say(5.3, 7.0, "em", "SALVA A CONTA DE LUZ PRIMEIRO, VACILÃO!", 680, 300, tail=(100, 380), style="shout", maxw=640)
say(7.0, 8.5, "ed", "QUAL FOI? TÁ ME AMEAÇANDO?", 330, 400, tail=(-40, 320))
say(8.5, 10.1, "em", "É AVISO DE CORTE, MEU FILHO.", 720, 400, tail=(80, 300))
say(10.6, 13.0, "em", "DESGRAÇADO! ATÉ PRA DISCUTIR TU METE O PÉ COM ESSE PODER!", 560, 420, tail=(200, 360), style="shout", maxw=700)
sfx(0.1, "door")
sfx(5.6, "whoosh")
sfx(10.15, "puf")
sfx(10.6, "hit")


# ================================================================ CENA 05
def salon_scene(t, bs, ed_expr="normal", ed_pose="down", li_expr="normal", li_look=-1, ed_alpha=True, li_pose="nails", edx=270):
    img = bg_salon().copy()
    Li = human("lilly", li_expr, li_pose, speaking(bs, "li", t), t, look=li_look)
    # cadeira atrás dela
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((640, 820, 960, 1260), radius=40, fill=(150, 40, 100), outline=BLK, width=8)
    place(img, Li, 800, 1640, 1.02, flip=True)
    salon_table(img)
    if ed_alpha:
        L = human("ed", ed_expr, ed_pose, speaking(bs, "ed", t), t, look=1)
        place(img, L, edx, 1860, 1.02)
    return img


@scene(14.0, "funk")
def s05(t, S):
    bs = S["balloons"]
    li_expr = "normal"
    if 5.8 <= t < 6.9:
        li_expr = "suspicious"
    elif t >= 6.9:
        li_expr = "sly"
    ed_expr = "sly" if t < 5.9 else ("normal" if t < 9.6 else "deflated")
    img = salon_scene(t, bs, ed_expr, "hips" if t < 5.9 else "down", li_expr, li_look=(0 if t < 5.8 else -1), ed_alpha=t >= 0.3)
    puf(img, t, 0.2, 270, 1300)
    if 5.8 <= t < 6.9:  # close lento nos olhos dela
        k = ease((t - 5.8) / 1.0)
        img = camera(img, lerp(1.0, 2.6, k), lerp(540, 800, k), lerp(960, 700, k))
        if t > 6.4:
            sfx_text(img, "...", 540, 1500, 220, t, 6.4, fill=WHT, rot=0, dur=0.5)
    draw_balloons(img, t, bs)
    return img


say(0.8, 3.6, "ed", "AMOR, BROTEI AQUI PRA PEDIR UM INVESTIMENTO PRA CONHECER PARIS.", 420, 380, tail=(-100, 360), maxw=720)
say(3.6, 4.7, "li", "QUANTO?", 760, 560, tail=(40, 160))
say(4.7, 5.8, "ed", "DEZ CONTO.", 330, 600, tail=(-40, 200))
say(6.9, 9.6, "li", "TU VAI PRA PARIS COM DEZ CONTO? VAI PRO PARIS LANCHES, MEU BEM.", 640, 420, tail=(140, 300), maxw=760)
say(9.6, 10.6, "ed", "...", 300, 620, tail=(-20, 160), fs=80)
say(10.6, 14.0, "li", "TU NÃO É SUPER-HERÓI, NÃO. TU É UM VALE-TRANSPORTE COM CRISE DE ANSIEDADE.", 600, 380, tail=(180, 340), maxw=800)
sfx(0.2, "puf")
sfx(5.8, "zoom")
sfx(9.6, "cricket")
sfx(13.6, "rimshot")


# ================================================================ CENA 06
@scene(13.0, "funk")
def s06(t, S):
    bs = S["balloons"]
    if t < 3.2 or t >= 9.4:
        ed_expr = "normal" if t < 2.8 else ("starry" if t < 3.2 else "deflated")
        img = salon_scene(t, bs, ed_expr, "down", "sly" if t >= 9.4 else "normal", li_look=-1)
        if 2.8 <= t < 3.2:
            d = ImageDraw.Draw(img)
            k = back((t - 2.8) / 0.2)
            r = 90 * k
            d.ellipse((270 - r, 330 - r, 270 + r, 330 + r), fill=(255, 245, 150), outline=BLK, width=7)
            d.rectangle((245, 330 + r * 0.8, 295, 330 + r * 1.3), fill=(160, 160, 160), outline=BLK, width=5)
            for i in range(10):
                a = i * 2 * math.pi / 10
                d.line([(270 + 120 * math.cos(a), 330 + 120 * math.sin(a)), (270 + 170 * math.cos(a), 330 + 170 * math.sin(a))], fill=YEL, width=10)
        draw_balloons(img, t, bs)
        return img
    tt = t - 3.2
    img = rays_bg((240, 200, 70), (250, 225, 110), W / 2, 1100, 24, tt * 0.4)
    overlay_ht(img, (220, 160, 40), 100, 26, 7)
    d = ImageDraw.Draw(img)
    # mansão
    d.rectangle((60, 760, 1020, 1240), fill=WHT, outline=BLK, width=8)
    d.polygon([(30, 770), (540, 520), (1050, 770)], fill=RED, outline=BLK, width=8)
    for x in (140, 330, 690, 880):
        d.rectangle((x, 830, x + 90, 1000), fill=(150, 200, 230), outline=BLK, width=6)
        d.rectangle((x + 20, 1000, x + 50, 1240), fill=(230, 230, 230), outline=BLK, width=5)
    # jatinho
    jx = lerp(-300, 1300, tt / 6.0)
    d.polygon([(jx, 420), (jx + 260, 400), (jx + 300, 420), (jx + 260, 440)], fill=WHT, outline=BLK, width=6)
    d.polygon([(jx + 110, 420), (jx + 160, 340), (jx + 190, 420)], fill=BLU, outline=BLK, width=5)
    # carro importado
    d.rounded_rectangle((600, 1520, 1060, 1660), radius=50, fill=RED, outline=BLK, width=8)
    d.polygon([(690, 1520), (760, 1440), (930, 1440), (990, 1520)], fill=(150, 200, 230), outline=BLK, width=7)
    for x in (680, 960):
        d.ellipse((x - 55, 1610, x + 55, 1720), fill=BLK)
        d.ellipse((x - 25, 1640, x + 25, 1690), fill=(180, 180, 180))
    L = human("ed_suit", "happy", "up2", speaking(bs, "ed", t), t)
    place(img, L, 330, 1830, 1.0)
    # chuva de dinheiro
    rnd = random.Random(5)
    for i in range(26):
        x = rnd.randint(0, W)
        y = (rnd.randint(0, H) + tt * (500 + rnd.randint(0, 300))) % (H + 200) - 100
        a = rnd.random() * 360 + tt * 90
        bill = Image.new("RGBA", (150, 74), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bill)
        bd.rectangle((2, 2, 148, 72), fill=(120, 200, 120), outline=BLK, width=4)
        bd.text((40, 8), "R$", font=F(50), fill=(40, 110, 40))
        bill = bill.rotate(a, expand=True)
        img.paste(bill, (x, int(y)), bill)
    # logo
    if tt > 0.5:
        k = back((tt - 0.5) / 0.35)
        logo = Image.new("RGBA", (980, 420), (0, 0, 0, 0))
        ld = ImageDraw.Draw(logo)
        ld.rounded_rectangle((20, 20, 960, 400), radius=40, fill=BLU, outline=BLK, width=10)
        text_c(ld, (490, 140), "JÁ-FUI EXPRESS", F(130), fill=YEL, stroke=6)
        text_c(ld, (490, 300), "ENTREGA EM 3 SEGUNDOS.\n*CONSULTE OS BAIRROS DISPONÍVEIS", F(48, "comic"), fill=WHT)
        logo = logo.resize((int(980 * min(k, 1.1)), int(420 * min(k, 1.1))))
        logo = logo.rotate(-4, expand=True)
        img.paste(logo, (int(540 - logo.width / 2), int(170 - logo.height / 2 + 80)), logo)
    draw_balloons(img, t, bs)
    return img


say(0.2, 2.8, "li", "E SE TU DESSE O PAPO DE ENTREGA INSTANTÂNEA, HEIN?", 600, 420, tail=(180, 340), maxw=760)
say(6.4, 9.3, "ed", "É O PAPO! VOU SER O ELON MUSK DE REALENGO, RAPAZIADA!", 560, 900, tail=(-170, 200), style="shout", maxw=620)
say(9.6, 12.8, "li", "PRIMEIRO DEVOLVE MEU DINHEIRO, ELON DA SHOPEE.", 640, 450, tail=(140, 320), maxw=700)
sfx(2.8, "bulb")
sfx(3.2, "cash")
sfx(9.4, "scratch")


# ================================================================ CENA 07
@scene(13.0, "funk")
def s07(t, S):
    bs = S["balloons"]
    if t < 3.8:
        pose, ex = "phone", "starry" if t > 2.0 else "normal"
    elif t < 6.3:
        pose, ex = "up", "happy"
    elif t < 8.2:
        pose, ex = "strain", "strain"
    elif t < 11.8:
        pose, ex = "down", "deflated" if t > 9.8 else "panic"
    else:
        pose, ex = "down", "deflated"
    img = salon_scene(t, bs, ex, pose, "suspicious" if t > 8.0 else "normal", li_look=-1)
    if 3.8 <= t < 6.3:
        speed_lines(img, 270, 1000, 40, YEL, seed=9, inner=560)
    for t0 in (6.4, 7.0, 7.6):
        fizzle(img, t, t0, 330, 950)
    if 6.3 <= t < 8.2:
        img = camera(img, 1.05, 400, 960, shake=6, t=t)
    if t >= 11.8:  # silêncio constrangedor
        img = camera(img, 1.0)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, W, 200), fill=BLK)
        d.rectangle((0, H - 200, W, H), fill=BLK)
        sfx_text(img, "cri... cri...", 540, 1780, 90, t, 11.9, fill=WHT, rot=0, stroke=4, dur=1.2)
    draw_balloons(img, t, bs)
    return img


say(0.3, 3.8, "phone", "PRECISO ENTREGAR UM DOCUMENTO NA BARRA DA TIJUCA. PAGO DUZENTOS REAIS.", 560, 400, tail=(-120, 330), style="phone", maxw=800)
say(3.9, 6.3, "ed", "AGORA FOI, RAPAZIADA! PRIMEIRO CONTRATO CORPORATIVO!", 450, 380, tail=(-160, 300), style="shout", maxw=680)
say(8.2, 9.8, "li", "PERA... TU NUNCA PISOU NA BARRA?", 720, 520, tail=(80, 240))
say(9.8, 11.8, "ed", "JÁ PASSEI PERTINHO... NO GOOGLE MAPS.", 400, 520, tail=(-110, 300), maxw=640)
sfx(0.1, "ping")
sfx(3.9, "fanfare")
sfx(6.4, "fizzle")
sfx(7.0, "fizzle")
sfx(7.6, "fizzle")
sfx(11.9, "cricket")


# ================================================================ CENA 08
@scene(13.0, "bus")
def s08(t, S):
    bs = S["balloons"]
    img = Image.new("RGB", (W, H), (230, 220, 190))
    d = ImageDraw.Draw(img)
    # janelas com paisagem passando
    for k in range(3):
        x0 = 40 + k * 350
        d.rectangle((x0, 260, x0 + 320, 700), fill=(130, 200, 240), outline=BLK, width=8)
        off = (t * 900 + k * 350) % 700
        for j in range(3):
            bx = x0 + 320 - ((off + j * 260) % 700)
            if x0 < bx < x0 + 300:
                d.rectangle((bx, 480, min(bx + 120, x0 + 316), 700), fill=(230, 160, 120), outline=BLK, width=4)
    overlay_ht(img, (180, 170, 140), 100, 24, 6, (0, 700, W, H))
    for x in (180, 540, 900):  # barras
        d.rectangle((x - 12, 0, x + 12, 1500), fill=(220, 200, 60), outline=BLK, width=5)
    d.rectangle((0, 160, W, 190), fill=(220, 200, 60), outline=BLK, width=5)
    rnd = random.Random(21)
    sway = math.sin(t * 3) * 14
    for i in range(9):  # multidão
        x = rnd.randint(-80, W + 80)
        y = rnd.randint(1200, 1500)
        col = rnd.choice([(120, 90, 160), (60, 120, 90), (200, 100, 80), (90, 90, 110), (160, 130, 60)])
        d.ellipse((x - 110 + sway, y - 620, x + 110 + sway, y - 390), fill=(150 + rnd.randint(0, 80), 110 + rnd.randint(0, 60), 80), outline=BLK, width=7)
        d.rounded_rectangle((x - 170 + sway, y - 400, x + 170 + sway, y + 500), radius=70, fill=col, outline=BLK, width=7)
    ex = "deflated"
    if speaking(bs, "ed", t):
        ex = "smug" if t > 7.2 else "deflated"
    L = human("ed", ex, "down", speaking(bs, "ed", t), t, look=1, sweat=True)
    place(img, L, 470 + sway, 1900, 1.05, sx=0.82)
    # passageiros espremendo
    for x in (150, 820):
        d.rounded_rectangle((x - 160 + sway, 1100, x + 160 + sway, 2100), radius=80, fill=(80, 80, 130), outline=BLK, width=8)
    # banco + senhora
    d.rounded_rectangle((640, 1480, 1080, 1700), radius=30, fill=(60, 110, 170), outline=BLK, width=8)
    S_ = human("senhora", "suspicious" if t < 5.6 else "normal", "down", speaking(bs, "sen", t), t, look=-1)
    place(img, S_, 870, 1960, 0.95, flip=True)
    if 0.2 <= t < 1.7:
        pass
    if t >= 9.2:  # interface de videogame
        tt = t - 9.2
        k = back(tt / 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((0, 0, W, H), fill=(0, 0, 20, 130))
        bw = 960 * min(1, k)
        d.rectangle((540 - bw / 2, 700, 540 + bw / 2, 1180), fill=(20, 20, 40), outline=(90, 255, 140), width=10)
        if tt > 0.25:
            text_c(d, (540, 800), "NOVO DESTINO DESBLOQUEADO!", F(64), fill=(90, 255, 140))
            text_c(d, (540, 960), "BARRA DA TIJUCA", F(130), fill=YEL, stroke=6)
            d.rectangle((140, 1080, 940, 1120), outline=WHT, width=4)
            d.rectangle((144, 1084, 144 + 792 * clamp((tt - 0.4) / 1.2), 1116), fill=(90, 255, 140))
    draw_balloons(img, t, bs)
    return img


say(0.2, 1.8, "nar", "LILLY EMPRESTOU A PASSAGEM.", 540, 120, style="caption", fs=50)
say(1.8, 4.4, "sen", "UÉ, TU NÃO É AQUELE SUPER-HERÓI QUE SOME NO PUF?", 640, 400, tail=(200, 760), maxw=760)
say(4.4, 5.6, "ed", "SOU EU MESMO, TIA.", 300, 560, tail=(120, 400), fs=70)
say(5.6, 7.4, "sen", "E TÁ FAZENDO O QUÊ NESSE BUSÃO LOTADO?", 680, 460, tail=(170, 700))
say(7.4, 9.1, "ed", "ATUALIZANDO O MAPA, TIA.", 360, 560, tail=(80, 400))
sfx(9.2, "levelup")


# ================================================================ CENA 09
@lru_cache(None)
def bg_barra():
    img = grad_bg((120, 200, 250), (220, 240, 255))
    d = ImageDraw.Draw(img)
    for i, (x, h_) in enumerate([(40, 900), (260, 1100), (520, 950), (760, 1200)]):
        d.rectangle((x, 1300 - h_, x + 220, 1300), fill=(110, 170, 210), outline=BLK, width=7)
        for y in range(1300 - h_ + 30, 1290, 60):
            d.line([(x + 10, y), (x + 210, y)], fill=(200, 235, 255), width=6)
    d.rectangle((0, 1300, W, 1500), fill=(40, 120, 200), outline=BLK, width=6)
    overlay_ht(img, (20, 80, 160), 120, 20, 5, (0, 1300, W, 1500))
    d.rectangle((0, 1500, W, H), fill=(245, 215, 140), outline=BLK, width=6)
    overlay_ht(img, (210, 170, 90), 120, 20, 5, (0, 1500, W, H))
    for px in (120, 960):
        d.line([(px, 1700), (px + 30, 1150)], fill=(120, 80, 40), width=34)
        for a in range(6):
            ang = a * math.pi / 3 + 0.3
            d.line([(px + 30, 1150), (px + 30 + 190 * math.cos(ang), 1150 + 110 * math.sin(ang) - 40)], fill=(50, 150, 60), width=26)
    return img


@scene(13.0, "funk")
def s09(t, S):
    bs = S["balloons"]
    img = bg_barra().copy()
    if t < 1.6:
        C = human("cliente", "happy", "down", False, t, look=-1)
        place(img, C, 820, 1880, 0.95, flip=True)
        L = human("ed", "happy", "give", False, t, look=1)
        place(img, L, 330, 1880, 1.0)
        d = ImageDraw.Draw(img)
        d.rectangle((560, 1300, 700, 1400), fill=(230, 210, 160), outline=BLK, width=5)
        d.polygon([(560, 1300), (630, 1350), (700, 1300)], outline=BLK, fill=(220, 200, 150), width=4)
    elif t < 7.0:
        L = human("ed", "happy" if t < 5.4 else "shock", "up2" if t < 5.4 else "phonefront", False, t)
        hop = abs(math.sin(t * 9)) * 60 if t < 5.4 else 0
        place(img, L, 540, 1880 - hop, 1.05)
        if t < 5.4:
            rnd = random.Random(int(t * 6))
            d = ImageDraw.Draw(img)
            for i in range(40):
                x = rnd.randint(0, W)
                y = rnd.randint(0, H)
                d.rectangle((x, y, x + 22, y + 12), fill=rnd.choice([YEL, RED, MAG, BLU, (60, 200, 90)]))
    else:
        L = human("ed", "cry", "kneel", speaking(bs, "ed", t), t, tear=clamp((t - 7.0) / 2))
        place(img, L, 540, 1880, 1.05)
        speed_lines(img, 540, 1100, 40, (40, 60, 120), seed=4, inner=650)
    notif(img, t, 1.6, "PIX RECEBIDO", "R$ 200,00 — TRANSFERÊNCIA CONFIRMADA", 140, (40, 160, 90)) if 1.6 <= t < 5.4 else None
    if 5.4 <= t < 7.4:
        notif(img, t, 5.4, "AVISO DO BANCO", "SALDO UTILIZADO PARA COBRIR O CHEQUE ESPECIAL. DISPONÍVEL: R$ 0,00", 140, RED)
    if t >= 11.0:
        img = camera(img, lerp(1.0, 0.85, ease((t - 11) / 2)) if False else 1.0)
    draw_balloons(img, t, bs)
    return img


say(7.5, 11.6, "ed", "NEM O TELETRANSPORTE É MAIS RÁPIDO QUE ESSE BANCO, MERMÃO! QUE ISSO!", 540, 420, tail=(0, 360), style="shout", maxw=760)
sfx(1.6, "pix")
sfx(1.9, "cash")
sfx(5.4, "scratch")
sfx(5.5, "bankfail")
sfx(7.0, "thud")
sfx(11.6, "trombone")


# ================================================================ CENA 10
@scene(19.0, "novela")
def s10(t, S):
    bs = S["balloons"]
    if t < 2.2:
        img = Image.new("RGB", (W, H), (245, 170, 200))
        overlay_ht(img, (220, 110, 160), 120, 24, 6)
        hand_holding(img, 380, 1250)

        def chat(d, x, y, w, h, tt):
            d.rectangle((x, y, x + w, y + 140), fill=MAG)
            d.text((x + 40, y + 35), "LILLY <3", font=F(70), fill=WHT)
            if tt > 0.3:
                d.rounded_rectangle((x + 30, y + 200, x + w - 30, y + 520), radius=30, fill=(255, 220, 235), outline=BLK, width=4)
                d.multiline_text((x + 55, y + 220), "\n".join(wrap("AMOR, MARQUEI UMA CLIENTE NOVA AQUI. VEM ME AJUDAR. <3", F(46, "comic"), w - 110)), font=F(46, "comic"), fill=BLK, spacing=8)
        phone_screen(img, 270, 560, 540, 880, t, dict(fn=chat))
        return img
    # salão: emília na cadeira
    img = bg_salon().copy()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((520, 860, 860, 1300), radius=40, fill=(150, 40, 100), outline=BLK, width=8)
    em_expr = "normal"
    if t > 5.4:
        em_expr = "suspicious"
    if t > 11.9:
        em_expr = "angry"
    em = human("emilia", em_expr, "point" if t > 11.9 else "nails", speaking(bs, "em", t), t, look=-1)
    place(img, em, 690, 1660, 0.95, flip=True)
    d.rounded_rectangle((500, 1290, 880, 1400), radius=30, fill=(150, 40, 100), outline=BLK, width=8)
    li = human("lilly", "shock" if 8.0 < t < 11 else "suspicious", "hips", speaking(bs, "li", t), t, look=-1)
    place(img, li, 930, 1820, 0.95, flip=True)
    ed_ex = "happy" if t < 5.4 else ("panic")
    ed = human("ed", ed_ex, "down" if t < 11.9 else "strain", speaking(bs, "ed", t), t, look=1, sweat=t > 5.4)
    if t >= 2.2:
        place(img, ed, 260, 1880, 1.0)
    puf(img, t, 2.2, 260, 1300)
    tt = t - 2.2
    if tt < 3.2:  # câmera começa nos chinelos e sobe
        k = ease((tt - 0.6) / 2.4)
        if tt < 0.6:
            img = camera(img, 1.0)
        else:
            img = camera(img, lerp(3.0, 1.0, k), lerp(260, 540, k), lerp(1800, 960, k))
        draw_balloons(img, t, bs)
        return img
    if 5.6 <= t < 8.2:  # três olhares
        out = Image.new("RGB", (W, H), BLK)
        panels = [("lilly", "suspicious", -1, True), ("emilia", "suspicious", 1, True), ("ed", "panic", 0, False)]
        for i, (k_, ex_, lk, fl) in enumerate(panels):
            if t < 5.6 + i * 0.7:
                continue
            p = Image.new("RGB", (W - 60, 590), (245, 170, 200) if i < 2 else (60, 60, 120))
            overlay_ht(p, (220, 110, 160) if i < 2 else (30, 30, 80), 120, 20, 5)
            Lx = human(k_, ex_, "down", False, t, look=lk, sweat=(k_ == "ed"))
            place(p, Lx, p.width / 2, 2420, 4.2, flip=fl)
            frame_border(p, 10)
            out.paste(p, (30, 30 + i * 620))
        return out
    if 8.2 <= t < 10.6:  # "Amor?" / "Amor?"
        out = Image.new("RGB", (W, H), BLK)
        for i, (k_, x0) in enumerate((("emilia", 0), ("lilly", 1))):
            if i == 1 and t < 9.4:
                continue
            p = Image.new("RGB", (510, 1840), (245, 170, 200))
            overlay_ht(p, (220, 110, 160), 120, 20, 5)
            speed_lines(p, 255, 1100, 30, (220, 110, 160), seed=i, inner=380)
            Lx = human(k_, "shock", "down", speaking(bs, "em" if i == 0 else "li", t), t, look=-1)
            place(p, Lx, 255, 2700, 2.6, flip=True)
            frame_border(p, 10)
            out.paste(p, (25 + x0 * 520, 40))
        draw_balloons(out, t, bs)
        return out
    if 10.6 <= t < 12.0:  # close extremo desesperado
        img2 = Image.new("RGB", (W, H), (60, 40, 90))
        speed_lines(img2, 540, 900, 70, (30, 20, 50), seed=2, inner=520)
        Lx = human("ed", "panic", "down", False, t, look=0, sweat=True)
        z = lerp(3.0, 3.6, (t - 10.6) / 1.4)
        place(img2, Lx, 540, 960 + 750 * z * 0.98 - 250 * z, z)
        img2 = camera(img2, 1.0, shake=8, t=t)
        return img2
    if 15.8 <= t < 18.4 or t >= 18.4:  # olha para a câmera
        img2 = Image.new("RGB", (W, H), (230, 200, 90))
        overlay_ht(img2, (200, 150, 40), 120, 24, 7, grad=True)
        Lx = human("ed", "panic" if t < 17.0 else "deflated", "down", speaking(bs, "ed", t), t, look=0, sweat=True)
        place(img2, Lx, 540, 2560, 2.4)
        draw_balloons(img2, t, bs)
        if t >= 18.4:  # congela
            g = ImageOps.grayscale(img2).convert("RGB")
            img2 = Image.blend(g, Image.new("RGB", (W, H), (190, 150, 90)), 0.35)
            overlay_ht(img2, BLK, 60, 16, 4)
            if t < 18.55:
                img2 = Image.blend(img2, Image.new("RGB", (W, H), WHT), 0.7)
        return img2
    if t >= 12.0:
        img = camera(img, 1.25, 640, 900)
    draw_balloons(img, t, bs)
    return img


say(2.9, 5.4, "nar", "MAS QUEM ERA A CLIENTE NOVA...?", 540, 160, style="caption", fs=52)
say(8.3, 10.6, "em", "AMOR?", 280, 260, tail=(0, 200), fs=90)
say(9.4, 10.6, "li", "AMOR?", 800, 260, tail=(0, 200), fs=90)
say(12.3, 15.7, "em", "PENSA BEM PRA ONDE TU VAI METER O PÉ, PORQUE EU CONHEÇO TODOS OS LUGAR QUE TU CONHECE.", 540, 330, tail=(140, 360), maxw=860, fs=56)
say(15.9, 18.4, "ed", "FODEU, PAI. VOU TER QUE CONHECER OUTRO PAÍS.", 540, 300, tail=(0, 260), maxw=760, fs=64)
sfx(0.1, "ping")
sfx(2.2, "puf")
sfx(5.4, "novela")
sfx(8.3, "sting")
sfx(9.4, "sting")
sfx(10.6, "heartbeat")
sfx(11.9, "fizzle")
sfx(18.4, "novela")


# ================================================================ CENA 11
@scene(6.0, "none")
def s11(t, S):
    img = Image.new("RGB", (W, H), RED)
    overlay_ht(img, (140, 20, 30), 150, 30, 10, grad=True)
    d = ImageDraw.Draw(img)
    k = back(t / 0.35)
    f = F(int(250 * max(0.05, min(1.1, k))))
    text_c(d, (W / 2 + 14, 760 + 14), "CONTINUA...", f, fill=BLK, stroke=14)
    text_c(d, (W / 2, 760), "CONTINUA...", f, fill=YEL, stroke=14)
    if t > 1.0:
        d.rectangle((70, 1080, 1010, 1520), fill=WHT, outline=BLK, width=8)
        text_c(d, (W / 2, 1150), "PRÓXIMO EPISÓDIO:", F(64), fill=RED)
        text_c(d, (W / 2, 1340), "CAPÍTULO 02\nO HOMEM QUE TENTOU\nFUGIR PARA O PARAGUAI", F(78), fill=BLK)
    return img


sfx(0.0, "hit")
sfx(1.0, "bankding")
sfx(1.8, "siren")

# tempos absolutos
_t = 0.0
for S in SCENES:
    S["start"] = _t
    _t += S["dur"]
TOTAL = _t
for si, S in enumerate(SCENES):
    for bi, b in enumerate(S["balloons"]):
        v = VOZ.get(f"{si}:{bi}")
        if v:
            b["vdur"], b["vfile"] = v["dur"], os.path.join(HERE, v["file"])


def render(gt):
    for S in SCENES:
        if S["start"] <= gt < S["start"] + S["dur"]:
            img = S["draw"](gt - S["start"], S)
            return finish(img)
    return finish(SCENES[-1]["draw"](SCENES[-1]["dur"] - 0.01, SCENES[-1]))
