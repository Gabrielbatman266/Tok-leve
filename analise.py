"""A parte que pensa: descobre videos repetidos, mede o que os posts do robo renderam e escreve o motivo de cada escolha."""
import json, math, re, statistics, time, unicodedata
from datetime import date, timedelta
from pathlib import Path
DD = Path(__file__).parent / 'dados'
ler = lambda n, p: json.loads((DD / n).read_text(encoding='utf-8')) if (DD / n).exists() else p


def palavras(x):
    x = ''.join(c for c in unicodedata.normalize('NFD', (x or '').lower()) if not unicodedata.combining(c))
    return {w for w in re.sub(r'[^a-z0-9 ]+', ' ', x).split() if len(w) > 3}


def base(): return {v['id']: v for v in ler('videos.json', []) + ler('novos.json', [])}


def igual(a, b): return len(a) > 8 and len(b) > 8 and len(a & b) / len(a | b) > .5


def copias(vid, B=None, reps=()):
    """videos com a mesma fala que este, mais os repostes que o robo fez dele"""
    B = B or base(); k = palavras(B.get(vid, {}).get('x')); f = {i for i, v in B.items() if i != vid and igual(k, palavras(v.get('x')))}
    fam = f | {vid}; return f | {p.get('tt') or 'r%s' % p['quando'] for p in reps if p['id'] in fam}


def notas_temas(R, agora=None):
    """o que cada tema rendeu de verdade, contra o que estava previsto. Poucos videos mudam pouco a nota."""
    agora = agora or time.time(); S = {}; B = base()
    for p in R['videos']:
        v = B.get(p.get('tt'))
        if not v or agora - v['t'] < 47 * 3600: continue
        S.setdefault(p['h'], []).append(math.log10(v['v'] + 10) - math.log10(math.sqrt(max(1, p['prev'][0]) * max(1, p['prev'][1])) + 10))
    return {h: round(sum(a) / (len(a) + 3), 3) for h, a in S.items()}


def painel(R, reps, escolha=None, cfg=None):
    """resumo que fica no dados/analise.json"""
    agora = time.time(); B = base(); L = [v for v in B.values() if 2 * 86400 < agora - v['t'] < 45 * 86400]; rob = {p.get('tt') for p in R['videos']} | {p.get('tt') for p in reps}
    n = statistics.median([v['v'] for v in L if v['id'] not in rob] or [0]); out = ler('analise.json', {}); out.update(quando=int(agora), normal=n, temas=notas_temas(R, agora))
    out['posts'] = [dict(id=v['id'], dia=p['dia'], tipo=t, nome=p.get('nome') or 'reposte', horas=round((agora - v['t']) / 3600), views=v['v'], contra_normal=round(v['v'] / n, 2) if n else None,
                         salvos=round(100 * v['f'] / max(1, v['v']), 1), compart=round(100 * v['s'] / max(1, v['v']), 1)) for t, P in (('pina', R['videos']), ('reposte', reps)) for p in P for v in [B.get(p.get('tt'))] if v][-60:]
    if escolha: out['escolhas'] = (out.get('escolhas', []) + [escolha])[-40:]
    (DD / 'analise.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    if cfg:
        import zernio
        if zernio.chave():
            h = date.today(); Z = {}
            for rede, conta in cfg['zernio'].items():
                try: Z[rede] = zernio.metricas(conta, str(h - timedelta(days=60)), str(h))
                except Exception as e: print('::warning::Metricas do Zernio:', e)
            if any(Z.values()): (DD / 'zernio.json').write_text(json.dumps(Z, ensure_ascii=False), encoding='utf-8')
    return out
