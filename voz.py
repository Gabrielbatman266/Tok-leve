"""Voz: gera no ElevenLabs, controla os creditos e descobre o tempo de cada palavra do roteiro."""
import base64, difflib, json, os, re, subprocess, time, unicodedata, urllib.error, urllib.request, wave
from pathlib import Path
import numpy as np

API = os.environ.get('ELEVEN_API', 'https://api.elevenlabs.io')


def chama(rota, corpo=None):
    q = urllib.request.Request(API + rota, data=json.dumps(corpo).encode() if corpo else None, headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'].strip(), 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(q, timeout=240) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'ElevenLabs respondeu {e.code}: ' + e.read().decode('utf-8', 'replace')[:300])


def saldo():
    a = chama('/v1/user/subscription'); return dict(plano=a['tier'], usado=a['character_count'], total=a['character_limit'], renova=a.get('next_character_count_reset_unix') or 0)


def orcamento(s, custo, agora, dias_ate_fim=None):
    """quantos videos ainda cabem ate a renovacao, com 5% de folga"""
    livre = s['total'] - s['usado']; dias = max(1, -(-(s['renova'] - agora) // 86400)) if s['renova'] else 30
    return dict(livre=livre, dias=dias, custo=round(custo), cabem=int(livre * .95 // max(1, custo)), por_dia=round(livre / dias), por_mes=int(s['total'] // max(1, custo)))


norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


def gerar(texto, voz, modelo, pasta, alinhar=True):
    """uma unica geracao por video: nunca repete sozinho, porque cada tentativa cobra de novo"""
    tag = '[shouting] ' if modelo in ('eleven_v3', 'eleven_v4', 'eleven_v4_turbo') else ''
    r = chama(f'/v1/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_128', dict(text=tag + texto, model_id=modelo, language_code='pt', voice_settings=dict(stability=.5, similarity_boost=.8)))
    (pasta / 'voz.mp3').write_bytes(base64.b64decode(r['audio_base64'])); preparar(pasta, pasta / 'voz.mp3')
    P = None
    try: P = por_letras(texto, r.get('alignment') or {}, pasta)
    except Exception as e: print('alinhamento da API nao serviu:', e)
    if P is None: P = por_ouvido(texto, pasta)
    (pasta / 'palavras.json').write_text(json.dumps(P, ensure_ascii=False))


def preparar(pasta, orig):
    """corta o silencio das pontas e encurta pausas longas"""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(orig), '-ac', '1', '-ar', '24000', str(pasta / 'b.wav')], check=True)
    with wave.open(str(pasta / 'b.wav')) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16); sr = 24000
    h = 240; n = len(a) // h; e = np.sqrt((a[:n * h].reshape(n, h).astype(np.float32) ** 2).mean(1)); alto = e > max(120, np.percentile(e, 95) * .035); v = np.flatnonzero(alto); i0, i1 = v[0], v[-1]
    fica = np.zeros(n, bool); par = 0
    for i in range(max(0, i0 - 6), min(n, i1 + 14)):
        par = 0 if alto[i] else par + 1
        fica[i] = par <= 38      # no maximo 0,38 s de pausa
    m = np.cumsum(fica) * h / sr; out = a[:n * h].reshape(n, h)[fica].reshape(-1)
    with wave.open(str(pasta / 'voz.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())
    np.save(pasta / 'mapa.npy', m)


def conserta(P, dur):
    for i, w in enumerate(P):
        if i and w['s'] < P[i - 1]['s'] + .04: w['s'] = P[i - 1]['s'] + .04
        w['s'] = min(w['s'], dur); w['e'] = max(w['e'], w['s'] + .06)
    for a, b in zip(P, P[1:]): a['e'] = min(a['e'], b['s'])
    return [dict(w=w['w'], s=round(float(w['s']), 3), e=round(float(w['e']), 3)) for w in P]


def duracao(pasta):
    with wave.open(str(pasta / 'voz.wav')) as w: return w.getnframes() / w.getframerate()


def por_letras(texto, al, pasta):
    ch = al.get('characters')
    if not ch: return None
    s, e = al['character_start_times_seconds'], al['character_end_times_seconds']; cru = ''.join(c if len(c) == 1 else ' ' for c in ch); i = cru.find(texto[:12])
    if i < 0 or cru[i:i + len(texto)] != texto: return None
    m = np.load(pasta / 'mapa.npy'); T = lambda t: float(m[min(len(m) - 1, max(0, int(t * 100)))]); P = []
    for w in re.finditer(r'\S+', texto): P.append(dict(w=w.group(0), s=T(s[i + w.start()]), e=T(e[i + w.end() - 1])))
    ini = [p['s'] for p in P]
    if max(b - a for a, b in zip(ini, ini[1:])) > 4 or ini[-1] < duracao(pasta) * .8: return None
    return conserta(P, duracao(pasta))


def por_ouvido(texto, pasta):
    """escuta com o Whisper (de graca) e encaixa no texto certo do roteiro"""
    from faster_whisper import WhisperModel
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(pasta / 'voz.wav'), '-ar', '16000', str(pasta / 'c.wav')], check=True)
    with wave.open(str(pasta / 'c.wav')) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    EQ = {'1': 'um', '2': 'dois', '3': 'tres', '4': 'quatro', '5': 'cinco', '8': 'oito', '9': 'nove', '10': 'dez', '6': 'seis', '7': 'sete', 'luka': 'luca', 'lucas': 'luca', 'jef': 'jeff', 'fina': 'pina', 'taco': 'taca'}
    O = [(EQ.get(norm(w.word), norm(w.word)), w.start, w.end) for g in WhisperModel('small', device='cpu', compute_type='int8').transcribe(a, language='pt', word_timestamps=True, initial_prompt='Pina, Luca, Jeff. Taca o foda-se, porra!')[0] for w in g.words]; O = [o for o in O if o[0]]
    W = texto.split(); A = [norm(w) for w in W]; ok = {}
    for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, A, [o[0] for o in O], autojunk=False).get_opcodes():
        if tag == 'equal':
            for k in range(i1 - i0): ok[i0 + k] = O[j0 + k][1:]
        elif tag == 'replace':
            t0, t1 = O[j0][1], O[j1 - 1][2]; L = [max(1, len(A[k])) for k in range(i0, i1)]; q = np.cumsum([0] + L) / sum(L)
            for k in range(i1 - i0): ok[i0 + k] = (t0 + q[k] * (t1 - t0), t0 + q[k + 1] * (t1 - t0))
    if len(ok) < len(W) * .8: raise RuntimeError('a voz saiu diferente do roteiro')
    dur = duracao(pasta); P = []
    for i, w in enumerate(W):
        if i in ok: P.append(dict(w=w, s=ok[i][0], e=ok[i][1])); continue
        a0 = P[-1]['e'] if P else 0; b0 = next((ok[j][0] for j in range(i + 1, len(W)) if j in ok), dur); P.append(dict(w=w, s=a0, e=max(a0 + .1, min(b0, a0 + .4))))
    return conserta(P, dur)
