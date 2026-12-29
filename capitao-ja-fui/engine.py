"""Motor genérico: lê universo/herois/<id>/bible.json + epNN.json e monta o motion comic.
Uso: python3 engine.py <id_heroi> <n_episodio> [--sheet arquivo.png]"""
import json, math, os, random, sys, wave, subprocess
from functools import lru_cache
from lib import *
import ep01 as E1  # reaproveita cenários do episódio 01

ROOT = os.path.join(HERE, "universo", "herois")
POSX = {"L": 270, "C": 540, "R": 810}
FEET = 1860


def say_dur(text):
    return clamp(1.1 + 0.058 * len(text), 1.5, 5.5)


# ================================================================ cenários
def plate(img, text):
    d = ImageDraw.Draw(img)
    f = F(110)
    while f.getlength(text) > 820 and f.size > 50:
        f = F(f.size - 6)
    d.rounded_rectangle((60, 100, 1020, 430), radius=30, fill=RED, outline=BLK, width=9)
    text_c(d, (540, 265), "\n".join(wrap(text, f, 880)), f, fill=YEL, stroke=5)


def props(d, kind, rnd):
    if kind == "balcao":
        d.rectangle((0, 1250, W, 1560), fill=(170, 110, 70), outline=BLK, width=8)
        d.rectangle((0, 1250, W, 1290), fill=(200, 140, 90), outline=BLK, width=6)
    elif kind == "prateleira":
        for y in (520, 760):
            d.rectangle((560, y, 1040, y + 22), fill=(140, 90, 60), outline=BLK, width=5)
            for k in range(8):
                x = 580 + k * 56
                h_ = rnd.randint(70, 150)
                d.rounded_rectangle((x, y - h_, x + 44, y), radius=8, fill=rnd.choice([MAG, YEL, (150, 220, 210), WHT, (200, 150, 240), (120, 200, 120), RED]), outline=BLK, width=4)
    elif kind == "janela":
        d.rectangle((90, 380, 430, 760), fill=(170, 220, 250), outline=BLK, width=8)
        d.line([(260, 380), (260, 760)], fill=BLK, width=7)
        d.line([(90, 570), (430, 570)], fill=BLK, width=7)
    elif kind == "poster":
        d.rectangle((640, 380, 960, 700), fill=YEL, outline=BLK, width=7)
        d.ellipse((720, 450, 880, 610), fill=RED, outline=BLK, width=6)
    elif kind == "cadeiras":
        for x in (120, 360, 600, 840):
            d.rectangle((x, 1150, x + 150, 1190), fill=(60, 110, 170), outline=BLK, width=6)
            d.rectangle((x, 1000, x + 30, 1190), fill=(60, 110, 170), outline=BLK, width=6)
    elif kind == "tv":
        d.rectangle((600, 380, 1000, 640), fill=BLK, outline=(90, 90, 90), width=10)
        d.rectangle((625, 405, 975, 615), fill=(80, 160, 90))
    elif kind == "senha":
        d.rectangle((640, 400, 1000, 600), fill=BLK, outline=BLK, width=6)
        d.text((680, 420), "SENHA\n 666", font=F(80), fill=(255, 60, 60))
    elif kind == "grade":
        for x in range(60, W, 70):
            d.rectangle((x, 300, x + 18, 1300), fill=(110, 110, 120), outline=BLK, width=4)
    elif kind == "garrafas":
        for k in range(10):
            x = 560 + k * 48
            d.rectangle((x, 640, x + 30, 760), fill=rnd.choice([(60, 140, 60), (150, 90, 40), (200, 200, 220)]), outline=BLK, width=4)
            d.rectangle((x + 9, 600, x + 21, 640), fill=BLK)


LOCAIS = {
    # parede, retícula, piso, objetos
    "escritorio": ((200, 210, 220), (150, 160, 180), (120, 120, 130), ["janela", "poster", "balcao"]),
    "bar": ((200, 120, 70), (150, 80, 40), (110, 70, 50), ["garrafas", "tv", "balcao"]),
    "hospital": ((200, 235, 225), (150, 200, 190), (210, 210, 210), ["senha", "cadeiras"]),
    "banco": ((210, 200, 170), (170, 160, 120), (150, 140, 120), ["senha", "balcao", "cadeiras"]),
    "mercado": ((240, 230, 200), (210, 190, 140), (200, 200, 200), ["prateleira", "balcao"]),
    "delegacia": ((170, 180, 150), (120, 130, 100), (120, 120, 110), ["grade", "poster"]),
}


