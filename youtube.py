"""Leva ate 3 videos por dia do TikTok para o YouTube Shorts.
Com ZERNIO_API_KEY: completa os horarios de youtube_horarios, contando o que ja esta agendado no Metricool.
Sem ela, cai no Buffer, com 1 por dia:
O Buffer divide uma cota de Shorts entre todos os usuarios. Ela zera as 5h de Brasilia e pode acabar durante o dia.
No plano gratis, cada canal posta 1 Short a cada 24 horas."""
import base64, json, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BR = timezone(timedelta(hours=-3))
AQUI = Path(__file__).parent
CFG = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))
CFG.update(CFG["youtube_antigos"])
ESTADO = AQUI / "dados/youtube.json"
PINA = AQUI / "dados/robo.json"
API = os.environ.get("BUFFER_API", "https://api.buffer.com")
UP = os.environ.get("BUFFER_UPLOAD", "https://uploads.buffer.com/uploads")
CHAVE = os.environ.get("BUFFER_API_KEY", "").strip()
TESTE = os.environ.get("TESTE", "").lower() in ("1", "true")
SOM = ("som original", "original sound", "son original", "originalton", "sonido original")
COTA = re.compile(r"limit|quota|maximum|pause|not available|upgrade", re.I)
PALAVRAO = re.compile(r"\b(foda\w*|fod\w+|caralh\w*|porra\w*|put[ao]s?|merda\w*|cacete|bucet\w*|cu)\b", re.I)


def http(url, dados, cab):
    # So repete em 429/503: num erro ambiguo, repetir poderia postar o video duas vezes.
    for t in range(3):
        req = urllib.request.Request(url, data=dados, method="POST", headers={
            "Authorization": f"Bearer {CHAVE}", "User-Agent": "tok-leve/1.0", **cab})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            corpo = e.read().decode("utf-8", "replace")[:500]
            if e.code in (429, 503) and t < 2:
                time.sleep(20 * (t + 1))
                continue
            sys.exit(f"Buffer respondeu {e.code}: {corpo}")


def gql(q, v=None):
    r = http(API, json.dumps({"query": q, "variables": v or {}}).encode(), {"Content-Type": "application/json"})
    if r.get("errors"):
        raise RuntimeError(r["errors"][0].get("message"))
    return r["data"]


def canal():
    for o in gql("{account{organizations{id name}}}")["account"]["organizations"]:
        cs = gql("query($i:ChannelsInput!){channels(input:$i){id name service}}", {"i": {"organizationId": o["id"]}})
        for c in cs["channels"]:
            if c["service"] == "youtube":
                return o["id"], c["id"], c["name"]
    sys.exit(print("Nenhum canal do YouTube conectado no Buffer.") or 0)


def ytdlp(*a):
    return subprocess.run([sys.executable, "-m", "yt_dlp", "--impersonate", "chrome", "--no-progress",
                           "--retries", "5", *a], capture_output=True, text=True)


def lista():
    r = ytdlp("--flat-playlist", "-J", f"https://www.tiktok.com/@{CFG['tiktok']}")
    try:
        v = [x for x in json.loads(r.stdout)["entries"] if x]
    except (ValueError, KeyError, TypeError):
        v = []
    if not v:
        sys.exit("O TikTok nao entregou a lista de videos. Tenta de novo no proximo horario.\n" + r.stderr[-800:])
    return v


