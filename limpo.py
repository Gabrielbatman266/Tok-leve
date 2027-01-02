"""Pina limpa: a versao do YouTube, sem palavrao, com a abertura no molde do que funcionou LA.
Por que existe: no canal, os videos sem "foda-se" fizeram 1.898 e 1.296 views; os com 4 a 6 "foda-se" fizeram 21 ou levaram 18+.
Faz no maximo 1 por dia e so gasta credito que sobra depois de garantir a Pina diaria do TikTok.
LOTE=3 faz 3 videos sem postar (saida/limpos/). TESTE=1 mostra a escolha e nao gasta nada."""
import json, math, os, re, shutil, sys, time
from datetime import datetime, timedelta
from pathlib import Path
import analise, historias, voz, zernio
import youtube as Y

AQ = Path(__file__).parent; CFG = json.loads((AQ / 'config.json').read_text(encoding='utf-8')); PEND = AQ / 'pendente_yt'
TESTE = os.environ.get('TESTE', '').lower() in ('1', 'true'); LOTE = int(os.environ.get('LOTE') or 0)
SUJO = re.compile(r'fod[aeiou]|porra|caralh|merda|\bput[ao]|cacete|bucet|\bcu\b', re.I)

# p = pergunta (molde de "Por que a pessoa que voce mais quer foge de voce"), o = ordem (molde de "Pare de querer"), t = titulo
ABRE = {
 'pedestal2': dict(p='Sabe por que ele te trata como opção?', o='Para de endeusar esse homem. Sério.', t=('Por que ele te trata como opção?', 'Pare de endeusar esse homem')),
 'querer2': dict(p='Sabe por que ele some quando você mais quer?', o='Para de querer esse homem. Sério.', t=('Por que ele some quando você mais quer?', 'Pare de querer e veja o que acontece')),
 'detetive': dict(p='Ele só respondeu "tá"? Escuta isso.', o='Para de analisar mensagem. Sério.', t=('Ele só respondeu "tá"?', 'Pare de analisar cada mensagem dele')),
 'sol2': dict(p='Sabe por que a sua vida gira em volta dele?', o='Para de girar em volta dele. Sério.', t=('Por que a sua vida gira em volta dele?', 'Pare de girar em volta dele: seja o sol')),
 'corda': dict(p='Sabe por que quanto mais você segura, ele escapa?', o='Solta esse homem. Sério.', t=('Por que ele escapa quando você segura?', 'Solta ele e veja o que acontece')),
 'oculos': dict(p='Sabe por que tudo te lembra ele?', o='Para de ver o mundo cinza. Sério.', t=('Por que tudo te lembra ele?', 'Pare de ver o mundo cinza por causa dele')),
 'mesa': dict(p='Sabe por que ele só te dá migalha?', o='Para de aceitar migalha. Sério.', t=('Por que ele só te dá migalha?', 'Pare de aceitar migalha')),
 'textao': dict(p='Vai mandar textão pra ele? Espera.', o='Para de mandar textão. Sério.', t=('Vai mandar textão pra ele? Veja isso antes', 'Pare de mandar textão')),
 'jardim': dict(p='Sabe por que a sua manifestação demora?', o='Para de conferir se ele volta. Sério.', t=('Por que a sua manifestação está demorando?', 'Pare de conferir se ele vai voltar')),
 'mochila': dict(p='Sabe por que você vive cansada?', o='Para de carregar tudo. Sério.', t=('Por que você vive cansada por causa dos outros?', 'Pare de carregar o que não é seu')),
 'jurado': dict(p='Sabe por que a opinião dele te derruba?', o='Para de pedir nota pra ele. Sério.', t=('Por que a opinião dele te derruba?', 'Pare de buscar a aprovação dele')),
 'podio2': dict(p='Ele curtiu a foto de outra? Escuta isso.', o='Para de se comparar com ela. Sério.', t=('Ele curtiu a foto de outra?', 'Pare de se comparar com ela')),
 'gaveta': dict(p='Você vigia se ele tá online? Escuta isso.', o='Para de vigiar o online dele. Sério.', t=('Você vigia se ele está online?', 'Pare de vigiar o online dele')),
 'etiqueta': dict(p='Sabe por que ele não te valoriza?', o='Para de fazer tudo por ele. Sério.', t=('Por que ele não te valoriza?', 'Pare de se dar desconto por ele')),
 'montanha': dict(p='Sabe por que esse problema parece enorme?', o='Para de fazer drama por ele. Sério.', t=('Por que esse problema parece tão grande?', 'Pare de sofrer por algo tão pequeno')),
 'espelho2': dict(p='Sabe por que ele não te nota?', o='Para de esperar ele mudar. Sério.', t=('Por que ele não te nota?', 'Pare de esperar ele mudar')),
 'casa': dict(p='Sabe por que ele some e volta?', o='Para de abrir a porta pra ele. Sério.', t=('Por que ele some e volta quando quer?', 'Pare de abrir a porta toda vez que ele volta')),
 'radio': dict(p='Sabe por que você não para de pensar nele?', o='Para de pensar nele. Sério.', t=('Por que você não para de pensar nele?', 'Como parar de pensar nele o dia inteiro')),
 'coroa': dict(p='Sabe por que ele não corre atrás de você?', o='Para de correr atrás dele. Sério.', t=('Por que ele não corre atrás de você?', 'Pare de correr atrás dele')),
 'filme': dict(p='Sabe por que você só fala dele?', o='Para de ser figurante da sua vida. Sério.', t=('Por que você só fala dele?', 'Pare de ser figurante na própria vida')),
}
TROCA = [('Então taca o foda-se, caralho!', 'Então liga o dane-se!'), ('Taca o foda-se, porra!', 'Liga o dane-se!'), ('Foda-se!', 'Dane-se!'), ('E a Pina tacou.', 'E a Pina fez isso.'),
         ('Apaga essa porra.', 'Apaga esse texto.'), ('Joga essa porra no chão.', 'Joga essa mochila no chão.'), ('uma merda', 'uma droga'), ('no link da bio', 'no link do canal')]


