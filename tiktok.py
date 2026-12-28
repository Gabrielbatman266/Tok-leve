"""Le os numeros publicos do TikTok (sem login), com a fala de cada video novo."""
import json, os, re, time, urllib.request

def crawl(perfil_sec, dias, conhecidos):
    import yt_dlp
    from yt_dlp.networking.impersonate import ImpersonateTarget
    Y = yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True, 'impersonate': ImpersonateTarget('chrome')}); ie = Y.get_info_extractor('TikTokUser'); ie.initialize()
    cur = int(time.time() * 1000); lim = cur - dias * 864e5; out = []; vis = set(); falha = 0
    for _ in range(90):
        try: d = ie._download_json(ie._API_BASE_URL, 'x', note=False, query=ie._build_web_query(perfil_sec, cur))
        except Exception:
            falha += 1
            if falha > 3: break
            time.sleep(3); continue
        L = d.get('itemList') or []
        for i in L:
            if i['id'] in vis: continue
            vis.add(i['id']); s = i['stats']; o = dict(id=i['id'], t=int(i['createTime']), d=i['video']['duration'], v=s['playCount'], l=s['diggCount'], c=s['commentCount'], s=s['shareCount'], f=int(s['collectCount']), desc=i.get('desc', ''))
            k = conhecidos.get(i['id'])
            if k and k.get('x'): o['x'] = k['x']; o['fim'] = k.get('fim', '')
            else:
                c = [z for z in i['video'].get('subtitleInfos') or [] if z['Source'] == 'ASR']; o['x'] = ''
                if c:
                    try:
                        t = urllib.request.urlopen(urllib.request.Request(c[0]['Url'], headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.tiktok.com/'}), timeout=20).read().decode()
                        x = ' '.join(l.strip() for l in t.split('\n') if l.strip() and '-->' not in l and l.strip() != 'WEBVTT'); o['x'] = x[:700]; o['fim'] = x[-260:] if len(x) > 700 else ''
                    except Exception: pass
            out.append(o)
        m = min([int(i['createTime']) * 1000 for i in L], default=cur); cur = m if m < cur else int(cur - 7 * 864e5)
        if cur < lim or not d.get('hasMorePrevious'): break
    return out
