"""Visual classico da Pina (vila italiana, papel creme, vestido mostarda) refeito com acabamento.
Troca os personagens, cenarios e letreiros de desenho.py; o resto do robo continua igual. Uso: import classico."""
import math, random
import cairo, numpy as np
import desenho as D
from desenho import W, H, TAU, LB, el, rr, poli, mix, cor, POSES, coracao, estrela, texto, larg, caber, brilho

INK = '#1e1512'; PELE = '#f8dfc6'; MOSTARDA = '#dda32f'; VERM = '#b3202c'; CREME = '#f4ead6'; AZUL = '#8db6de'; MARROM = '#5b3324'; VERDE = '#1f4a3a'
FT = 'Poppins'
def fonte(c, nome, tam): c.select_font_face(nome, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if nome == FT else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(tam)
D.fonte = fonte
D.OUT = INK
D.CORES.update(amarelo='#e3ab35', coral=VERM, verde='#3f8559', lilas='#4a3f86', creme=CREME, roxo='#3b2a68', vinho='#7d1620', rosa='#c4576a')

# ---- objetos antigos passam por um filtro de cor, para combinar com a paleta
_rgb0 = D.rgb; _filtro = [False]; TROCA = {'#c98f66': PELE, '#fde2d2': PELE, '#e8b08c': PELE}
def rgb(k, a=1.0):
    if isinstance(k, str): k = TROCA.get(k, k)
    r = _rgb0(k, a)
    if _filtro[0] and isinstance(k, str):
        l = .3 * r[0] + .59 * r[1] + .11 * r[2]; r = tuple(min(1, (l + (v - l) * .74) * m + b) for v, m, b in zip(r[:3], (.95, .91, .82), (.02, .01, 0))) + (r[3],)
    return r
D.rgb = rgb
def com_filtro(fn):
    def g(*a, **k):
        v = _filtro[0]; _filtro[0] = True
        try: return fn(*a, **k)
        finally: _filtro[0] = v
    return g
def sem_filtro(fn):
    def g(*a, **k):
        v = _filtro[0]; _filtro[0] = False
        try: return fn(*a, **k)
        finally: _filtro[0] = v
    return g


def tinta(c, fill, lw=6, out=None):
    if fill is not None: cor(c, fill); c.fill_preserve() if lw else c.fill()
    if lw: cor(c, out or INK); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
D.tinta = tinta


def forma(c, caminho, k, lw=7, *luzes):
    """preenche, sombreia por dentro e contorna. luzes = (caminho, cor, alfa)"""
    caminho(); cor(c, k); c.fill()
    if luzes:
        c.save(); caminho(); c.clip()
        for p, kk, a in luzes: p(); cor(c, kk, a); c.fill()
        c.restore()
    if lw: caminho(); cor(c, INK); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
SOMBRA = '#5a1f1a'


# ---------------------------------------------------------------- rosto
def linha(c, lw, k=INK): cor(c, k); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


def olho(c, x, y, r, e, s, olha, pisca, cilio=False):
    c.new_path()
    if e == 'feliz' and not pisca: c.arc(x, y + r * .45, r * .85, TAU * .54, TAU * .96); linha(c, r * .36)
    elif e == 'dorme' or pisca: c.arc(x, y - r * .3, r * .85, TAU * .06, TAU * .44); linha(c, r * .34)
    elif e == 'amor': coracao(c, x, y, r * (1.05)); tinta(c, '#d2323f', 4)
    else:
        ox, oy = olha[0] * r * .3, olha[1] * r * .28
        if e == 'choque': el(c, x, y, r * 1.18, r * 1.38); tinta(c, '#fffaf0', 4.5); el(c, x + ox * 1.6, y + oy * 1.6, r * .5, r * .62); cor(c, INK); c.fill(); el(c, x + ox * 1.6 - r * .16, y + oy * 1.6 - r * .24, r * .17, r * .2); cor(c, '#ffffff'); c.fill()
        else:
            el(c, x + ox, y + oy, r * .78, r * 1.12); cor(c, INK); c.fill(); c.save(); el(c, x + ox, y + oy, r * .78, r * 1.12); c.clip(); el(c, x + ox, y + oy + r * .85, r * .6, r * .5); cor(c, '#7a4a30', .8); c.fill(); c.restore()
            el(c, x + ox - r * .24, y + oy - r * .42, r * .27, r * .33); cor(c, '#ffffff'); c.fill(); el(c, x + ox + r * .26, y + oy + r * .38, r * .13, r * .15); cor(c, '#ffffff', .85); c.fill()
            if e in ('triste', 'choro'): el(c, x + ox, y + oy + r * .72, r * .5, r * .2); cor(c, '#cfe6fa', .85); c.fill()
    if cilio and e not in ('feliz', 'dorme', 'amor') and not pisca:
        for k in (0, 1): c.move_to(x + s * r * (.62 + .12 * k), y - r * (.72 - .42 * k)); c.line_to(x + s * r * (1.08 + .2 * k), y - r * (1.06 - .48 * k)); linha(c, 4.2)


def cenho(c, x, y, r, e, s, k=INK, lw=6):
    d = {'raiva': (.55, -.42), 'triste': (-.5, .3), 'choro': (-.62, .38), 'choque': (-.35, -.35), 'confiante': (.16, -.2), 'amor': (-.3, -.2)}.get(e, (0, 0))  # dentro, fora
    a, b = y - r * 1.72 + d[0] * r, y - r * 1.72 + d[1] * r
    c.move_to(x - s * r * .72, a); c.curve_to(x - s * r * .2, a - r * .2, x + s * r * .3, b - r * .16, x + s * r * .85, b); linha(c, lw, k)


def boca(c, x, y, w, e, fala=0):
    c.new_path()
    def aberta(rx, ry):
        el(c, x, y, rx, ry); cor(c, '#6d1420'); c.fill(); c.save(); el(c, x, y, rx, ry); c.clip(); el(c, x, y + ry * .85, rx * .8, ry * .6); cor(c, '#d9525c'); c.fill()
        if ry > w * .3: c.rectangle(x - rx, y - ry, 2 * rx, ry * .36); cor(c, '#fffaf0'); c.fill()
        c.restore(); el(c, x, y, rx, ry); linha(c, 4.6)
    if fala > .12: aberta(w * (.5 + .14 * fala), w * (.2 + .52 * min(1, fala)))
    elif e in ('feliz', 'amor'):
        def p(): c.new_path(); c.move_to(x - w * .72, y - w * .22); c.curve_to(x - w * .3, y - w * .08, x + w * .3, y - w * .08, x + w * .72, y - w * .22); c.curve_to(x + w * .62, y + w * .68, x - w * .62, y + w * .68, x - w * .72, y - w * .22); c.close_path()
        forma(c, p, '#6d1420', 4.6, (lambda: el(c, x, y + w * .52, w * .44, w * .3), '#d9525c', 1))
    elif e == 'choque': aberta(w * .34, w * .5)
    elif e == 'raiva': aberta(w * .42, w * .4)
    elif e in ('triste', 'choro'): c.arc(x, y + w * .5, w * .52, TAU * .6, TAU * .9); linha(c, 5)
    elif e == 'confiante': c.move_to(x - w * .48, y + w * .02); c.curve_to(x - w * .1, y + w * .32, x + w * .4, y + w * .22, x + w * .6, y - w * .2); linha(c, 5)
    else: c.arc(x, y - w * .3, w * .5, TAU * .1, TAU * .4); linha(c, 5)


def bochecha(c, x, y, r, a=.55):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *rgb('#ee7f78', a)); g.add_color_stop_rgba(.55, *rgb('#ee7f78', a * .7)); g.add_color_stop_rgba(1, *rgb('#ee7f78', 0)); c.save(); c.translate(x, y); c.scale(1, .68); c.translate(-x, -y); c.set_source(g); c.arc(x, y, r, 0, TAU); c.fill(); c.restore()


