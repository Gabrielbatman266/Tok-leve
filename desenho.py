"""Personagens, cenarios, celular e objetos da Pina, desenhados em codigo (cairo). Tela 1080x1920."""
import math, random
import cairo

W, H = 1080, 1920
TAU = math.tau
OUT = '#3a1c33'
CORES = dict(amarelo='#ffd93b', coral='#ff6b57', verde='#4fd8b0', lilas='#b58cf0', creme='#fff4e0', roxo='#5a3aa8', vinho='#8d1f3a', rosa='#ff8fb3')


def rgb(c, a=1.0):
    if isinstance(c, str):
        c = CORES.get(c, c).lstrip('#')
        c = tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (*c[:3], a)


def mix(a, b, k):
    a, b = rgb(a), rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def cor(c, k, a=1.0):
    c.set_source_rgba(*rgb(k, a))


def tinta(c, fill, lw=6, out=OUT):
    if fill is not None:
        cor(c, fill); c.fill_preserve() if lw else c.fill()
    if lw:
        cor(c, out); c.set_line_width(lw); c.stroke()


def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -TAU / 4, 0); c.arc(x + w - r, y + h - r, r, 0, TAU / 4)
    c.arc(x + r, y + h - r, r, TAU / 4, TAU / 2); c.arc(x + r, y + r, r, TAU / 2, 3 * TAU / 4)
    c.close_path()


def el(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, TAU); c.restore()


def poli(c, pts, fecha=True):
    c.new_sub_path()
    for p in pts: c.line_to(*p)
    if fecha: c.close_path()


def estrela(c, x, y, r, n=5, k=.48, rot=-TAU / 4):
    poli(c, [(x + math.cos(rot + i * TAU / n / 2) * (r if i % 2 == 0 else r * k), y + math.sin(rot + i * TAU / n / 2) * (r if i % 2 == 0 else r * k)) for i in range(2 * n)])


def coracao(c, x, y, s):
    c.new_sub_path(); c.move_to(x, y + s)
    c.curve_to(x - 1.5 * s, y - .1 * s, x - .8 * s, y - 1.1 * s, x, y - .35 * s)
    c.curve_to(x + .8 * s, y - 1.1 * s, x + 1.5 * s, y - .1 * s, x, y + s); c.close_path()


def grad(c, x0, y0, x1, y1, *st):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for i, k in enumerate(st): g.add_color_stop_rgba(i / (len(st) - 1), *rgb(k) if not isinstance(k, tuple) or len(k) != 4 else k)
    c.set_source(g)


def brilho(c, x, y, r, k, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *rgb(k, a)); g.add_color_stop_rgba(1, *rgb(k, 0))
    c.set_source(g); c.rectangle(x - r, y - r, 2 * r, 2 * r); c.fill()


