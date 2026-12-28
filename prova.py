"""Prova sem gastar voz: anima todas as historias com tempos simulados e acusa erro. python prova.py [id,id]"""
import json, subprocess, sys, wave
from pathlib import Path
import cairo, numpy as np
import video, cenas
P = Path('/tmp/prova'); P.mkdir(exist_ok=True)
js = r"""global.window=globalThis;require('./motor/motor.js');require('./motor/roteiros_jeff.js');require('./motor/roteiros.js');
const V=require('./dados/videos.json'),MD=Motor.modelo(V,1798484000),out={};for(let s=1;s<160;s++)for(const z of Roteiros.gerar(Motor,MD,{t:1798484000,semente:s*77,fmt:'pina',cta:['cartas','consultoria','nao'][s%3],limpo:s%7==0,n:30})){const k=z.h+z.idx.d+z.idx.j+z.idx.l;if(!out[k])out[k]=z}
require('fs').writeFileSync('/tmp/prova/t.json',JSON.stringify(out))"""
(P / 't.json').exists() or subprocess.run(['node', '-e', js], check=True); T = json.loads((P / 't.json').read_text()); so = sys.argv[1].split(',') if len(sys.argv) > 1 else None
n = 0; longas = []
for k, z in T.items():
    if so and k not in so: continue
    t = 0.0; W = []
    for w in z['x'].split(): d = .16 + .045 * len(w); W.append(dict(w=w, s=round(t, 3), e=round(t + d, 3))); t += d + (.3 if w[-1] in '.!?' else .1 if w[-1] in ',:' else 0)
    D = P / k; D.mkdir(exist_ok=True); (D / 'roteiro.json').write_text(json.dumps(z)); (D / 'palavras.json').write_text(json.dumps(W)); a = (np.random.default_rng(1).standard_normal(int(t * 24000)) * 3000).astype(np.int16)
    with wave.open(str(D / 'voz.wav'), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(a.tobytes())
    F = video.Filme(D); sf = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920)
    for a, b, _ in F.cenas:
        if b - a > 4.6: longas.append((k, round(a, 1), round(b - a, 1)))
        if b <= a: print('CENA VAZIA', k, a, b)
        for q in ((.05, .5, .95) if so else (.6,)): F.quadro(int((a + (b - a) * q) * 30), sf)
    n += 1
    if so: sys.argv = ['x', str(D), '--so']; subprocess.run([sys.executable, 'video.py', str(D), '--so'], check=True)
print(n, 'variacoes ok de', len(T), '| historias', len({k[:-3] for k in T}), '| cenas longas', len(longas), longas[:8])
