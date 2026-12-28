"""Robo da Pina: mede, escreve, narra, anima e posta um video por dia. Nao usa Claude.
Variaveis: ELEVENLABS_API_KEY, BUFFER_API_KEY. TESTE=1 faz o video sem postar (e sem voz nova se houver pendente/)."""
import json, os, shutil, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import buffer as B, voz

BR = timezone(timedelta(hours=-3)); AQ = Path(__file__).parent; DD = AQ / 'dados'
SEC = 'MS4wLjABAAAAVJSrmXH29nZ7SfN_6eF8pfFmU8bSvFFUeAIMs2nkdy41FMJnw0mMDp23pjKiUoQz'
CFG = json.loads((AQ / 'config.json').read_text()); TESTE = os.environ.get('TESTE', '').lower() in ('1', 'true')
ler = lambda n, p: json.loads((DD / n).read_text()) if (DD / n).exists() else p
def gravar(n, o): (DD / n).write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':'), indent=None if n != 'robo.json' else 1))
sem_acento = lambda s: s.replace('foda-se', 'f*da-se').replace('Foda-se', 'F*da-se')


def medir(R, agora):
    """junta os numeros novos e liga cada post do robo ao video no TikTok"""
    base = {v['id']: v for v in ler('videos.json', []) + ler('novos.json', [])}
    try:
        import tiktok
        N = tiktok.crawl(SEC, 45, base)
    except Exception as e: print('::warning::TikTok nao respondeu:', e); N = []
    if N:
        velho = {v['id'] for v in ler('videos.json', [])}; nv = {v['id']: v for v in ler('novos.json', [])}; nv.update({v['id']: v for v in N}); gravar('novos.json', list(nv.values())); base.update(nv)
        for p in R['videos']:
            if not p.get('tt') and p.get('posts', {}).get('tiktok'):
                usados = {q.get('tt') for q in R['videos']}; c = [v for v in N if -900 <= v['t'] - p['quando'] <= 4 * 3600 and v['id'] not in usados]
                if c: p['tt'] = min(c, key=lambda v: abs(v['d'] - p['dur']) * 60 + abs(v['t'] - p['quando']))['id']
            v = next((v for v in N if v['id'] == p.get('tt')), None)
            if v and agora - v['t'] < 31 * 86400: p.setdefault('medidas', []).append([agora, v['v'], v['l'], v['c'], v['s'], v['f']]); p['medidas'] = p['medidas'][:1] + p['medidas'][1:][-60:]
    return list(base.values())


def creditos(R, agora):
    s = voz.saldo(); m = R.get('custo_letra', 1.0); letras = R.get('letras_medias', 930); o = voz.orcamento(s, m * letras, agora); R['eleven'] = dict(**s, **o, quando=agora, custo_letra=round(m, 3)); return s, o


