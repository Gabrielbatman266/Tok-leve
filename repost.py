"""Dia sim, dia nao, alem da Pina: baixa um video antigo que deu certo e posta de novo no TikTok.
So entra video que nunca foi repetido: no perfil, a 1a copia ainda rende e da 2a em diante despenca (105 mil, 8,9 mil, 4,6 mil, 583, 580).
Trava: se os 3 ultimos repostes renderem muito menos que os videos normais, para sozinho e a Pina volta a ser diaria."""
import json, statistics, subprocess, sys, tempfile, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import analise as A, buffer as B, youtube as Y

CFG = Y.CFG; ARQ = Y.AQUI / "dados/repost.json"; BR = Y.BR


def estado():
    return json.loads(ARQ.read_text(encoding="utf-8")) if ARQ.exists() else {"feitos": [], "parou": ""}


def salvar(e):
    ARQ.write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8")


def dia_de_repost(dia):
    return CFG.get("tiktok_modo") == "alternar" and dia.toordinal() % 2 == 1 and not estado()["parou"]


def perto(v, quando):
    return -900 <= (v.get("timestamp") or 0) - quando <= 5400


def medir(videos, e, agora):
    """liga cada reposte ao video novo no TikTok e decide se vale continuar"""
    for p in e["feitos"]:
        c = [v for v in videos if v["id"] != p["id"] and perto(v, p["quando"])]
        if c:
            v = min(c, key=lambda v: abs(v["timestamp"] - p["quando"])); p["tt"] = v["id"]; p["v"] = v.get("view_count") or 0
    prontos = [p for p in e["feitos"] if "v" in p and agora - p["quando"] > 47 * 3600][-3:]
    reps = {p.get("tt") for p in e["feitos"]}
    normais = [v.get("view_count") or 0 for v in videos if v["id"] not in reps and 2 * 86400 < agora - (v.get("timestamp") or 0) < 45 * 86400]
    if len(prontos) == 3 and len(normais) >= 5:
        r, n = statistics.median(p["v"] for p in prontos), statistics.median(normais)
        print(f"Repostes: {r:.0f} views no meio. Videos normais: {n:.0f}.")
        if r < .4 * n:
            e["parou"] = f"Os repostes renderam pouco ({r:.0f} views, contra {n:.0f} dos normais). A Pina voltou a ser diaria."


def escolher(videos, e, agora):
    fora = {p["id"] for p in e["feitos"]} | {p.get("tt") for p in e["feitos"]} | set(CFG["pular"])
    tags = CFG["antigos_so_com_hashtag"]
    pode = [v for v in videos if v["id"] not in fora and (v.get("view_count") or 0) >= CFG["repost_min_views"]
            and agora - (v.get("timestamp") or agora) >= CFG["repost_min_dias"] * 86400
            and CFG["min_segundos"] <= (v.get("duration") or 0) <= 180
            and (v.get("track") or "").lower().startswith(Y.SOM)
            and any(t in (v.get("title") or "").lower() for t in tags)
            and not any(perto(v, p["quando"]) for p in e["feitos"])]
    base = A.base()
    for v in sorted(pode, key=lambda v: -v["view_count"]):
        c = A.copias(v["id"], base, e["feitos"])
        if not c: return v
        print(f"Pulei {v['id']} ({v['view_count']} views): ja foi repetido {len(c)}x.")
    return None


def chamada(orig, seg=5.0):
    """escreve a chamada nos ultimos segundos do reposte, sem mexer no som nem no resto do video"""
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height:format=duration", "-of", "json", str(orig)], capture_output=True, text=True, check=True).stdout)
    d = float(j["format"]["duration"]); alt = int(j["streams"][0]["height"])
    fonte = Y.AQUI / "fontes/BowlbyOne-Regular.ttf"; ini = max(0, d - seg)
    faixa = lambda t, y, cor: (f"drawtext=fontfile='{fonte}':text='{t}':fontsize=h/28:fontcolor=0x1c1203:box=1:boxcolor={cor}:boxborderw={alt // 90}:x=(w-tw)/2:y=h*{y}:enable='gte(t,{ini:.2f})'")
    return ["-vf", faixa("SUAS 3 CARTAS GRÁTIS", .13, "0xffd23f") + "," + faixa("LINK NA BIO", .19, "0x7be0a0")]