def lagrimas(c, t, xs, y):
    for i, x in enumerate(xs): q = (t * 1.2 + i * .5) % 1; c.new_path(); c.move_to(x, y + q * 74 - 14); c.curve_to(x + 12, y + q * 74 + 6, x + 8, y + q * 74 + 14, x, y + q * 74 + 14); c.curve_to(x - 8, y + q * 74 + 14, x - 12, y + q * 74 + 6, x, y + q * 74 - 14); cor(c, '#8cc4ee', 1 - q * .6); c.fill_preserve(); cor(c, '#3f78a8', 1 - q * .6); c.set_line_width(3); c.stroke()


def escuros(c, xs, y, w, h):
    c.move_to(xs[0], y - h * .22); c.line_to(xs[1], y - h * .22); linha(c, 8)
    for x in xs:
        def p(): rr(c, x - w / 2, y - h / 2, w, h, h * .42)
        forma(c, p, '#211a1c', 5, (lambda: poli(c, [(x - w * .32, y - h), (x - w * .08, y - h), (x - w * .3, y + h), (x - w * .54, y + h)]), '#ffffff', .28))


def curvas(c, pts):
    """caminho fechado e macio passando pelos pontos"""
    n = len(pts); c.new_path(); c.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    c.close_path()


# ---------------------------------------------------------------- Pina
@sem_filtro
def pina(c, t, e='normal', pose=POSES['normal'], fala=0, olha=(0, 0), extra=None, roupa=MOSTARDA):
    pisca = (t * .37) % 1 > .965; v = math.sin(t * 2.1) * 5; v2 = math.sin(t * 2.1 - .7) * 6; hy = -404
    for s in (-1, 1):
        rr(c, s * 27 - 15, -138, 30, 124, 9); tinta(c, '#2a1e20', 5)
        def pe(): c.new_path(); c.move_to(s * 27 - 25, -2); c.curve_to(s * 27 - 31, -38, s * 27 + 31, -38, s * 27 + 25, -2); c.close_path()
        forma(c, pe, '#b8222e', 6, (lambda: el(c, s * 27 - 7, -24, 9, 4), '#ffffff', .4))
    frente = pose[0][1] < -20 or pose[1][1] < -20 or extra == 'sorvete'; maos = []
    def bracos():
        alto = max(pose[0][0], pose[1][0]) > 100
        for i, s in ((0, -1), (1, 1)): maos.append(D.braco(c, s * 47, -290, s, *pose[i], 96 if alto else 66, 108 if alto else 62, 16, PELE, PELE, 17))
    if not frente: bracos()
    def saia(): c.new_path(); c.move_to(-42, -322); c.line_to(42, -322); c.curve_to(58, -250, 84, -180, 112 + v, -124); c.curve_to(60 + v, -104, -60 + v, -104, -112 + v, -124); c.curve_to(-84, -180, -58, -250, -42, -322); c.close_path()
    forma(c, saia, roupa, 7, (lambda: (c.new_path(), c.move_to(18, -330), c.curve_to(26, -240, 44, -170, 50 + v, -90), c.line_to(150, -90), c.line_to(150, -330), c.close_path()), SOMBRA, .17), (lambda: (c.new_path(), c.move_to(-34, -300), c.curve_to(-46, -230, -66, -180, -86 + v, -140), c.line_to(-66 + v, -136), c.curve_to(-50, -180, -34, -240, -24, -300), c.close_path()), '#fff3c4', .4))
    c.move_to(-103 + v, -146); c.curve_to(-56 + v, -127, 56 + v, -127, 103 + v, -146); linha(c, 5, '#a8431f')
    for x in (-34, 30): c.move_to(x * 1.1 + v * .6, -196); c.line_to(x * 1.45 + v, -136); linha(c, 3.5, '#a87418')
    # coque atras da cabeca
    def coque(): el(c, v2 * .5, hy - 112, 48, 44)
    forma(c, coque, MARROM, 7, (lambda: el(c, v2 * .5 + 16, hy - 98, 42, 38), '#2c1410', .3)); c.new_path(); c.arc(v2 * .5, hy - 108, 27, TAU * .55, TAU * .86); linha(c, 5, '#8d5a3f')
    def cabelo(): el(c, 0, hy - 5, 105, 97)
    forma(c, cabelo, MARROM, 7)
    def face(): el(c, 0, hy + 8, 96, 82)
    forma(c, face, PELE, 0, (lambda: el(c, 0, hy + 8, 96, 82), PELE, 1), (lambda: (c.new_path(), c.arc(-22, hy - 10, 104, 0, TAU), c.arc_negative(0, hy + 8, 180, TAU, 0)), '#d98a6a', .28))
    # franja repartida, com brilho
    def franja(): c.new_path(); c.move_to(-104, hy + 6); c.curve_to(-108, hy - 74, -56, hy - 103, 0, hy - 102); c.curve_to(56, hy - 103, 108, hy - 74, 104, hy + 6); c.curve_to(96, hy - 26, 74, hy - 50, 26, hy - 62); c.curve_to(6, hy - 67, -10, hy - 66, -26, hy - 60); c.curve_to(-70, hy - 48, -94, hy - 26, -104, hy + 6); c.close_path()
    c.save(); cabelo(); c.clip(); forma(c, franja, MARROM, 5); c.restore(); cabelo(); linha(c, 7)
    c.new_path(); c.arc(0, hy + 4, 88, TAU * .61, TAU * .70); linha(c, 7, '#94613f'); c.new_path(); c.arc(0, hy + 4, 88, TAU * .725, TAU * .745); linha(c, 7, '#94613f')
    for s in (-1, 1): bochecha(c, s * 62, hy + 34, 27)
    ex = 37; ey = hy + 2; te = 'triste' if e == 'choro' else e
    for s in (-1, 1): olho(c, s * ex, ey, 15, te, s, olha, pisca, True); cenho(c, s * ex, ey, 17, e, s, '#3c2018')
    c.new_path(); c.arc(0, ey + 17, 5, TAU * .05, TAU * .45); linha(c, 3.5, '#c98468')
    boca(c, 0, hy + 46, 27, e, fala)
    if e == 'choro': lagrimas(c, t, (-46, 46), ey + 24)
    if extra == 'oculos': escuros(c, (-ex, ex), ey, 66, 42)
    # laco
    yb = hy - 84
    for s in (-1, 1):
        def asa(): c.new_path(); c.move_to(0, yb); c.curve_to(s * 16, yb - 30, s * 46, yb - 34 + v2, s * 50, yb - 18 + v2); c.curve_to(s * 52, yb, s * 50, yb + 14, s * 44, yb + 20 + v2 * .5); c.curve_to(s * 28, yb + 20, s * 12, yb + 12, 0, yb); c.close_path()
        forma(c, asa, '#c12430', 6, (lambda: el(c, s * 40, yb + 14, 26, 12), '#4d0610', .35)); c.move_to(s * 14, yb - 3); c.line_to(s * 30, yb - 8); linha(c, 3.5, '#7a0f1a')
    rr(c, -11, yb - 13, 22, 26, 8); tinta(c, '#d8323e', 6)
    # lenco no pescoco
    def lenco(): c.new_path(); c.move_to(-50, -326); c.curve_to(-20, -308, 20, -308, 50, -326); c.line_to(46, -298); c.curve_to(18, -284, -18, -284, -46, -298); c.close_path()
    def ponta(): poli(c, [(18, -300), (42, -304), (56 + v2, -244), (34 + v2, -236)])
    forma(c, ponta, '#a51b27', 5.5); forma(c, lenco, '#c12430', 6, (lambda: c.rectangle(-60, -300, 120, 20), '#4d0610', .3))
    if frente: bracos()
    if extra == 'celular' and len(maos) == 2: D.celular_mao(c, (maos[0][0] + maos[1][0]) / 2, (maos[0][1] + maos[1][1]) / 2 - 10, 1.15)
    if extra == 'sorvete' and maos: sorvete(c, maos[1][0], maos[1][1])
    if extra == 'coroa':
        def co(): poli(c, [(-50, hy - 140), (-60, hy - 206), (-26, hy - 174), (0, hy - 222), (26, hy - 174), (60, hy - 206), (50, hy - 140)])
        forma(c, co, '#eab73a', 6, (lambda: c.rectangle(-60, hy - 156, 120, 20), SOMBRA, .2)); el(c, 0, hy - 160, 8, 8); tinta(c, '#c12430', 4)