@lru_cache(None)
def bg_interior(nome):
    wall, ht, floor, ps = LOCAIS[nome]
    img = Image.new("RGB", (W, H), wall)
    overlay_ht(img, ht, 120, 24, 6, (0, 0, W, 1350))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1350, W, H), fill=floor, outline=BLK, width=8)
    for y in range(1400, H, 90):
        d.line([(0, y), (W, y)], fill=mix(floor, BLK, 0.25), width=5)
    rnd = random.Random(len(nome))
    for p in ps:
        props(d, p, rnd)
    return img


@lru_cache(None)
def bg_rua(praca=False):
    img = grad_bg((120, 190, 240), (230, 240, 250))
    d = ImageDraw.Draw(img)
    rnd = random.Random(9 if praca else 3)
    x = -20
    while x < W:
        w_, h_ = rnd.randint(150, 240), rnd.randint(500, 900)
        y = 1420 - h_
        d.rectangle((x, y, x + w_, 1420), fill=rnd.choice([(240, 160, 120), (120, 190, 200), (240, 210, 120), (200, 140, 180), (170, 200, 140)]), outline=BLK, width=6)
        for wy in range(y + 40, 1380, 120):
            for wx in range(x + 25, x + w_ - 50, 80):
                d.rectangle((wx, wy, wx + 42, wy + 55), fill=(80, 70, 100), outline=BLK, width=4)
        x += w_
    for k in range(3):
        y0 = 500 + k * 40
        d.line([(0, y0), (360, y0 + 60), (720, y0 + 20), (1080, y0 + 70)], fill=BLK, width=4, joint="curve")
    d.rectangle((0, 1420, W, H), fill=(150, 150, 150), outline=BLK, width=8)
    overlay_ht(img, (100, 100, 100), 110, 20, 5, (0, 1420, W, H))
    if praca:
        for px in (160, 920):
            d.rectangle((px - 25, 900, px + 25, 1500), fill=(120, 80, 40), outline=BLK, width=6)
            d.ellipse((px - 200, 620, px + 200, 1000), fill=(60, 150, 70), outline=BLK, width=7)
        d.rectangle((380, 1500, 700, 1540), fill=(150, 100, 60), outline=BLK, width=6)
    return img


@lru_cache(None)
def bg_onibus():
    img = Image.new("RGB", (W, H), (230, 220, 190))
    d = ImageDraw.Draw(img)
    for k in range(3):
        x0 = 40 + k * 350
        d.rectangle((x0, 260, x0 + 320, 700), fill=(130, 200, 240), outline=BLK, width=8)
    overlay_ht(img, (180, 170, 140), 100, 24, 6, (0, 700, W, H))
    for x in (180, 540, 900):
        d.rectangle((x - 12, 0, x + 12, 1500), fill=(220, 200, 60), outline=BLK, width=5)
    d.rectangle((0, 160, W, 190), fill=(220, 200, 60), outline=BLK, width=5)
    return img


def background(local):
    if local == "laje":
        return E1.bg_realengo().copy()
    if local == "quarto":
        return E1.bg_room().copy()
    if local == "salao":
        img = E1.bg_salon().copy()
        E1.salon_table(img, laptop=False)
        return img
    if local == "lanchonete":
        return E1.bg_lanches().copy()
    if local == "praia":
        return E1.bg_barra().copy()
    if local == "onibus":
        return bg_onibus().copy()
    if local in ("rua", "praca"):
        return bg_rua(local == "praca").copy()
    if local in LOCAIS:
        return bg_interior(local).copy()
    return bg_rua().copy()


