# Tok Leve: robô da Pina

Todo dia o robô mede os vídeos, escolhe o roteiro com maior previsão, narra com o Will, anima e agenda no TikTok e no YouTube. Não gasta Claude. Gasta cerca de 620 créditos do ElevenLabs por vídeo do TikTok (v3) e 310 por vídeo do YouTube (v4 Turbo; troque em `modelo_youtube` no `config.json`).

## Ligar
1. Conecte TikTok e YouTube no Buffer: https://publish.buffer.com/settings/channels
2. Em Settings > Secrets and variables > Actions, crie `BUFFER_API_KEY` e `ELEVENLABS_API_KEY`.
3. Em Actions > "Vídeo do dia" > Run workflow, marque "Só testar" na primeira vez. O vídeo sai em Artifacts. O teste gasta a voz, que fica guardada em `pendente/` e é usada no próximo post.

## Mudar (`config.json`)
- `ligado`: `false` pausa. `horario`: hora do post em Brasília, entre 18:40 e 22:50.
- `max_letras`: limite de letras por roteiro (1 letra = 1 crédito).
- `chamada`: frase da legenda no TikTok (vazio desliga). `chamada_no_reposte`: escreve a chamada nos últimos 5 s dos repostes.
- `convite`: `cartas`, `consultoria` ou `nao`. `sem_palavrao`: `true` troca por "dane-se".

## Regras de gasto
- Uma geração de voz por vídeo. Se o post falhar, a voz paga é reaproveitada.
- Se os créditos não fecham o mês, o roteiro encurta. Se ainda não fechar, usa a voz econômica (metade do preço).

## Arquivos
- `motor/roteiros.js`: histórias. `cenas.py`: o que aparece em cada história. `desenho.py`: personagens, cenários e objetos.
- `classico.py`: visual atual (vila italiana, Pina de vestido mostarda, Jeff de cachos e camisa QI). Fica por cima do `desenho.py`; tirar o `import classico` do `video.py` volta ao anterior.
- `video.py pasta --so`: folha com uma imagem por cena. `prova.py id`: testa uma história sem gastar voz.
- `dados/robo.json`: posts, gastos e medidas de cada vídeo.

## História nova
1. Em `motor/roteiros.js`, copie um bloco de `H` (dor, metáfora do Jeff, virada, Pina, Luca, fecho; 2 opções de cada, com os índices combinando).
2. Em `cenas.py`, crie a mesma chave em `V` com cenário, celular ou objeto e letreiros.
3. Rode `python prova.py ID000` e olhe a folha.

## TikTok

`tiktok_modo`: `alternar` = um dia Pina nova, no outro um video antigo que deu certo (`repost.py`); `pina` = Pina todo dia. Se os 3 ultimos repostes renderem menos de 40% do normal, o robo para de repostar sozinho (`dados/repost.json`, campo `parou`).

## YouTube

Tenta de hora em hora desde as 5:17 (`youtube.yml`) ate conseguir, porque a cota de Shorts do Buffer e dividida entre todos os usuarios e zera as 5h. No plano gratis, 1 Short a cada 24 horas. Em `config.json`, `youtube_modo` decide a vaga: `alternar` (um dia Pina, no outro o video mais visto do TikTok que ainda nao foi), `pina` (sempre a Pina) ou `tiktok` (sempre os videos do TikTok). Ate a data de `youtube_so_sucessos_ate`, vao so os mais vistos do TikTok.

## YouTube sem palavrao (limpo.py)
- Videos com "foda-se" levam 18+ no YouTube: `youtube.py` nao manda nenhum deles, e `limpo.py` faz 1 Pina limpa por dia so para o canal ("Liga o dane-se").
- `dados/yt.json`: views, curtidas e % assistida de cada video do canal. `analise.notas_youtube()` usa isso para escolher a historia e o tipo de abertura (p = pergunta, o = ordem).
- `dados/limpos.json`: o que ja foi feito. Historia nova precisa entrar em `historias.py` e em `ABRE` no `limpo.py`. Conferir com `python prova.py` e `TESTE=1 python limpo.py`.
- A Pina do TikTok tem prioridade nos creditos do ElevenLabs.