def sorvete(c, x, y):
    poli(c, [(x - 17, y - 26), (x + 17, y - 26), (x, y + 38)]); tinta(c, '#d49a55', 5); el(c, x, y - 40, 23, 22); tinta(c, '#a9dcc6', 5); el(c, x - 7, y - 47, 6, 5); cor(c, '#ffffff', .8); c.fill(); el(c, x, y + 4, 17, 15); tinta(c, PELE, 5)


# ---------------------------------------------------------------- Jeff e Luca
CACHOS = [(-88, -64, 34), (-60, -92, 36), (-20, -108, 38), (24, -108, 38), (62, -90, 36), (90, -60, 33), (-104, -26, 31), (104, -24, 31), (-108, 14, 31), (108, 16, 31), (-104, 54, 33), (104, 56, 33), (-88, 92, 34), (88, 94, 34)]
FRENTE = [(-66, -58, 28), (-34, -74, 30), (2, -78, 31), (38, -72, 30), (68, -54, 27)]


@sem_filtro
def rapaz(c, t, k, e, pose, fala, olha, extra=None):
    J = k == 'jeff'; pele = PELE if J else '#f6d7ba'; pisca = (t * .31 + (.4 if J else .1)) % 1 > .965; v = math.sin(t * 1.9) * 3; hy = -628
    calca = '#3e6aa3' if J else '#2b3c60'
    for s in (-1, 1):
        def perna(): rr(c, s * 32 - 27, -282, 54, 262, 7)
        forma(c, perna, calca, 6, (lambda: c.rectangle(s * 32 + 6, -290, 30, 280), '#101a38', .28)); c.move_to(s * 32 - 16, -236); c.line_to(s * 32 - 16, -48); linha(c, 2.5, mix(calca, '#ffffff', .3))
        def pe(): c.new_path(); c.move_to(s * 36 - 38, -4); c.curve_to(s * 36 - 44, -46, s * 36 + 44, -46, s * 36 + 38, -4); c.close_path()
        forma(c, pe, '#fbf4e6' if J else '#4a2a1e', 6)
        if J: c.move_to(s * 36 - 36, -12); c.line_to(s * 36 + 36, -12); linha(c, 4.5, VERM)
        else: el(c, s * 36 - 8, -28, 12, 4); cor(c, '#ffffff', .3); c.fill()
    frente = pose[0][1] < -20 or pose[1][1] < -20; maos = []; manga = VERDE if J else AZUL
    def bracos():
        for i, s in ((0, -1), (1, 1)): maos.append(D.braco(c, s * 80, -478, s, *pose[i], 108, 102, 34, manga, pele, 21))
    if J:   # cachos de tras, ate o ombro
        for x, y, r in CACHOS: el(c, x + v * (y / 90), hy + y, r + 3.5, r + 3.5); cor(c, INK); c.fill()
        el(c, 0, hy, 104, 108); cor(c, '#4a2a1c'); c.fill()
        for x, y, r in CACHOS: el(c, x + v * (y / 90), hy + y, r - 3, r - 3); cor(c, '#6b3f29'); c.fill()
        for x, y, r in CACHOS: c.new_path(); c.arc(x + v * (y / 90), hy + y, r * .55, TAU * .52, TAU * .86); linha(c, 4.5, '#96603f'); c.new_path(); c.arc(x + v * (y / 90) + 2, hy + y + 4, r * .5, TAU * .04, TAU * .3); linha(c, 4, '#3a2016')
    if not frente: bracos()
    rr(c, -23, -548, 46, 54, 8); tinta(c, mix(pele, '#c07a55', .25), 6)
    if J:
        def camisa(): rr(c, -62, -514, 124, 256, 10)
        forma(c, camisa, '#fbf4e6', 6, (lambda: c.rectangle(-62, -290, 124, 40), SOMBRA, .12)); texto(c, 'QI', 0, -404, FT, 50, VERM)
        for s in (-1, 1):
            def jq(): c.new_path(); c.move_to(s * 24, -522); c.curve_to(s * 60, -518, s * 88, -508, s * 98, -478); c.line_to(s * 104, -250); c.line_to(s * 48, -246); c.line_to(s * 44, -420); c.close_path()
            forma(c, jq, VERDE, 7, (lambda: c.rectangle(74 if s > 0 else -58, -530, 60 if s > 0 else 14, 300), '#04140e', .3))
            def gola(): poli(c, [(s * 22, -524), (s * 62, -512), (s * 66, -470), (s * 42, -412)])
            forma(c, gola, '#2b6350', 5.5); c.move_to(s * 64, -322); c.line_to(s * 90, -326); linha(c, 4.5, '#0f2b20')
    else:
        def cam(): c.new_path(); c.move_to(-76, -510); c.curve_to(-30, -522, 30, -522, 76, -510); c.curve_to(94, -500, 96, -480, 92, -440); c.line_to(84, -262); c.line_to(-84, -262); c.line_to(-92, -440); c.curve_to(-96, -480, -94, -500, -76, -510); c.close_path()
        forma(c, cam, AZUL, 7, (lambda: (c.new_path(), c.move_to(34, -530), c.line_to(46, -250), c.line_to(120, -250), c.line_to(120, -530), c.close_path()), '#1d3560', .2)); poli(c, [(-30, -520), (30, -520), (0, -466)]); tinta(c, pele, 6)
        c.move_to(0, -464); c.line_to(0, -266); linha(c, 3.5, '#4a75a6'); [(el(c, 0, y, 5, 5), cor(c, '#fffaf0'), c.fill()) for y in (-420, -360, -300)]
    # cabeca
    if not J:
        for s in (-1, 1): el(c, s * 88, hy + 12, 17, 23); tinta(c, pele, 6); c.new_path(); c.arc(s * 88, hy + 12, 9, TAU * .2, TAU * .8) if s > 0 else c.arc(s * 88, hy + 12, 9, TAU * .7, TAU * .3); linha(c, 3.5, '#c98468')
        def nuca(): el(c, 0, hy - 14, 92, 86)
        forma(c, nuca, '#1b1718', 6)
    def face():
        c.new_path(); c.move_to(-80, hy - 26); c.curve_to(-84, hy + 46, -48, hy + 92, 0, hy + 92); c.curve_to(48, hy + 92, 84, hy + 46, 80, hy - 26); c.curve_to(76, hy - 100, -76, hy - 100, -80, hy - 26); c.close_path()
    forma(c, face, pele, 6.5, (lambda: (c.new_path(), c.arc(-24, hy - 4, 92, 0, TAU), c.arc_negative(0, hy, 190, TAU, 0)), '#d98a6a', .3))
    for s in (-1, 1): bochecha(c, s * 50, hy + 32, 22, .3)
    ex, ey = 31, hy - 2; te = 'triste' if e == 'choro' else e
    if J:
        for s in (-1, 1): el(c, s * ex, ey, 27, 27); cor(c, '#fffdf6', .85); c.fill()
    for s in (-1, 1): olho(c, s * ex, ey, 12.5, te, s, olha, pisca)
    if J:
        if e in ('confiante', 'normal') and not pisca:   # olhar de quem ja sabe
            for s in (-1, 1): c.save(); el(c, s * ex, ey, 25, 25); c.clip(); c.rectangle(s * ex - 28, ey - 30, 56, 25); cor(c, mix(pele, '#d98a6a', .2)); c.fill(); c.move_to(s * ex - 28, ey - 5); c.line_to(s * ex + 28, ey - 5); linha(c, 5); c.restore()
        for s in (-1, 1): c.new_path(); c.arc(s * ex, ey, 27, 0, TAU); linha(c, 6)
        for s in (-1, 1): c.new_path(); c.arc(s * ex, ey, 20, TAU * .56, TAU * .66); linha(c, 4, '#ffffff')
        c.move_to(-5, ey - 3); c.line_to(5, ey - 3); linha(c, 6)
        r = random.Random(2)
        for _ in range(26): a = r.uniform(.12, .88) * TAU / 2; q = r.uniform(.8, .95); el(c, math.cos(a) * 72 * q, hy + 16 + math.sin(a) * 74 * q, 1.9, 1.9); cor(c, '#6b3f29', .6); c.fill()
    for s in (-1, 1): cenho(c, s * ex, ey - (12 if J else 0), 16, 'normal' if J and e == 'confiante' else e, s, '#4a2a1c' if J else '#1b1718', 7.5)
    c.move_to(1, ey + 10); c.line_to(10, ey + 30); c.line_to(-2, ey + 32); linha(c, 4.2, INK if not J else '#a8603f')
    boca(c, 0, hy + 56, 31 if J else 25, e, fala)
    if e == 'choro': lagrimas(c, t, (-36, 36), ey + 20)
    if J:
        for x, y, r in FRENTE: el(c, x, hy + y, r + 3, r + 3); cor(c, INK); c.fill()
        for x, y, r in FRENTE: el(c, x, hy + y, r - 3, r - 3); cor(c, '#7a4a31'); c.fill()
        for x, y, r in FRENTE: c.new_path(); c.arc(x, hy + y, r * .52, TAU * .52, TAU * .88); linha(c, 4.5, '#a87049'); c.new_path(); c.arc(x + 2, hy + y + 3, r * .5, TAU * .04, TAU * .3); linha(c, 4, '#45271a')
    else:
        def top(): curvas(c, [(-88, hy + 6), (-94, hy - 44), (-74, hy - 92), (-24, hy - 116), (30, hy - 112), (52, hy - 138), (92, hy - 132), (106, hy - 98), (90, hy - 66), (90, hy - 20), (86, hy + 4), (74, hy - 36), (40, hy - 56), (-10, hy - 52), (-60, hy - 40), (-76, hy - 20)])
        forma(c, top, '#1f1a1b', 6); c.move_to(-58, hy - 74); c.curve_to(-30, hy - 94, 6, hy - 98, 34, hy - 88); linha(c, 6, '#5a5054'); c.move_to(62, hy - 120); c.curve_to(76, hy - 122, 88, hy - 112, 90, hy - 100); linha(c, 5, '#5a5054')
    if extra == 'oculos': escuros(c, (-ex, ex), ey, 58, 38)
    if frente: bracos()
    if extra == 'flor' and maos:
        x, y = maos[1]
        for dx, dy, kk in ((-24, -66, '#c12430'), (2, -86, '#e3ab35'), (26, -64, '#d98090'), (-2, -56, '#c12430')): c.move_to(x, y); c.line_to(x + dx, y + dy); linha(c, 5, '#3f8559'); el(c, x + dx, y + dy, 18, 18); tinta(c, kk, 5); el(c, x + dx, y + dy, 6, 6); cor(c, CREME); c.fill()
        poli(c, [(x - 30, y - 40), (x + 30, y - 40), (x + 6, y + 46), (x - 6, y + 46)]); tinta(c, CREME, 5.5); el(c, x, y + 4, 21, 19); tinta(c, pele, 5)
    if extra == 'bolo' and maos: x, y = maos[1]; D.objeto(c, 'bolo', x - 10, y - 50, .38, t)


