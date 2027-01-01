"""Zernio: posta no YouTube sem limite por mes e le as metricas do perfil. A chave fica no segredo ZERNIO_API_KEY."""
import json, os, time, urllib.error, urllib.request, uuid
from pathlib import Path
API = os.environ.get('ZERNIO_API', 'https://api.zernio.com/v2')
chave = lambda: os.environ.get('ZERNIO_API_KEY', '').strip()


def http(met, cam, corpo=None, idem=None):
    # repete so em 429/503; o Idempotency-Key impede post dobrado se a mesma chamada for refeita
    for t in range(3):
        cab = {'Authorization': 'Bearer ' + chave(), 'User-Agent': 'tok-leve/3.0', 'Content-Type': 'application/json'}
        if idem: cab['Idempotency-Key'] = str(uuid.uuid5(uuid.NAMESPACE_URL, idem))
        q = urllib.request.Request(API + cam, data=None if corpo is None else json.dumps(corpo).encode(), method=met, headers=cab)
        try:
            with urllib.request.urlopen(q, timeout=120) as r: b = r.read(); return json.loads(b) if b else {}
        except urllib.error.HTTPError as e:
            c = e.read().decode('utf-8', 'replace')[:400]
            if e.code in (429, 503) and t < 2: time.sleep(20 * (t + 1)); continue
            raise RuntimeError(f'Zernio respondeu {e.code}: {c}')


def subir(mp4, nome, idem):
    d = Path(mp4).read_bytes(); u = http('POST', '/media/uploads', {'filename': nome, 'contentType': 'video/mp4', 'size': len(d)}, idem + '/arquivo')
    with urllib.request.urlopen(urllib.request.Request(u['uploadUrl'], data=d, method='PUT', headers={'Content-Type': 'video/mp4'}), timeout=300) as r: r.read()
    http('POST', f'/media/uploads/{u["id"]}/complete', {}); return u['url']


def postar(rede, conta, texto, quando, mp4, nome, opcoes, tags=()):
    """quando: ISO com fuso. O mesmo arquivo no mesmo dia nunca vira dois posts."""
    idem = f'tok-leve/{rede}/{nome}'
    r = http('POST', '/posts', {'content': texto, 'mediaItems': [{'type': 'video', 'url': subir(mp4, nome, idem)}], 'scheduledFor': quando, 'timezone': 'America/Sao_Paulo',
                                'tags': list(tags), 'platforms': [{'platform': rede, 'accountId': conta, 'platformOptions': opcoes}]}, idem)
    return r['id']


def situacao(pid):
    r = http('GET', '/posts/' + pid); p = (r.get('platforms') or [{}])[0]
    return p.get('status') or r.get('status'), p.get('platformPostUrl'), p.get('error')


def tentar(pid): http('POST', f'/posts/{pid}/retries', {}, f'tok-leve/retry/{pid}/{int(time.time() // 3600)}')


def metricas(conta, de, ate):
    """uma linha por post, com tudo que a rede entrega (inclui os que nao sairam pelo Zernio)"""
    out = []; cur = ''
    for _ in range(10):
        r = http('GET', f'/metrics/posts?accountId={conta}&fromDate={de}&toDate={ate}&limit=100' + (f'&cursor={cur}' if cur else ''))
        out += [{'id': p.get('platformPostId'), 't': p.get('publishedAt'), **(p.get('metrics') or {})} for p in r.get('data', [])]
        g = r.get('pagination') or {}; cur = g.get('nextCursor')
        if not g.get('hasMore') or not cur: break
    return out