def limpar(t):
    for a, b in TROCA: t = t.replace(a, b)
    return re.sub(r',? (porra|caralho)(?=[.!?,])', '', t)


def roteiro(h, tipo):
    z = historias.roteiro(h, CFG['convite'] != 'nao'); z['p'] = [[k, ABRE[h][tipo] if k == 'Gancho' else limpar(t)] for k, t in z['p']]
    z['x'] = ' '.join(t for _, t in z['p']); z['tipo'] = tipo; z['titulo'] = ABRE[h]['t'][tipo == 'o'] + ' | Pina e Luca'; z['n'] = z['titulo']
    assert not SUJO.search(z['x'] + z['titulo']), SUJO.search(z['x'] + z['titulo']); return z


def escolher(feitos):
    """historia com a maior nota no YouTube que ainda nao foi para la; tipo de abertura que mais rende la"""
    notas, tipos = analise.notas_youtube(); ja = {v['h'] for v in feitos}; pool = [h for h in historias.H if h in ABRE and h not in ja]
    if not pool: return None
    ult = feitos[-1].get('mae') if feitos else None; h = max(pool, key=lambda h: notas[h] - (.4 if historias.H[h]['mae'] == ult else 0))
    n = {t: [r for r in tipos.get(t, [])] for t in 'po'}
    if min(len(n['p']), len(n['o'])) < 3 or len(feitos) % 4 == 3: t = 'o' if feitos and feitos[-1]['tipo'] == 'p' else 'p'   # ainda testando as duas
    else: t = max('po', key=lambda t: sum(n[t]) / len(n[t]))
    return h, t, notas[h]