D.pina = pina; D.rapaz = rapaz
D.FIG = {'pina': (pina, 1.0), 'luca': (D.luca, .84), 'jeff': (D.jeff, .87)}
_ator = D.ator
def ator(c, quem, x, y, esc, t, rim=None, **k): _ator(c, quem, x, y, esc, t, rim='#fff6e0', **k)   # filete creme, igual recorte de papel
D.ator = ator


# ---------------------------------------------------------------- cenarios
_bg = {}


def tremida(c, pts, r, q=2.2):
    """linha reta com leve irregularidade de mao"""
    c.new_path(); c.move_to(*pts[0])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): c.curve_to(x0 + (x1 - x0) / 3 + r.uniform(-q, q), y0 + (y1 - y0) / 3 + r.uniform(-q, q), x0 + (x1 - x0) * 2 / 3 + r.uniform(-q, q), y0 + (y1 - y0) * 2 / 3 + r.uniform(-q, q), x1, y1)


def janela(c, x, y, w, h, ven, acesa, r, vaso):
    for s in (-1, 1):
        X = x - 19 if s < 0 else x + w + 3; c.rectangle(X, y + 8, 16, h - 8); tinta(c, ven, 3.5)
        for j in range(6): c.move_to(X + 3, y + 18 + j * (h - 14) / 6); c.line_to(X + 13, y + 18 + j * (h - 14) / 6)
        linha(c, 2, mix(ven, '#000000', .35))
    def p(): c.new_path(); c.move_to(x, y + h); c.line_to(x, y + w / 2); c.arc(x + w / 2, y + w / 2, w / 2, TAU / 2, 0); c.line_to(x + w, y + h); c.close_path()
    forma(c, p, '#f2c25a' if acesa else '#4a3833', 5, (lambda: poli(c, [(x, y + h * .6), (x + w * .7, y), (x + w, y), (x, y + h * .95)]), '#ffffff', .22 if acesa else .13), (lambda: c.rectangle(x, y, 8, h), '#000000', .22))
    c.move_to(x + w / 2, y + 4); c.line_to(x + w / 2, y + h); c.move_to(x, y + h * .5); c.line_to(x + w, y + h * .5); linha(c, 3)
    c.rectangle(x - 7, y + h, w + 14, 9); tinta(c, '#d8c7a6', 3.5)
    if vaso:
        for i in range(5): el(c, x + 4 + i * (w - 8) / 4, y + h - 9 - (i % 2) * 5, 9, 9); tinta(c, '#4f8a5c', 2.5)
        for i in range(3): el(c, x + 11 + i * (w - 22) / 2, y + h - 15, 5.5, 5.5); cor(c, VERM); c.fill()
        c.rectangle(x - 3, y + h - 4, w + 6, 15); tinta(c, '#a8583a', 3.5)


