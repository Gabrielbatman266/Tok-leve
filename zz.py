"""sonda temporaria"""
import json,voz,zernio
from datetime import date,timedelta
h=date.today()
try:
    r=voz.chama('/v1/history?page_size=100'); 
    for x in r['history']: print(x['history_item_id'],x['date_unix'],x.get('voice_id'),x.get('model_id'),len(x.get('text') or ''),(x.get('text') or '')[:70].replace('\n',' '))
    print('mais',r.get('has_more'))
except Exception as e: print('HIST',e)
A='6b360b4c44f485cc948966a7'; T='6b360bd3d7710dc18af51b79'
for n,c in (('yt posts',f'/metrics/posts?accountId={A}&limit=5'),('tt posts',f'/metrics/posts?accountId={T}&limit=3'),('yt video',f'/metrics/insights?accountId={A}&platformPostId=y-dD1BL6m-s'),('yt ret',f'/metrics/insights?accountId={A}&platformPostId=y-dD1BL6m-s&groupBy=retention'),('yt conta',f'/metrics/insights?accountId={A}&fromDate={h-timedelta(days=28)}&toDate={h}'),('cat','/metrics/catalog?entity=insights&platform=youtube'),('catp','/metrics/catalog?entity=posts&platform=youtube'),('com',f'/comments?accountId={T}&limit=5')):
    try: print('##',n,json.dumps(zernio.http('GET',c),ensure_ascii=False)[:3500])
    except Exception as e: print('##',n,'ERRO',e)
