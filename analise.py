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


def resultados(R, agora=None):
    """views de cada video do robo com 47 h ou mais, contra o normal do perfil (0 = normal, 0,3 = o dobro, -0,3 = a metade)"""
    agora = agora or time.time(); B = base(); meus = {p.get('tt') for p in R['videos']}
    n = statistics.median([v['v'] for v in B.values() if 2 * 86400 < agora - v['t'] < 45 * 86400 and v['id'] not in meus] or [1500])
    return [(p, math.log10((B[p['tt']]['v'] + 10) / (n + 10))) for p in R['videos'] if p.get('tt') in B and agora - B[p['tt']]['t'] >= 47 * 3600]


def notas_moldes(R, agora=None):
    """nota de cada molde: comeca nas views do sucesso original e muda conforme os videos novos feitos nele (e no mesmo tema) rendem"""
    import historias
    B = base(); res = resultados(R, agora); out = {}
    for h in historias.H.values():
        m = B.get(h['mae'], {}).get('v', 5000); irm = [r for p, r in res if p.get('mae') == h['mae']]; tem = [r for p, r in res if p.get('tema') == h['tema']]
        out[h['h']] = round(.5 * math.log10(m) + 1.2 * sum(irm) / (len(irm) + 1) + .8 * sum(tem) / (len(tem) + 2), 3)
    return out


def painel(R, reps, escolha=None, cfg=None):
    """resumo que fica no dados/analise.json"""
    agora = time.time(); B = base(); L = [v for v in B.values() if 2 * 86400 < agora - v['t'] < 45 * 86400]; rob = {p.get('tt') for p in R['videos']} | {p.get('tt') for p in reps}
    n = statistics.median([v['v'] for v in L if v['id'] not in rob] or [0]); out = ler('analise.json', {}); out.update(quando=int(agora), normal=n, moldes=notas_moldes(R, agora))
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
