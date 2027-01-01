"""Monta o video: roteiro + voz com tempos -> mp4 1080x1920. Uso: python video.py pasta [--so 3.2,10.5]"""
import json, math, re, subprocess, sys, wave
from multiprocessing import Pool
from pathlib import Path
import cairo, numpy as np
import desenho as D
import historias  # acrescenta as cenas das historias inteiras em V
import classico   # visual da vila italiana: troca personagens, cenarios e letreiros
from cenas import V

FPS = 30; POS = D.POSES
FRASE = re.compile(r'(?<=[.!?…])\s+')
FORTE = re.compile(r'foda|porra|caralho|dane|luca|jeff|pina|nunca|nada|tudo|seu|sua|voc[eê]', re.I)
ruim = re.compile(r'foda|porra|caralho', re.I)
suave = lambda k: 1 - (1 - max(0, min(1, k))) ** 3
def salto(k): k = max(0, min(1, k)); return 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2
SC = 'amarelo coral verde lilas rosa'.split()


def linhas(s, mx=15):
    """divide um letreiro em ate 2 linhas equilibradas"""
    p = s.split()
    if len(s) <= mx or len(p) < 2: return [s]
    return min(([' '.join(p[:i]), ' '.join(p[i:])] for i in range(1, len(p))), key=lambda z: max(map(len, z)))