# ================================================================ compilação do roteiro
class Ep:
    def __init__(self, hero, n):
        self.dir = os.path.join(ROOT, hero)
        self.bible = json.load(open(os.path.join(self.dir, "bible.json")))
        self.ep = json.load(open(os.path.join(self.dir, f"ep{n:02d}.json")))
        self.cast = {}
        for cid, c in self.bible["cast"].items():
            register(cid, c.get("visual", {}))
            self.cast[cid] = c
            if c.get("heroi"):
                self.hero = cid
        self.hero = getattr(self, "hero", next(iter(self.cast)))
        self.scenes = [self.title_scene()] + [self.compile(s) for s in self.ep["cenas"]] + [self.end_scene()]
        t = 0
        for S in self.scenes:
            S["start"] = t
            t += S["dur"]
        self.total = t

    # ---------------------------------------------- abertura / encerramento
    def title_scene(self):
        hv = STY[self.hero]

        def draw(t, S):
            img = rays_bg(tuple(hv.get("cape_color", hv["top"])), mix(tuple(hv["top"]), WHT, 0.2), W / 2, 760, 20, t * 0.25)
            overlay_ht(img, BLK, 70, 26, 8)
            d = ImageDraw.Draw(img)
            serie = self.bible["serie"].upper()
            k = back(t / 0.35)
            f = F(int(200 * max(0.05, min(1.1, k))))
            while f.getlength(serie) > 980 and f.size > 60:
                f = F(f.size - 8)
            lines = serie if f.getlength(serie) <= 980 else serie.replace(" ", "\n", 1)
            text_c(d, (W / 2 + 12, 560 + 12), lines, f, fill=BLK, stroke=12)
            text_c(d, (W / 2, 560), lines, f, fill=YEL, stroke=12)
            if t > 0.8:
                d.rectangle((70, 880, 1010, 1180), fill=WHT, outline=BLK, width=8)
                text_c(d, (W / 2, 940), f"EPISÓDIO {self.ep['n']:02d}", F(70), fill=RED)
                tl = "\n".join(wrap(self.ep["titulo"].upper(), F(72), 860))
                text_c(d, (W / 2, 1080), tl, F(72), fill=BLK)
            if t > 0.4:
                place(img, human(self.hero, "smug", "hips", False, t), W / 2, H + 250, 1.15)
            return img
        return dict(dur=5.0, music="epic", draw=draw, balloons=[], sfx=[(0, "hit", 1), (0.05, "fanfare", 1)], blips=[])

    def end_scene(self):
        def draw(t, S):
            img = Image.new("RGB", (W, H), RED)
            overlay_ht(img, (140, 20, 30), 150, 30, 10, grad=True)
            d = ImageDraw.Draw(img)
            k = back(t / 0.35)
            f = F(int(250 * max(0.05, min(1.1, k))))
            text_c(d, (W / 2 + 14, 760 + 14), "CONTINUA...", f, fill=BLK, stroke=14)
            text_c(d, (W / 2, 760), "CONTINUA...", f, fill=YEL, stroke=14)
            if t > 1.0 and self.ep.get("proximo"):
                d.rectangle((70, 1080, 1010, 1560), fill=WHT, outline=BLK, width=8)
                text_c(d, (W / 2, 1150), "PRÓXIMO EPISÓDIO:", F(64), fill=RED)
                text_c(d, (W / 2, 1360), "\n".join(wrap(self.ep["proximo"].upper(), F(76), 860)), F(76), fill=BLK)
            return img
        return dict(dur=5.5, music="none", draw=draw, balloons=[], sfx=[(0, "hit", 1), (1.0, "bankding", 1), (1.8, "siren", 1)], blips=[])

    # ---------------------------------------------- cena do roteiro
    def compile(self, sc):
        shot = sc.get("shot", "wide")
        elenco = [dict(e) for e in sc.get("elenco", []) if e.get("id") in STY]
        if shot == "wide" or shot == "fantasia":
            used = [e.get("pos") for e in elenco]
            free = [p for p in ("L", "R", "C") if p not in used]
            for e in elenco:
                if e.get("pos") not in POSX:
                    e["pos"] = free.pop(0) if free else "C"
        state0 = {e["id"]: dict(pos=e.get("pos", "C"), pose=e.get("pose", "down"), expr=e.get("expr", "normal"), vis=True) for e in elenco}
        changes, balloons, fx, sfx, blips = [], [], [], [], []
        t = 0.4
        slot = 0
        beats = sc.get("beats", [])
        for i, b in enumerate(beats):
            if "fala" in b:
                who, text = b["fala"], str(b.get("texto", "")).strip()
                if not text:
                    continue
                d = say_dur(text)
                for k in ("expr", "pose"):
                    if b.get(k) and who in state0:
                        changes.append((t, who, k, b[k]))
                nxt = beats[i + 1] if i + 1 < len(beats) else {}
                extra = say_dur(str(nxt.get("texto", ""))) * 0.9 if "fala" in nxt and nxt.get("fala") != who else 0
                balloons.append(dict(t0=t, t1=t + d + extra, who=who, text=text.upper(), slot=slot % 2,
                                     style="phone" if who == "telefone" else ("shout" if b.get("estilo") == "grito" else "speech")))
                slot += 1
                if who != "telefone" or True:
                    blips.append((t, d, who, text))
                t += d
            elif "narrador" in b:
                text = str(b["narrador"]).upper()
                d = say_dur(text)
                balloons.append(dict(t0=t, t1=t + d + 0.8, who="nar", text=text, slot=-1, style="caption"))
                blips.append((t, d, "nar", text))
                t += d
            elif "muda" in b:
                for k in ("expr", "pose"):
                    if b.get(k) and b["muda"] in state0:
                        changes.append((t, b["muda"], k, b[k]))
                t += 0.6
            elif "puf" in b:
                who = b["puf"]
                ac = b.get("acao", "some")
                if who in state0:
                    if ac == "aparece":
                        if not any(c[1] == who and c[2] == "vis" for c in changes) and state0[who]["vis"]:
                            state0[who]["vis"] = False
                        changes.append((t + 0.05, who, "vis", True))
                    else:
                        changes.append((t + 0.15, who, "vis", False))
                fx.append(dict(t=t, kind="puf", who=who, word=str(b.get("palavra", "PUF!"))[:8]))
                sfx.append((t, "puf", 1))
                t += 0.9
            elif "falha" in b:
                fx.append(dict(t=t, kind="falha", who=b["falha"]))
                sfx.append((t, "fizzle", 1))
                t += 0.6
            elif "notificacao" in b:
                n = b["notificacao"]
                ttl, body = (n + ["", ""])[:2] if isinstance(n, list) else (str(n), "")
                red = b.get("cor") == "vermelho"
                fx.append(dict(t=t, t1=t + 3.0, kind="notif", title=str(ttl).upper(), body=str(body).upper(), red=red))
                sfx.append((t, "bankfail" if red else "pix", 1))
                t += 3.0
            elif "som" in b:
                sfx.append((t, b["som"], 1))
                t += 0.3
            elif "onomatopeia" in b:
                fx.append(dict(t=t, kind="ono", text=str(b["onomatopeia"]).upper()[:14]))
                sfx.append((t, "hit", 1))
                t += 1.0
            elif "conquista" in b:
                fx.append(dict(t=t, t1=t + 3.0, kind="game", text=str(b["conquista"]).upper()))
                sfx.append((t, "levelup", 1))
                t += 3.0
            elif "pausa" in b:
                try:
                    p = float(b["pausa"])
                except Exception:
                    p = 1.0
                fx.append(dict(t=t, t1=t + p, kind="pausa"))
                sfx.append((t, "cricket", 0.7))
                t += clamp(p, 0.4, 3.0)
            elif "zoom" in b:
                fx.append(dict(t=t, kind="zoom", who=b["zoom"]))
                sfx.append((t, "zoom", 1))
                t += 0.7
            elif "congela" in b:
                fx.append(dict(t=t, kind="freeze"))
                sfx.append((t, "novela", 1))
                t += 1.6
        dur = t + 0.5
        S = dict(sc=sc, shot=shot, dur=dur, music=sc.get("musica", "funk"), state0=state0, changes=sorted(changes, key=lambda c: c[0]),
                 balloons=balloons, fx=fx, sfx=sfx, blips=blips)
        S["draw"] = self.draw_scene
        return S

    # ---------------------------------------------- desenho
    def state_at(self, S, t):
        st = {k: dict(v) for k, v in S["state0"].items()}
        for (tc, who, k, v) in S["changes"]:
            if tc <= t:
                st[who][k] = v
        return st

    def speaking(self, S, who, t):
        for b in S["balloons"]:
            if b["who"] == who and b["t0"] + 0.1 <= t < b["t0"] + 0.15 + len(b["text"]) * 0.045:
                return True
        return False

    def char_xy(self, S, who):
        st = S["state0"].get(who)
        if not st:
            return 540, 1000
        if S["shot"] in ("close",):
            return 540, 900
        return POSX.get(st["pos"], 540), 1150

    def draw_scene(self, t, S):
        freeze = next((f for f in S["fx"] if f["kind"] == "freeze"), None)
        if freeze and t > freeze["t"]:
            img = self.draw_scene_raw(freeze["t"], S)
            g = ImageOps.grayscale(img).convert("RGB")
            img = Image.blend(g, Image.new("RGB", (W, H), (190, 150, 90)), 0.35)
            overlay_ht(img, BLK, 60, 16, 4)
            if t < freeze["t"] + 0.15:
                img = Image.blend(img, Image.new("RGB", (W, H), WHT), 0.7)
            return img
        return self.draw_scene_raw(t, S)

    def draw_scene_raw(self, t, S):
        sc, shot = S["sc"], S["shot"]
        st = self.state_at(S, t)
        img = None
        if shot in ("wide", "fantasia"):
            if shot == "wide":
                img = background(sc.get("local", "rua"))
            else:
                img = rays_bg((240, 200, 70), (250, 225, 110), W / 2, 1100, 24, t * 0.4)
                overlay_ht(img, (220, 160, 40), 100, 26, 7)
            if sc.get("placa") or sc.get("local") == "lanchonete":
                plate(img, str(sc.get("placa") or "LANCHONETE").upper())
            order = sorted(st.items(), key=lambda kv: {"C": 0, "L": 1, "R": 1}.get(kv[1]["pos"], 1))
            for cid, s in order:
                if not s["vis"]:
                    continue
                x = POSX.get(s["pos"], 540)
                if sc.get("local") == "onibus":
                    x += math.sin(t * 3) * 12
                L = human(cid, s["expr"], s["pose"], self.speaking(S, cid, t), t + x, look=(-1 if s["pos"] == "R" else 1), sweat=s["expr"] in ("panic",))
                place(img, L, x, FEET, 0.86 if len(st) >= 3 else 1.0, flip=(s["pos"] == "R"))
            if shot == "fantasia" and sc.get("chuva"):
                self.rain(img, t, sc["chuva"])
        elif shot == "close":
            cid = next(iter(st), self.hero)
            s = st.get(cid, dict(expr="normal", pose="down", vis=True))
            col = tuple(sc.get("cor") or mix(tuple(STY[cid]["top"]), BLK, 0.45))
            img = rays_bg(col, mix(col, WHT, 0.15), W / 2, 900, 22, t * 0.15)
            overlay_ht(img, mix(col, BLK, 0.4), 120, 24, 7, grad=True)
            if s["vis"]:
                L = human(cid, s["expr"], s["pose"], self.speaking(S, cid, t), t, sweat=s["expr"] == "panic", tear=clamp(t / 2.5) if s["expr"] == "cry" else 0)
                place(img, L, 540, 2700, 2.6)
        elif shot == "split":
            ids = list(st)[:3]
            img = Image.new("RGB", (W, H), BLK)
            if len(ids) <= 2:
                for i, cid in enumerate(ids):
                    s = st[cid]
                    p = Image.new("RGB", (510, 1840), mix(tuple(STY[cid]["top"]), WHT, 0.35))
                    overlay_ht(p, mix(tuple(STY[cid]["top"]), BLK, 0.2), 120, 20, 5)
                    speed_lines(p, 255, 1100, 30, mix(tuple(STY[cid]["top"]), BLK, 0.3), seed=i, inner=380)
                    L = human(cid, s["expr"], s["pose"], self.speaking(S, cid, t), t, look=(1 if i == 0 else -1))
                    place(p, L, 255, 2700, 2.6, flip=(i == 1))
                    frame_border(p, 10)
                    img.paste(p, (25 + i * 520, 40))
            else:
                for i, cid in enumerate(ids):
                    s = st[cid]
                    p = Image.new("RGB", (W - 60, 590), mix(tuple(STY[cid]["top"]), WHT, 0.35))
                    overlay_ht(p, mix(tuple(STY[cid]["top"]), BLK, 0.2), 120, 20, 5)
                    L = human(cid, s["expr"], s["pose"], self.speaking(S, cid, t), t)
                    place(p, L, p.width / 2, 1900, 2.2)
                    frame_border(p, 10)
                    img.paste(p, (30, 30 + i * 620))
        elif shot == "celular":
            tela = sc.get("tela", {"tipo": "chamada", "de": "DESCONHECIDO"})
            img = rays_bg((60, 110, 170), (80, 140, 200), W / 2, 900, 24, t * 0.3)
            overlay_ht(img, (30, 70, 120), 120, 24, 6)
            sk = STY[self.hero]["skin"]
            sh = math.sin(t * 60) * 8 if tela.get("tipo") == "chamada" and t < 2.5 else 0
            E1.hand_holding(img, 380 + sh, 1230, sk)
            E1.phone_screen(img, 270 + sh, 600, 540, 900, t, dict(fn=lambda d, x, y, w, h, tt: self.screen(d, x, y, w, h, tt, tela)))
        elif shot == "mapa":
            img = self.map_img(t, sc)
        else:
            img = background("rua")

        # efeitos por cima
        zoom = None
        for f in S["fx"]:
            k = f["kind"]
            if k == "puf":
                x, y = self.char_xy(S, f["who"])
                puf(img, t, f["t"], x, y + 100, 1.0, f.get("word", "PUF!"))
            elif k == "falha":
                x, y = self.char_xy(S, f["who"])
                fizzle(img, t, f["t"], x + 60, y - 180)
            elif k == "notif" and f["t"] <= t < f["t1"]:
                E1.notif(img, t, f["t"], f["title"][:22], f["body"], 140, RED if f["red"] else (40, 160, 90))
            elif k == "ono":
                sfx_text(img, f["text"], 540, 1000, 220 if len(f["text"]) < 8 else 150, t, f["t"], dur=1.0)
            elif k == "game" and f["t"] <= t < f["t1"]:
                self.game(img, t - f["t"], f["text"])
            elif k == "pausa" and f["t"] <= t < f["t1"]:
                d = ImageDraw.Draw(img)
                d.rectangle((0, 0, W, 180), fill=BLK)
                d.rectangle((0, H - 180, W, H), fill=BLK)
            elif k == "zoom" and t >= f["t"]:
                zoom = f
        if zoom:
            x, y = self.char_xy(S, zoom["who"])
            kz = ease((t - zoom["t"]) / 0.6)
            img = camera(img, lerp(1.0, 1.9, kz), lerp(540, x, kz), lerp(960, y - 150, kz), shake=4 * kz, t=t)
        self.balloons(img, t, S)
        return img

    def rain(self, img, t, kind):
        rnd = random.Random(5)
        d = ImageDraw.Draw(img)
        for i in range(26):
            x = rnd.randint(0, W)
            y = (rnd.randint(0, H) + t * (500 + rnd.randint(0, 300))) % (H + 200) - 100
            if kind == "dinheiro":
                d.rectangle((x, y, x + 120, y + 60), fill=(120, 200, 120), outline=BLK, width=4)
                d.text((x + 28, y + 4), "R$", font=F(44), fill=(40, 110, 40))
            else:
                d.rectangle((x, y, x + 24, y + 14), fill=rnd.choice([YEL, RED, MAG, BLU, (60, 200, 90)]))

    def game(self, img, tt, text):
        k = back(tt / 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((0, 0, W, H), fill=(0, 0, 20, 130))
        bw = 960 * min(1, k)
        d.rectangle((540 - bw / 2, 700, 540 + bw / 2, 1180), fill=(20, 20, 40), outline=(90, 255, 140), width=10)
        if tt > 0.25:
            text_c(d, (540, 790), "DESBLOQUEADO!", F(70), fill=(90, 255, 140))
            f = F(110)
            while f.getlength(text) > 880 and f.size > 50:
                f = F(f.size - 6)
            text_c(d, (540, 950), text, f, fill=YEL, stroke=5)
            d.rectangle((140, 1080, 940, 1120), outline=WHT, width=4)
            d.rectangle((144, 1084, 144 + 792 * clamp((tt - 0.4) / 1.2), 1116), fill=(90, 255, 140))

    def screen(self, d, x, y, w, h, tt, tela):
        tipo = tela.get("tipo")
        if tipo == "chat":
            d.rectangle((x, y, x + w, y + 140), fill=MAG)
            d.text((x + 40, y + 35), str(tela.get("de", "")).upper()[:14], font=F(70), fill=WHT)
            if tt > 0.3:
                lines = wrap(str(tela.get("texto", "")).upper(), F(46, "comic"), w - 110)[:8]
                d.rounded_rectangle((x + 30, y + 200, x + w - 30, y + 240 + 56 * len(lines)), radius=30, fill=(255, 220, 235), outline=BLK, width=4)
                d.multiline_text((x + 55, y + 220), "\n".join(lines), font=F(46, "comic"), fill=BLK, spacing=8)
        elif tipo == "banco":
            d.rectangle((x, y, x + w, y + 150), fill=(120, 40, 160))
            text_c(d, (x + w / 2, y + 80), "BANCO", F(80), fill=WHT)
            text_c(d, (x + w / 2, y + 300), "SALDO\nDISPONÍVEL", F(60, "comic"), fill=(90, 90, 90))
            if tt > 0.4:
                k = back((tt - 0.4) / 0.3)
                text_c(d, (x + w / 2, y + 520), str(tela.get("saldo", "R$ 0,00"))[:12], F(int(130 * min(1.1, k))), fill=RED, stroke=3)
        else:
            d.rectangle((x, y, x + w, y + h), fill=(40, 160, 90))
            text_c(d, (x + w / 2, y + 200), "CHAMADA\n" + "\n".join(wrap(str(tela.get("de", "")).upper(), F(70), w - 60)), F(70), fill=WHT, stroke=3)
            d.ellipse((x + w / 2 - 70, y + h - 230, x + w / 2 + 70, y + h - 90), fill=(60, 200, 90), outline=BLK, width=5)

    def map_img(self, t, sc):
        img = Image.new("RGB", (W, H), (140, 160, 190))
        overlay_ht(img, (100, 120, 160), 120, 24, 6)
        d = ImageDraw.Draw(img)
        d.rectangle((40, 560, 1040, 1300), fill=(180, 210, 235), outline=BLK, width=10)
        E1.map_land(d, 60, 620, 1.58)
        spots = [(520, 700), (545, 790), (340, 840), (760, 880), (1000, 770), (600, 1000), (880, 1180), (300, 700)]
        for i, n in enumerate(sc.get("pinos", [])[:8]):
            if t > 0.3 + i * 0.3:
                x, y = spots[i]
                E1.padlock(d, x - 40, y, 1.0)
                n = str(n).upper()[:14]
                d.text((x - 40 - F(40).getlength(n) / 2, y + 35), n, font=F(40), fill=WHT, stroke_width=5, stroke_fill=BLK)
        rx, ry = 420, 1110
        pulse = 30 + 14 * math.sin(t * 8)
        d.ellipse((rx - pulse * 2, ry - pulse * 2, rx + pulse * 2, ry + pulse * 2), fill=(120, 255, 120))
        d.ellipse((rx - 22, ry - 22, rx + 22, ry + 22), fill=(40, 200, 60), outline=BLK, width=5)
        d.text((rx + 40, ry - 40), str(sc.get("desbloqueado", "REALENGO")).upper()[:14], font=F(56), fill=(60, 230, 80), stroke_width=6, stroke_fill=BLK)
        return camera(img, lerp(1.0, 1.1, clamp(t / 5)), 540, 1000)

    def balloons(self, img, t, S):
        caps = 0
        for b in S["balloons"]:
            if not (b["t0"] <= t < b["t1"]):
                if b["style"] == "caption" and t >= b["t1"]:
                    pass
                continue
            if b["style"] == "caption":
                bb = dict(b, x=540, y=150 + caps * 170, tail=(0, 0), maxw=880, fs=50)
                caps += 1
            else:
                x, y = self.char_xy(S, b["who"])
                if b["who"] == "telefone":
                    x, y = 540, 1300 if S["shot"] == "celular" else 1100
                if S["shot"] == "split":
                    ids = list(S["state0"])
                    i = ids.index(b["who"]) if b["who"] in ids else 0
                    if len(ids) <= 2:
                        x, y = 280 + i * 520, 700
                    else:
                        x, y = 700, 200 + i * 620
                by = 340 if b["slot"] == 0 else 660
                if S["shot"] == "split" and len(S["state0"]) <= 2:
                    by = 260 if b["slot"] == 0 else 560
                if S["shot"] == "split" and len(S["state0"]) > 2:
                    by = y - 40
                bx = clamp(x, 330, 750)
                if S["shot"] in ("close", "celular"):
                    bx, by = 540, 260 if b["slot"] == 0 else 600
                ty = (y - 160) - by
                tx = (x - bx) * 0.8
                Lt = math.hypot(tx, ty)
                if Lt > 420:
                    tx, ty = tx * 420 / Lt, ty * 420 / Lt
                if ty < 120:
                    ty = 140
                maxw = 440 if (S["shot"] == "split" and len(S["state0"]) <= 2) else 680
                fs = 54 if len(b["text"]) < 70 else 48
                tw = balloon_tile(b["text"], b["style"], maxw, fs, (0, 0))[0].width
                bx = clamp(bx, tw / 2 + 10, W - tw / 2 - 10)
                if S["shot"] == "split" and len(S["state0"]) <= 2:
                    i0 = 0 if x < 540 else 1
                    bx = clamp(bx, i0 * 540 + tw / 2 + 5, i0 * 540 + 540 - tw / 2 - 5)
                tx = (x - bx) * 0.8
                bb = dict(b, x=bx, y=by, tail=(int(tx), int(ty)), maxw=maxw, fs=fs)
            balloon(img, t, bb)

    # ---------------------------------------------- render
    def render(self, gt):
        for S in self.scenes:
            if S["start"] <= gt < S["start"] + S["dur"]:
                return finish(S["draw"](gt - S["start"], S))
        S = self.scenes[-1]
        return finish(S["draw"](S["dur"] - 0.01, S))


# ================================================================ áudio
def build_audio(ep, out):
    import numpy as np
    import synth as Y
    N = int(ep.total * Y.SR) + Y.SR
    mixb = np.zeros(N)

    def add(t0, x, g=1.0):
        i = int(t0 * Y.SR)
        if i >= N:
            return
        x = x[: N - i]
        mixb[i:i + len(x)] += x * g
    musmap = {"fantasia": "funk", "onibus": "bus"}
    rnd = random.Random(1)
    for S in ep.scenes:
        st = S["start"]
        m = S.get("music", "none")
        m = musmap.get(m, m)
        if m in ("epic", "funk", "bus", "sad", "novela"):
            add(st, Y.music(m, S["dur"]), 0.55)
        for (t0, name, g) in S["sfx"]:
            try:
                add(st + t0, Y.S(name), g)
            except Exception:
                pass
        for (t0, d, who, text) in S.get("blips", []):
            f0 = ep.cast.get(who, {}).get("voz", 85 if who == "nar" else 170)
            try:
                f0 = float(f0)
            except Exception:
                f0 = 160
            n_syl = max(1, int(len(text) / 3.2))
            dd = min(d - 0.2, 0.25 + len(text) * 0.045)
            for k in range(n_syl):
                ts = t0 + 0.1 + k * dd / n_syl
                sd = dd / n_syl * 0.85
                f = f0 * (1 + rnd.uniform(-0.12, 0.18))
                tt_ = Y.tt(sd)
                form = rnd.choice([(700, 1200), (400, 2000), (300, 900), (500, 1700)])
                x = sum(np.sin(2 * np.pi * f * h * tt_) * (1.0 / h) * (1.5 if abs(f * h - form[0]) < 200 or abs(f * h - form[1]) < 300 else 0.4) for h in range(1, 12))
                x = Y.env(x, 0.01, 0.03) * (0.07 if who != "nar" else 0.09)
                if who == "telefone":
                    x = np.clip(x * 3, -0.08, 0.08)
                add(st + ts, x)
    mixb = mixb / (np.max(np.abs(mixb)) + 1e-9) * 0.89
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(Y.SR)
        w.writeframes((mixb * 32767).astype(np.int16).tobytes())


_EP = None


def _init(hero, n):
    global _EP
    _EP = Ep(hero, n)


def _frame(i):
    return _EP.render(i / FPS).tobytes()


def make_video(hero, n, workers=4):
    from multiprocessing import Pool
    ep = Ep(hero, n)
    outdir = os.path.join(HERE, "videos", hero)
    os.makedirs(outdir, exist_ok=True)
    wav = os.path.join(outdir, f"ep{n:02d}.wav")
    mp4 = os.path.join(outdir, f"ep{n:02d}.mp4")
    build_audio(ep, wav)
    nfr = int(ep.total * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest",
                          "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    with Pool(workers, initializer=_init, initargs=(hero, n)) as pool:
        for b in pool.imap(_frame, range(nfr), chunksize=8):
            p.stdin.write(b)
    p.stdin.close()
    p.wait()
    os.remove(wav)
    print(f"{mp4}  {ep.total:.1f}s")
    return mp4


def sheet(hero, n, out, step=None):
    ep = Ep(hero, n)
    ts = []
    for S in ep.scenes:  # 2 quadros por cena
        ts += [S["start"] + S["dur"] * 0.35, S["start"] + S["dur"] * 0.8]
    ims = [ep.render(t).resize((216, 384)) for t in ts]
    cols = 10
    rows = (len(ims) + cols - 1) // cols
    s = Image.new("RGB", (216 * cols, 384 * rows), BLK)
    for i, im in enumerate(ims):
        s.paste(im, ((i % cols) * 216, (i // cols) * 384))
    s.save(out)
    print(out, f"{ep.total:.1f}s", len(ep.scenes), "cenas")


if __name__ == "__main__":
    hero, n = sys.argv[1], int(sys.argv[2])
    if "--sheet" in sys.argv:
        sheet(hero, n, sys.argv[sys.argv.index("--sheet") + 1])
    else:
        make_video(hero, n)