# ---------------------------------------------------------------- texto
def fonte(c, nome, tam):
    c.select_font_face(nome, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(tam)


def larg(c, s): return c.text_extents(s).x_advance


def caber(c, nome, s, tam, maxw):
    fonte(c, nome, tam); w = larg(c, s)
    if w > maxw: tam *= maxw / w; fonte(c, nome, tam)
    return tam


def texto(c, s, x, y, nome, tam, k, maxw=9999):
    """centrado em x, linha de base em y"""
    tam = caber(c, nome, s, tam, maxw); c.move_to(x - larg(c, s) / 2, y); cor(c, k); c.show_text(s); return tam


def titulo(c, s, x, y, tam, k='coral', rot=-.03, esc=1, maxw=980):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(esc, esc)
    tam = caber(c, 'Bowlby One', s, tam, maxw); w = larg(c, s); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for d, kk, lw in ((13, OUT, 26), (10, k, 18), (5, k, 18), (0, OUT, 16)):
        c.move_to(-w / 2, d + tam * .36); c.text_path(s); cor(c, kk); c.set_line_width(lw); c.stroke_preserve(); c.fill()
    c.move_to(-w / 2, tam * .36); c.text_path(s); cor(c, '#fffaf0'); c.fill(); c.restore()


def fita(c, s, x, y, tam, k='amarelo', rot=.025, esc=1, maxw=960):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(esc, esc)
    tam = caber(c, 'Bowlby One', s, tam, maxw - 70); w = larg(c, s) + 70; h = tam * 1.42
    r = random.Random(s); L = [(-w / 2 + r.uniform(-7, 7), -h / 2 + i * h / 6) for i in range(7)]; R = [(w / 2 + r.uniform(-7, 7), h / 2 - i * h / 6) for i in range(7)]
    c.translate(5, 8); poli(c, L + R); c.set_source_rgba(0, 0, 0, .28); c.fill(); c.translate(-5, -8)
    poli(c, L + R); cor(c, k); c.fill()
    c.move_to(-w / 2 + 35, tam * .36); cor(c, '#3a1020'); c.show_text(s); c.restore()


# ---------------------------------------------------------------- rostos
def olho(c, x, y, r, tipo, iris, lado, olha=(0, 0), pisca=0):
    if tipo == 'feliz' or tipo == 'dorme' or pisca:
        c.set_line_width(6); cor(c, OUT); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.new_sub_path(); (c.arc(x, y + 6, r * .8, TAU / 2, 0) if tipo == 'feliz' and not pisca else c.arc(x, y - 4, r * .8, .3, TAU / 2 - .3)); c.stroke(); return
    if tipo == 'amor':
        coracao(c, x, y, r * .95); tinta(c, '#ff4f6d', 4); return
    R = r * (1.18 if tipo == 'choque' else 1)
    el(c, x, y, R, R * 1.05); tinta(c, '#ffffff', 4)
    c.save(); el(c, x, y, R, R * 1.05); c.clip()
    ir = R * (.42 if tipo == 'choque' else .56 if r < 18 else .62); ox, oy = olha
    el(c, x + ox * R * .32, y + oy * R * .3 + (2 if tipo == 'triste' else 0), ir, ir); cor(c, iris); c.fill()
    el(c, x + ox * R * .32, y + oy * R * .3 + (2 if tipo == 'triste' else 0), ir * .52, ir * .52); cor(c, '#241426'); c.fill()
    el(c, x + ox * R * .32 - ir * .35, y + oy * R * .3 - ir * .4, ir * .26, ir * .26); cor(c, '#ffffff'); c.fill()
    c.restore()


def palpebra(c, x, y, r, tipo, pele, lado):
    if tipo not in ('triste', 'raiva', 'confiante'): return
    c.save(); el(c, x, y, r + 2, r * 1.05 + 2); c.clip()
    d = {'triste': (-.15, -.75), 'raiva': (-.95, -.1), 'confiante': (-.25, -.25)}[tipo]   # altura fora, dentro
    a, b = (d if lado > 0 else d[::-1]); a, b = (a, b)
    ye, yd = (y + d[1] * r, y + d[0] * r) if lado > 0 else (y + d[0] * r, y + d[1] * r)
    poli(c, [(x - r - 9, y - r - 9), (x + r + 9, y - r - 9), (x + r + 9, yd), (x - r - 9, ye)]); cor(c, pele); c.fill()
    c.move_to(x - r - 9, ye); c.line_to(x + r + 9, yd); cor(c, OUT); c.set_line_width(6); c.stroke(); c.restore()


def boca(c, x, y, w, tipo, fala=0):
    cor(c, OUT); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if fala > .12:
        h = 7 + 24 * min(1, fala) * w / 30; el(c, x, y + h * .2, w * (.62 + .15 * fala), h); tinta(c, '#7a1830', 5)
        c.save(); el(c, x, y + h * .2, w * (.6 + .15 * fala), h - 1); c.clip(); el(c, x, y + h * 1.05, w * .5, h * .55); cor(c, '#ff7d8a'); c.fill(); c.restore(); return
    if tipo in ('feliz', 'amor'):
        c.new_path(); c.arc(x, y - 5, w * .72, 0, TAU / 2); c.close_path(); tinta(c, '#8f1d36', 5)
    elif tipo == 'choque': el(c, x, y + 3, w * .36, w * .5); tinta(c, '#7a1830', 5)
    elif tipo in ('triste', 'choro'): c.new_path(); c.arc(x, y + 15, w * .55, TAU * .59, TAU * .91); c.stroke()
    elif tipo == 'raiva': rr(c, x - w * .5, y - 6, w, 17, 6); tinta(c, '#ffffff', 5); c.move_to(x - w * .45, y + 2.5); c.line_to(x + w * .45, y + 2.5); c.set_line_width(3); c.stroke()
    elif tipo == 'confiante': c.move_to(x - w * .4, y + 3); c.curve_to(x - w * .1, y + 11, x + w * .35, y + 8, x + w * .55, y - 7); c.stroke()
    else: c.new_path(); c.arc(x, y - 9, w * .55, TAU * .09, TAU * .41); c.stroke()


POSES = {  # (braco, antebraco) esquerdo e direito: 0 = para baixo, 90 = para fora, negativo = para dentro
    'normal': ((9, 3), (9, 3)), 'cima': ((118, 166), (118, 166)), 'cintura': ((42, -52), (42, -52)), 'cruzado': ((5, -99), (5, -81)),
    'aponta': ((9, 3), (88, 93)), 'apontaE': ((88, 93), (9, 3)), 'queixo': ((12, 4), (18, -158)), 'celular': ((14, -128), (14, -128)), 'maos': ((40, 120), (40, 120)),
    'triste': ((3, -6), (3, -6)), 'rosto': ((28, -165), (28, -165)), 'mostra': ((9, 3), (50, 118)), 'flor': ((9, 3), (16, -118)), 'tchau': ((9, 3), (120, 170))}


def braco(c, sx, sy, lado, a1, a2, L1, L2, esp, manga, pele, mao):
    a1, a2 = math.radians(a1), math.radians(a2)
    ex, ey = sx + lado * math.sin(a1) * L1, sy + math.cos(a1) * L1; hx, hy = ex + lado * math.sin(a2) * L2, ey + math.cos(a2) * L2
    el(c, hx, hy, mao, mao); tinta(c, pele, 5)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    fx, fy = hx - lado * math.sin(a2) * mao * .9, hy - math.cos(a2) * mao * .9
    for lw, k in ((esp + 10, OUT), (esp, manga)):
        c.move_to(sx, sy); c.line_to(ex, ey); c.line_to(fx, fy); cor(c, k); c.set_line_width(lw); c.stroke()
    return hx, hy


def pose_mix(p, q, k):
    A, B = POSES[p], POSES[q]; return tuple(tuple(A[i][j] + (B[i][j] - A[i][j]) * k for j in (0, 1)) for i in (0, 1))


def celular_mao(c, x, y, s=1):
    c.save(); c.translate(x, y); c.scale(s, s); rr(c, -21, -36, 42, 70, 9); tinta(c, '#2b2440', 5); rr(c, -14, -28, 28, 52, 4); cor(c, '#bfe3ff'); c.fill(); c.restore()


def pina(c, t, e='normal', pose=POSES['normal'], fala=0, olha=(0, 0), extra=None, roupa='#fff8f2'):
    pisca = (t * .37) % 1 > .965; bal = math.sin(t * 2.1) * 3
    cab, cab2, pele = '#b48be8', '#8a5fc9', '#fde2d2'
    # cabelo de tras
    c.new_path(); c.move_to(-94, -430); c.curve_to(-112, -330, -108 + bal, -230, -98 + bal, -188); c.curve_to(-88 + bal, -172, -60 + bal, -176, -52, -200)
    c.line_to(52, -200); c.curve_to(60 + bal, -176, 88 + bal, -172, 98 + bal, -188); c.curve_to(108 + bal, -230, 112, -330, 94, -430); c.close_path(); tinta(c, cab2, 7)
    for s in (-1, 1):
        rr(c, s * 24 - 15, -178, 30, 160, 8); tinta(c, '#33203f', 5); rr(c, s * 26 - 27, -33, 54, 34, 15); tinta(c, '#ff8fa8', 5)
    poli(c, [(-64, -222), (64, -222), (84, -152), (-84, -152)]); tinta(c, '#6b3fb5', 6)
    c.set_line_width(3); cor(c, '#4d2a8c')
    for x in (-40, -14, 14, 40): c.move_to(x * .85, -214); c.line_to(x * 1.15, -158); c.stroke()
    c.new_path(); c.move_to(-50, -330); c.curve_to(-66, -326, -72, -260, -72, -212); c.curve_to(-40, -202, 40, -202, 72, -212); c.curve_to(72, -260, 66, -326, 50, -330); c.close_path(); tinta(c, roupa, 6)
    rr(c, -34, -262, 68, 36, 13); tinta(c, None, 4); coracao(c, 0, -305, 13); tinta(c, '#ff6b81', 4)
    frente = pose[0][1] < -20 or pose[1][1] < -20
    maos = []
    def bracos():
        
        alto = max(pose[0][0], pose[1][0]) > 100
        for i, s in ((0, -1), (1, 1)): maos.append(braco(c, s * 52, -308, s, *pose[i], 92 if alto else 62, 108 if alto else 58, 27, roupa, pele, 15))
    if not frente: bracos()
    el(c, 0, -416, 92, 87); tinta(c, pele, 7)
    for s in (-1, 1): el(c, s * 58, -385, 15, 9); cor(c, '#ff9fa8', .55); c.fill()
    ty = 'triste' if e == 'choro' else e
    for s in (-1, 1): olho(c, s * 37, -408, 21, ty, '#8d6bd1', s, olha, pisca); (not pisca and palpebra(c, s * 37, -408, 21, ty, pele, s))
    if e not in ('feliz', 'dorme'):
        cor(c, OUT); c.set_line_width(4)
        for s in (-1, 1):
            for k in (0, 1): c.move_to(s * (54 + k * 3), -418 + k * 9); c.line_to(s * (66 + k * 3), -426 + k * 11); c.stroke()
    boca(c, 0, -364, 26, e, fala)
    if e == 'choro':
        for s in (-1, 1): yy = (t * 1.3 + (s > 0) * .5) % 1; el(c, s * 40, -380 + yy * 70, 7, 11); cor(c, '#7fc8ff', 1 - yy * .7); c.fill()
    # franja
    c.new_path(); c.move_to(-98, -398); c.curve_to(-108, -530, 108, -530, 98, -398); c.curve_to(92, -430, 74, -452, 46, -458); c.curve_to(10, -452, -40, -450, -60, -440); c.curve_to(-82, -432, -92, -418, -98, -398); c.close_path(); tinta(c, cab, 7)
    c.new_path(); c.move_to(-60, -478); c.curve_to(-30, -502, 20, -504, 40, -496); cor(c, '#d9bfff'); c.set_line_width(9); c.stroke()
    estrela(c, 60, -472, 21); tinta(c, '#ffd93b', 5)
    if frente: bracos()
    if extra == 'celular' and len(maos) == 2: celular_mao(c, (maos[0][0] + maos[1][0]) / 2, (maos[0][1] + maos[1][1]) / 2 - 10)
    if extra == 'coroa':
        poli(c, [(-46, -500), (-54, -556), (-24, -528), (0, -568), (24, -528), (54, -556), (46, -500)]); tinta(c, '#ffd93b', 6)
    if extra == 'oculos':
        for s in (-1, 1): rr(c, s * 37 - 28, -428, 56, 38, 14); tinta(c, '#2b1836', 5)
        c.move_to(-9, -414); c.line_to(9, -414); c.stroke()


def rapaz(c, t, k, e, pose, fala, olha, extra=None):
    """Luca e Jeff dividem o mesmo esqueleto."""
    J = k == 'jeff'; pele = '#e8b08c' if J else '#c98f66'; jaq = '#8d1f3a' if J else '#6f7f45'; perna = '#2f3b5f' if J else '#7f9cc4'; bota = '#5a2f22' if J else '#fff3e6'
    pisca = (t * .31 + (.4 if J else .1)) % 1 > .965; lw = 6
    for s in (-1, 1): rr(c, s * 33 - 28, -322, 56, 296, 8); tinta(c, perna, lw); rr(c, s * 36 - 38, -44, 76, 45, 15); tinta(c, bota, lw)
    rr(c, -46, -574, 92, 262, 14); tinta(c, '#fffaf2' if J else '#2a2430', lw)
    rr(c, -20, -606, 40, 44, 8); tinta(c, pele, lw)
    c.new_path(); c.arc(0, -580, 27, .35, TAU / 2 - .35); cor(c, '#ffcf4a'); c.set_line_width(5); c.stroke(); el(c, 0, -552, 6, 6); cor(c, '#ffcf4a'); c.fill()
    for s in (-1, 1):
        c.new_path(); c.move_to(s * 22, -590); c.line_to(s * 74, -574); c.curve_to(s * 92, -560, s * 92, -420, s * 90, -290); c.line_to(s * 36, -286); c.line_to(s * 36, -480); c.close_path(); tinta(c, jaq, lw)
        poli(c, [(s * 20, -594), (s * 50, -584), (s * 36, -510)]); tinta(c, mix(jaq, '#000000', .18), 5)
    frente = pose[0][1] < -20 or pose[1][1] < -20; maos = []
    def bracos():
        for i, s in ((0, -1), (1, 1)): maos.append(braco(c, s * 78, -546, s, *pose[i], 112, 104, 40, jaq, pele, 20))
    if not frente: bracos()
    hy = -672
    if J:
        cb, cb2 = '#7a3f26', '#55291a'
        for a in range(0, 13): an = math.radians(172 + a * 16.3); el(c, math.cos(an) * 74, hy - 14 + math.sin(an) * 78, 29, 29); tinta(c, cb2, lw)
        for s in (-1, 1): el(c, s * 72, hy + 8, 22, 34); tinta(c, cb2, lw)
    else:
        for s in (-1, 1): el(c, s * 62, hy + 4, 13, 18); tinta(c, pele, 5)
    if J: el(c, 0, hy + 40, 63, 56); tinta(c, '#6b3420', lw)
    el(c, 0, hy, 61 if J else 60, 70); tinta(c, pele, lw)
    if J:  # barba
        c.save(); el(c, 0, hy, 58, 67); c.clip(); c.new_path(); c.move_to(-70, hy + 8); c.curve_to(-46, hy + 34, -40, hy + 24, -24, hy + 25); c.curve_to(-8, hy + 20, 8, hy + 20, 24, hy + 25); c.curve_to(40, hy + 24, 46, hy + 34, 70, hy + 8); c.line_to(70, hy + 90); c.line_to(-70, hy + 90); c.close_path(); cor(c, '#6b3420'); c.fill()
        el(c, 0, hy + 41, 27, 12); cor(c, pele); c.fill(); c.restore()
    oy = hy - 9; ty = e
    for s in (-1, 1): olho(c, s * 25, oy, 14, ty, '#5a3a22', s, olha, pisca); (not pisca and palpebra(c, s * 25, oy, 14, ty, pele, s))
    cor(c, cb2 if J else '#2a1a16'); c.set_line_width(7); d = {'raiva': 8, 'triste': -7, 'choque': -2, 'confiante': 4}.get(e, 2); up = 8 if e == 'choque' else 0
    for s in (-1, 1): c.move_to(s * 12, oy - 22 + d - up); c.line_to(s * 39, oy - 25 - d * .6 - up); c.stroke()
    if J:
        cor(c, OUT); c.set_line_width(5)
        for s in (-1, 1): c.new_sub_path(); c.arc(s * 25, oy, 21, 0, TAU); c.stroke()
        c.move_to(-5, oy - 2); c.line_to(5, oy - 2); c.stroke()
    c.move_to(1, oy + 13); c.line_to(6, oy + 26); c.line_to(-2, oy + 27); cor(c, mix(pele, '#7a3a20', .5)); c.set_line_width(4); c.stroke()
    boca(c, 0, hy + 41, 21, e, fala)
    if J:
        for x, y, r in ((-46, -62, 26), (-20, -76, 28), (10, -80, 28), (38, -68, 26), (56, -44, 22), (-60, -38, 22), (-8, -56, 20), (22, -56, 20)): el(c, x, hy + y, r, r * .9); tinta(c, cb, 5)
        c.set_line_width(4); cor(c, '#a35f3a')
        for x, y in ((-20, -80), (12, -84), (38, -72)): c.new_sub_path(); c.arc(x, hy + y + 6, 14, TAU * .55, TAU * .85); c.stroke()
    else:
        poli(c, [(-64, hy - 12), (-70, hy - 56), (-56, hy - 62), (-58, hy - 92), (-36, hy - 80), (-26, hy - 108), (-6, hy - 86), (12, hy - 112), (24, hy - 86), (46, hy - 98), (48, hy - 72), (68, hy - 70), (64, hy - 12), (52, hy - 40), (20, hy - 48), (-24, hy - 46), (-52, hy - 38)]); tinta(c, '#3b2218', lw)
    if frente: bracos()
    if extra == 'flor' and maos:
        x, y = maos[1]
        poli(c, [(x - 26, y - 44), (x + 26, y - 44), (x + 4, y + 44), (x - 4, y + 44)]); tinta(c, '#fff0f4', 5)
        for dx, dy, k in ((-22, -56, '#ff6b81'), (0, -72, '#ffd93b'), (22, -56, '#ff8fb3'), (-6, -50, '#b58cf0')): el(c, x + dx, y + dy, 16, 16); tinta(c, k, 4)
    if extra == 'bolo' and maos: x, y = maos[1]; objeto(c, 'bolo', x - 10, y - 50, .38, t)


def luca(c, t, e='normal', pose=POSES['normal'], fala=0, olha=(0, 0), extra=None): rapaz(c, t, 'luca', e, pose, fala, olha, extra)
def jeff(c, t, e='confiante', pose=POSES['normal'], fala=0, olha=(0, 0), extra=None): rapaz(c, t, 'jeff', e, pose, fala, olha, extra)


FIG = {'pina': (pina, 1.0), 'luca': (luca, .80), 'jeff': (jeff, .86)}
_tmp = {}


def ator(c, quem, x, y, esc, t, rim='#ffe9b0', sombra=.3, vira=1, **k):
    """desenha com luz de contorno e sombra no chao, para nao parecer flutuando"""
    f, s0 = FIG[quem]; s = esc * s0; bw, bh = int(700 * s) + 40, int(1010 * s) + 40
    sf = _tmp.get((bw, bh)) or _tmp.setdefault((bw, bh), cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh))
    g = cairo.Context(sf); g.set_operator(cairo.OPERATOR_CLEAR); g.paint(); g.set_operator(cairo.OPERATOR_OVER)
    resp = 1 + math.sin(t * 2.6 + len(quem)) * .008
    g.translate(bw / 2, bh - 16); g.scale(s * vira, s * resp); f(g, t, **k); sf.flush()
    ox, oy = x - bw / 2, y - bh + 16
    if sombra:
        c.save(); el(c, x, y + 2, 92 * s, 15 * s); c.set_source_rgba(.1, .03, .12, sombra + .12); c.fill()
        c.translate(x, y); c.transform(cairo.Matrix(1, 0, .95, -.3, 0, 0)); c.set_source_rgba(.1, .03, .12, sombra * .75); c.mask_surface(sf, -bw / 2, -bh + 16); c.restore()
    if rim: cor(c, rim, .95); c.mask_surface(sf, ox + 7, oy - 3)
    c.set_source_surface(sf, ox, oy); c.paint()


