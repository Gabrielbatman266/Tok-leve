import base64, time, json, limpo, voz
x = limpo.roteiro('mochila', 'o')['x']; f = x.split('. '); t = ''
for p in f:
    if len(t) > 85: break
    t += p + '. '
t = '[shouting] ' + t.strip(); print('TEXTO', len(t), t); u = voz.saldo()['usado']
for m in ('eleven_v4', 'eleven_v4_turbo'):
    r = voz.chama('/v1/text-to-speech/CstacWqMhJQlnfLPxRG4/with-timestamps?output_format=mp3_44100_128', dict(text=t, model_id=m, language_code='pt', voice_settings=dict(stability=.5, similarity_boost=.8)))
    open(m + '.mp3', 'wb').write(base64.b64decode(r['audio_base64'])); a = r.get('alignment') or {}; time.sleep(8); n = voz.saldo()['usado']
    print('GASTO', m, n - u, 'letras', len(t), 'alinhamento', len(a.get('characters', [])), flush=True); u = n