def escolher(R, base, agora, max_letras):
    ped = dict(videos=base, t=agora + 3600, semente=agora // 3600, usados=[v['texto'] for v in R['videos']][-60:], recentes=[v['h'] for v in R['videos']][-19:], cta=CFG['convite'], limpo=CFG['sem_palavrao'], longo=False, max_letras=max_letras)
    f = AQ / 'pedido.tmp'; f.write_text(json.dumps(ped)); L = json.loads(subprocess.run(['node', str(AQ / 'motor/gerar.js'), str(f)], capture_output=True, text=True, check=True).stdout); f.unlink()
    if not L: sys.exit('Nenhum roteiro coube no limite de letras.')
    return L[0]


def main():
    ag = datetime.now(BR); agora = int(ag.timestamp()); hoje = ag.date().isoformat(); R = ler('robo.json', {'videos': [], 'aviso': ''}); R['aviso'] = ''
    base = medir(R, agora); R['rodou'] = agora; gravar('robo.json', R)
    h, m = map(int, CFG['horario'].split(':')); vaga = ag.replace(hour=h, minute=m, second=0, microsecond=0)
    tem_voz = bool(os.environ.get('ELEVENLABS_API_KEY', '').strip()); tem_b = bool(os.environ.get('BUFFER_API_KEY', '').strip()); pend = AQ / 'pendente'
    def para(msg, erro=False):
        R['aviso'] = msg; gravar('robo.json', R); print(('::error::' if erro else '') + msg); sys.exit(1 if erro else 0)
    canais = {}
    if not TESTE:
        if tem_b:
            canais = B.canais(); R['canais'] = {k: v[2] for k, v in canais.items()}
            for s in ('tiktok', 'youtube'):
                if s in canais:
                    try: E = B.erros(canais[s])
                    except RuntimeError as e: print('::warning::', e); E = {}
                    for p in R['videos']:
                        if p.get('posts', {}).get(s) in E: p.setdefault('falhou', {})[s] = E[p['posts'][s]] or 'erro'; print(f'::warning::{p["nome"]} falhou no {s}: {E[p["posts"][s]]}')
        if tem_voz: creditos(R, agora)
        if not CFG['ligado']: para('Robô pausado.')
        if any(v['dia'] == hoje for v in R['videos']): para('O vídeo de hoje já foi feito.')
        import repost
        if repost.dia_de_repost(ag.date()): para('Hoje é dia de repostar um vídeo seu que deu certo.')
        if not tem_voz and not (pend / 'voz.mp3').exists(): para('Falta o segredo ELEVENLABS_API_KEY.', True)
        if not tem_b: para('Falta o segredo BUFFER_API_KEY.', True)
        if 'tiktok' not in canais: para('Conecte o TikTok no Buffer.', True)
        if ag > vaga - timedelta(minutes=4): para('O horário de hoje já passou. Volta amanhã.')
    pasta = AQ / 'saida'; shutil.rmtree(pasta, ignore_errors=True); pasta.mkdir()
    if (pend / 'voz.mp3').exists():      # voz ja paga de uma tentativa que falhou: reaproveita
        for f in pend.iterdir(): shutil.copy(f, pasta)
        z = json.loads((pasta / 'roteiro.json').read_text()); print('Reaproveitando a voz que ja foi paga.')
        if not (pasta / 'palavras.json').exists(): voz.preparar(pasta, pasta / 'voz.mp3'); (pasta / 'palavras.json').write_text(json.dumps(voz.por_ouvido(z['x'], pasta)))
        if not (pasta / 'voz.wav').exists(): voz.preparar(pasta, pasta / 'voz.mp3')
    else:
        if not tem_voz: para('Falta o segredo ELEVENLABS_API_KEY.', True)
        s, o = creditos(R, agora); mod = CFG['modelo']; mx = CFG['max_letras']; livre = o['livre'] - CFG['reserva_creditos']; cl = R.get('custo_letra', 1.0)
        # se o mes nao fecha com um video por dia, encurta o roteiro; se ainda nao fecha, usa a voz economica
        if livre * .97 / o['dias'] < cl * R.get('letras_medias', 930): mx = max(860, min(mx, int(livre * .97 / o['dias'] / cl)))
        if livre * .97 / o['dias'] < cl * 860: mod = CFG['modelo_economico']; print('Creditos apertados: usando a voz economica.')
        z = escolher(R, base, agora, mx); f = cl * (.5 if 'flash' in mod or 'turbo' in mod else 1)
        if livre < len(z['x']) * f + 20: para(f'Sem créditos no ElevenLabs para hoje (sobram {o["livre"]}). Renova em {o["dias"]} dias.')
        (pasta / 'roteiro.json').write_text(json.dumps(z, ensure_ascii=False)); print(f'Roteiro: {z["n"]} ({len(z["x"])} letras, {mod})\n{z["x"]}')
        try: voz.gerar(z['x'], CFG['voz'], mod, pasta)
        finally:
            if (pasta / 'voz.mp3').exists():
                pend.mkdir(exist_ok=True); [shutil.copy(pasta / n, pend) for n in ('voz.mp3', 'roteiro.json', 'palavras.json') if (pasta / n).exists()]
                time.sleep(4); gasto = max(0, voz.saldo()['usado'] - s['usado'])
                z['gasto'] = gasto; z['mod'] = mod; (pend / 'roteiro.json').write_text(json.dumps(z, ensure_ascii=False)); (pasta / 'roteiro.json').write_text(json.dumps(z, ensure_ascii=False))
                if gasto and mod == CFG['modelo']: R['custo_letra'] = round(gasto / (len(z['x']) + 11), 4)
                R['letras_medias'] = round(.7 * R.get('letras_medias', len(z['x'])) + .3 * len(z['x'])); print('Creditos gastos:', gasto); gravar('robo.json', R)
    import video
    mp4 = video.render(pasta, os.cpu_count() or 2); dur = round(voz.duracao(pasta) + .7); print(f'Video pronto: {dur} s, {mp4.stat().st_size / 1e6:.1f} MB')
    if TESTE: return print('TESTE: nada foi postado.')
    quando = vaga.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'); nome = f'pina-{hoje}.mp4'
    p = dict(dia=hoje, h=z['h'], nome=z['n'], texto=z['x'], letras=len(z['x']), gasto=z.get('gasto', 0), modelo=z.get('mod', ''), dur=dur, prev=[round(z['baixo']), round(z['alto'])], chance=round(z['ch'], 3), quando=int(vaga.timestamp()), posts={})
    p['posts']['tiktok'] = B.postar(canais['tiktok'], f'{z["n"]}. {CFG["hashtags"]}', quando, mp4, nome); R['videos'].append(p); shutil.rmtree(pend, ignore_errors=True); gravar('robo.json', R); print(f'TikTok agendado para {vaga:%d/%m %H:%M}.')
    # o Buffer aceita 1 Short por dia: alternar = um dia Pina, no outro um video do TikTok (youtube.py)
    vez = CFG.get('youtube_modo', 'pina'); vez = vez == 'pina' or (vez == 'alternar' and ag.toordinal() % 2 == 0)
    vez = vez and hoje > CFG.get('youtube_so_sucessos_ate', '')
    if CFG['postar_youtube'] and vez and 'youtube' in canais:
        try: p['posts']['youtube'] = B.postar(canais['youtube'], f'{CFG["descricao"]}\n\n{CFG["hashtags"]}', quando, mp4, nome, {'youtube': {'title': f'{z["n"]} | Pina e a lei da suposição'[:95], 'categoryId': CFG['categoria'], 'type': 'short', 'privacy': CFG['privacidade'], 'madeForKids': False}}); print('YouTube agendado.')
        except RuntimeError as e: print('::warning::YouTube:', e)
    if tem_voz: creditos(R, agora)
    gravar('robo.json', R)


if __name__ == '__main__':
    try: main()
    except Exception as e:       # deixa o motivo visivel no app e falha a rodada, para a proxima tentar de novo
        R = ler('robo.json', {'videos': []}); R['aviso'] = f'Falhou: {str(e)[:220]}'; gravar('robo.json', R); raise