# ---------------------------------------------------------------- cenarios (desenhados uma vez, com folga lateral para o movimento)
LB = 1320
_bg = {}


def janela(c, x, y, w, h, vidro, luz=0):
    rr(c, x, y, w, h, 4); tinta(c, vidro, 5); c.move_to(x + w / 2, y); c.line_to(x + w / 2, y + h); c.set_line_width(4); c.stroke()
    if luz:
        c.save(); rr(c, x + 3, y + 3, w - 6, h - 6, 3); c.clip(); poli(c, [(x, y + h * .55), (x + w * .6, y), (x + w * .85, y), (x, y + h * .85)]); c.set_source_rgba(1, 1, 1, .3); c.fill(); c.restore()
    rr(c, x - 9, y + h, w + 18, 12, 3); tinta(c, mix(vidro, '#8a5a4a', .5), 4)


def predios(c, y0, base, cores, r, w0=70, w1=150, h0=120, h1=420, luz=None):
    x = -20
    while x < LB:
        w = r.uniform(w0, w1); h = r.uniform(h0, h1); k = r.choice(cores); c.rectangle(x, y0 - h, w, h + base); cor(c, k); c.fill()
        if luz:
            for i in range(int(w // 22)):
                for j in range(int(h // 34)):
                    if r.random() < .4: c.rectangle(x + 9 + i * 22, y0 - h + 14 + j * 34, 9, 15); cor(c, luz, .85); c.fill()
        x += w + r.uniform(-8, 12)


def fundo(nome):
    if nome in _bg: return _bg[nome]
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, LB, H); c = cairo.Context(sf); lugar, _, hora = nome.partition('-'); hora = hora or 'dia'; r = random.Random(7)
    noite = hora == 'noite'
    ceu = {'dia': ('#8fc7ee', '#ffe9d2', '#fff4d6'), 'tarde': ('#5b3f94', '#f0668f', '#ffc27a'), 'noite': ('#120f33', '#2a1f5e', '#4b2f7d')}[hora]
    if lugar == 'rua':
        P = [('#ff9a62', 'PADARIA', '#f2412f'), ('#fbe59a', 'AÇAÍ', '#7a2596'), ('#9fdcbb', 'FLORES', '#ec5f93'), ('#f5a9b8', 'CAFÉ', '#8a4a28')]
        for i, (k, n, k2) in enumerate(P):
            x = -140 + i * 400; c.rectangle(x, 0, 400, 1340); tinta(c, k, 6)
            for a in range(2):
                for b in range(3): janela(c, x + 62 + a * 165, 60 + b * 190, 104, 130, ('#2f2654' if (a + b + i) % 3 else '#ffd97a') if noite else '#ffe6c4', not noite)
            c.rectangle(x + 24, 840, 352, 500); tinta(c, '#3a2038', 6); rr(c, x + 40, 880, 190, 420, 4); tinta(c, '#ffd88a' if noite else '#b9dcef', 5); rr(c, x + 258, 880, 100, 460, 4); tinta(c, '#ffcf73' if noite else '#5a3048', 5)
            c.rectangle(x + 12, 670, 376, 168); tinta(c, k2, 6); texto(c, n, x + 200, 778, 'Archivo Black', 74, '#fff6df', 320)
            for j in range(7):
                a = x + 6 + j * 55; c.new_path(); c.move_to(a, 838); c.line_to(a + 55, 838); c.line_to(a + 50, 985); c.arc(a + 25, 985, 25, 0, TAU / 2); c.close_path(); tinta(c, k2 if j % 2 == 0 else '#fff6df', 5)
        c.rectangle(0, 1330, LB, 350); cor(c, '#fbeccb'); c.fill(); cor(c, '#a9805e'); c.set_line_width(9)
        for j in range(8):
            c.new_path()
            for i in range(0, LB + 40, 20): c.line_to(i, 1362 + j * 42 + math.sin(i / 62 + j * 1.1) * 13)
            c.stroke()
        c.rectangle(0, 1676, LB, 26); tinta(c, '#d9cbb8', 5); c.rectangle(0, 1702, LB, 230); cor(c, '#4a3b55'); c.fill()
        for x in (1165,):
            rr(c, x, 330, 17, 1340, 7); tinta(c, '#3a1c33', 0); c.new_path(); c.arc(x + 68, 336, 60, TAU / 2, 0); cor(c, '#3a1c33'); c.set_line_width(16); c.stroke()
            if noite or hora == 'tarde': brilho(c, x + 128, 350, 340, '#ffd97a', .6)
        for x, y, q in ((60, 1010, 95), (150, 940, 100), (20, 900, 85), (190, 1060, 78), (95, 1090, 88)): el(c, x, y, q, q); cor(c, mix('#ffd23b', '#e8a01f', r.random())); c.fill()
        rr(c, 82, 1140, 42, 400, 10); tinta(c, '#7a4428', 6)
    elif lugar == 'laje':
        grad(c, 0, 0, 0, 1250, *ceu); c.paint()
        if not noite:
            for x, y, q in ((220, 230, 1), (780, 150, 1.3), (1080, 330, .9)):
                for dx, dy, z in ((0, 0, 70), (75, 12, 58), (-72, 16, 52), (30, -34, 55)): el(c, x + dx * q, y + dy * q, z * q, z * .62 * q); cor(c, '#ffffff', .45); c.fill()
            brilho(c, 660, 1050, 700, '#fff2c0', .75)
        else:
            for _ in range(90): el(c, r.uniform(0, LB), r.uniform(0, 800), *(2 * [r.uniform(1.5, 4)])); cor(c, '#ffffff', r.uniform(.3, .9)); c.fill()
            el(c, 900, 260, 70, 70); cor(c, '#fff3cf'); c.fill(); brilho(c, 900, 260, 260, '#fff3cf', .4)
        predios(c, 1240, 40, [mix(ceu[1], '#5a3a78', .35), mix(ceu[1], '#5a3a78', .5)], r, 60, 140, 160, 560, '#ffd97a' if noite else None)
        predios(c, 1250, 40, ['#d9866a', '#c97a86', '#b0698a', '#e0a27a'] if not noite else ['#33285c', '#2a2150'], r, 120, 230, 90, 300, '#ffe6b0')
        for x in (180, 980): rr(c, x, 900, 200, 300, 20); tinta(c, '#2f68ad', 6); rr(c, x - 14, 880, 228, 44, 12); tinta(c, '#3f7fc8', 6)
        c.new_path(); c.move_to(0, 760); c.curve_to(400, 850, 900, 850, LB, 740); cor(c, OUT); c.set_line_width(5); c.stroke()
        for x, y, k in ((90, 788, '#f7a8b8'), (300, 822, '#fff6ea'), (480, 834, '#7fe0a8'), (820, 830, '#fff6ea'), (1010, 806, '#ffd93b'), (1180, 778, '#b58cf0')): poli(c, [(x, y), (x + 34, y), (x + 50, y + 14), (x + 66, y), (x + 100, y), (x + 128, y + 44), (x + 102, y + 58), (x + 98, y + 150), (x + 4, y + 150), (x, y + 58), (x - 26, y + 44)]); tinta(c, k, 5)
        c.rectangle(0, 1210, LB, 130); tinta(c, '#ecc9a8' if not noite else '#5a4a80', 6); rr(c, -10, 1195, LB + 20, 36, 8); tinta(c, '#fbe2c4' if not noite else '#6d5c96', 6)
        grad(c, 0, 1340, 0, H, '#d9a07c' if not noite else '#4a3a70', '#b87860' if not noite else '#2d2350'); c.rectangle(0, 1340, LB, 600); c.fill()
        c.set_source_rgba(.2, .05, .15, .13); c.set_line_width(5)
        for y in range(1420, H, 90): c.move_to(0, y); c.line_to(LB, y); c.stroke()
        for x, k in ((70, '#ef3d3d'), (1120, '#fff6ea')): rr(c, x, 1380, 130, 110, 20); tinta(c, k, 6); rr(c, x - 8, 1480, 146, 28, 10); tinta(c, k, 6); [(c.move_to(x + d, 1508), c.line_to(x + d + o, 1590), c.stroke()) for d, o in ((14, -10), (116, 10))]
    elif lugar == 'quarto':
        grad(c, 0, 0, 0, H, '#2a2152', '#3a2a63') if noite else grad(c, 0, 0, 0, H, '#ffd9b8', '#ffe9d2'); c.paint()
        rr(c, 700, 240, 430, 640, 12); tinta(c, '#1a1440' if noite else '#a9dcf5', 12); c.save(); rr(c, 706, 246, 418, 628, 8); c.clip()
        if noite: c.save(); c.translate(560, -330); predios(c, 1210, 0, ['#2c2468', '#372c7a'], r, 50, 90, 90, 330, '#ffd97a'); c.restore(); el(c, 1020, 340, 38, 38); cor(c, '#fff3cf'); c.fill()
        else: brilho(c, 915, 470, 420, '#fff6c8', .95)
        c.restore(); c.move_to(915, 244); c.line_to(915, 880); c.move_to(700, 540); c.line_to(1130, 540); cor(c, OUT); c.set_line_width(9); c.stroke()
        for x, y, k in ((120, 330, '#ff8fb3'), (330, 410, '#4fd8b0')): rr(c, x, y, 160, 220, 6); tinta(c, mix(k, '#2a2152', .45 if noite else 0), 7); coracao(c, x + 80, y + 108, 34); cor(c, '#fff4e0', .8); c.fill()
        c.new_path(); c.move_to(0, 130); c.curve_to(300, 240, 800, 240, LB, 120); cor(c, '#1a1236'); c.set_line_width(4); c.stroke()
        for i in range(15):
            k = i / 14; x = k * LB; y = 130 + 4 * k * (1 - k) * 86; el(c, x, y + 12, 9, 12); cor(c, '#ffd97a'); c.fill(); brilho(c, x, y + 12, 55, '#ffd97a', .5)
        c.rectangle(0, 1330, LB, 600); cor(c, '#241a45' if noite else '#e2a884'); c.fill(); el(c, 640, 1560, 500, 120); cor(c, '#5d43a0' if noite else '#ffb7a0'); c.fill()
        rr(c, -60, 1090, 470, 330, 30); tinta(c, '#4a3488' if noite else '#b58cf0', 7); rr(c, -50, 1050, 250, 120, 40); tinta(c, '#cfc3f2' if noite else '#fff8f2', 6)
        for a in range(-3, 4): c.save(); c.translate(1190, 1330); c.rotate(a * .33); el(c, 0, -120, 28, 125); tinta(c, '#255a4d' if noite else '#3fae7d', 5); c.restore()
        rr(c, 1120, 1300, 150, 130, 20); tinta(c, '#c96b4a', 6)
        if noite: brilho(c, 420, 1080, 520, '#ff9e6b', .4)
    elif lugar == 'praia':
        grad(c, 0, 0, 0, 1150, *(ceu if hora != 'noite' else ('#0d0b2b', '#241a5a', '#5a2f86'))); c.paint()
        for _ in range(70 if noite else 0): el(c, r.uniform(0, LB), r.uniform(0, 700), *(2 * [r.uniform(1.5, 3.5)])); cor(c, '#ffffff', .7); c.fill()
        grad(c, 0, 1130, 0, 1420, '#2b3f9a' if noite else '#4fc3d9', '#3a5fc0' if noite else '#a8ecf0'); c.rectangle(0, 1130, LB, 300); c.fill()
        for j in range(7): c.new_path(); [c.line_to(i, 1160 + j * 38 + math.sin(i / 48 + j) * 7) for i in range(0, LB + 30, 15)]; cor(c, '#ffffff', .35); c.set_line_width(5); c.stroke()
        c.new_path(); c.move_to(0, 1420); [c.line_to(i, 1405 + math.sin(i / 120) * 22) for i in range(0, LB + 30, 20)]; c.line_to(LB, H); c.line_to(0, H); c.close_path(); tinta(c, '#b98f7a' if noite else '#ffe0a8', 7, '#ffffff')
    elif lugar == 'festa':
        grad(c, 0, 0, 0, 1350, '#ff9db5', '#ffd6b0'); c.paint()
        for i in range(12): poli(c, [(i * 115 - 10, 200 + abs(i - 6) * -10 + 60), (i * 115 + 90, 200 + abs(i - 5) * -10 + 60), (i * 115 + 40, 350 - abs(i - 6) * 10)]); tinta(c, ['#4fd8b0', '#ffd93b', '#b58cf0', '#ff6b57'][i % 4], 5)
        for x, y, k in ((120, 620, '#ff6b57'), (240, 520, '#ffd93b'), (1090, 560, '#b58cf0'), (1210, 680, '#4fd8b0')): c.move_to(x, y + 100); c.curve_to(x + 30, y + 260, x - 30, y + 380, x, y + 520); cor(c, OUT); c.set_line_width(4); c.stroke(); el(c, x, y, 78, 96); tinta(c, k, 6); el(c, x - 26, y - 34, 14, 22, .4); cor(c, '#ffffff', .6); c.fill()
        c.rectangle(0, 1340, LB, 600); cor(c, '#a8587a'); c.fill()
        for i in range(-2, 16): poli(c, [(i * 110, H), (i * 110 + 55, H), (600 + (i * 110 + 27 - 600) * .62, 1340), (600 + (i * 110 - 600) * .62, 1340)]); cor(c, '#c0708f'); c.fill()
    # luz da hora e vinheta
    if hora == 'tarde' and lugar == 'rua': c.set_source_rgba(1, .45, .2, .2); c.paint()
    if noite and lugar == 'rua':
        c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgb(.5, .42, .78); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        for x in (1293,): brilho(c, x, 380, 420, '#ffd97a', .5)
        for i in range(4): brilho(c, -10 + i * 400, 1090, 230, '#ffc86b', .45)
    _bg[nome] = sf; return sf


def raios(c, k1, k2, t, cx=540, cy=900):
    cor(c, k1); c.paint(); cor(c, k2)
    for i in range(14): a = i * TAU / 14 + t * .25; poli(c, [(cx, cy), (cx + math.cos(a) * 1900, cy + math.sin(a) * 1900), (cx + math.cos(a + TAU / 28) * 1900, cy + math.sin(a + TAU / 28) * 1900)]); c.fill()


_vin = None


def vinheta(c, forca=1):
    global _vin
    if _vin is None:
        _vin = cairo.RadialGradient(540, 900, 620, 540, 960, 1260); _vin.add_color_stop_rgba(0, .07, .02, .12, 0); _vin.add_color_stop_rgba(1, .07, .02, .12, .55)
    c.set_source(_vin); c.paint()


# ---------------------------------------------------------------- celular
def celular(c, x, y, esc, t, tela, rot=0):
    """tela = dict(tipo, ...) - conversa, perfil, bloqueio, grupo"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(esc, esc); w, h = 560, 1120
    rr(c, -w / 2 + 16, -h / 2 + 20, w, h, 76); c.set_source_rgba(0, 0, 0, .35); c.fill()
    rr(c, -w / 2, -h / 2, w, h, 76); tinta(c, '#1d1730', 8, '#0d0a18'); rr(c, -w / 2 + 18, -h / 2 + 18, w - 36, h - 36, 60); c.clip()
    tp = tela['tipo']; x0, y0 = -w / 2 + 18, -h / 2 + 18; ww, hh = w - 36, h - 36
    if tp == 'bloqueio':
        grad(c, x0, y0, x0 + ww, y0 + hh, '#6a3fd0', '#ff7d9c', '#ffc27a'); c.paint(); texto(c, tela.get('hora', '23:47'), 0, y0 + 250, 'Archivo Black', 128, '#ffffff')
        for i, (n, m) in enumerate(tela.get('avisos', [])[:5]):
            a = min(1, max(0, (t - .25 - i * .3) * 5))
            if a <= 0: continue
            yy = y0 + 330 + i * 142 + (1 - a) * 50; rr(c, x0 + 22, yy, ww - 44, 126, 30); cor(c, '#ffffff', .93 * a); c.fill(); el(c, x0 + 78, yy + 63, 32, 32); cor(c, '#c98f66' if n == 'Luca' else '#b58cf0', a); c.fill()
            fonte(c, 'Archivo Black', 27); c.move_to(x0 + 126, yy + 50); cor(c, '#241426', a); c.show_text(n); caber(c, 'DejaVu Sans', m, 27, ww - 190); c.move_to(x0 + 126, yy + 90); c.show_text(m)
    else:
        cor(c, '#efe3d6' if tp != 'perfil' else '#ffffff'); c.paint(); c.rectangle(x0, y0, ww, 150); cor(c, '#fff8f0'); c.fill()
        el(c, x0 + 82, y0 + 98, 36, 36); cor(c, '#c98f66' if tela.get('nome', 'Luca') == 'Luca' else '#ff8fb3'); c.fill(); el(c, x0 + 82, y0 + 74, 34, 18); cor(c, '#3b2218'); c.fill()
        fonte(c, 'Archivo Black', 33); c.move_to(x0 + 136, y0 + 96); cor(c, '#241426'); c.show_text(tela.get('nome', 'Luca'))
        st = tela.get('status', 'online'); fonte(c, 'DejaVu Sans', 23); c.move_to(x0 + 136, y0 + 130); cor(c, '#2fa36b' if st in ('online', 'digitando...') else '#8a7a86'); c.show_text(st)
        if tp == 'perfil':
            r = random.Random(3); des = -min(1, t / 2.2) * 500 if tela.get('rola', 1) else 0; c.save(); c.rectangle(x0, y0 + 152, ww, hh); c.clip()
            for i in range(24):
                a, b = i % 3, i // 3; xx, yy = x0 + 8 + a * 171, y0 + 164 + b * 200 + des; rr(c, xx, yy, 162, 190, 12); k = r.choice(['#ffb7a0', '#b9dcef', '#cdb5f5', '#ffe08a', '#a8e6c8']); cor(c, k); c.fill()
                el(c, xx + 81, yy + 88, 30, 32); cor(c, '#8a4a38'); c.fill(); el(c, xx + 81, yy + 94, 24, 26); cor(c, '#f7cdb2'); c.fill(); rr(c, xx + 42, yy + 128, 78, 70, 26); cor(c, mix(k, '#5a3a78', .6)); c.fill()
            c.restore()
        else:
            yy = y0 + 200
            for i, m in enumerate(tela.get('msgs', [])):
                de, tx, quando = m; a = min(1, max(0, (t - quando) * 6))
                if a <= 0: continue
                fonte(c, 'DejaVu Sans', 31); L = []; ln = ''
                for p in tx.split():
                    if larg(c, (ln + ' ' + p).strip()) > 330: L.append(ln); ln = p
                    else: ln = (ln + ' ' + p).strip()
                L.append(ln); bw = max(larg(c, l) for l in L) + 48; bh = 40 + 42 * len(L); eu = de == 'eu'; bx = x0 + ww - bw - 22 if eu else x0 + 22
                c.save(); c.translate(bx + (bw if eu else 0), yy + bh); c.scale(.6 + .4 * a, .6 + .4 * a); c.translate(-(bw if eu else 0), -bh); rr(c, 0, 0, bw, bh, 26); cor(c, '#c9f2cf' if eu else '#ffffff', a); c.fill()
                fonte(c, 'DejaVu Sans', 31); cor(c, '#241426', a); [(c.move_to(24, 48 + j * 42), c.show_text(l)) for j, l in enumerate(L)]; c.restore(); yy += bh + 18
            if tela.get('digitando') and (t * .55) % 1 < .72:
                rr(c, x0 + 22, yy, 140, 76, 34); cor(c, '#ffffff'); c.fill()
                for i in range(3): el(c, x0 + 58 + i * 34, yy + 38 - max(0, math.sin(t * 7 - i * .9)) * 13, 10, 10); cor(c, '#8a7a96'); c.fill()
            rr(c, x0 + 20, y0 + hh - 92, ww - 120, 68, 34); cor(c, '#ffffff'); c.fill(); el(c, x0 + ww - 54, y0 + hh - 58, 34, 34); cor(c, '#2fa36b'); c.fill()
    rr(c, -80, y0 + 14, 160, 40, 20); cor(c, '#0d0a18'); c.fill(); c.restore()


# ---------------------------------------------------------------- objetos das metaforas (centrados, ~400px)
def objeto(c, nome, x, y, esc=1, t=0):
    c.save(); c.translate(x, y + math.sin(t * 2.4) * 8 * min(1, esc)); c.scale(esc, esc); c.rotate(math.sin(t * 1.7) * .035); L = 7
    T = lambda s, yy, tam, k=OUT, mw=360, f='Archivo Black': texto(c, s, 0, yy, f, tam, k, mw)
    if nome == 'controle':
        rr(c, -82, -210, 164, 420, 50); tinta(c, '#3a3158', L); el(c, 0, -140, 32, 32); tinta(c, '#ff4f4f', 5); el(c, 0, -20, 58, 58); tinta(c, '#4fd8b0', 6); poli(c, [(-16, -48), (32, -20), (-16, 8)]); cor(c, '#ffffff'); c.fill()
        for a in (-1, 1):
            for b in (0, 1): el(c, a * 34, 90 + b * 56, 18, 18); tinta(c, '#8d80b8', 4)
    elif nome == 'claquete':
        rr(c, -200, -70, 400, 260, 16); tinta(c, '#2b2440', L); T('CENA DA PINA', 40, 40, '#fff4e0'); T('TOMA: A SUA', 110, 34, '#ffd93b'); c.save(); c.translate(-200, -80); c.rotate(-.12 - abs(math.sin(t * 3)) * .25); rr(c, 0, -66, 400, 66, 10); tinta(c, '#fff4e0', L)
        for i in range(5): poli(c, [(20 + i * 80, -64), (56 + i * 80, -64), (36 + i * 80, -4), (0 + i * 80, -4)]); cor(c, '#2b2440'); c.fill()
        c.restore()
    elif nome == 'copia':
        for dx, a in ((60, .35), (0, 1)): rr(c, -150 + dx, -190 - dx * .3, 280, 380, 12); cor(c, '#ffffff', a); c.fill_preserve(); cor(c, OUT, a); c.set_line_width(L); c.stroke(); el(c, -10 + dx, -60 - dx * .3, 60, 60); cor(c, '#ff8fb3', a); c.fill(); rr(c, -80 + dx, 20 - dx * .3, 140, 100, 40); cor(c, '#ff8fb3', a); c.fill()
        c.save(); c.rotate(-.3); rr(c, -170, -44, 340, 88, 12); cor(c, '#ff4f4f'); c.set_line_width(12); c.stroke(); T('CÓPIA', 26, 76, '#ff4f4f'); c.restore()
    elif nome == 'podio':
        for a, h, k in ((-130, 130, '#cfc3f2'), (0, 220, '#ffd93b'), (130, 90, '#ffb7a0')): c.rectangle(a - 62, 190 - h, 124, h); tinta(c, k, L)
        estrela(c, 0, -90, 62); tinta(c, '#fff4e0', L); T('SÓ TEM 1', 130, 26, OUT, 104)
    elif nome == 'cadeira':
        rr(c, -110, -200, 220, 200, 36); tinta(c, '#ef5b5b', L); rr(c, -126, -10, 252, 50, 18); tinta(c, '#d94848', L); cor(c, OUT); c.set_line_width(16)
        for a in (-1, 1): c.move_to(a * 96, 40); c.line_to(a * 116, 200); c.stroke()
        T('LUCA', -84, 52, '#fff4e0')
    elif nome == 'bolo':
        rr(c, -170, 30, 340, 130, 22); tinta(c, '#ffb7c8', L); rr(c, -120, -80, 240, 116, 20); tinta(c, '#fff4e0', L)
        for i in range(5): el(c, -136 + i * 68, 34, 34, 26); tinta(c, '#fff4e0', 5)
        for i in (-1, 0, 1): rr(c, i * 60 - 9, -160, 18, 80, 6); tinta(c, ['#b58cf0', '#4fd8b0', '#ffd93b'][i + 1], 5); el(c, i * 60, -184 + math.sin(t * 12 + i) * 3, 13, 22); tinta(c, '#ff9d3b', 4)
        rr(c, -210, 158, 420, 26, 12); tinta(c, '#cfc3f2', L)
    elif nome == 'agenda':
        rr(c, -190, -190, 380, 390, 24); tinta(c, '#fffaf0', L); rr(c, -190, -190, 380, 84, 24); tinta(c, '#ff6b57', L); T('AGENDA', -130, 48, '#ffffff')
        n = int(min(12, t * 5))
        for i in range(12):
            a, b = i % 4, i // 4; rr(c, -166 + a * 86, -84 + b * 90, 74, 74, 10); tinta(c, ['#ffd93b', '#4fd8b0', '#b58cf0'][i % 3] if i < n else '#efe6f5', 4)
            if i < n: coracao(c, -129 + a * 86, -50 + b * 90, 17); cor(c, '#ffffff'); c.fill()
    elif nome == 'migalha':
        el(c, 0, 90, 210, 66); tinta(c, '#ffffff', L); el(c, 0, 84, 140, 40); cor(c, '#efe6f5'); c.fill()
        for a, b, q in ((-30, 74, 14), (16, 84, 10), (44, 68, 8), (-4, 96, 8)): el(c, a, b, q, q * .8); tinta(c, '#d99a5b', 4)
        T('TALVEZ', -40, 74, '#ff6b57')
    elif nome == 'volante':
        c.save(); c.rotate(math.sin(t * 2) * .4); [(c.new_sub_path(), c.arc(0, 0, 170, 0, TAU), cor(c, k), c.set_line_width(q), c.stroke()) for q, k in ((58, OUT), (42, '#5a4a80'))]
        for a in (.25, .5, 1): an = a * TAU + .0; c.move_to(0, 0); c.line_to(math.cos(an) * 150, math.sin(an) * 150); cor(c, OUT); c.set_line_width(44); c.stroke_preserve(); cor(c, '#8d80b8'); c.set_line_width(30); c.stroke()
        el(c, 0, 0, 54, 54); tinta(c, '#ffd93b', L); c.restore()
    elif nome == 'votacao':
        for i in range(8): a = i % 4; b = i // 4; xx, yy = -165 + a * 110, -90 + b * 150; rr(c, xx - 48, yy - 40, 96, 74, 22); tinta(c, ['#ffb7a0', '#b9dcef', '#cdb5f5', '#ffe08a'][(a + b) % 4], 5); texto(c, ['CORRE', 'SOME', 'REZA', 'VAI', 'NÃO', 'SIM', 'ESPERA', 'LIGA'][i], xx, yy + 6, 'Archivo Black', 24, OUT, 84)
    elif nome == 'pizza':
        c.save(); c.rotate(.1); rr(c, -190, -190, 380, 380, 20); tinta(c, '#e8b078', L); el(c, 0, 0, 158, 158); tinta(c, '#d98a3b', L); el(c, 0, 0, 132, 132); tinta(c, '#ffd35c', 5)
        for i in range(8): a = i * TAU / 8 + .2; el(c, math.cos(a) * 82, math.sin(a) * 82, 23, 23); tinta(c, '#e0453b', 4)
        c.restore()
    elif nome == 'passagem':
        c.save(); c.rotate(-.12); rr(c, -230, -110, 460, 220, 24); tinta(c, '#fff4e0', L); c.rectangle(110, -106, 116, 212); cor(c, '#4fd8b0'); c.fill(); fonte(c, 'Archivo Black', 44); cor(c, OUT); c.move_to(-200, -40); c.show_text('EMBARQUE'); c.set_font_size(38); c.move_to(-200, 24); c.show_text('JÁ É SEU'); c.set_font_size(28); c.move_to(-200, 74); c.show_text('ASSENTO: 1A'); c.restore()
    elif nome == 'relogio1111':
        rr(c, -210, -110, 420, 220, 36); tinta(c, '#2b2440', L); T('11:11' if t % 1 < .8 else '11 11', 42, 120, '#ff6b81'); [(rr(c, a - 22, 104, 44, 30, 8), tinta(c, '#2b2440', 5)) for a in (-140, 140)]
    elif nome == 'rodape':
        rr(c, -160, -210, 320, 420, 12); tinta(c, '#fffaf0', L); T('LUCA', -130, 62, '#ff6b57')
        for i in range(6): rr(c, -124, -90 + i * 36, 248 - (i % 3) * 40, 14, 6); cor(c, '#d9cbe6'); c.fill()
        rr(c, -128, 150, 110, 34, 8); tinta(c, '#ffd93b', 4); texto(c, '* pina', -73, 175, 'Archivo Black', 22, OUT)
    elif nome == 'capa':
        rr(c, -165, -220, 330, 440, 12); tinta(c, '#ff8fb3', L); T('PINA', -130, 96, '#fff4e0', 290); c.save(); c.scale(.62, .62); c.translate(0, 330); pina(c, t, 'confiante', POSES['cintura']); c.restore()
    elif nome == 'espelho':
        el(c, 0, -20, 140, 190); tinta(c, '#ffcf4a', L); el(c, 0, -20, 114, 162); tinta(c, '#cfeaf7', 5); c.save(); el(c, 0, -20, 111, 159); c.clip(); c.translate(0, 330); c.scale(.92, .92); pina(c, t, 'normal'); c.restore(); rr(c, -16, 166, 32, 60, 8); tinta(c, '#ffcf4a', 5)
    elif nome == 'apagando':
        c.save(); c.translate(0, 210); c.scale(.8, .8); c.push_group(); pina(c, t, 'triste'); c.pop_group_to_source(); c.paint_with_alpha(.25 + .15 * math.sin(t * 5)); c.restore(); rr(c, 60, -170, 150, 74, 14); tinta(c, '#ff8fa8', L); rr(c, 60, -170, 50, 74, 14); tinta(c, '#7fb4ff', 5)
    elif nome == 'batom':
        rr(c, -52, 0, 104, 190, 14); tinta(c, '#2b2440', L); rr(c, -42, -60, 84, 74, 8); tinta(c, '#ffcf4a', L); c.new_path(); c.move_to(-34, -60); c.line_to(-34, -160); c.curve_to(-20, -200, 30, -220, 34, -180); c.line_to(34, -60); c.close_path(); tinta(c, '#e8273f', L)
    elif nome == 'fechadura':
        c.new_path(); c.arc(0, -60, 88, TAU / 2, 0); cor(c, OUT); c.set_line_width(56); c.stroke_preserve(); cor(c, '#cfc3f2'); c.set_line_width(40); c.stroke(); rr(c, -140, -56, 280, 230, 30); tinta(c, '#ffcf4a', L); el(c, 0, 36, 28, 28); cor(c, OUT); c.fill(); poli(c, [(-12, 46), (12, 46), (20, 116), (-20, 116)]); c.fill()
    elif nome == 'conta':
        rr(c, -170, -210, 340, 420, 10); tinta(c, '#fffaf0', L); T('CONTA DE LUZ', -140, 40); T('LUCA', -40, 86, '#ff6b57'); T('VENCE TODO MÊS', 30, 28); T('PAGO COM: SONO', 90, 28); c.save(); c.rotate(-.2); T('VENCIDA', 178, 60, '#ff4f4f'); c.restore()
    elif nome == 'mala':
        c.new_path(); rr(c, -60, -210, 120, 90, 24); cor(c, OUT); c.set_line_width(20); c.stroke(); rr(c, -200, -140, 400, 310, 34); tinta(c, '#a8623a', L)
        for a in (-1, 1): c.rectangle(a * 120 - 16, -138, 32, 306); tinta(c, '#6d3a20', 5)
        c.save(); c.rotate(-.08); rr(c, -92, -40, 184, 74, 10); tinta(c, '#ffd93b', 5); T('ANO VELHO', 10, 34, OUT, 160); c.restore()
    elif nome in ('lista', 'riscada'):
        rr(c, -160, -210, 320, 420, 10); tinta(c, '#fffaf0', L)
        for i, s in enumerate(('1. LUCA', '2. LUCA', '3. ÁGUA')): texto(c, s, 0, -110 + i * 100, 'Caveat Brush', 74, '#ff4f4f' if i < 2 else OUT, 280)
        if nome == 'riscada' and t > .6: k = min(1, (t - .6) * 3); c.move_to(-140, -180); c.line_to(-140 + 280 * k, -180 + 360 * k); cor(c, '#ff4f4f'); c.set_line_width(18); c.stroke()
    elif nome in ('carta', 'cartas'):
        for i, a in ((-1, -.22), (1, .22), (0, 0)) if nome == 'cartas' else ((0, 0),):
            c.save(); c.translate(i * 130, abs(i) * 24); c.rotate(a); gira = max(.08, abs(math.cos(max(0, 1 - (t - .3 * (i + 1))) * TAU / 4))) if nome == 'cartas' else 1; c.scale(gira, 1); rr(c, -105, -170, 210, 340, 18); tinta(c, '#fff4e0', L); rr(c, -88, -153, 176, 306, 10); tinta(c, '#5a3aa8', 4)
            (coracao(c, 0, 0, 44) if i == -1 else estrela(c, 0, 0, 58) if i == 0 else el(c, 0, 0, 46, 46)); tinta(c, '#ffd93b', 5); c.restore()
    elif nome == 'coracao': coracao(c, 0, 0, 130 * (1 + .06 * math.sin(t * 9))); tinta(c, '#ff4f6d', L)
    elif nome == 'megafone': pass
    elif nome == 'semaforo':
        rr(c, -80, -210, 160, 420, 40); tinta(c, '#2b2440', L); [(el(c, 0, -130 + i * 130, 50, 50), tinta(c, k, 5)) for i, k in enumerate(('#5a2a3a', '#5a4a2a', '#4fe08a'))]
    elif nome == 'guarda':
        c.move_to(0, -60); c.line_to(0, 160); cor(c, OUT); c.set_line_width(16); c.stroke(); c.new_path(); c.arc(0, -40, 190, TAU / 2, 0); c.close_path(); tinta(c, '#ff6b57', L)
        for i in range(12): yy = (t * 1.6 + i * .37) % 1; c.move_to(-230 + i * 42, -260 + yy * 460); c.line_to(-236 + i * 42, -226 + yy * 460); cor(c, '#7fc8ff', .8); c.set_line_width(6); c.stroke()
    elif nome == 'museu':
        for a in (-1, 1): rr(c, a * 150 - 14, -60, 28, 230, 6); tinta(c, '#ffcf4a', 6); el(c, a * 150, -70, 22, 22); tinta(c, '#ffcf4a', 6)
        c.new_path(); c.move_to(-150, -40); c.curve_to(-60, 60, 60, 60, 150, -40); cor(c, OUT); c.set_line_width(32); c.stroke_preserve(); cor(c, '#e0304a'); c.set_line_width(20); c.stroke(); T('NÃO TOQUE', -120, 60, '#b3202c')
    elif nome == 'fila':
        for i in range(5): el(c, -190 + i * 95, -30, 34, 38); tinta(c, ['#e8b08c', '#c98f66', '#fde2d2', '#8a5a3a', '#e8b08c'][i], 6); rr(c, -230 + i * 95, 6, 80, 150, 30); tinta(c, ['#6f7f45', '#4fd8b0', '#b58cf0', '#ff8fb3', '#ffd93b'][i], 6)
        T('FILA', -120, 80, '#b3202c')
    elif nome == 'bateria':
        k = max(.08, 1 - t * .25); rr(c, -190, -90, 360, 180, 28); tinta(c, '#fffaf0', L + 3); rr(c, 172, -36, 32, 72, 10); tinta(c, '#fffaf0', L); rr(c, -172, -72, 324 * k, 144, 18); cor(c, '#4fe08a' if k > .5 else '#ff4f4f'); c.fill(); T(f'{int(k * 100)}%', 24, 72)
    elif nome == 'porta':
        rr(c, -130, -220, 260, 430, 10); tinta(c, '#a8623a', L); [(rr(c, -96, yy, 192, 150, 8), tinta(c, '#8a4a28', 5)) for yy in (-190, 10)]; el(c, 96, 0, 15, 15); tinta(c, '#ffcf4a', 5)
    elif nome == 'pedestal':
        rr(c, -150, 160, 300, 50, 8); tinta(c, '#d9cdb4', L); c.rectangle(-92, -10, 184, 172); tinta(c, '#f3ead6', L); [(c.rectangle(a * 46 - 9, 4, 18, 144), cor(c, '#cfc0a2'), c.fill()) for a in (-1, 0, 1)]; rr(c, -124, -50, 248, 46, 8); tinta(c, '#d9cdb4', L)
        for i in range(10): a = i * TAU / 10 + t * .5; c.move_to(math.cos(a) * 118, -150 + math.sin(a) * 118); c.line_to(math.cos(a) * 158, -150 + math.sin(a) * 158); cor(c, '#e8b03c'); c.set_line_width(9); c.stroke()
        c.save(); c.translate(0, -50); c.scale(.4, .4); FIG['luca'][0](c, t, 'confiante', POSES['cintura']); c.restore()
    elif nome == 'sol':
        c.save(); c.rotate(t * .35)
        for i in range(12): c.save(); c.rotate(i * TAU / 12); poli(c, [(-26, -140), (26, -140), (0, -212)]); tinta(c, '#e8963c' if i % 2 else '#f0c04a', 5); c.restore()
        c.restore(); el(c, 0, 0, 122, 122); tinta(c, '#f0c04a', L); T('VOCÊ', 18, 54, OUT, 200); a = t * 1.5; el(c, math.cos(a) * 205, math.sin(a) * 70, 34, 34); tinta(c, '#6f8fb8', 5); texto(c, 'LUCA', math.cos(a) * 205, math.sin(a) * 70 + 7, 'Archivo Black', 19, '#ffffff', 58)
    elif nome == 'corda':
        w = math.sin(t * 9) * 10; c.move_to(-230, 10); c.curve_to(-120, 10 + w, -70, -w, -20, w * .4); c.move_to(20, w * .4); c.curve_to(70, -w, 120, 10 + w, 230, 10); cor(c, OUT); c.set_line_width(40); c.stroke_preserve(); cor(c, '#d6a566'); c.set_line_width(26); c.stroke()
        for i in range(-9, 10): x0 = i * 23; c.move_to(x0 - 6, -9); c.line_to(x0 + 8, 13); cor(c, '#96683a'); c.set_line_width(5); c.stroke()
        el(c, 0, 2, 50, 46); tinta(c, '#d6a566', L); c.move_to(-28, -12); c.curve_to(0, 22, 14, 22, 32, -4); cor(c, '#96683a'); c.set_line_width(8); c.stroke(); T('SOLTA', -90, 84, '#c0392f')
    elif nome == 'oculos':
        for a in (-1, 1): el(c, a * 112, 0, 98, 88); tinta(c, '#9b958c' if a < 0 else '#bfe0ea', L + 5)
        c.move_to(-18, -14); c.curve_to(-8, -34, 8, -34, 18, -14); cor(c, OUT); c.set_line_width(14); c.stroke()
        for x0, y0, q in ((-150, -26, 20), (-96, 20, 26), (-124, 44, 12), (-70, -30, 13)): el(c, x0, y0, q, q * .8); cor(c, '#5f574c', .75); c.fill()
        c.move_to(74, 30); c.line_to(128, -40); c.move_to(112, 40); c.line_to(148, -8); cor(c, '#ffffff', .9); c.set_line_width(12); c.stroke()
    elif nome == 'mochila':
        rr(c, -140, -150, 280, 330, 70); tinta(c, '#b8433a', L); rr(c, -104, 20, 208, 130, 26); tinta(c, '#d8604f', 6); c.new_path(); c.arc(0, -150, 46, TAU / 2, 0); cor(c, OUT); c.set_line_width(16); c.stroke()
        for x0, y0, q, s in ((-92, -176, 60, 'LUCA'), (40, -204, 66, 'BOLETO'), (128, -120, 56, 'TIA'), (-24, -96, 58, 'CHEFE')): el(c, x0, y0, q * 1.15, q * .82); tinta(c, '#a39c90', 6); texto(c, s, x0, y0 + 9, 'Archivo Black', 27, OUT, q * 1.9)
        T('TUDO', 104, 56, '#fff4e0', 180)
    elif nome == 'etiqueta':
        c.save(); c.rotate(-.16 + math.sin(t * 2) * .05); poli(c, [(-210, 0), (-120, -120), (210, -120), (210, 120), (-120, 120)]); tinta(c, '#f0c04a', L); el(c, -130, 0, 20, 20); tinta(c, '#fff4e0', 6); texto(c, 'PINA', 50, -44, 'Archivo Black', 52, OUT); texto(c, 'R$ 0,99', 50, 28, 'Archivo Black', 66, '#c0392f', 270); texto(c, 'PROMOÇÃO', 50, 84, 'Archivo Black', 34, OUT, 250); c.restore()
    elif nome == 'montanha':
        poli(c, [(-236, 190), (-20, -200), (90, -40), (130, -90), (240, 190)]); tinta(c, '#7f9a86', L); poli(c, [(-64, -122), (-20, -200), (30, -128), (6, -104), (-20, -126), (-42, -100)]); tinta(c, '#fff8ea', 5); c.move_to(-20, -200); c.line_to(-20, -262); cor(c, OUT); c.set_line_width(8); c.stroke(); poli(c, [(-20, -262), (44, -242), (-20, -222)]); tinta(c, '#c0392f', 5)
        el(c, 176, 158, 10 + 2 * math.sin(t * 6), 10); cor(c, '#c0392f'); c.fill(); texto(c, 'O PROBLEMA', 74, 128, 'Archivo Black', 25, OUT, 190)
    elif nome == 'radio':
        c.move_to(110, -110); c.line_to(176, -226); cor(c, OUT); c.set_line_width(11); c.stroke(); rr(c, -210, -112, 420, 270, 34); tinta(c, '#b8433a', L); el(c, -106, 30, 78, 78); tinta(c, '#3a2b28', 6); [(el(c, -106, 30, q, q), cor(c, '#8f7f72'), c.set_line_width(5), c.stroke()) for q in (22, 44, 62)]
        rr(c, 0, -76, 180, 76, 10); tinta(c, '#f4e6c4', 5); texto(c, 'LUCA FM', 90, -28, 'Archivo Black', 34, '#c0392f', 164); [(el(c, 44 + i * 92, 78, 32, 32), tinta(c, '#f0c04a', 6)) for i in (0, 1)]
        for i in (0, 1): q = (t * .9 + i * .5) % 1; c.new_sub_path(); c.arc(-106, 30, 90 + q * 90, 2.5, 3.8); cor(c, OUT, 1 - q); c.set_line_width(9); c.stroke()
    elif nome == 'broto':
        el(c, 0, 120, 210, 62); tinta(c, '#7a5136', L); el(c, 0, 112, 120, 30); cor(c, '#4d3020'); c.fill(); h = 70 + 12 * math.sin(t * 3); c.move_to(0, 112); c.curve_to(-8, 70, 8, 40, 0, 112 - h - 40); cor(c, OUT); c.set_line_width(20); c.stroke_preserve(); cor(c, '#6f9a4a'); c.set_line_width(11); c.stroke()
        for a in (-1, 1): c.save(); c.translate(0, 72 - h); c.rotate(a * .6); el(c, a * 46, 0, 46, 22); tinta(c, '#7fb055', 6); c.restore()
        c.save(); c.translate(150, 10); c.rotate(.35 + .25 * math.sin(t * 6)); c.rectangle(-9, -190, 18, 160); tinta(c, '#b9824a', 5); poli(c, [(-38, -34), (38, -34), (30, 40), (0, 72), (-30, 40)]); tinta(c, '#aab0b5', 6); c.restore()
    elif nome == 'flores':
        for i, (x0, h, k) in enumerate(((-150, 210, '#c0392f'), (-76, 290, '#f0c04a'), (0, 240, '#e58a96'), (78, 310, '#c0392f'), (152, 220, '#f0c04a'))):
            b = math.sin(t * 1.8 + i) * 9; c.move_to(x0, 190); c.curve_to(x0, 100, x0 + b, 60, x0 + b, 190 - h); cor(c, OUT); c.set_line_width(17); c.stroke_preserve(); cor(c, '#6f9a4a'); c.set_line_width(9); c.stroke()
            for j in range(6): a = j * TAU / 6; el(c, x0 + b + math.cos(a) * 30, 190 - h + math.sin(a) * 30, 23, 23); tinta(c, k, 5)
            el(c, x0 + b, 190 - h, 21, 21); tinta(c, '#fff4e0', 5)
    elif nome == 'coroa':
        poli(c, [(-170, 110), (-196, -96), (-92, 4), (0, -160), (92, 4), (196, -96), (170, 110)]); tinta(c, '#f0c04a', L); rr(c, -176, 92, 352, 62, 14); tinta(c, '#d99a2b', L)
        for x0, y0, k in ((-196, -108, '#c0392f'), (0, -174, '#c0392f'), (196, -108, '#c0392f')): el(c, x0, y0, 23, 23); tinta(c, k, 6)
        for i, k in enumerate(('#6f8fb8', '#c0392f', '#6f8fb8')): el(c, -96 + i * 96, 122, 19, 19); tinta(c, k, 5)
    elif nome == 'lupa':
        c.save(); c.translate(math.sin(t * 2) * 16, 0); c.save(); c.translate(82, 86); c.rotate(-.78); rr(c, -21, 0, 42, 172, 18); tinta(c, '#8a4a28', L); c.restore(); el(c, -20, -30, 142, 142); tinta(c, '#f0c04a', L); el(c, -20, -30, 114, 114); tinta(c, '#dcecf0', 6); texto(c, 'tá', -20, 8, 'Archivo Black', 112, '#c0392f', 190); c.restore()
    elif nome == 'curriculo':
        rr(c, -165, -215, 330, 430, 12); tinta(c, '#fffaf0', L); T('CURRÍCULO', -150, 44, '#c0392f', 290); el(c, -92, -72, 46, 46); tinta(c, '#e8b08c', 5); texto(c, 'PINA', 50, -84, 'Archivo Black', 38, OUT); texto(c, 'VAGA: AMOR DO LUCA', 56, -44, 'Archivo Black', 19, OUT, 180)
        for i, s in enumerate(('* escuto muito', '* cozinho bem', '* juro que sou legal')): texto(c, s, 0, 34 + i * 58, 'Archivo Black', 28, '#5a4a4a', 280)
    elif nome == 'gps':
        el(c, 0, 176, 90, 22); cor(c, '#000000', .25); c.fill(); c.new_path(); c.move_to(0, 170); c.curve_to(-60, 60, -140, 10, -140, -70); c.arc(0, -70, 140, TAU / 2, 0); c.curve_to(140, 10, 60, 60, 0, 170); c.close_path(); tinta(c, '#ff4f6d', L); el(c, 0, -70, 58, 58); tinta(c, '#fffaf0', L)
    c.restore()


def confete(c, t, n=46):
    r = random.Random(4)
    for i in range(n):
        x = r.uniform(0, W); v = r.uniform(260, 520); y = (r.uniform(0, H) + t * v) % (H + 60) - 30; k = r.choice(['#ffd93b', '#ff6b57', '#4fd8b0', '#b58cf0', '#fff4e0']); c.save(); c.translate(x + math.sin(t * 3 + i) * 24, y); c.rotate(t * 4 + i); c.rectangle(-9, -5, 18, 10); cor(c, k); c.fill(); c.restore()


def fogos(c, t):
    for i in range(4):
        q = (t * .7 + i * .27) % 1; r = random.Random(i + int(t * .7 + i * .27) * 9); x, y = r.uniform(150, 930), r.uniform(330, 800); k = r.choice(['#ffd93b', '#ff6b81', '#7fe0ff', '#c79bff'])
        for j in range(18): a = j * TAU / 18; R = 230 * (1 - (1 - q) ** 3); c.move_to(x + math.cos(a) * R * .7, y + math.sin(a) * R * .7 + q * 40); c.line_to(x + math.cos(a) * R, y + math.sin(a) * R + q * 50); cor(c, k, 1 - q); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