def vila(c, hora):
    r = random.Random(5); noite = hora == 'noite'; base = 1492
    ceu = {'dia': ('#cfc8b6', '#ece2cb'), 'tarde': ('#e5b48a', '#f6dcb0'), 'noite': ('#241d44', '#4a3a6e')}[hora]; D.grad(c, 0, 0, 0, base, *ceu); c.paint()
    if noite:
        for _ in range(70): q = r.uniform(1.5, 3.6); el(c, r.uniform(0, LB), r.uniform(0, 700), q, q); cor(c, '#f6e9c4', r.uniform(.4, .95)); c.fill()
        brilho(c, 1000, 210, 230, '#f6e9c4', .4); el(c, 1000, 210, 58, 58); tinta(c, '#f3e2b4', 5)
    else:
        el(c, 300, 260, 100, 100); cor(c, '#f7ecd0' if hora == 'dia' else '#f7c46a', .8); c.fill()
        for x, y, q in ((180, 380, 1), (860, 190, 1.2)): [(el(c, x + dx * q, y + dy * q, z * q, z * .55 * q), cor(c, '#fbf5e6', .75), c.fill()) for dx, dy, z in ((0, 0, 74), (74, 12, 54), (-70, 14, 52), (22, -30, 52))]
    for x, w, h in ((40, 190, 760), (300, 150, 1010), (620, 210, 840), (960, 170, 980), (1160, 200, 780)): c.rectangle(x, base - h, w, h); cor(c, mix(ceu[1], '#8a7a66' if not noite else '#1a1436', .24)); c.fill(); poli(c, [(x - 12, base - h), (x + w / 2, base - h - 60), (x + w + 12, base - h)]); c.fill()
    P = [(-40, 330, 1050, '#8fb4d6', VERM, 3), (290, 380, 1290, '#e0c69a', '#4a7fb5', 3), (670, 370, 1150, '#efe0ba', VERM, 3), (1040, 330, 900, '#8fb4d6', VERM, 2)]
    for i, (x, w, h, k, ven, nj) in enumerate(P):
        y = base - h
        def corpo(): c.rectangle(x, y, w, h)
        forma(c, corpo, k, 7, (lambda: c.rectangle(x + w - 34, y, 34, h), SOMBRA, .13), (lambda: c.rectangle(x, y, w, 46), SOMBRA, .16), (lambda: c.rectangle(x, base - 46, w, 46), '#6b4a34', .22))
        for _ in range(7):   # reboco descascado
            a, b = x + r.uniform(16, w - 70), r.uniform(y + 70, base - 330); c.move_to(a, b); c.line_to(a + r.uniform(18, 40), b); c.move_to(a + 10, b + 11); c.line_to(a + r.uniform(30, 48), b + 11); linha(c, 2.6, mix(k, '#5a3a28', .3))
        def telha(): poli(c, [(x - 20, y), (x + 12, y - 52), (x + w - 12, y - 52), (x + w + 20, y)])
        forma(c, telha, '#c5623a', 7, (lambda: c.rectangle(x - 20, y - 18, w + 40, 18), SOMBRA, .25))
        n = int(w // 34)
        for j in range(1, n): a = x + w * j / n; c.move_to(a + (a - x - w / 2) * -.05, y - 48); c.line_to(a + (a - x - w / 2) * .06, y - 3)
        linha(c, 3, '#7d3418')
        lj = 62; esp = (w - 40) / nj
        for l in range(int((h - 420) // 176) + 1):
            for j in range(nj): ac = noite and r.random() < .5; janela(c, x + 20 + esp * j + (esp - lj) / 2, y + 62 + l * 176, lj, 112, ven, ac, r, l == 1 and j % 2 == 0)
        # porta e toldo
        px = x + w * (.3 if i % 2 else .62) - 55; loja = i in (2, 3)
        def porta(): c.new_path(); c.move_to(px, base); c.line_to(px, base - 190); c.arc(px + 55, base - 190, 55, TAU / 2, 0); c.line_to(px + 110, base); c.close_path()
        forma(c, porta, '#7a4a2e', 7, (lambda: c.rectangle(px + 78, base - 260, 40, 270), '#2a120a', .25))
        c.move_to(px + 55, base - 240); c.line_to(px + 55, base); [(c.move_to(px + a, base - 170), c.line_to(px + a, base - 24)) for a in (22, 88)]; linha(c, 3.5, '#4a2816'); el(c, px + 68, base - 92, 6, 6); tinta(c, '#e3ab35', 3)
        if loja:
            tx, tw = x + 14, w - 28; m = 7
            for j in range(m):
                a = tx + j * tw / m; q = tw / m; c.new_path(); c.move_to(a, base - 356); c.line_to(a + q, base - 356); c.line_to(a + q, base - 286); c.arc(a + q / 2, base - 286, q / 2, 0, TAU / 2); c.close_path(); tinta(c, VERM if j % 2 == 0 else '#fbf4e6', 5)
            c.rectangle(tx, base - 262, tw, 26); c.set_source_rgba(.15, .05, .03, .14); c.fill()
    # varal de bandeirinhas
    for x0, y0, x1, y1, f in ((-20, 1010, 660, 1010, 90), (660, 1010, 1340, 990, 90)):
        q = lambda k: (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k + 4 * k * (1 - k) * f); c.new_path(); [c.line_to(*q(j / 30)) for j in range(31)]; linha(c, 4)
        for j in range(9): a, b = q((j + .5) / 9); poli(c, [(a - 27, b), (a + 27, b + 1), (a, b + 54)]); tinta(c, ('#e3ab35', '#9cc0e2', '#fbf4e6', VERM)[j % 4], 4.5)
    # calcamento
    D.grad(c, 0, base, 0, H, '#cbbd9f', '#b5a586'); c.rectangle(0, base, LB, H - base); c.fill(); c.rectangle(0, base, LB, 34); c.set_source_rgba(.25, .13, .08, .16); c.fill()
    for j in range(9):
        q = 34 + j * 7; y = base + 34 + j * 26 + j * j * 2.7
        for i in range(-1, int(LB // (q * 2.1)) + 2): el(c, i * q * 2.1 + (j % 2) * q + r.uniform(-7, 7), y + r.uniform(-4, 4), q * .84, q * .28); cor(c, mix('#b8a888', '#8d7b5e', r.random() * .75), .55); c.fill()
    c.move_to(0, base); c.line_to(LB, base); linha(c, 7)
    if hora == 'tarde': c.set_source_rgba(.95, .45, .15, .13); c.paint()
    if noite:
        c.set_operator(cairo.OPERATOR_MULTIPLY); D.grad(c, 0, 0, 0, H, '#9a90cc', '#8478b4'); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        for x in (240, 1010): c.rectangle(x - 5, 1130, 10, 366); tinta(c, '#2a2024', 4); rr(c, x - 26, 1068, 52, 66, 10); tinta(c, '#f7cf6e', 6); brilho(c, x, 1100, 330, '#f7c95a', .55)


def lousa(c):
    r = random.Random(3); D.grad(c, 0, 0, 0, 1492, '#ded3ba', '#f1e8d2'); c.paint()
    for x, y, w, h in ((130, 560, 1060, 640),):
        rr(c, x + 14, y + 20, w, h, 16); c.set_source_rgba(.2, .1, .05, .22); c.fill(); rr(c, x, y, w, h, 16); tinta(c, '#6b4028', 8); rr(c, x + 24, y + 24, w - 48, h - 48, 8); tinta(c, '#24513f', 6); c.save(); rr(c, x + 24, y + 24, w - 48, h - 48, 8); c.clip()
        for _ in range(9): el(c, r.uniform(x, x + w), r.uniform(y, y + h), r.uniform(90, 220), r.uniform(14, 40), -.3); cor(c, '#ffffff', .035); c.fill()
        for s, a, b, q in (('E = mc²', 210, 690, 62), ('fé  =  já é seu', 210, 790, 66), ('QUERER = FALTA', 690, 680, 60), ('ASSUMIR > PEDIR', 672, 770, 60)): fonte(c, 'Caveat Brush', q); c.move_to(a, b); cor(c, '#f4eedd', .88); c.show_text(s)
        c.restore(); rr(c, x + 330, y + h - 10, 400, 22, 6); tinta(c, '#8a5636', 5); rr(c, x + 380, y + h - 22, 46, 13, 5); tinta(c, '#fbf4e6', 3); rr(c, x + 450, y + h - 22, 34, 13, 5); tinta(c, '#e8a0a0', 3)
    piso(c, 1492, '#cda678', '#a97a4e')


def piso(c, y, a, b):
    D.grad(c, 0, y, 0, H, a, b); c.rectangle(0, y, LB, H - y); c.fill()
    for j in range(1, 6): yy = y + j * 40 + j * j * 7; c.move_to(0, yy); c.line_to(LB, yy)
    for j in range(5):
        for i in range(5): x = (i * 290 + j * 130) % LB; c.move_to(x, y + j * 40 + j * j * 7); c.line_to(x, y + (j + 1) * 40 + (j + 1) ** 2 * 7)
    linha(c, 3, mix(b, '#5a3018', .35)); c.move_to(0, y); c.line_to(LB, y); linha(c, 7)


def listras(c, a, b, w=66):
    cor(c, a); c.paint(); cor(c, b)
    for i in range(0, LB // w + 2, 2): c.rectangle(i * w, 0, w, H); c.fill()


def quarto(c, noite):
    listras(c, '#ead9b8', '#e0cba4'); r = random.Random(8)
    rr(c, 700, 330, 400, 560, 8); tinta(c, '#6b4028', 8); 
    def v(): rr(c, 724, 354, 352, 512, 4)
    c.save(); v(); c.clip(); D.grad(c, 0, 354, 0, 866, *(('#241d44', '#54427c') if noite else ('#a9cbe6', '#f1e6c8'))); c.paint()
    if noite: [(el(c, r.uniform(724, 1076), r.uniform(354, 640), 2.6, 2.6), cor(c, '#f6e9c4'), c.fill()) for _ in range(26)]; el(c, 1000, 440, 40, 40); cor(c, '#f3e2b4'); c.fill()
    for x, w, h, k in ((716, 120, 210, '#8fb4d6'), (836, 130, 290, '#e0c69a'), (966, 130, 180, '#efe0ba')): c.rectangle(x, 866 - h, w, h); tinta(c, k, 5); poli(c, [(x - 8, 866 - h), (x + w / 2, 840 - h), (x + w + 8, 866 - h)]); tinta(c, '#c5623a', 5); [(c.rectangle(x + 22 + j * 46, 900 - h, 28, 44), tinta(c, '#f2c25a' if noite else '#4a3833', 4)) for j in (0, 1)]
    c.restore(); v(); linha(c, 6); c.move_to(900, 354); c.line_to(900, 866); c.move_to(724, 600); c.line_to(1076, 600); linha(c, 9, '#6b4028')
    for s in (-1, 1): 
        x = 900 + s * 236
        def cort(): c.new_path(); c.move_to(x - 62, 300); c.line_to(x + 62, 300); c.curve_to(x + 46, 560, x + 74, 760, x + 56, 960); c.line_to(x - 60, 960); c.curve_to(x - 76, 760, x - 46, 560, x - 62, 300); c.close_path()
        forma(c, cort, '#c9606c', 6, (lambda: c.rectangle(x + 14, 290, 30, 700), '#4d0610', .2), (lambda: c.rectangle(x - 40, 290, 16, 700), '#4d0610', .15))
    c.move_to(590, 298); c.line_to(1210, 298); linha(c, 14, '#6b4028')
    for x, y, w, h, k in ((200, 420, 190, 240, '#9cc0e2'), (430, 520, 130, 160, '#e3ab35')): rr(c, x, y, w, h, 5); tinta(c, '#6b4028', 6); c.rectangle(x + 16, y + 16, w - 32, h - 32); tinta(c, k, 4); coracao(c, x + w / 2, y + h / 2, w * .17); tinta(c, VERM, 4)
    # sofa rosa do video antigo
    c.rectangle(120, 1480, 560, 30); c.set_source_rgba(.2, .08, .05, .2); c.fill()
    for x in (170, 600): rr(c, x, 1450, 26, 48, 5); tinta(c, '#6b4028', 5)
    for a, b, w, h, k in ((130, 1080, 530, 250, '#e39aa0'), (130, 1280, 530, 180, '#d98890')):
        def s_(): rr(c, a, b, w, h, 44)
        forma(c, s_, k, 7, (lambda: c.rectangle(a, b + h - 46, w, 46), '#5a1020', .16), (lambda: rr(c, a + 40, b + 18, w - 80, 14, 7), '#ffffff', .25))
    for a in (96, 620): rr(c, a, 1190, 76, 280, 36); tinta(c, '#e39aa0', 7)
    rr(c, 1090, 1330, 130, 162, 14); tinta(c, '#b9603c', 6); [(c.save(), c.translate(1155, 1332), c.rotate(a * .36), el(c, 0, -110, 26, 112), tinta(c, '#4f8a5c', 5), c.restore()) for a in range(-3, 4)]
    piso(c, 1492, '#c49a6c', '#a3764a'); el(c, 640, 1640, 480, 86); tinta(c, '#b8434c', 6); el(c, 640, 1640, 430, 68); linha(c, 5, '#f4ead6')
    if noite: c.set_operator(cairo.OPERATOR_MULTIPLY); D.grad(c, 0, 0, 0, H, '#8f86c4', '#9c8cba'); c.paint(); c.set_operator(cairo.OPERATOR_OVER); brilho(c, 900, 640, 560, '#c9d4ff', .2)


def praia(c, hora):
    noite = hora == 'noite'; r = random.Random(4); D.grad(c, 0, 0, 0, 1130, *(('#1c1638', '#463468', '#8a5478') if noite else ('#a9cbe6', '#dfe6d6', '#f3e6c4'))); c.paint()
    if noite: [(el(c, r.uniform(0, LB), r.uniform(0, 760), 2.6, 2.6), cor(c, '#f6e9c4', r.uniform(.4, 1)), c.fill()) for _ in range(80)]
    else:
        brilho(c, 930, 420, 380, '#f7dc92', .7); el(c, 930, 420, 92, 92); tinta(c, '#efbf4c', 6)
        for x, y in ((260, 330), (560, 560)): [(el(c, x + dx, y + dy, z, z * .55), cor(c, '#fbf5e6', .9), c.fill()) for dx, dy, z in ((0, 0, 80), (80, 12, 56), (-74, 14, 54), (22, -32, 54))]
    for x, w, h in ((-60, 420, 150), (900, 520, 190)): c.new_path(); c.move_to(x, 1130); c.curve_to(x + w * .3, 1130 - h, x + w * .7, 1130 - h, x + w, 1130); c.close_path(); tinta(c, '#6f9a78' if not noite else '#2d2a4c', 6)
    D.grad(c, 0, 1130, 0, 1420, *(('#2c2f62', '#4a4a86') if noite else ('#5f9cc0', '#a8d0d6'))); c.rectangle(0, 1130, LB, 330); c.fill(); c.move_to(0, 1130); c.line_to(LB, 1130); linha(c, 6)
    for j in range(6):
        for i in range(8): x = i * 190 + (j % 2) * 90; y = 1168 + j * 38; c.move_to(x, y); c.curve_to(x + 22, y - 13, x + 44, y - 13, x + 66, y); linha(c, 5, mix('#ffffff', '#5f9cc0', .15) if not noite else '#7a78b4')
    def areia(): c.new_path(); c.move_to(-10, H); c.line_to(-10, 1420); [c.line_to(i, 1408 + math.sin(i / 130) * 20) for i in range(0, LB + 40, 20)]; c.line_to(LB + 20, H); c.close_path()
    areia(); cor(c, '#fbf5e6'); c.set_line_width(38); c.stroke(); forma(c, areia, '#ead09a' if not noite else '#7d6a86', 6); [(el(c, r.uniform(0, LB), r.uniform(1480, H), 4, 2.5), cor(c, '#a8834e', .5), c.fill()) for _ in range(120)]
    c.save(); c.translate(1120, 1470); poli(c, [(-14, 0), (14, 0), (30, -560), (12, -560)]); tinta(c, '#8a5636', 6); c.translate(20, -560); [(c.save(), c.rotate(a), el(c, 0, -120, 30, 128), tinta(c, '#4f8a5c' if not noite else '#2f4a4c', 5), c.restore()) for a in (-1.9, -1.2, -.5, .3, 1, 1.7)]; c.restore()


def festa(c):
    listras(c, '#efc4bf', '#e8b3ae', 80)
    for x0, y0, f in ((-20, 420, 110), (640, 420, 110)):
        q = lambda k: (x0 + 690 * k, y0 + 4 * k * (1 - k) * f); c.new_path(); [c.line_to(*q(j / 30)) for j in range(31)]; linha(c, 4)
        for j in range(8): a, b = q((j + .5) / 8); poli(c, [(a - 32, b), (a + 32, b + 1), (a, b + 66)]); tinta(c, ('#e3ab35', '#9cc0e2', '#fbf4e6', VERM)[j % 4], 5)
    for x, y, k in ((190, 760, VERM), (290, 680, '#e3ab35'), (1050, 700, '#9cc0e2'), (1150, 790, '#4f8a5c')):
        c.move_to(x, y + 96); c.curve_to(x + 26, y + 240, x - 26, y + 360, x, y + 520); linha(c, 4)
        def ba(): el(c, x, y, 72, 88)
        forma(c, ba, k, 6, (lambda: el(c, x + 34, y + 30, 60, 80), '#2a0808', .15), (lambda: el(c, x - 26, y - 34, 13, 21, .4), '#ffffff', .6)); poli(c, [(x - 11, y + 102), (x + 11, y + 102), (x, y + 86)]); tinta(c, k, 4)
    piso(c, 1492, '#c49a6c', '#a3764a')


def fundo(nome):
    if nome in _bg: return _bg[nome]
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, LB, H); c = cairo.Context(sf); lugar, _, hora = nome.partition('-'); hora = hora or 'dia'; v = _filtro[0]; _filtro[0] = False
    if lugar == 'rua': vila(c, hora)
    elif lugar == 'laje': lousa(c) if hora == 'tarde' else raios(c, '#5fb394', '', .4, 660, 1000)
    elif lugar == 'quarto': quarto(c, hora == 'noite')
    elif lugar == 'praia': praia(c, hora)
    else: festa(c)
    _filtro[0] = v; _bg[nome] = sf; return sf
D.fundo = fundo


RAIOS = {'#e8344e': ('#b93a40', '#dca49a'), '#5a3aa8': ('#dba93f', '#efdcae'), '#1f8f7a': ('#94c0a3', '#e8e2c8'), '#c2417a': ('#dd9b98', '#f0d3c8'), '#2f5fb3': ('#9dbcd6', '#e9e2cd'), '#3d2a7d': ('#dd9b98', '#f0d3c8'), '#2a1a66': ('#2d2050', '#40306c'), '#5fb394': ('#a4cbb0', '#ece6cd'), 'final': ('#c8562c', '#e6ae38')}
def raios(c, k1, k2, t, cx=540, cy=900):
    a, b = RAIOS.get(k1, (k1, k2)); cor(c, b); c.paint(); cor(c, a); n = 20
    for i in range(n): g = i * TAU / n + t * .12; poli(c, [(cx, cy), (cx + math.cos(g) * 2100, cy + math.sin(g) * 2100), (cx + math.cos(g + TAU / n / 2) * 2100, cy + math.sin(g + TAU / n / 2) * 2100)]); c.fill()
    brilho(c, cx, cy, 760, '#fff8e2' if k1 != '#2a1a66' else '#8a6cc0', .6)
D.raios = raios


def halo(c, x, y, t, a):
    """luz dourada girando atras do Jeff"""
    for i in range(12):
        g = i * TAU / 12 + t * .3; p = cairo.RadialGradient(x, y, 60, x, y, 720); p.add_color_stop_rgba(0, *rgb('#f7c94f', .62 * a)); p.add_color_stop_rgba(1, *rgb('#f7c94f', 0)); poli(c, [(x, y), (x + math.cos(g) * 900, y + math.sin(g) * 900), (x + math.cos(g + .27) * 900, y + math.sin(g + .27) * 900)]); c.set_source(p); c.fill()
D.halo = halo


# ---------------------------------------------------------------- letreiros: faixa vermelha costurada, carimbo, plaquinha e letra dourada
def contorno(c, s, x, y, tam, k, lw=.2, maxw=9999):
    tam = caber(c, FT, s, tam, maxw); c.move_to(x - larg(c, s) / 2, y); c.text_path(s); cor(c, INK); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(tam * lw); c.stroke_preserve(); cor(c, k); c.fill(); return tam


def titulo(c, s, x, y, tam, k='coral', rot=-.03, esc=1, maxw=980):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(esc, esc)
    if k == 'coral':
        tam = caber(c, FT, s, tam * .94, maxw - 190); w = larg(c, s) + 90; h = tam * 1.5
        for s_ in (-1, 1):
            poli(c, [(s_ * (w / 2 - 30), -h / 2 + 26), (s_ * (w / 2 + 62), -h / 2 + 26), (s_ * (w / 2 + 30), 26), (s_ * (w / 2 + 62), h / 2 + 26), (s_ * (w / 2 - 30), h / 2 + 26)]); tinta(c, '#7d1620', 7); poli(c, [(s_ * w / 2, h / 2), (s_ * (w / 2 - 30), h / 2), (s_ * (w / 2 - 30), h / 2 + 26)]); tinta(c, '#4d0a12', 5)
        def f(): c.rectangle(-w / 2, -h / 2, w, h)
        forma(c, f, VERM, 7, (lambda: c.rectangle(-w / 2, h / 2 - h * .2, w, h * .2), '#3a0408', .22), (lambda: c.rectangle(-w / 2, -h / 2, w, h * .1), '#ffffff', .1))
        c.rectangle(-w / 2 + 14, -h / 2 + 14, w - 28, h - 28); c.set_dash([14, 9]); cor(c, '#f7d9c4', .9); c.set_line_width(3.5); c.stroke(); c.set_dash([]); contorno(c, s, 0, tam * .36, tam, '#e8b03c', .17)
    elif k == 'amarelo': contorno(c, s, 5, tam * .36 + 9, tam, INK, .24, maxw); contorno(c, s, 0, tam * .36, tam, '#e8b03c', .2, maxw)
    else: carimbo(c, s, tam * .8, k, maxw)
    c.restore()
D.titulo = titulo


def carimbo(c, s, tam, k, maxw):
    kk = D.CORES.get(k, k); tam = caber(c, FT, s, tam, maxw - 80); w = larg(c, s) + 64; h = tam * 1.5; rr(c, -w / 2 + 6, -h / 2 + 9, w, h, 16); c.set_source_rgba(.12, .06, .04, .3); c.fill(); rr(c, -w / 2, -h / 2, w, h, 16); cor(c, '#faf2e0'); c.fill()
    rr(c, -w / 2, -h / 2, w, h, 16); cor(c, kk); c.set_line_width(9); c.stroke(); rr(c, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 9); c.set_line_width(2.5); c.stroke(); fonte(c, FT, tam); c.move_to(-larg(c, s) / 2, tam * .36); cor(c, kk); c.show_text(s)


def fita(c, s, x, y, tam, k='amarelo', rot=.025, esc=1, maxw=960):
    c.save(); c.translate(x, y); c.rotate(rot * .7); c.scale(esc, esc)
    if k in ('creme', 'amarelo'):
        tam = caber(c, FT, s, tam * .86, maxw - 70); w = larg(c, s) + 66; h = tam * 1.5; rr(c, -w / 2 + 5, -h / 2 + 11, w, h, 18); cor(c, INK); c.fill(); rr(c, -w / 2, -h / 2, w, h, 18); tinta(c, '#faf2e0' if k == 'creme' else '#e8b03c', 6.5); rr(c, -w / 2 + 12, -h / 2 + 9, w - 24, h * .16, 6); cor(c, '#ffffff', .35); c.fill(); fonte(c, FT, tam); c.move_to(-larg(c, s) / 2, tam * .36); cor(c, INK); c.show_text(s)
    else: carimbo(c, s, tam * .9, k, maxw)
    c.restore()
D.fita = fita; D.contorno = contorno


# ---------------------------------------------------------------- papel, vinheta e granulado por cima de tudo
_pap = []
def papel(c, T):
    if not _pap:
        g = np.random.default_rng(1); hh, ww = H + 64, W + 64
        def suave(a, n):
            for _ in range(2): a = sum(np.roll(a, i, 0) for i in range(-n, n + 1)) / (2 * n + 1); a = sum(np.roll(a, i, 1) for i in range(-n, n + 1)) / (2 * n + 1)
            return a / a.std()
        z = .55 * g.standard_normal((hh, ww)) + .8 * suave(g.standard_normal((hh, ww)), 2) + .5 * suave(g.standard_normal((hh, ww)), 24)
        yy, xx = np.mgrid[0:hh, 0:ww]; vin = np.clip((np.hypot((xx - ww / 2) / 860, (yy - hh * .48) / 1330) - .52) / .5, 0, 1) ** 1.6
        for sinal, forca in ((-1, 8.5), (1, 6)):
            st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, ww); b = np.zeros((hh, st), np.uint8); b[:, :ww] = np.clip(np.clip(z * sinal, 0, 4) * forca, 0, 60); buf = bytearray(b.tobytes()); _pap.append((cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_A8, ww, hh, st), buf))
        b = np.zeros((hh, st), np.uint8); b[:, :ww] = vin * 118; buf = bytearray(b.tobytes()); _pap.append((cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_A8, ww, hh, st), buf))
    dx, dy = -14, -30; c.identity_matrix()   # papel parado: mexer o grao dobrava o tamanho do arquivo
    cor(c, '#3a1c0c'); c.mask_surface(_pap[2][0], -32, -32); c.mask_surface(_pap[0][0], dx, dy); cor(c, '#fff8e4'); c.mask_surface(_pap[1][0], dx, dy)
D.papel = papel
D.vinheta = lambda c, forca=1: None


# ---------------------------------------------------------------- objetos
_obj = com_filtro(D.objeto)
def objeto(c, nome, x, y, esc=1, t=0):
    if nome not in ('carta', 'cartas'): return _obj(c, nome, x, y, esc, t)
    c.save(); c.translate(x, y + math.sin(t * 2.4) * 8 * min(1, esc)); c.scale(esc, esc)
    for i, a in ((-1, -.14), (1, .14), (0, 0)) if nome == 'cartas' else ((0, 0),):
        c.save(); c.translate(i * 172, abs(i) * 20 + math.sin(t * 2 + i) * 5); c.rotate(a); q = min(1, max(0, (t - .12 * (i + 1)) / .35)); c.scale(max(.05, math.sin(q * TAU / 4)) if nome == 'cartas' else 1, 1)
        rr(c, -72, -112, 156, 244, 14); c.set_source_rgba(.05, .02, .08, .35); c.fill(); rr(c, -78, -122, 156, 244, 14); tinta(c, '#33245f', 6); rr(c, -66, -110, 132, 220, 8); cor(c, '#e8b03c'); c.set_line_width(3); c.stroke()
        for j in range(12): g = j * TAU / 12 + t * .4; r1 = 54 if j % 2 else 46; c.move_to(math.cos(g) * 32, -14 + math.sin(g) * 32); c.line_to(math.cos(g) * r1, -14 + math.sin(g) * r1)
        linha(c, 4, '#e8b03c'); el(c, 0, -14, 23, 23); tinta(c, '#f0c04a', 3.5, '#a87418'); texto(c, 'JEFF', 0, 88, FT, 24, '#e8b03c'); c.restore()
    c.restore()
D.objeto = objeto; D.celular = com_filtro(D.celular); D.confete = com_filtro(D.confete); D.fogos = com_filtro(D.fogos)


def placa_qi(c, x, y, esc):
    c.save(); c.translate(x, y); c.scale(esc, esc); rr(c, -205, -52, 420, 124, 22); cor(c, INK); c.fill(); rr(c, -210, -62, 420, 124, 22); tinta(c, '#faf2e0', 6.5); fonte(c, FT, 78); c.move_to(-160, 28); cor(c, '#2b3c60'); c.show_text('QI:')
    c.new_path(); c.move_to(62, 0); c.curve_to(34, -38, -2, -30, -2, 0); c.curve_to(-2, 30, 34, 38, 62, 0); c.curve_to(90, -38, 126, -30, 126, 0); c.curve_to(126, 30, 90, 38, 62, 0); linha(c, 13, '#2b3c60'); c.restore()
D.placa_qi = placa_qi