def escolher(videos, est):
    pina = json.loads(PINA.read_text(encoding="utf-8"))["videos"] if PINA.exists() else []
    feitos = {**est["postados"], **{p["tt"]: 1 for p in pina if p.get("tt") and p["posts"].get("youtube")}}
    perto = lambda v, ps: any(-900 <= (v.get("timestamp") or 0) - p["quando"] <= 5400 for p in ps)
    videos = [v for v in videos if not perto(v, [p for p in pina if p["posts"].get("youtube")])]
    rp = AQUI / "dados/repost.json"; rp = json.loads(rp.read_text(encoding="utf-8"))["feitos"] if rp.exists() else []
    videos = [v for v in videos if not perto(v, rp)]  # a copia repostada nao vai duas vezes para o YouTube
    st = AQUI / "dados/studio.json"  # videos que vao agendados pelo YouTube Studio
    feitos.update({x["id"]: 1 for x in json.loads(st.read_text(encoding="utf-8"))} if st.exists() else {})
    pode = [v for v in videos if v["id"] not in feitos and v["id"] not in CFG["pular"]
            and est["falhas"].get(v["id"], 0) < 2
            and CFG["min_segundos"] <= (v.get("duration") or 0) <= 180
            and (v.get("track") or "").lower().startswith(SOM)]
    import analise as A
    base = A.base(); pesado = lambda v: A.pesado((base.get(v["id"]) or {}).get("x"))
    pode = [v for v in pode if not pesado(v)]  # "foda-se" no YouTube vira 18+ e o video morre
    for i in CFG.get("youtube_fila", []):  # escolhidos a mao passam na frente
        v = next((v for v in pode if v["id"] == i), None)
        if v:
            return v, "fila"
    novos = [v for v in pode if (v.get("timestamp") or 0) >= est["inicio"] and not perto(v, pina)]  # Pina do robo entra pela fila de mais vistos
    agora = time.time()
    so_sucessos = datetime.now(BR).date().isoformat() <= CFG.get("youtube_so_sucessos_ate", "")
    novos = [] if so_sucessos else [v for v in novos if agora - v["timestamp"] < 3 * 86400]
    modo = CFG.get("youtube_modo", "alternar")
    if not so_sucessos and (modo == "pina" or modo == "alternar" and datetime.now(BR).toordinal() % 2 == 1):
        frescos = [v for v in pode if agora - (v.get("timestamp") or 0) < 3 * 86400 and perto(v, pina)]
        if frescos:
            return max(frescos, key=lambda v: v["timestamp"]), "Pina nova"
        if modo == "pina":
            return None, ""
    ja = [A.palavras(base[i].get("x")) for i in feitos if i in base]
    repetido = lambda v: any(A.igual(A.palavras(base.get(v["id"], {}).get("x")), k) for k in ja)
    if novos:
        return min(novos, key=lambda v: v["timestamp"]), "novo"
    if CFG["postar_antigos"]:
        tags = CFG["antigos_so_com_hashtag"]
        velhos = [v for v in pode if any(t in (v.get("title") or "").lower() for t in tags)]
        for v in sorted(velhos, key=lambda v: -A.nota_antigo(v, base)):
            if not repetido(v):  # outra versao do mesmo video ja foi para o canal
                return v, "antigo"
    return None, ""


def ouvir(mp4, pasta):
    import wave
    import numpy as np
    from faster_whisper import WhisperModel
    wav = pasta / "a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-t", "40", "-ac", "1", "-ar", "16000", wav], check=True)
    with wave.open(str(wav)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    m = WhisperModel("small", device="cpu", compute_type="int8")
    return " ".join(s.text.strip() for s in m.transcribe(a, language="pt", vad_filter=True)[0])


def limpar(s):
    return re.sub(r"\s+", " ", re.sub(r"[<>]", "", s)).strip()


def titulo(fala, legenda):
    """Primeira frase boa e sem palavrao da fala; sem fala, usa a legenda escrita."""
    leg = limpar(re.sub(r"[#@]\S+|^Replying to", "", legenda))
    fs = [limpar(f) for f in re.split(r"(?<=[.!?…])\s+", fala)] + [leg]
    boas = [f for f in fs if 22 <= len(f) <= 95 and not PALAVRAO.search(f)]
    inteiras = [f for f in boas if re.search(r"[^.][.!?]$", f)]  # frase cortada so em ultimo caso
    t = (inteiras or boas or [CFG["titulo_reserva"]])[0].rstrip(" .,")
    return t[:1].upper() + t[1:]


def subir(mp4, org, vid):
    b = lambda s: base64.b64encode(s.encode()).decode()
    d = Path(mp4).read_bytes()
    r = http(UP, d, {"Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream",
                     "Upload-Length": str(len(d)),
                     "Upload-Metadata": f"filename {b(vid + '.mp4')},organizationId {b(org)}"})
    return r["id"]


def devolver_falhas(org, ch, est):
    """Post que deu erro no Buffer volta para a fila (no maximo 2 tentativas)."""
    try:
        r = gql("query($i:PostsInput!){posts(first:20,input:$i){edges{node{id error{message}}}}}",
                {"i": {"organizationId": org, "filter": {"channelIds": [ch], "status": ["error"]}}})
        erros = {e["node"]["id"]: (e["node"].get("error") or {}).get("message") for e in r["posts"]["edges"]}
    except (RuntimeError, KeyError, TypeError) as e:
        print("::warning::Nao deu para conferir falhas antigas:", e)
        return
    for vid, p in list(est["postados"].items()):
        if p["buffer"] in erros:
            print(f"::warning::{p['titulo']} falhou no YouTube: {erros[p['buffer']]}")
            if not COTA.search(erros[p["buffer"]] or ""):  # cota cheia nao e culpa do video
                est["falhas"][vid] = est["falhas"].get(vid, 0) + 1
            del est["postados"][vid]
            if est["ultimo_dia"] == p["dia"]:
                est["ultimo_dia"] = ""


def hora_livre(est, agora):
    """Daqui a 10 min, ou 24h10 depois do ultimo Short. None se isso cair no dia seguinte: pula e volta para a madrugada."""
    q = agora + timedelta(minutes=10)
    ult = max((p.get("quando", 0) for p in est["postados"].values()), default=0)
    q = max(q, datetime.fromtimestamp(ult, BR) + timedelta(hours=24, minutes=10))
    return q if q <= agora.replace(hour=23, minute=40, second=0, microsecond=0) else None


def no_canal(nome):
    """Titulos que ja estao no canal, para nao repetir um video postado a mao."""
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "-I", "1:60", "--print", "title",
                        f"https://www.youtube.com/@{CFG['youtube']}/shorts"], capture_output=True, text=True)
    return {t.strip().lower() for t in r.stdout.splitlines() if t.strip()}