class Filme:
    def __init__(f, pasta):
        f.p = Path(pasta); f.r = json.loads((f.p / 'roteiro.json').read_text()); f.w = json.loads((f.p / 'palavras.json').read_text())
        with wave.open(str(f.p / 'voz.wav')) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; sr = w.getframerate()
        f.dur = len(a) / sr + .7; n = int(f.dur * FPS) + 1; h = sr // FPS
        e = np.array([math.sqrt(float((a[i * h:(i + 1) * h] ** 2).mean())) if len(a[i * h:(i + 1) * h]) else 0 for i in range(n)]); f.amp = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)
        f.sfx = []; f.cenas = []; f.montar(); f.legendas()

    # ---- pedacos
    def parte(f, s):
        """frase comprida vira dois ou tres cortes, sempre numa virgula"""
        p = s[0].split()
        if len(p) < 9: return [s]
        cor = [i + 1 for i, w in enumerate(p[:-3]) if w[-1] in ',:' and i >= 2]; out = []; a = 0
        for k in cor:
            if k - a >= 3: out.append((' '.join(p[a:k]), s[1] + a, s[1] + k)); a = k
        out.append((' '.join(p[a:]), s[1] + a, s[2])); fim = []
        for tx, i, j in out:         # sem virgula: corta perto do meio, de preferencia antes de "e", "que", "pra"
            q = tx.split()
            while len(q) > 10:
                alvo = min(7, len(q) // 2); k = min(range(3, len(q) - 3), key=lambda n: abs(n - alvo) + (0 if q[n] in ('e', 'que', 'pra', 'com', 'no', 'na', 'porque', 'esperando') else 2.5)); fim.append((' '.join(q[:k]), i, i + k)); q = q[k:]; i += k
            fim.append((' '.join(q), i, j))
        return fim
    def montar(f):
        i = 0; v = V[f.r['h']]; ix = f.r['idx']; tudo = []
        for nome, tx in f.r['p']:
            fr = []
            for s in FRASE.split(tx):
                n = len(s.split()); fr.append((s, i, i + n)); i += n
            if nome in ('Dor', 'Pina muda', 'Luca volta'): fr = [q for s in fr for q in f.parte(s)]
            tudo.append((nome, fr))
        ini = lambda k: f.w[k]['s'] if k < len(f.w) else f.dur
        plano = []
        def junta(fr, mn, mxn=9):
            g = []; 
            for s in fr:
                if g and ini(g[-1][-1][2]) - ini(g[-1][0][1]) < mn: g[-1].append(s)
                else: g.append([s])
            if len(g) > 1 and ini(g[-1][-1][2]) - ini(g[-1][0][1]) < mn * .8: u = g.pop(); g[-1] += u
            while len(g) > mxn: g[-2] += g.pop()
            return g
        for nome, fr in tudo:
            if nome == 'Gancho': plano.append((ini(fr[0][1]), f.gancho(fr)))
            elif nome == 'Dor':
                d = v['d'][ix['d']]
                for k, g in enumerate(junta(fr, 1.8, 7)): plano.append((ini(g[0][1]), f.dor(d, k, ini(g[0][1]))))
            elif nome == 'Jeff entra': plano.append((ini(fr[0][1]), f.entra(fr[0], ini)))
            elif nome == 'Jeff explica':
                j = v['j'][ix['j']]
                for k, g in enumerate(junta(fr, 2.2, 5)): plano.append((ini(g[0][1]), f.explica(j, k, ' '.join(s[0] for s in g))))
            elif nome == 'Virada':
                for k, g in enumerate(junta(fr, 1.3, 3)): plano.append((ini(g[0][1]), f.virada(g, k)))
            elif nome == 'Foda-se':
                n = 0; k = 0
                while k < len(fr):
                    s = fr[k]
                    if s[0].endswith('?') and k + 1 < len(fr): plano.append((ini(s[1]), f.carta(s[0], ini(fr[k + 1][1]) - ini(s[1]), n, fr[k + 1][0]))); f.sfx += [(ini(s[1]), 'whoosh'), (ini(fr[k + 1][1]), 'carimbo')]; n += 1; k += 2
                    else: plano.append((ini(s[1]), f.grito(s[0], n))); f.sfx.append((ini(s[1]), 'carimbo')); k += 1
            elif nome == 'Pina muda':
                p = v['p'][ix['d']]; g = junta(fr, 1.8, 6)
                for k, q in enumerate(g): plano.append((ini(q[0][1]), f.muda(p, k, q)))
            elif nome == 'Luca volta':
                l = v['l'][ix['l']]; g = junta(fr, 1.9, 6)
                for k, q in enumerate(g): plano.append((ini(q[0][1]), f.volta(l, k)))
            elif nome == 'Fecho':
                resto = fr[:]; k = 0
                while k < len(resto):
                    s = resto[k][0]; a = ini(resto[k][1])
                    if s.startswith('Eu falei'):
                        m = k + 1
                        while m < len(resto) and not re.match(r'(Quer|Tira|Para|Você|Taca|Liga)', resto[m][0]) and m < k + 2 and len(resto[m][0].split()) < 4: m += 1
                        plano.append((a, f.falei())); k = m
                    elif s.startswith('Quer'):
                        m = k + 1
                        if m < len(resto) and re.match(r'(Tira|Faz)', resto[m][0]): m += 1
                        plano.append((a, f.convite())); k = m
                    elif re.match(r'(O de fora|Não é)', s) or any(z[0].startswith('Quer') for z in resto[k + 1:]) or (k and resto[k - 1][0].startswith('Eu falei')): plano.append((a, f.virada([resto[k]], 1))); k += 1
                    else: plano.append((a, f.final(resto[k:]))); k = len(resto)
        plano.sort(key=lambda z: z[0]); plano[0] = (0, plano[0][1])
        for k, (a, fn) in enumerate(plano):
            b = plano[k + 1][0] if k + 1 < len(plano) else f.dur; f.cenas.append((max(0, a - .06) if k else 0, b - .06 if k + 1 < len(plano) else f.dur, fn))
            if k and not any(abs(x[0] - a) < .25 for x in f.sfx): f.sfx.append((max(0, a - .1), 'corte'))
        f.sfx.append((.05, 'carimbo'))

    # ---- utilidades de cena
    def bg(f, c, nome, t, dur, foco=0, esc=0):
        c.set_source_surface(D.fundo(nome), -120 - 46 * math.sin(t * .35 + foco) - foco * 50, 0); c.paint()
    def cam(f, c, t, z0=1.0, z1=1.06, dur=3, cx=540, cy=1150, treme=0):
        z = z0 + (z1 - z0) * min(1, t / max(.1, dur)); c.translate(cx, cy); c.scale(z, z); c.translate(-cx + treme * math.sin(t * 71) * 16, -cy + treme * math.cos(t * 83) * 14)
    def letra(f, c, t, s, y=330, k='amarelo', atraso=.12):
        """primeira linha em relevo, segunda em fita"""
        if not s: return
        L = linhas(s.upper())
        q = salto((t - atraso) / .28)
        if t > atraso: (D.fita if len(L) == 1 and len(s) > 9 else D.titulo)(c, L[0], 540, y, 118 if len(L) > 1 or len(s) <= 9 else 96, 'coral' if k == 'amarelo' and (len(L) > 1 or len(s) <= 9) else k, -.03, q)
        if len(L) > 1 and t > atraso + .14: D.fita(c, L[1], 540, y + 150, 92, k, .025, salto((t - atraso - .14) / .28))

    def tarja(f, c, s, y, k, rot, esc):
        L = linhas(s.upper(), 24); [D.fita(c, l, 540, y + i * 112, 78, k, rot * (1 - 2 * i), esc) for i, l in enumerate(L)]
    # ---- cenas
    def gancho(f, fr):
        s = ' '.join(x[0] for x in fr); s = re.sub(r'[?!.]+$', lambda m: m.group(0)[0], s.replace('"', ''))
        p = s.split(); L = []; ln = ''
        for w in p:
            if len(ln) + len(w) > 14 and ln: L.append(ln); ln = w
            else: ln = (ln + ' ' + w).strip()
        L.append(ln); perg = s.endswith('?')
        def d(c, t, dur, m):
            c.save(); f.cam(c, t, 1.12, 1.0, .5, treme=max(0, 1 - t * 2.6)); f.bg(c, 'rua-tarde', t, dur)
            k = suave(t / .35); D.ator(c, 'luca', 800 + (1 - k) * 400, 1530, 1.06, t, e='choque', pose=POS['maos'] if not perg else POS['normal'], olha=(-1, 0))
            D.ator(c, 'pina', 330, 1530 - abs(math.sin(t * 7)) * 16 * (not perg), 1.12, t, e='choque' if perg else 'raiva', pose=POS['rosto'] if perg else POS['cima'], fala=m); c.restore()
            for i, l in enumerate(L[:4]):
                a = .02 + i * .16
                if t > a: (D.titulo if i % 2 == 0 else D.fita)(c, l.upper(), 540, 235 + i * 138, 112 if i % 2 == 0 else 90, 'coral' if i % 2 == 0 else 'amarelo', (-.03, .025)[i % 2], salto((t - a) / .25))
        return d
    def dor(f, d, k, _):
        s = d['t'][k] if k < len(d['t']) else ''; claro = d['b'] in ('festa',) or 'dia' in d['b']
        rim = '#ffe9b0' if not 'noite' in d['b'] else '#8fb6ff'; tem_obj = 'o' in d; tel = 'tela' in d
        perto = k % 4 in (1, 3) and not tem_obj
        def ator(c, t, dur, m):
            c.save(); f.cam(c, t, 1.0, 1.08, dur, cy=1250); f.bg(c, d['b'], t, dur, k % 2)
            if d.get('fogos'): D.fogos(c, t + k)
            D.ator(c, 'pina', 540 if not (tem_obj and k) else 330, 1580 if not perto else 1790, (2.0 if perto else 1.4) if not (tem_obj and k) else 1.2, t, rim=rim, e=('triste', 'choque', 'choro', 'triste', 'choro')[k % 5], pose=POS['celular'] if tel else POS[('triste', 'rosto', 'maos')[k % 3]], extra='celular' if tel else None, olha=(math.sin(t * 1.4) * .7, .5))
            if tem_obj and k: D.objeto(c, d['o'], 800, 1130, 1.0 * salto(t / .35), t)
            c.restore(); D.vinheta(c); f.letra(c, t, s, k=SC[k % 5])
        def tela(c, t, dur, m):
            f.bg(c, d['b'], t, dur); c.set_source_rgba(.12, .06, .04, .34); c.paint(); q = suave(t / .4); T = dict(d['tela'])
            if T['tipo'] == 'conversa': T['msgs'] = [(a, b, .35 + i * max(.45, dur / (len(T['msgs']) + 1.6))) for i, (a, b) in enumerate(T['msgs'])]
            D.celular(c, 540, 1035 + (1 - q) * 1100, 1.0 + .04 * t / max(1, dur), t, T, -.03 + math.sin(t) * .008); f.letra(c, t, s, 250, SC[k % 5])
        def obj(c, t, dur, m):
            D.raios(c, '#3d2a7d', '#48338f', t); D.objeto(c, d['o'], 540, 900, 1.75 * salto(t / .35), t); D.ator(c, 'pina', 210, 1590, .82, t, e='triste', pose=POS['triste'], olha=(1, -.8), rim='#c9b2ff'); f.letra(c, t, s, 290, SC[k % 5])
        return tela if tel and k % 2 == (0 if d['tela']['tipo'] != 'conversa' or k else 1) else obj if tem_obj and k % 3 == 2 else ator
    def entra(f, s, ini):
        ks = s[0].split(); at = next((ini(s[1] + i) - ini(s[1]) for i, w in enumerate(ks) if w.startswith('Jeff')), 1.2); f.sfx.append((ini(s[1]) + at, 'brilho'))
        def d(c, t, dur, m):
            c.save(); f.cam(c, t, 1.0, 1.1, dur, cx=640, cy=1150); f.bg(c, 'rua-dia', t, dur); q = suave((t - at + .35) / .5)
            if q > 0: D.halo(c, 750, 1080, t, q)
            D.ator(c, 'pina', 300, 1530, 1.1, t, e='choque' if q > .4 else 'triste', olha=(1, -.6)); D.ator(c, 'jeff', 750 + (1 - q) * 560, 1530, 1.08, t, e='confiante', pose=D.pose_mix('normal', 'queixo', suave((t - at - .3) * 2.5)), olha=(-.6, .2)); c.restore(); D.vinheta(c, .6)
            if t > at + .2: D.titulo(c, 'JEFF', 540, 300, 150, 'coral', -.03, salto((t - at - .2) / .28))
            if t > at + .6: D.placa_qi(c, 540, 475, salto((t - at - .6) / .28))
        return d
    def explica(f, j, k, s):
        m1 = re.match(r'Quem (.+?) (assume|esquece|dá|responde) (.+?)[.!]', s)
        def dois(c, t, dur, m):
            c.save(); f.cam(c, t, 1.0, 1.07, dur, cx=600, cy=1100); f.bg(c, 'laje-tarde', t, dur); D.ator(c, 'pina', 270, 1580, 1.1, t, e='choque' if k == 0 else 'triste', olha=(1, -.5))
            D.ator(c, 'jeff', 740, 1580, 1.14, t, e='confiante', fala=m, pose=D.pose_mix('normal', 'apontaE', suave(t * 3) * (.85 + .15 * math.sin(t * 5))), olha=(-1, .3)); c.restore(); D.vinheta(c, .7); f.letra(c, t, j['t'] if k == 0 else None)
        def obj(c, t, dur, m):
            D.raios(c, '#2f5fb3', '#3a6cc4', t, 640, 860); D.objeto(c, j['o'], 640, 840, 1.6 * salto(t / .35), t); D.ator(c, 'jeff', 230, 1610, .98, t, e='confiante', fala=m, pose=POS['aponta'], olha=(1, -.6), rim='#ffffff')
            if m1: f.tarja(c, 'QUEM ' + m1.group(1), 230, 'creme', -.02, salto(t / .28)); (t > dur * .5) and f.tarja(c, m1.group(2) + ' ' + m1.group(3), 1290, 'coral', .02, salto((t - dur * .5) / .28))
            else: f.letra(c, t, j['t'], 270, 'verde')
        def perto(c, t, dur, m):
            c.save(); f.cam(c, t, 1.0, 1.09, dur, cy=800); f.bg(c, 'laje-tarde', t, dur, 1); D.ator(c, 'jeff', 540, 1980, 1.95, t, e='confiante', fala=m, pose=POS['mostra']); c.restore(); D.vinheta(c, .7)
            if m1: f.tarja(c, 'QUEM ' + m1.group(1), 170, 'creme', -.02, salto(t / .28)); (t > dur * .5) and f.tarja(c, m1.group(2) + ' ' + m1.group(3), 410, 'coral', .02, salto((t - dur * .5) / .28))
        return dois if k == 0 else obj if k == 1 else perto
    def virada(f, g, k):
        s = ' '.join(x[0] for x in g); s = re.sub(r' (n?essa|dessa) porra', '', s, flags=re.I); s = re.sub(r'[,]? ?(caralho|porra)', '', s, flags=re.I).strip('.!? '); s = re.split(r'(?<=[.!?])\s', s)[0].strip('.')
        def d(c, t, dur, m):
            c.save(); f.cam(c, t, 1.0, 1.1, dur, cy=850, treme=max(0, .5 - t * 1.6)); f.bg(c, 'laje-dia' if k else 'laje-tarde', t, dur, k)
            if k % 2 == 0: D.ator(c, 'jeff', 540, 1960, 1.9, t, e='raiva' if t < .5 else 'confiante', fala=m, pose=POS['mostra'])
            else: D.ator(c, 'pina', 540, 1640, 1.7, t, e='choque' if t < dur * .45 else 'confiante', pose=POS['normal'] if t < dur * .45 else POS['cintura'], olha=(.5, -.4))
            c.restore(); L = linhas(s.upper(), 16); q = salto(t / .3)
            if len(s) < 46: D.titulo(c, L[0], 540, 250, 108, SC[(k + 1) % 5], -.025, q); len(L) > 1 and t > .2 and D.titulo(c, L[1], 540, 395, 108, SC[(k + 1) % 5], .02, salto((t - .2) / .3))
        return d
    def grito(f, s, n):
        final = 'aca' in s or 'iga' in s
        def d(c, t, dur, m):
            D.raios(c, '#e8344e', '#ff5468', t * 3); tr = max(0, 1 - t * 2.2); c.save(); f.cam(c, t, 1.15, 1.0, .3, treme=tr); D.ator(c, 'pina', 330, 1580, 1.25, t, e='raiva', pose=POS['cima'], rim='#ffffff'); D.ator(c, 'jeff', 780, 1580, 1.12, t, e='raiva', pose=POS['cima'], fala=m, rim='#ffffff'); c.restore()
            D.titulo(c, 'TACA O' if 'dane' not in s else 'LIGA O', 540, 280, 150, 'amarelo', -.04, salto(t / .22)); t > .18 and D.titulo(c, 'FODA-SE!' if 'dane' not in s else 'DANE-SE!', 540, 470, 190, 'amarelo', .02, salto((t - .18) / .22))
        return d
    def carta(f, q, at, n, resp):
        ks = [('#5a3aa8', '#6a48bd'), ('#1f8f7a', '#27a58d'), ('#c2417a', '#d6548d'), ('#2f5fb3', '#3a6cc4')][n % 4]; poses = ['cintura', 'cruzado', 'tchau', 'cima']; L = linhas(q.upper(), 17)
        def d(c, t, dur, m):
            D.raios(c, *ks, t); b = t > at; tr = max(0, 1 - (t - at) * 3) if b else 0; c.save(); f.cam(c, t, 1, 1.04, dur, treme=tr * .9)
            D.ator(c, 'pina', 540, 1590, 1.45, t, e='confiante' if b else 'choque', pose=POS[poses[n % 4]] if b else POS['normal'], extra='oculos' if b and n % 4 == 1 else None, olha=(0, 0) if b else (0, -1), rim='#ffffff', fala=0); c.restore()
            for i, l in enumerate(L): D.fita(c, l, 540, 270 + i * 130, 88, 'creme', (-.02, .02)[i % 2], salto((t - i * .08) / .24))
            if b: k = (t - at) / .16; z = 1 + 1.6 * (1 - suave(k)); D.titulo(c, resp.strip('.!').upper() + '!', 540, 640, 182, 'coral' if n % 4 != 2 else 'amarelo', -.07, z, 860)
        return d
    def muda(f, p, k, g):
        def d(c, t, dur, m):
            c.save(); f.cam(c, t, 1.0, 1.08, dur, cy=1200); f.bg(c, p['b'], t, dur, k % 2)
            if p.get('fogos'): D.fogos(c, t + k)
            o = p.get('o') and k > 0 and k % 3 != 2; x = 330 if o else 540; q = suave(t * 4) if k == 0 else 1
            D.ator(c, 'pina', x, 1590 - (abs(math.sin(t * 6.4)) * 22 if p['a'] == 'cima' else 0), 1.42 if not o else 1.22, t, rim='#fff3c0', e=('raiva' if t < .5 else p['e']) if k == 0 else p['e'], pose=D.pose_mix('normal', p['a'] if p['a'] in POS else 'normal', q), extra=p.get('x')) if k % 3 != 2 else D.ator(c, 'pina', 540, 1800, 2.05, t, rim='#fff3c0', e='confiante', pose=POS['tchau'] if not p.get('x') else POS['cintura'], extra=p.get('x') or ('sorvete' if k == 2 else 'oculos'), olha=(.5 * math.sin(t), 0))
            if o: D.objeto(c, p['o'], 800, 1130, 1.0 * salto(t / .35), t)
            c.restore(); (p['e'] == 'feliz') and D.confete(c, t + k, 26); D.vinheta(c, .5)
            f.letra(c, t, ('E A PINA TACOU' if 'tacou' in g[0][0] else 'E A PINA FEZ ISSO') if k == 0 else (p['t'] if isinstance(p['t'], str) and k == 1 else p['t'][k - 1] if isinstance(p['t'], list) and k <= len(p['t']) else None), k='verde' if k == 0 else 'amarelo')
        return d
    def volta(f, l, k):
        if 'tela' in l:
            def d(c, t, dur, m):
                f.bg(c, 'quarto-dia', t, dur); c.set_source_rgba(.12, .06, .04, .16); c.paint(); T = dict(l['tela'])
                if T['tipo'] == 'conversa': T['msgs'] = [(a, b, (.3 + i * max(.5, dur / (len(T['msgs']) + 1.5))) if k == 0 else -1) for i, (a, b) in enumerate(T['msgs'])]
                D.celular(c, 540, 1035 + (1 - suave(t / .4)) * 1100, 1.02 + .03 * math.sin(t * 34) * max(0, .5 - t), t if k == 0 else 9, T, .02); f.letra(c, t, l['t'], 250, 'coral')
            def e(c, t, dur, m):
                c.save(); f.cam(c, t, 1, 1.09, dur, cy=1150); f.bg(c, 'quarto-dia', t, dur); D.ator(c, 'pina', 540, 1600, 1.5, t, e='confiante' if k % 2 else 'feliz', pose=POS['celular'], extra='celular', olha=(.2, .6)); c.restore(); f.letra(c, t, 'OLHA QUEM É...' if k == 1 else 'ELA? TRANQUILA.', k='rosa')
            return d if k % 2 == 0 else e
        def r(c, t, dur, m):
            if k >= 2 and k % 2 == 0:
                c.save(); f.cam(c, t, 1, 1.1, dur, cy=1000); f.bg(c, l['b'], t, dur, 1); D.ator(c, 'pina', 540, 1780, 2.0, t, e='confiante', pose=POS['cintura'], olha=(-.7, 0)); c.restore(); f.letra(c, t, 'ELA? TRANQUILA.', k='rosa'); return
            c.save(); f.cam(c, t, 1, 1.07, dur, cx=560); f.bg(c, l['b'], t, dur, k % 2); q = suave(t / .6) if k == 0 else 1
            D.ator(c, 'pina', 730, 1550, 1.2, t, e='choque' if k == 0 and .3 < t < 1.1 else 'confiante', pose=POS['cintura'] if k else POS['normal'], olha=(-1, -.2)); D.ator(c, 'luca', 310 - (1 - q) * 520, 1550, 1.12, t, e='amor' if k == 0 else 'normal', pose=POS['flor'] if l['luca'] != 'nada' else POS['tchau'] if k == 0 else POS['normal'], extra=l['luca'] if l['luca'] != 'nada' else None, olha=(1, .2), fala=0); c.restore()
            if k: [(D.coracao(c, 470 + i * 50, 1000 - ((t * .5 + i * .3) % 1) * 260, 20), D.cor(c, '#ff4f6d', 1 - (t * .5 + i * .3) % 1), c.fill()) for i in range(4)]
            f.letra(c, t, 'OLHA QUEM VOLTOU' if k == 0 else l['t'], k='coral' if k == 0 else 'rosa')
        return r
    def falei(f):
        def d(c, t, dur, m):
            c.save(); f.cam(c, t, 1.0, 1.08, dur, cy=1000, treme=max(0, .5 - t * 2)); f.bg(c, 'laje-dia', t, dur); D.ator(c, 'jeff', 540, 1610, 1.5, t, e='confiante', fala=m, pose=POS['cruzado']); c.restore(); D.titulo(c, 'EU FALEI.', 540, 300, 178, 'amarelo', -.03, salto(t / .28))
        return d
    def convite(f):
        cons = any('onsultoria' in b[1] for b in f.r['p']); canal = 'link do canal' in f.r['x']
        def d(c, t, dur, m):
            D.raios(c, '#2a1a66', '#352379', t); D.brilho(c, 540, 900, 700, '#b58cf0', .5); D.objeto(c, 'cartas', 540, 790, 1.5, t); D.ator(c, 'jeff', 540, 2190, 1.3, t, e='confiante', fala=m, pose=POS['maos'], rim='#ffd97a')
            D.titulo(c, 'FALA COM O JEFF' if cons else 'SUAS 3 CARTAS', 540, 260, 124, 'lilas', -.02, salto(t / .28)); t > .3 and D.fita(c, 'CONSULTORIA' if cons else 'DE GRAÇA', 540, 400, 104, 'verde', .02, salto((t - .3) / .28)); t > dur * .45 and D.fita(c, 'LINK NO CANAL' if canal else 'LINK NA BIO', 540, 1180, 104 + 5 * math.sin(t * 9), 'amarelo', -.02, salto((t - dur * .45) / .28))
        return d
    def final(f, fr):
        at = next((f.w[s[1]]['s'] - f.w[fr[0][1]]['s'] for s in fr if re.match(r'(Taca|Liga)', s[0])), 1); s0 = re.sub(r'[.!]+$', '', fr[0][0]); f.sfx.append((f.w[fr[0][1]]['s'] + at, 'carimbo')); L0 = linhas(s0.upper(), 16); dane = 'Liga' in fr[-1][0]
        def d(c, t, dur, m):
            b = t > at; u = t - at; c.save(); f.cam(c, u if b else t, 1.1 if b else 1.0, 1.0 if b else 1.05, .4 if b else 2, treme=max(0, 1 - u * 2.4) if b else 0); (D.raios(c, 'final', '', t * 2) if b else f.bg(c, 'laje-dia', t, dur, 1))
            D.ator(c, 'pina', 310, 1570 - (abs(math.sin(u * 7)) * 24 if b else 0), 1.18, t, e='feliz' if b else 'confiante', pose=POS['cima'] if b else POS['cintura']); D.ator(c, 'jeff', 770, 1570 - (abs(math.sin(u * 7 + 1)) * 18 if b else 0), 1.1, t, e='feliz' if b else 'confiante', pose=POS['cima'] if b else POS['mostra'], fala=m); c.restore()
            if b: D.confete(c, u); D.titulo(c, 'LIGA O DANE-SE' if dane else 'TACA O FODA-SE', 540, 270, 124, 'coral', -.03, salto(u / .25)); u > .3 and not dane and D.fita(c, 'PORRA!', 540, 430, 140, 'amarelo', .03, salto((u - .3) / .25))
            else: [D.titulo(c, l, 540, 270 + i * 150, 112, 'verde', (-.025, .02)[i], salto((t - i * .15) / .28)) for i, l in enumerate(L0)]
        return d

    # ---- legenda: ate 3 palavras, a falada vira etiqueta
    def legendas(f):
        G = []; g = []
        for w in f.w:
            if g and (len(g) >= 3 or sum(len(x['w']) for x in g) + len(w['w']) > 17 or re.search(r'[.!?…:]["”]?$', g[-1]['w']) or w['s'] - g[-1]['e'] > .6): G.append(g); g = []
            g.append(w)
        G.append(g); f.leg = [(g[0]['s'] - .05, (G[i + 1][0]['s'] - .05 if i + 1 < len(G) and G[i + 1][0]['s'] - g[-1]['e'] < .7 else g[-1]['e'] + .35), g) for i, g in enumerate(G)]
    def legenda(f, c, T):
        for a, b, g in f.leg:
            if a <= T < b: break
        else: return
        tam = 80; D.fonte(c, 'Poppins', tam); P = [w['w'].upper() for w in g]; esp = 26; med = lambda L: sum(D.larg(c, P[i]) for i in L) + esp * (len(L) - 1); I = list(range(len(P))); LN = [I]
        if med(I) > 900 and len(I) > 1: LN = min(([I[:k], I[k:]] for k in range(1, len(I))), key=lambda z: max(med(z[0]), med(z[1])))
        mx = max(med(L) for L in LN)
        if mx > 960: tam *= 960 / mx; D.fonte(c, 'Poppins', tam); esp *= 960 / mx
        for n, L in enumerate(LN):
            x = 540 - med(L) / 2; y = 1690 + (n - (len(LN) - 1) / 2) * tam * 1.22
            for i in L:
                w, p = g[i], P[i]; l = D.larg(c, p); on = T >= w['s'] - .04; vez = on and (i == len(P) - 1 or T < g[i + 1]['s'] - .04); q = .86 + .14 * salto((T - w['s'] + .04) / .14) if on else 1
                k = '#a39b8f' if not on else '#e8503f' if ruim.search(p) else '#edb53f' if vez else '#fbf4e6'
                c.save(); c.translate(x + l / 2, y - tam * .36); c.scale(q, q); D.fonte(c, 'Poppins', tam)
                for dy, kk, lw in ((7, '#1e1512', 22), (0, '#1e1512', 20)): c.move_to(-l / 2, tam * .36 + dy); c.text_path(p); D.cor(c, kk); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
                c.move_to(-l / 2, tam * .36); D.cor(c, k); c.show_text(p); c.restore(); D.fonte(c, 'Poppins', tam); x += l + esp

    def quadro(f, i, sf=None):
        sf = sf or cairo.ImageSurface(cairo.FORMAT_RGB24, D.W, D.H); c = cairo.Context(sf); T = i / FPS
        k = next((k for k, z in enumerate(f.cenas) if z[0] <= T < z[1]), len(f.cenas) - 1); a, b, fn = f.cenas[k]; m = float(f.amp[min(i, len(f.amp) - 1)]); fn(c, T - a, b - a, m if m > .22 else 0); D.papel(c, T)
        u = T - a
        if k and u < .1: c.identity_matrix(); c.set_source_rgba(1, .97, .9, .5 * (1 - u / .1)); c.paint()
        c.identity_matrix(); f.legenda(c, T); sf.flush(); return sf


def parte(a):
    pasta, i0, i1, out = a; f = Filme(pasta); sf = cairo.ImageSurface(cairo.FORMAT_RGB24, D.W, D.H)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-threads', '2', out], stdin=subprocess.PIPE)
    for i in range(i0, i1): f.quadro(i, sf); p.stdin.write(sf.get_data())
    p.stdin.close(); assert p.wait() == 0
    return out


def render(pasta, nucleos=2):
    import som
    pasta = Path(pasta); f = Filme(pasta); n = int(f.dur * FPS); som.mixar(pasta, f.dur, f.sfx, f.cenas)
    cortes = [n * i // nucleos for i in range(nucleos + 1)]; J = [(str(pasta), cortes[i], cortes[i + 1], str(pasta / f'p{i}.mp4')) for i in range(nucleos)]
    with Pool(nucleos) as p: P = p.map(parte, J)
    (pasta / 'l.txt').write_text(''.join(f"file '{Path(x).name}'\n" for x in P))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(pasta / 'l.txt'), '-i', str(pasta / 'mix.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(pasta / 'video.mp4')], check=True)
    for x in P: Path(x).unlink()
    return pasta / 'video.mp4'


if __name__ == '__main__':
    if '--so' in sys.argv:
        f = Filme(sys.argv[1]); ts = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [min(b - .05, a + max(.75, (b - a) * .7)) for a, b, _ in f.cenas]
        col = 7; lin = -(-len(ts) // col); o = cairo.ImageSurface(cairo.FORMAT_RGB24, col * 270, lin * 480); c = cairo.Context(o)
        for k, t in enumerate(ts): s = f.quadro(int(t * FPS)); c.save(); c.translate(k % col * 270, k // col * 480); c.scale(.25, .25); c.set_source_surface(s, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
        o.write_to_png(str(Path(sys.argv[1]) / 'folha.png')); print(len(f.cenas), 'cenas', round(f.dur, 1), 's')
    else:
        import os; print(render(sys.argv[1], os.cpu_count() or 2))