def produzir(z):
    import video
    pasta = AQ / 'saida_yt'; shutil.rmtree(pasta, ignore_errors=True); pasta.mkdir(); pd = PEND / z['h']
    if (pd / 'voz.mp3').exists():           # voz ja paga numa rodada que falhou
        for f in pd.iterdir(): shutil.copy(f, pasta)
        z = json.loads((pasta / 'roteiro.json').read_text()); voz.preparar(pasta, pasta / 'voz.mp3')
        if not (pasta / 'palavras.json').exists(): (pasta / 'palavras.json').write_text(json.dumps(voz.por_ouvido(z['x'], pasta)))
    else:
        s = voz.saldo(); R = analise.ler('robo.json', {}); cl = R.get('custo_letra', 1.0); dias = voz.orcamento(s, 1, int(time.time()))['dias']
        hoje = datetime.now(Y.BR).date().isoformat(); faltam = dias - any(v['dia'] == hoje for v in R.get('videos', []))
        reserva = faltam * cl * R.get('letras_medias', 950) * 1.03; mod = CFG.get('modelo_youtube', CFG['modelo']); z['modelo'] = mod; custo = cl * (.5 if 'flash' in mod or 'turbo' in mod else 1) * (len(z['x']) + 11)
        if s['total'] - s['usado'] - custo < reserva: return print(f'Sem credito sobrando: o que resta ({s["total"] - s["usado"]}) e da Pina do TikTok.')
        (pasta / 'roteiro.json').write_text(json.dumps(z, ensure_ascii=False)); print(f'{z["titulo"]} ({len(z["x"])} letras, {mod})\n{z["x"]}')
        try: voz.gerar(z['x'], CFG['voz'], mod, pasta)
        finally:
            if (pasta / 'voz.mp3').exists():
                pd.mkdir(parents=True, exist_ok=True); [shutil.copy(pasta / n, pd) for n in ('voz.mp3', 'roteiro.json', 'palavras.json') if (pasta / n).exists()]
    return z, video.render(pasta, os.cpu_count() or 2), round(voz.duracao(pasta) + .7)


def vaga(est, agora):
    """primeiro horario livre de hoje; se o dia ja encheu, o de amanha"""
    for d in (0, 1):
        q = agora if not d else (agora + timedelta(days=1)).replace(hour=0, minute=1)
        v = Y.vagas_zernio(est, q, reservar=False)
        if v: return v[0]


def main():
    agora = datetime.now(Y.BR); hoje = agora.date().isoformat(); L = analise.ler('limpos.json', {'videos': []}); gravar = lambda: (analise.DD / 'limpos.json').write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf-8')
    if not CFG['ligado'] or not CFG.get('youtube_pina_limpa', True): return print('Pina limpa desligada.')
    if not LOTE and any(v['dia'] == hoje and v.get('por') != 'metricool' for v in L['videos']): return print('A Pina limpa de hoje ja foi feita.')
    if not TESTE and not LOTE and not zernio.chave(): return print('Sem ZERNIO_API_KEY.')
    for _ in range(LOTE or 1):
        e = escolher(L['videos'])
        if not e: return print('::warning::Acabaram as historias limpas. Hora de escrever mais.')
        h, tipo, nota = e; z = roteiro(h, tipo); print(f'Escolhida: {h} (nota {nota}, abertura {tipo})')
        if TESTE: return print(z['titulo'], '\n', z['x'])
        est = json.loads(Y.ESTADO.read_text(encoding='utf-8')); q = None if LOTE else vaga(est, agora)
        if not LOTE and not q: return print('Sem horario livre hoje nem amanha.')
        r = produzir(z)
        if not r: return
        z, mp4, dur = r; reg = dict(dia=hoje, h=h, mae=z['mae'], tema=z['tema'], tipo=z['tipo'], titulo=z['titulo'], letras=len(z['x']), dur=dur, nota=nota, modelo=z.get('modelo', CFG['modelo']))
        if LOTE: (AQ / 'saida/limpos').mkdir(parents=True, exist_ok=True); shutil.copy(mp4, AQ / f'saida/limpos/{h}.mp4'); reg['por'] = 'metricool'
        else:
            tags = re.findall(r'#\w+', CFG['hashtags']); desc = '\n\n'.join((z['titulo'], CFG['descricao'], ' '.join(tags)))
            reg['quando'] = int(q.timestamp()); reg['zernio'] = zernio.postar('youtube', CFG['zernio']['youtube'], desc, q.isoformat(), mp4, f'pina-limpa-{h}.mp4', {
                'title': z['titulo'], 'visibility': CFG['privacidade'], 'categoryId': CFG['categoria'], 'madeForKids': False}, [t[1:] for t in tags])
            est['postados']['pina-' + h] = dict(buffer='', titulo=z['titulo'], dia=q.date().isoformat(), quando=reg['quando'], zernio=reg['zernio']); Y.salvar(est); print(f'YouTube agendado para {q:%d/%m %H:%M}.')
        L['videos'].append(reg); gravar(); shutil.rmtree(PEND / h, ignore_errors=True)
    if len([h for h in ABRE if h not in {v['h'] for v in L['videos']}]) < 6: print('::warning::Restam menos de 6 historias limpas.')


if __name__ == '__main__': main()
