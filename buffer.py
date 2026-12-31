"""Postagem pelo Buffer (TikTok e YouTube)."""
import base64, json, os, time, urllib.error, urllib.request
from pathlib import Path
API = os.environ.get('BUFFER_API', 'https://api.buffer.com'); UP = os.environ.get('BUFFER_UPLOAD', 'https://uploads.buffer.com/uploads')


def http(url, dados, cab):
    # repete so em 429/503: num erro ambiguo, repetir poderia postar o video duas vezes
    for t in range(3):
        q = urllib.request.Request(url, data=dados, method='POST', headers={'Authorization': 'Bearer ' + os.environ['BUFFER_API_KEY'].strip(), 'User-Agent': 'tok-leve/2.0', **cab})
        try:
            with urllib.request.urlopen(q, timeout=300) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            c = e.read().decode('utf-8', 'replace')[:400]
            if e.code in (429, 503) and t < 2: time.sleep(20 * (t + 1)); continue
            raise RuntimeError(f'Buffer respondeu {e.code}: {c}')


def gql(q, v=None):
    r = http(API, json.dumps({'query': q, 'variables': v or {}}).encode(), {'Content-Type': 'application/json'})
    if r.get('errors'): raise RuntimeError('Buffer: ' + str(r['errors'][0].get('message')))
    return r['data']


def canais():
    out = {}
    for o in gql('{account{organizations{id name}}}')['account']['organizations']:
        for c in gql('query($i:ChannelsInput!){channels(input:$i){id name service}}', {'i': {'organizationId': o['id']}})['channels']: out.setdefault(c['service'], (o['id'], c['id'], c['name']))
    return out


def subir(mp4, org, nome):
    b = lambda s: base64.b64encode(s.encode()).decode(); d = Path(mp4).read_bytes()
    return http(UP, d, {'Tus-Resumable': '1.0.0', 'Content-Type': 'application/offset+octet-stream', 'Upload-Length': str(len(d)), 'Upload-Metadata': f'filename {b(nome)},organizationId {b(org)}'})['id']


def postar(canal, texto, quando, mp4, nome, meta=None):
    org, ch, _ = canal
    e = {'channelId': ch, 'text': texto, 'schedulingType': 'automatic', 'mode': 'customScheduled', 'dueAt': quando, 'assets': [{'video': {'id': subir(mp4, org, nome)}}]}
    if meta: e['metadata'] = meta
    r = gql('mutation($i:CreatePostInput!){createPost(input:$i){...on PostActionSuccess{post{id}}...on MutationError{message}}}', {'i': e})['createPost']
    if not r.get('post'): raise RuntimeError('O Buffer recusou o post: ' + str(r.get('message')))
    return r['post']['id']


def apagar(pid):
    r = gql('mutation($i:DeletePostInput!){deletePost(input:$i){...on DeletePostSuccess{id}...on VoidMutationError{message}}}', {'i': {'id': pid}})['deletePost']
    if not r.get('id'): raise RuntimeError('O Buffer nao apagou o post: ' + str(r.get('message')))


def erros(canal):
    org, ch, _ = canal
    r = gql('query($i:PostsInput!){posts(first:20,input:$i){edges{node{id error{message}}}}}', {'i': {'organizationId': org, 'filter': {'channelIds': [ch], 'status': ['error']}}})
    return {e['node']['id']: (e['node'].get('error') or {}).get('message') for e in r['posts']['edges']}
