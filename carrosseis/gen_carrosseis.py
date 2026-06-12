# -*- coding: utf-8 -*-
"""
Atlas Clínico — gerador dos 3 carrosséis (4 slides cada) da Especialidade Pet.
Renderiza em 2x (2160x2700) e reduz para 1080x1350 para traços nítidos.
"""
import os, math
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1080 * S, 1350 * S
FONT_DIR = r"C:\Users\Administrador\AppData\Roaming\Claude\local-agent-mode-sessions\skills-plugin\d2003a25-707b-4836-813b-78efff31a91e\88c228b8-8d32-4476-89a8-3ef9c2acd4f6\skills\canvas-design\canvas-fonts"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)))

CREAM  = (244, 238, 225)
CREAM2 = (238, 230, 213)
INK    = (23, 47, 41)      # verde-tinta profundo
INK_SOFT = (58, 84, 76)
CORAL  = (217, 104, 70)
SAGE   = (158, 178, 158)
GOLD   = (197, 158, 95)

_fc = {}
def F(name, size):
    key = (name, int(size * S))
    if key not in _fc:
        _fc[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), int(size * S))
    return _fc[key]

GLOOCK   = "Gloock-Regular.ttf"
CRIM_I   = "CrimsonPro-Italic.ttf"
CRIM     = "CrimsonPro-Regular.ttf"
WORK     = "WorkSans-Regular.ttf"
WORK_B   = "WorkSans-Bold.ttf"
MONO     = "IBMPlexMono-Regular.ttf"

def px(v): return int(round(v * S))

def grain(img, strength=14):
    noise = Image.effect_noise((W, H), 36).convert("L")
    overlay = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(img, overlay, strength / 255.0)

def tracked(d, xy, s, font, fill, tracking=0.0, anchor="la"):
    """Texto com espaçamento entre letras (tracking em unidades de design)."""
    t = tracking * S
    widths = [font.getlength(c) for c in s]
    total = sum(widths) + t * (len(s) - 1 if len(s) > 1 else 0)
    x, y = xy
    if anchor[0] == "m": x -= total / 2
    elif anchor[0] == "r": x -= total
    for c, w in zip(s, widths):
        d.text((x, y), c, font=font, fill=fill, anchor="l" + anchor[1])
        x += w + t
    return total

def wrap(s, font, maxw_px):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= maxw_px or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def draw_wrapped(d, xy, s, font, fill, maxw, leading, anchor_x="l"):
    lines = wrap(s, font, px(maxw))
    x, y = xy
    for ln in lines:
        a = {"l": "la", "m": "ma", "r": "ra"}[anchor_x]
        d.text((x, y), ln, font=font, fill=fill, anchor=a)
        y += px(leading)
    return y

