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
    As = assistido({i: v['d'] for i, v in B.items()})
    return [(p, math.log10((B[p['tt']]['v'] + 10) / (n + 10)) + As.get(p['tt'], 0)) for p in R['videos'] if p.get('tt') in B and agora - B[p['tt']]['t'] >= 47 * 3600]


def pesado(x): return bool(re.search(r'\bfod[aeiou]|\bfuder', x or '', re.I))


def assistido(dur):
    """quanto do video o pessoal assiste no TikTok, contra o normal do perfil (vem do Zernio)"""
    Z = {z['id']: z for z in ler('zernio.json', {}).get('tiktok', []) if z.get('averageWatchTime')}; fr = {i: z['averageWatchTime'] / 1000 / dur[i] for i, z in Z.items() if dur.get(i)}
    n = statistics.median(fr.values()) if len(fr) >= 5 else None
    return {i: max(-.3, min(.3, math.log10(max(.01, f) / n))) for i, f in fr.items()} if n else {}


def medir_youtube(cfg, est):
    """dados/yt.json: cada video do canal com views, curtidas, % assistida (sai uns 3 dias depois) e de qual molde ele veio"""
    import subprocess, sys, zernio
    hoje = date.today(); velho = {v['id']: v for v in ler('yt.json', [])}
    if velho and max(v.get('lido', 0) for v in velho.values()) > time.time() - 5 * 3600: return
    try: N = zernio.metricas(cfg['zernio']['youtube'], str(hoje - timedelta(days=60)), str(hoje))
    except Exception as e: return print('::warning::Metricas do YouTube:', e)
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--flat-playlist', '-I', '1:100', '--print', '%(id)s\t%(title)s', f"https://www.youtube.com/@{cfg['youtube']}/shorts"], capture_output=True, text=True)
    tit = dict(l.split('\t', 1) for l in r.stdout.splitlines() if '\t' in l); B = base(); L = {'pina-' + v['h']: v for v in ler('limpos.json', {'videos': []})['videos']}
    de = {x['titulo']: x['id'] for x in ler('studio.json', [])}; de.update({p['titulo']: k for k, p in est['postados'].items()}); de.update({v['titulo']: k for k, v in L.items()}); pedidos = 0
    for p in N:
        v = velho.setdefault(p['id'], {'id': p['id']}); t = tit.get(p['id']) or v.get('titulo') or ''; o = de.get(t); x = (B.get(o) or {}).get('x') or ''
        from datetime import datetime
        v.update(titulo=t, t=int(datetime.fromisoformat(p['t'].replace('Z', '+00:00')).timestamp()), views=p.get('views') or 0, likes=p.get('likes') or 0, lido=int(time.time()))
        if o: v.update(origem=o, pina=o in L or 'pina' in x.lower(), pesado=pesado(x), mae=L[o]['mae'] if o in L else o, tema=L.get(o, {}).get('tema'), tipo=L.get(o, {}).get('tipo') or TIPO.get(o))
        idade = time.time() - v['t']
        if 3 * 86400 < idade < 45 * 86400 and v.get('pct_em', 0) < time.time() - 2 * 86400 and pedidos < 12:
            pedidos += 1
            try: m = zernio.http('GET', f"/metrics/insights?accountId={cfg['zernio']['youtube']}&platformPostId={p['id']}&fromDate={date.fromtimestamp(v['t'])}&toDate={hoje}")['data'][0]['metrics']; v.update(pct=m.get('averageViewPercentage'), inscritos=m.get('subscribersGained'), pct_em=int(time.time()))
            except Exception as e: print('::warning::Detalhe do YouTube:', e)
    (DD / 'yt.json').write_text(json.dumps(sorted(velho.values(), key=lambda v: -v.get('t', 0)), ensure_ascii=False, indent=1), encoding='utf-8'); print(f'YouTube medido: {len(N)} videos.')


TIPO = {'7708817892329999637': 'p', '7709332359698533652': 'o', '7711147170564443413': 'o'}


def resultados_youtube():
    """(video, resultado contra o normal do canal). Os 18+ ficam de fora: ali quem derrubou foi a restricao, nao a historia"""
    V = [v for v in ler('yt.json', []) if v.get('origem') and time.time() - v['t'] > 20 * 3600]
    if not V: return []
    n = statistics.median([v['views'] for v in V]); return [(v, max(-1, min(1, math.log10((v['views'] + 10) / (n + 10)))) + (.5 * math.log10(max(5, v['pct']) / 50) if v.get('pct') else 0)) for v in V if not v.get('pesado')]


def notas_youtube():
    """nota de cada historia para o YouTube e o resultado de cada tipo de abertura"""
    import historias
    B = base(); res = resultados_youtube(); out = {}; tipos = {}
    for v, r in res: v.get('tipo') and tipos.setdefault(v['tipo'], []).append(r)
    for h in historias.H.values():
        a = [r for v, r in res if v.get('mae') == h['mae']]; b = [r for v, r in res if v.get('tema') == h['tema']]
        out[h['h']] = round(.5 * math.log10(B.get(h['mae'], {}).get('v', 5000)) + 1.2 * sum(a) / (len(a) + 1) + .6 * sum(b) / (len(b) + 2), 3)
    return out, tipos


def nota_antigo(v, B):
    """video antigo do TikTok: views de la + como o formato (Pina ou ele falando) vai no YouTube"""
    eh = 'pina' in ((B.get(v['id']) or {}).get('x') or '').lower(); r = [x for y, x in resultados_youtube() if bool(y.get('pina')) == eh]
    return math.log10((v.get('view_count') or 0) + 10) + sum(r) / (len(r) + 1)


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
    Z = {z['id']: z for z in ler('zernio.json', {}).get('tiktok', [])}
    for q in out['posts']:
        z = Z.get(q['id'])
        if z: q.update(segundos=round((z.get('averageWatchTime') or 0) / 1000, 1), terminou=round(100 * (z.get('completionRate') or 0), 1), seguiu=z.get('follows'))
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