def agendados(est, dia):
    """horarios do dia que ja tem video: Metricool (studio.json) e os do robo"""
    st = AQUI / "dados/studio.json"
    hs = [datetime.fromisoformat(f"{x['data']}T{x['hora']}:00-03:00") for x in (json.loads(st.read_text(encoding="utf-8")) if st.exists() else []) if x["data"] == dia]
    return hs + [datetime.fromtimestamp(p["quando"], BR) for p in est["postados"].values() if p["dia"] == dia and p.get("quando")]


def guardar_para_pina(est, agora):
    """ate as 18h, deixa 1 lugar do dia para a Pina limpa (limpo.py); depois disso libera"""
    f = AQUI / "dados/limpos.json"; L = json.loads(f.read_text(encoding="utf-8"))["videos"] if f.exists() else []
    feita = any(k.startswith("pina-") and p["dia"] == agora.date().isoformat() for k, p in est["postados"].items())
    return int(CFG.get("youtube_pina_limpa", False) and not feita and agora.hour < 18 and len(L) < 20)


def vagas_zernio(est, agora, reservar=True):
    """horarios que faltam hoje, ate o limite do dia, com 2 h de distancia entre um e outro"""
    limite = CFG["youtube_por_dia"] - (guardar_para_pina(est, agora) if reservar else 0)
    cheios = agendados(est, agora.date().isoformat()); out = []
    opcoes = [agora.replace(hour=int(h[:2]), minute=int(h[3:]), second=0, microsecond=0) for h in CFG["youtube_horarios"]]
    for q in opcoes:
        if len(cheios) + len(out) >= limite:
            break
        if q >= agora + timedelta(minutes=15) and all(abs((q - c).total_seconds()) >= 7200 for c in cheios + out):
            out.append(q)
    return out


def conferir_zernio(est):
    """post que falhou volta para a fila, no maximo 2 vezes"""
    import zernio
    for vid, p in list(est["postados"].items()):
        if not p.get("zernio") or p.get("link") or time.time() < p["quando"] + 900:
            continue
        try:
            sit, link, erro = zernio.situacao(p["zernio"])
        except RuntimeError as e:
            print("::warning::", e); continue
        if link:
            p["link"] = link
        elif sit == "failed":
            print(f"::warning::{p['titulo']} falhou no YouTube: {erro}")
            est["falhas"][vid] = est["falhas"].get(vid, 0) + 1
            if vid.startswith("pina-"):  # a voz ja foi paga: manda o mesmo arquivo de novo
                if est["falhas"][vid] <= 3:
                    try: zernio.tentar(p["zernio"])
                    except RuntimeError as e: print("::warning::", e)
                continue
            del est["postados"][vid]


def salvar(est):
    ESTADO.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")


def preparar(v, t):
    """baixa, converte e escreve titulo e descricao. Devolve (arquivo, titulo, descricao, tags)"""
    link = f"https://www.tiktok.com/@{CFG['tiktok']}/video/{v['id']}"
    r = ytdlp("-o", str(t / "o.%(ext)s"), "-f", "b[vcodec!=none]", link)
    orig = next(t.glob("o.*"), None)
    if r.returncode or not orig:
        sys.exit("Download falhou:\n" + r.stderr[-800:])
    final = t / "v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", orig, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                    "-maxrate", "3800k", "-bufsize", "7600k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-map_metadata", "-1", "-movflags", "+faststart", final], check=True)
    legenda = v.get("description") or v.get("title") or ""
    tit = CFG.get("titulos", {}).get(v["id"]) or titulo(ouvir(final, t), legenda)  # titulo revisado tem prioridade: a fala automatica erra nomes
    tags = list(dict.fromkeys(x.lower() for x in re.findall(r"#\w+", legenda)))[:5]
    desc = "\n\n".join(x for x in (tit, CFG["descricao"], " ".join(tags)) if x)
    print(f"Titulo: {tit}\n---\n{desc}\n---\n{final.stat().st_size / 1e6:.1f} MB")
    return final, tit, desc, tags