def chrome(d, fg, page, total, vol_label, footer_right, accent):
    lw = max(2, int(1.1 * S))
    d.rectangle([px(34), px(34), W - px(34), H - px(34)], outline=fg, width=lw)
    # ticks de canto
    for cx, cy, dx, dy in [(34,34,1,1),(1046,34,-1,1),(34,1316,1,-1),(1046,1316,-1,-1)]:
        d.line([px(cx), px(cy + 14*dy), px(cx), px(cy + 26*dy)], fill=fg, width=lw)
        d.line([px(cx + 14*dx), px(cy), px(cx + 26*dx), px(cy)], fill=fg, width=lw)
    # cabeçalho
    tracked(d, (px(72), px(66)), "ESPECIALIDADE PET · CLÍNICA VETERINÁRIA", F(MONO, 13.5), fg, tracking=2.4)
    tracked(d, (px(1008), px(66)), f"N.º {page:02d}/{total:02d}", F(MONO, 13.5), accent, tracking=2.4, anchor="ra")
    d.line([px(72), px(96), px(1008), px(96)], fill=fg, width=max(1, S//2 + 1))
    # rodapé
    d.line([px(72), px(1252), px(1008), px(1252)], fill=fg, width=max(1, S//2 + 1))
    tracked(d, (px(72), px(1272)), vol_label, F(MONO, 13), fg, tracking=2.2)
    tracked(d, (px(1008), px(1272)), footer_right, F(MONO, 13), fg, tracking=2.2, anchor="ra")

def paw(d, cx, cy, r, fill):
    """Pegada: almofada central + 4 dedos."""
    cx, cy, r = px(cx), px(cy), px(r)
    d.ellipse([cx - r*0.78, cy - r*0.18, cx + r*0.78, cy + r*0.95], fill=fill)
    toe = r * 0.34
    for ang, dist in [(-58, 1.02), (-20, 1.12), (20, 1.12), (58, 1.02)]:
        a = math.radians(ang - 90)
        tx, ty = cx + math.cos(a) * r * dist, cy + math.sin(a) * r * dist + r*0.18
        d.ellipse([tx - toe, ty - toe*1.25, tx + toe, ty + toe*1.25], fill=fill)

def cat_icon(d, cx, cy, r, fg, lw):
    cx, cy, r = px(cx), px(cy), px(r)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fg, width=lw)
    # orelhas
    for sgn in (-1, 1):
        bx = cx + sgn * r * 0.62
        ax = cx + sgn * r * 0.16
        d.line([ax, cy - r * 0.985 + (r*0.0), bx + sgn*r*0.18, cy - r * 1.55], fill=fg, width=lw)
        d.line([bx + sgn*r*0.18, cy - r * 1.55, cx + sgn * r * 0.92, cy - r * 0.40], fill=fg, width=lw)
    # olhos serenos (arcos fechados)
    for sgn in (-1, 1):
        ex = cx + sgn * r * 0.42
        d.arc([ex - r*0.20, cy - r*0.26, ex + r*0.20, cy + r*0.06], 20, 160, fill=fg, width=lw)
    # nariz
    d.polygon([(cx - r*0.10, cy + r*0.22), (cx + r*0.10, cy + r*0.22), (cx, cy + r*0.38)], fill=fg)
    # bigodes
    for sgn in (-1, 1):
        for k, dy in enumerate((-0.06, 0.12, 0.30)):
            x0 = cx + sgn * r * 0.55
            y0 = cy + r * (0.18 + dy * 0.6)
            d.line([x0, y0, x0 + sgn * r * 0.75, cy + r * (dy)], fill=fg, width=lw)

def dog_icon(d, cx, cy, r, fg, lw):
    cx, cy, r = px(cx), px(cy), px(r)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fg, width=lw)
    # orelhas caídas (preenchidas, queda suave)
    for sgn in (-1, 1):
        d.polygon([(cx + sgn*r*0.42, cy - r*0.90), (cx + sgn*r*0.78, cy - r*0.78),
                   (cx + sgn*r*1.12, cy - r*0.28), (cx + sgn*r*0.92, cy + r*0.18),
                   (cx + sgn*r*0.66, cy - r*0.10)], fill=fg)
    # olhos
    for sgn in (-1, 1):
        ex = cx + sgn * r * 0.38
        d.arc([ex - r*0.17, cy - r*0.26, ex + r*0.17, cy + r*0.02], 20, 160, fill=fg, width=lw)
    # focinho
    d.ellipse([cx - r*0.12, cy + r*0.20, cx + r*0.12, cy + r*0.40], fill=fg)
    d.arc([cx - r*0.28, cy + r*0.34, cx + r*0.28, cy + r*0.70], 40, 140, fill=fg, width=lw)

def ecg(d, x0, x1, y, fg, lw, beats=(0.5,), amp=46, dot=None):
    """Linha de pulso com batimentos nas frações indicadas."""
    pts = [(px(x0), px(y))]
    span = x1 - x0
    for b in beats:
        bx = x0 + span * b
        pts += [(px(bx - 26), px(y)), (px(bx - 16), px(y + 12)),
                (px(bx - 6), px(y - amp)), (px(bx + 6), px(y + amp * 0.55)),
                (px(bx + 14), px(y)), ]
    pts.append((px(x1), px(y)))
    d.line(pts, fill=fg, width=lw, joint="curve")
    if dot is not None and beats:
        bx = x0 + span * beats[0]
        r = px(5)
        d.ellipse([px(bx - 6) - r, px(y - amp) - r, px(bx - 6) + r, px(y - amp) + r], fill=dot)

def pill(d, cx, cy, text_s, font, fg, bg=None, pad_x=34, pad_y=16, lw=3):
    tw = font.getlength(text_s) + 2.4 * S * (len(text_s) - 1)
    w = tw + px(pad_x * 2); h = px(pad_y * 2) + font.size
    box = [px(cx) - w/2, px(cy) - h/2, px(cx) + w/2, px(cy) + h/2]
    if bg: d.rounded_rectangle(box, radius=h/2, fill=bg)
    else:  d.rounded_rectangle(box, radius=h/2, outline=fg, width=lw)
    tracked(d, (px(cx), (box[1]+box[3])/2 ), text_s, font, fg if not bg else CREAM, tracking=2.4, anchor="mm")

def base(bg):
    img = Image.new("RGB", (W, H), bg)
    return img, ImageDraw.Draw(img)

def lw_thin():  return max(2, int(1.3 * S))
def lw_med():   return max(3, int(2.2 * S))

def save(img, folder, name):
    img = grain(img, 12)
    img = img.resize((1080, 1350), Image.LANCZOS)
    path = os.path.join(OUT, folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "PNG")
    print("ok", path)

# ----------------------------------------------------------------------------
# CARROSSEL 01 — A DOR SILENCIOSA (páginas escuras)
# ----------------------------------------------------------------------------
C1 = "carrossel-01-a-dor-silenciosa"
VOL1 = "DOSSIÊ CLÍNICO · VOL. 01"

def c1_s1():
    img, d = base(INK)
    chrome(d, CREAM2, 1, 4, VOL1, "ARRASTE →", CORAL)
    # eclipse: gato que se esconde
    cx, cy, r = 540, 462, 228
    d.ellipse([px(cx-r), px(cy-r), px(cx+r), px(cy+r)], outline=CREAM2, width=lw_med())
    # disco que oculta (mesma cor do fundo, deslocado)
    d.ellipse([px(cx-r+92), px(cy-r-36), px(cx+r+92), px(cy+r-36)], fill=INK)
    d.arc([px(cx-r+92), px(cy-r-36), px(cx+r+92), px(cy+r-36)], 95, 250, fill=INK_SOFT, width=lw_thin())
    # orelhas discretas no topo do círculo
    for sgn in (-1, 1):
        a0 = math.radians(-90 + sgn * 26); a1 = math.radians(-90 + sgn * 8)
        x0, y0 = cx + math.cos(a0)*r, cy + math.sin(a0)*r
        x1, y1 = cx + math.cos(a1)*r, cy + math.sin(a1)*r
        tipx = cx + math.cos(math.radians(-90 + sgn*17)) * (r*1.15)
        tipy = cy + math.sin(math.radians(-90 + sgn*17)) * (r*1.15)
        d.line([px(x0), px(y0), px(tipx), px(tipy)], fill=CREAM2, width=lw_med())
        d.line([px(tipx), px(tipy), px(x1), px(y1)], fill=CREAM2, width=lw_med())
    tracked(d, (px(540), px(160)), "REGISTRO DE OBSERVAÇÃO — COMPORTAMENTO", F(MONO, 13.5), SAGE, tracking=3.0, anchor="ma")
    # linha de pulso quase plana
    ecg(d, 110, 970, 755, CREAM2, lw_thin(), beats=(0.78,), amp=26, dot=CORAL)
    tracked(d, (px(110), px(778)), "SINAIS QUASE IMPERCEPTÍVEIS", F(MONO, 12.5), SAGE, tracking=2.6)
    # título
    d.text((px(96), px(845)), "A dor", font=F(GLOOCK, 104), fill=CREAM)
    d.text((px(96), px(965)), "silenciosa.", font=F(GLOOCK, 104), fill=CREAM)
    d.line([px(100), px(1108), px(360), px(1108)], fill=CORAL, width=lw_med())
    draw_wrapped(d, (px(96), px(1130)), "Por instinto, cães e gatos escondem o que sentem. Aprenda a ler os quatro sinais de cada um.",
                 F(CRIM_I, 30), CREAM2, 720, 40)
    save(img, C1, "slide-01-capa.png")

def c1_signs(page, species, subtitle, icon_fn, entries, fname):
    img, d = base(INK)
    chrome(d, CREAM2, page, 4, VOL1, "ARRASTE →", CORAL)
    tracked(d, (px(96), px(150)), f"REGISTRO {page:02d} — SINAIS DE DOR", F(MONO, 13), SAGE, tracking=2.8)
    d.text((px(96), px(186)), species, font=F(GLOOCK, 78), fill=CREAM)
    d.text((px(96), px(290)), subtitle, font=F(CRIM_I, 31), fill=SAGE)
    icon_fn(d, 880, 235, 72, CREAM2, lw_med())
    y = 392
    for i, (title, desc) in enumerate(entries, 1):
        d.line([px(96), px(y), px(984), px(y)], fill=INK_SOFT, width=lw_thin())
        tracked(d, (px(96), px(y + 30)), f"{i:02d}", F(MONO, 30), CORAL, tracking=1.0)
        d.text((px(196), px(y + 26)), title, font=F(WORK_B, 29), fill=CREAM)
        draw_wrapped(d, (px(196), px(y + 76)), desc, F(WORK, 22.5), CREAM2, 760, 31)
        y += 208
    d.line([px(96), px(y), px(984), px(y)], fill=INK_SOFT, width=lw_thin())
    save(img, C1, fname)

def c1_s4():
    img, d = base(INK)
    chrome(d, CREAM2, 4, 4, VOL1, "@ESPECIALIDADEPET", CORAL)
    # pulso que volta a bater
    ecg(d, 110, 970, 300, CREAM2, lw_thin(), beats=(0.22, 0.5, 0.78), amp=44, dot=CORAL)
    tracked(d, (px(540), px(380)), "CONCLUSÃO DO DOSSIÊ", F(MONO, 13.5), SAGE, tracking=3.0, anchor="ma")
    d.text((px(540), px(470)), "Mudança de", font=F(GLOOCK, 84), fill=CREAM, anchor="ma")
    d.text((px(540), px(575)), "comportamento", font=F(GLOOCK, 84), fill=CREAM, anchor="ma")
    d.text((px(540), px(688)), "é sintoma.", font=F(CRIM_I, 76), fill=CORAL, anchor="ma")
    draw_wrapped(d, (px(540), px(830)), "Você conhece seu pet melhor do que ninguém. Se algo nesta lista soou familiar, não espere piorar.",
                 F(CRIM_I, 29), CREAM2, 700, 40, anchor_x="m")
    pill(d, 540, 1010, "AGENDE UMA AVALIAÇÃO", F(WORK_B, 24), CORAL)
    # pegadas caminhando para fora
    for i, (xx, yy, rr) in enumerate([(420, 1130, 16), (510, 1158, 18), (606, 1132, 20)]):
        paw(d, xx, yy, rr, (CREAM2 if i % 2 == 0 else CORAL))
    save(img, C1, "slide-04-cta.png")

# ----------------------------------------------------------------------------
# CARROSSEL 02 — ARQUIVO DE CURIOSIDADES (páginas claras)
# ----------------------------------------------------------------------------
C2 = "carrossel-02-curiosidades"
VOL2 = "ARQUIVO DE CURIOSIDADES · VOL. 02"

def c2_s1():
    img, d = base(CREAM)
    chrome(d, INK, 1, 4, VOL2, "ARRASTE →", CORAL)
    tracked(d, (px(540), px(150)), "FATOS CLÍNICOS VERIFICADOS — CÃES & GATOS", F(MONO, 13.5), INK_SOFT, tracking=3.0, anchor="ma")
    # numeral-espécime com marcas de registro (prancha de catálogo)
    d.text((px(540), px(205)), "04", font=F(GLOOCK, 330), fill=CORAL, anchor="ma")
    for mx, my, dx, dy in [(330, 222, 1, 1), (750, 222, -1, 1), (330, 566, 1, -1), (750, 566, -1, -1)]:
        d.line([px(mx), px(my), px(mx + 30*dx), px(my)], fill=INK, width=lw_thin())
        d.line([px(mx), px(my), px(mx), px(my + 30*dy)], fill=INK, width=lw_thin())
    tracked(d, (px(540), px(620)), "FATOS", F(MONO, 22), INK, tracking=14.0, anchor="ma")
    d.text((px(540), px(700)), "Parece mentira.", font=F(GLOOCK, 88), fill=INK, anchor="ma")
    d.text((px(540), px(810)), "É fisiologia.", font=F(CRIM_I, 80), fill=CORAL, anchor="ma")
    d.line([px(420), px(950), px(660), px(950)], fill=INK, width=lw_thin())
    draw_wrapped(d, (px(540), px(985)), "Quatro curiosidades sobre cães e gatos que a medicina veterinária leva muito a sério.",
                 F(CRIM_I, 30), INK_SOFT, 640, 40, anchor_x="m")
    paw(d, 540, 1130, 17, INK)
    save(img, C2, "slide-01-capa.png")

def c2_fact(page, kicker, icon_side_fn, headline_lines, body, extra_label, extra, fname):
    img, d = base(CREAM)
    chrome(d, INK, page, 4, VOL2, "ARRASTE →" if page < 4 else "@ESPECIALIDADEPET", CORAL)
    tracked(d, (px(96), px(150)), kicker, F(MONO, 13), INK_SOFT, tracking=2.8)
    icon_side_fn(d)
    y = 660
    for ln, fnt, col in headline_lines:
        d.text((px(96), px(y)), ln, font=fnt, fill=col)
        y += int(fnt.size / S * 1.18)
    y += 18
    y = draw_wrapped(d, (px(96), px(y)), body, F(WORK, 24), INK_SOFT, 860, 35) / S
    # cartão "E MAIS"
    by = 1060
    d.rectangle([px(96), px(by), px(984), px(by + 130)], outline=INK, width=lw_thin())
    tracked(d, (px(126), px(by + 26)), extra_label, F(MONO, 13), CORAL, tracking=2.6)
    draw_wrapped(d, (px(126), px(by + 58)), extra, F(CRIM_I, 25), INK, 800, 33)
    save(img, C2, fname)

def c2_s2_visual(d):
    # ondas de ronronado: arcos concêntricos saindo de um gato à esquerda
    cat_icon(d, 230, 390, 88, INK, lw_med())
    for i, rr in enumerate(range(150, 480, 55)):
        col = CORAL if i % 3 == 1 else INK
        d.arc([px(230 - rr), px(390 - rr), px(230 + rr), px(390 + rr)], -35, 50, fill=col, width=lw_thin())
    tracked(d, (px(870), px(330)), "25–150 Hz", F(MONO, 21), CORAL, tracking=2.0, anchor="ma")
    tracked(d, (px(870), px(368)), "FREQUÊNCIA DO RONRONADO", F(MONO, 11.5), INK_SOFT, tracking=2.0, anchor="ma")

def c2_s3_visual(d):
    # impressão nasal: anéis tracejados concêntricos
    cx, cy = 540, 400
    for i, rr in enumerate(range(46, 230, 26)):
        col = CORAL if i == 3 else INK
        steps = 26 + i * 4
        for k in range(steps):
            if k % 3 == 0: continue
            a0 = 360 / steps * k + i * 7
            d.arc([px(cx - rr), px(cy - rr*0.86), px(cx + rr), px(cy + rr*0.86)], a0, a0 + 360/steps - 4, fill=col, width=lw_thin())
    d.ellipse([px(cx - 14), px(cy - 12), px(cx + 14), px(cy + 12)], fill=INK)
    tracked(d, (px(540), px(602)), "FIG. 03 — PADRÃO NASAL ÚNICO", F(MONO, 11.5), INK_SOFT, tracking=2.2, anchor="ma")

def c2_s4_visual(d):
    # duas pegadas espécime: esquerda e direita
    for cx, rot_lbl, col in [(390, "ESQ.", INK), (690, "DIR.", CORAL)]:
        d.ellipse([px(cx - 130), px(270 - 130), px(cx + 130), px(270 + 130)], outline=INK, width=lw_thin())
        paw(d, cx, 262, 52, col)
        tracked(d, (px(cx), px(430)), rot_lbl, F(MONO, 14), INK_SOFT, tracking=3.0, anchor="ma")
    tracked(d, (px(540), px(560)), "FIG. 04 — LATERALIDADE OBSERVADA", F(MONO, 11.5), INK_SOFT, tracking=2.2, anchor="ma")

# ----------------------------------------------------------------------------
# CARROSSEL 03 — PROTOCOLO DE PREVENÇÃO
# ----------------------------------------------------------------------------
C3 = "carrossel-03-prevencao"
VOL3 = "PROTOCOLO DE PREVENÇÃO · VOL. 03"

def c3_s1():
    img, d = base(CREAM)
    chrome(d, INK, 1, 4, VOL3, "ARRASTE →", CORAL)
    tracked(d, (px(540), px(150)), "ESTUDO DO TEMPO — LONGEVIDADE COMPARADA", F(MONO, 13.5), INK_SOFT, tracking=3.0, anchor="ma")
    # anéis de tempo: externo (1 marca = você), interno (7 marcas = ele)
    cx, cy = 540, 470
    R1, R2 = 250, 168
    d.ellipse([px(cx-R1), px(cy-R1), px(cx+R1), px(cy+R1)], outline=INK, width=lw_med())
    d.ellipse([px(cx-R2), px(cy-R2), px(cx+R2), px(cy+R2)], outline=CORAL, width=lw_med())
    # marca única no anel externo
    a = math.radians(-90)
    d.line([px(cx + math.cos(a)*(R1-16)), px(cy + math.sin(a)*(R1-16)),
            px(cx + math.cos(a)*(R1+16)), px(cy + math.sin(a)*(R1+16))], fill=INK, width=lw_med())
    # sete marcas no anel interno
    for k in range(7):
        a = math.radians(-90 + k * (360/7))
        d.line([px(cx + math.cos(a)*(R2-14)), px(cy + math.sin(a)*(R2-14)),
                px(cx + math.cos(a)*(R2+14)), px(cy + math.sin(a)*(R2+14))], fill=CORAL, width=lw_med())
    paw(d, cx, cy - 6, 26, INK)
    tracked(d, (px(cx), px(cy + R1 + 28)), "1 VOLTA SUA  ·  7 VOLTAS DELE", F(MONO, 13), INK_SOFT, tracking=2.6, anchor="ma")
    d.text((px(540), px(818)), "Um ano seu.", font=F(GLOOCK, 86), fill=INK, anchor="ma")
    d.text((px(540), px(925)), "Até sete dele.", font=F(GLOOCK, 86), fill=CORAL, anchor="ma")
    draw_wrapped(d, (px(540), px(1062)), "Cães e gatos envelhecem em outra velocidade. Por isso o check-up anual não é exagero — é proporção.",
                 F(CRIM_I, 30), INK_SOFT, 700, 40, anchor_x="m")
    save(img, C3, "slide-01-capa.png")

def c3_s2():
    img, d = base(CREAM)
    chrome(d, INK, 2, 4, VOL3, "ARRASTE →", CORAL)
    tracked(d, (px(96), px(150)), "REGISTRO 02 — SAÚDE BUCAL", F(MONO, 13), INK_SOFT, tracking=2.8)
    # numeral espécime 8/10 com fileira de dentes
    d.text((px(96), px(205)), "8", font=F(GLOOCK, 230), fill=CORAL)
    d.text((px(255), px(330)), "em cada 10", font=F(CRIM_I, 52), fill=INK)
    # fileira de 10 dentes (rounded squares com raízes)
    y0 = 530
    for i in range(10):
        x0 = 102 + i * 89
        filled = i < 8
        col = CORAL if filled else None
        box = [px(x0), px(y0), px(x0 + 62), px(y0 + 56)]
        if filled:
            d.rounded_rectangle(box, radius=px(16), fill=CORAL)
        else:
            d.rounded_rectangle(box, radius=px(16), outline=INK, width=lw_thin())
        for rx in (x0 + 12, x0 + 38):
            rbox = [px(rx), px(y0 + 52), px(rx + 12), px(y0 + 84)]
            if filled: d.rounded_rectangle(rbox, radius=px(6), fill=CORAL)
            else:      d.rounded_rectangle(rbox, radius=px(6), outline=INK, width=lw_thin())
    tracked(d, (px(96), px(648)), "FIG. 02 — INCIDÊNCIA DE DOENÇA PERIODONTAL AOS 3 ANOS", F(MONO, 11.5), INK_SOFT, tracking=2.0)
    d.text((px(96), px(722)), "A doença mais comum", font=F(GLOOCK, 56), fill=INK)
    d.text((px(96), px(795)), "passa despercebida.", font=F(GLOOCK, 56), fill=INK)
    draw_wrapped(d, (px(96), px(890)),
                 "Aos 3 anos de idade, a maioria dos cães e gatos já apresenta doença periodontal. E ela não fica só na boca: as bactérias da gengiva podem alcançar coração e rins.",
                 F(WORK, 24), INK_SOFT, 860, 35)
    by = 1060
    d.rectangle([px(96), px(by), px(984), px(by + 130)], outline=INK, width=lw_thin())
    tracked(d, (px(126), px(by + 26)), "O QUE MUDA O NÚMERO:", F(MONO, 13), CORAL, tracking=2.6)
    draw_wrapped(d, (px(126), px(by + 58)), "Escovação em casa + avaliação odontológica no check-up anual.", F(CRIM_I, 25), INK, 800, 33)
    save(img, C3, "slide-02-bucal.png")

def c3_s3():
    img, d = base(CREAM)
    chrome(d, INK, 3, 4, VOL3, "ARRASTE →", CORAL)
    tracked(d, (px(96), px(150)), "REGISTRO 03 — CONDIÇÃO CORPORAL", F(MONO, 13), INK_SOFT, tracking=2.8)
    # balança clássica: coluna, travessão inclinado, pratos pendurados
    cx, cy = 540, 230
    ang = math.radians(7)
    L = 300
    x0, y0 = cx - math.cos(ang)*L, cy + math.sin(ang)*L
    x1, y1 = cx + math.cos(ang)*L, cy - math.sin(ang)*L
    d.line([px(cx), px(cy), px(cx), px(cy + 250)], fill=INK, width=lw_med())          # coluna
    d.line([px(cx - 70), px(cy + 250), px(cx + 70), px(cy + 250)], fill=INK, width=lw_med())  # base
    d.line([px(x0), px(y0), px(x1), px(y1)], fill=INK, width=lw_med())                # travessão
    d.ellipse([px(cx - 8), px(cy - 8), px(cx + 8), px(cy + 8)], fill=CORAL)           # pivô
    # prato esquerdo (mais pesado, desce) com pegada
    d.line([px(x0), px(y0), px(x0), px(y0 + 56)], fill=INK, width=lw_thin())
    d.arc([px(x0 - 78), px(y0 - 22), px(x0 + 78), px(y0 + 134)], 0, 180, fill=CORAL, width=lw_med())
    paw(d, x0, y0 + 86, 24, CORAL)
    # prato direito (peso ideal, sobe)
    d.line([px(x1), px(y1), px(x1), px(y1 + 56)], fill=INK, width=lw_thin())
    d.arc([px(x1 - 62), px(y1 - 6), px(x1 + 62), px(y1 + 118)], 0, 180, fill=INK, width=lw_thin())
    tracked(d, (px(x1), px(y1 + 86)), "IDEAL", F(MONO, 12), INK_SOFT, tracking=2.0, anchor="ma")
    tracked(d, (px(cx), px(cy + 295)), "FIG. 03 — O PESO QUE A BALANÇA NÃO MOSTRA SOZINHA", F(MONO, 11.5), INK_SOFT, tracking=2.0, anchor="ma")
    d.text((px(96), px(640)), "Mais da metade dos pets", font=F(GLOOCK, 56), fill=INK)
    d.text((px(96), px(713)), "está acima do peso.", font=F(GLOOCK, 56), fill=CORAL)
    draw_wrapped(d, (px(96), px(815)),
                 "E quase nenhum tutor percebe. O excesso de peso sobrecarrega articulações, favorece diabetes e pode encurtar a vida em mais de 2 anos.",
                 F(WORK, 24), INK_SOFT, 860, 35)
    by = 1010
    d.rectangle([px(96), px(by), px(984), px(by + 175)], outline=INK, width=lw_thin())
    tracked(d, (px(126), px(by + 26)), "TESTE RÁPIDO EM CASA:", F(MONO, 13), CORAL, tracking=2.6)
    draw_wrapped(d, (px(126), px(by + 58)),
                 "Você consegue sentir as costelas do seu pet com um toque leve, sem apertar? Se precisa procurar, é hora de uma avaliação nutricional.",
                 F(CRIM_I, 25), INK, 800, 33)
    save(img, C3, "slide-03-peso.png")

def c3_s4():
    img, d = base(INK)
    chrome(d, CREAM2, 4, 4, VOL3, "@ESPECIALIDADEPET", CORAL)
    tracked(d, (px(540), px(150)), "PROTOCOLO ANUAL — CÃES & GATOS", F(MONO, 13.5), SAGE, tracking=3.0, anchor="ma")
    d.text((px(540), px(205)), "Prevenir é dar", font=F(GLOOCK, 76), fill=CREAM, anchor="ma")
    d.text((px(540), px(300)), "mais tempo.", font=F(CRIM_I, 72), fill=CORAL, anchor="ma")
    items = [
        ("Vacinas e vermifugação em dia", "o básico que evita o grave"),
        ("Check-up anual com exames de sangue", "doenças silenciosas aparecem antes dos sintomas"),
        ("Avaliação odontológica", "a boca conta a história do corpo todo"),
        ("A partir dos 7 anos: a cada 6 meses", "na velocidade deles, 6 meses são anos"),
    ]
    y = 455
    for title, sub in items:
        bx = 116
        d.rectangle([px(bx), px(y + 6), px(bx + 34), px(y + 40)], outline=CORAL, width=lw_thin())
        d.line([px(bx + 8), px(y + 22), px(bx + 15), px(y + 32)], fill=CORAL, width=lw_med())
        d.line([px(bx + 15), px(y + 32), px(bx + 27), px(y + 12)], fill=CORAL, width=lw_med())
        d.text((px(bx + 64), px(y)), title, font=F(WORK_B, 27), fill=CREAM)
        d.text((px(bx + 64), px(y + 42)), sub, font=F(CRIM_I, 23), fill=SAGE)
        y += 132
        if title != items[-1][0]:
            d.line([px(116), px(y - 36), px(964), px(y - 36)], fill=INK_SOFT, width=lw_thin())
    pill(d, 540, 1075, "AGENDE O CHECK-UP", F(WORK_B, 24), CREAM, bg=CORAL)
    tracked(d, (px(540), px(1158)), "QUEM AMA, MONITORA.", F(MONO, 13), SAGE, tracking=3.2, anchor="ma")
    save(img, C3, "slide-04-protocolo.png")

# ----------------------------------------------------------------------------
if __name__ == "__main__":
    c1_s1()
    c1_signs(2, "Gatos:", "os mestres do disfarce.", cat_icon, [
        ("Some da rotina", "Esconder-se em lugares incomuns é um dos sinais mais precoces de dor ou doença."),
        ("Para de se cuidar", "Pelo opaco ou embaraçado: a autolimpeza é a primeira coisa que a dor interrompe."),
        ("Dorme encolhido", "Gato com dor evita se esticar e adota posturas rígidas, sempre na mesma posição."),
        ("Reage mal ao toque", "Agressividade súbita durante o carinho costuma ser dor — não “mau humor”."),
    ], "slide-02-gatos.png")
    c1_signs(3, "Cães:", "a alegria que disfarça.", dog_icon, [
        ("Lambe sempre o mesmo ponto", "Lambedura insistente sobre uma articulação costuma indicar dor localizada."),
        ("Ofega em repouso", "Respiração ofegante sem calor e sem exercício é sinal de alerta."),
        ("Evita escadas e sofá", "Relutância em pular ou subir sugere dor articular — comum e tratável."),
        ("Muda a postura", "Sentar “de lado”, costas arqueadas ou cabeça baixa merecem avaliação."),
    ], "slide-03-caes.png")
    c1_s4()

    c2_s1()
    c2_fact(2, "FATO 01 — FELINOS · ACÚSTICA TERAPÊUTICA", c2_s2_visual,
            [("O ronronar também", F(GLOOCK, 56), INK), ("é remédio.", F(GLOOCK, 56), CORAL)],
            "Gatos ronronam numa faixa de frequência associada, em estudos, a estímulo de regeneração óssea e alívio de dor. Por isso muitos ronronam até doentes: é autorregulação.",
            "E MAIS:", "Gatos não sentem sabor doce — a espécie perdeu o receptor na língua.",
            "slide-02-ronronar.png")
    c2_fact(3, "FATO 02 — CANINOS · IDENTIFICAÇÃO E OLFATO", c2_s3_visual,
            [("O focinho é uma", F(GLOOCK, 56), INK), ("impressão digital.", F(GLOOCK, 56), CORAL)],
            "O padrão de sulcos do nariz canino é único de cada indivíduo — e esse mesmo nariz percebe alterações sutis no corpo humano, como variações de glicemia.",
            "E MAIS:", "O olfato canino é dezenas de milhares de vezes mais sensível que o nosso.",
            "slide-03-focinho.png")
    c2_fact(4, "FATO 03 — AMBOS · LATERALIDADE", c2_s4_visual,
            [("Eles também têm", F(GLOOCK, 56), INK), ("“mão” dominante.", F(GLOOCK, 56), CORAL)],
            "Estudos de comportamento mostram preferência de pata em cães e gatos — observável em qual pata seu pet usa primeiro para descer um degrau ou alcançar um brinquedo.",
            "SALVE ESTE POST:", "E siga @especialidadepet para mais ciência do dia a dia pet.",
            "slide-04-lateralidade.png")

    c3_s1(); c3_s2(); c3_s3(); c3_s4()
    print("12 slides gerados.")