def ja_chama(v):
    """video que ja fala do link da bio nao precisa de outra chamada na tela"""
    for n in ("videos.json", "novos.json"):
        a = Y.AQUI / "dados" / n
        for x in json.loads(a.read_text(encoding="utf-8")) if a.exists() else []:
            if x["id"] == v["id"] and "link da bio" in (x.get("x", "") + " " + x.get("fim", "")).lower(): return True
    return False


def main():
    ag = datetime.now(BR); agora = time.time(); hoje = ag.date().isoformat(); e = estado()
    h, m = map(int, CFG["repost_horario"].split(":")); vaga = ag.replace(hour=h, minute=m, second=0, microsecond=0)
    if not Y.TESTE:
        if not CFG["ligado"] or not dia_de_repost(ag.date()): return print("Hoje nao e dia de reposte.")
        if any(p["dia"] == hoje for p in e["feitos"]): return print("O reposte de hoje ja foi agendado.")
        if not Y.CHAVE: return print("Sem BUFFER_API_KEY.")
        if ag > vaga - timedelta(minutes=10): return print("O horario de hoje ja passou.")
        canal = B.canais().get("tiktok") or sys.exit("Conecte o TikTok no Buffer.")
    videos = Y.lista(); medir(videos, e, agora)
    if e["parou"]: salvar(e); return print("::warning::" + e["parou"])
    v = escolher(videos, e, agora)
    if not v: return print("::warning::Nenhum sucesso antigo sobrando para repostar.")
    link = f"https://www.tiktok.com/@{CFG['tiktok']}/video/{v['id']}"; print(f"Escolhido ({v['view_count']} views): {link}")
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); r = Y.ytdlp("-o", str(t / "o.%(ext)s"), "-f", "b[vcodec!=none]", link); orig = next(t.glob("o.*"), None)
        if r.returncode or not orig: sys.exit("Download falhou:\n" + r.stderr[-800:])
        mp4 = t / "v.mp4"
        vf = chamada(orig) if CFG.get("chamada_no_reposte") and not ja_chama(v) else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", orig, *vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-maxrate", "5000k", "-bufsize", "10000k",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-map_metadata", "-1", "-movflags", "+faststart", mp4], check=True)
        leg = (v.get("description") or v.get("title") or "").strip()
        if CFG.get("chamada") and "link da bio" not in leg.lower() and "link na bio" not in leg.lower(): leg = (CFG["chamada"] + " " + leg).strip()
        print(f"Legenda: {leg}\n{mp4.stat().st_size / 1e6:.1f} MB")
        if Y.TESTE:
            (Y.AQUI / "saida").mkdir(exist_ok=True); (Y.AQUI / "saida/video.mp4").write_bytes(mp4.read_bytes()); return print("TESTE: nada foi postado.")
        b = B.postar(canal, leg, vaga.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"), mp4, f"reposte-{hoje}.mp4")
    e["feitos"].append({"id": v["id"], "dia": hoje, "quando": int(vaga.timestamp()), "buffer": b, "antes": v["view_count"], "legenda": leg[:120]}); salvar(e)
    A.painel(A.ler("robo.json", {"videos": []}), e["feitos"], dict(dia=hoje, tipo="reposte", nome=leg[:60], motivo=f"Sucesso de {v['view_count']} views que nunca foi repetido."))
    print(f"Reposte agendado para {vaga:%d/%m %H:%M}.")


if __name__ == "__main__":
    main()