def pelo_buffer(org, ch, vaga, v, final, tit, desc):
    r = gql("mutation($i:CreatePostInput!){createPost(input:$i){...on PostActionSuccess{post{id}}"
            "...on MutationError{message}}}", {"i": {
                "channelId": ch, "text": desc, "schedulingType": "automatic", "mode": "customScheduled",
                "dueAt": vaga.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                "assets": [{"video": {"id": subir(final, org, v["id"])}}],
                "metadata": {"youtube": {"title": tit, "categoryId": CFG["categoria"], "type": "short",
                                         "privacy": CFG["privacidade"], "madeForKids": False}}}})["createPost"]
    if r.get("post"):
        return r["post"]["id"]
    if not COTA.search(str(r.get("message"))):
        sys.exit("O Buffer recusou o post: " + str(r.get("message")))
    print("::warning::O Buffer nao aceitou YouTube automatico agora: " + str(r.get("message")))


def main():
    import zernio
    agora = datetime.now(BR)
    est = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {
        "inicio": int(agora.timestamp()) - 86400, "ultimo_dia": "", "postados": {}, "falhas": {}}
    hoje = agora.date().isoformat()
    if not CFG["ligado"] or not CFG["postar_youtube"]:
        return print("YouTube desligado.")
    z = bool(zernio.chave()); org = ch = None
    if TESTE:
        vagas = [None]
    elif z:
        conferir_zernio(est); salvar(est)
        import analise; analise.medir_youtube(CFG, est)
        vagas = [agora + timedelta(minutes=10)] if os.environ.get("AGORA", "").lower() == "true" else vagas_zernio(est, agora)
        if not vagas:
            return print("YouTube de hoje completo, ou sem horario livre.")
    else:
        if hoje < CFG.get("youtube_robo_desde", ""):
            return print("Sem ZERNIO_API_KEY. O YouTube segue pelo Metricool ate a vespera de", CFG["youtube_robo_desde"])
        if not CHAVE:
            return print("Sem BUFFER_API_KEY.")
        org, ch, nome = canal()
        print("Canal:", nome)
        devolver_falhas(org, ch, est); salvar(est)
        if est["ultimo_dia"] == hoje:
            return print("O video de hoje ja foi agendado.")
        vagas = [hora_livre(est, agora)]
        if not vagas[0]:
            return print("Sem horario livre hoje. Volta amanha cedo.")
    videos = lista(); titulos = no_canal(CFG["youtube"]); pulos = 0
    while vagas and pulos < 6:
        v, tipo = escolher(videos, est)
        if not v:
            return print("Nenhum video na fila.")
        print(f"Escolhido ({tipo}, {v.get('view_count')} views): {v['id']}")
        with tempfile.TemporaryDirectory() as t:
            final, tit, desc, tags = preparar(v, Path(t))
            if TESTE:
                return print("TESTE: nada foi postado.")
            if tit != CFG["titulo_reserva"] and tit.lower() in titulos:
                est["postados"][v["id"]] = {"buffer": "", "titulo": tit, "dia": hoje, "quando": 0}; salvar(est); pulos += 1
                print("Esse video ja esta no canal. Indo para o proximo."); continue
            vaga = vagas.pop(0); post = {"buffer": "", "titulo": tit, "dia": hoje, "quando": int(vaga.timestamp())}
            if z:
                post["zernio"] = zernio.postar("youtube", CFG["zernio"]["youtube"], desc, vaga.isoformat(), final, f"{v['id']}-{hoje}.mp4", {
                    "title": tit, "visibility": CFG["privacidade"], "categoryId": CFG["categoria"], "madeForKids": False}, [x[1:] for x in tags])
            else:
                post["buffer"] = pelo_buffer(org, ch, vaga, v, final, tit, desc)
                if not post["buffer"]:
                    return
                est["ultimo_dia"] = hoje
        est["postados"][v["id"]] = post; titulos.add(tit.lower()); salvar(est)
        print(f"Agendado para {vaga:%d/%m %H:%M}.")


if __name__ == "__main__":
    main()
