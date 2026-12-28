"""Musica e efeitos feitos em codigo (sem direitos autorais), com a voz sempre na frente."""
import wave, subprocess
import numpy as np
SR = 44100


def ler(p):
    with wave.open(str(p)) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return a, w.getframerate()


def mixar(pasta, dur, sfx, cenas):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(pasta / 'voz.wav'), '-ar', str(SR), '-ac', '1', '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-15:TP=-1.5', str(pasta / 'v44.wav')], check=True)
    v, _ = ler(pasta / 'v44.wav'); n = int(dur * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; rg = np.random.default_rng(3); mus = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    def add(b, t, s):
        i = int(t * SR)
        if i < 0: s = s[-i:]; i = 0
        s = s[:max(0, n - i)]; b[i:i + len(s)] += s
    tt = lambda d: np.arange(int(d * SR), dtype=np.float32) / SR
    bpm = 92; q = 60 / bpm; viradaT = next((a for a, b, fn in cenas if 'falei' in fn.__qualname__ or 'muda' in fn.__qualname__), dur * .6)
    AC = [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]]; AF = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 67]]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12); k = 0; t = 0.0
    kick = np.sin(2 * np.pi * (48 * tt(.28) + 60 * (1 - np.exp(-tt(.28) * 32)) / 32)) * np.exp(-tt(.28) * 13); chi = rg.standard_normal(int(.05 * SR)).astype(np.float32) * np.exp(-tt(.05) * 90); chi = np.diff(chi, prepend=0); cx = rg.standard_normal(int(.18 * SR)).astype(np.float32) * np.exp(-tt(.18) * 26)
    while t < dur:
        fel = t > viradaT; A = (AF if fel else AC)[k % 4]; d = tt(q * 4 * 1.05); env = np.minimum(1, d * 5) * np.exp(-d * .55)
        for j, m in enumerate(A): f = hz(m); s = (np.sin(2 * np.pi * f * d) + .35 * np.sin(4 * np.pi * f * d + .4) * np.exp(-d * 2.5) + .12 * np.sin(6 * np.pi * f * d)) * env * .05; add(mus, t + j * .018, s)
        for b in range(4):
            add(mus, t + b * q, np.sin(2 * np.pi * hz(A[0] - 24) * tt(q * .9)) * np.exp(-tt(q * .9) * 2.4) * .12)
            if t > 2: b % 2 == 0 and add(mus, t + b * q, kick * .32); b % 2 == 1 and add(mus, t + b * q, cx * .055); add(mus, t + (b + .56) * q, chi * .06); add(mus, t + b * q, chi * .04)
            if fel: m = A[(b * 2 + k) % 4] + 12; d2 = tt(.5); add(mus, t + (b + .5) * q, np.sin(2 * np.pi * hz(m) * d2) * np.exp(-d2 * 7) * .045)
        t += q * 4; k += 1
    for a, tipo in sfx:
        if tipo in ('whoosh', 'corte'): d = tt(.3); r = rg.standard_normal(len(d)).astype(np.float32); r = np.convolve(r, np.ones(14) / 14, 'same'); add(fx, a - .08, r * np.sin(np.pi * d / .3) ** 2 * (.34 if tipo == 'whoosh' else .2))
        elif tipo == 'carimbo': d = tt(.35); add(fx, a, (np.sin(2 * np.pi * (52 * d + 90 * (1 - np.exp(-d * 28)) / 28)) * np.exp(-d * 11) * .55 + rg.standard_normal(len(d)).astype(np.float32) * np.exp(-d * 60) * .12))
        elif tipo == 'brilho':
            for j in range(6): d = tt(.5); add(fx, a + j * .055, np.sin(2 * np.pi * (1300 + 260 * j) * d) * np.exp(-d * 8) * .035)
    e = np.convolve(np.abs(v), np.ones(4000) / 4000, 'same'); duck = 1 - .5 * np.clip(e / .05, 0, 1); mix = v * .95 + mus * duck * .8 + fx * .75; fim = int(.5 * SR); mix[-fim:] *= np.linspace(1, 0, fim); mix = np.tanh(mix * 1.02); mix *= min(1, .93 / float(np.abs(mix).max()))
    mix = np.tanh(mix * 1.32) * .95
    with wave.open(str(pasta / 'mix.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
