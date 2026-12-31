"""Historias inteiras da Pina. Cada uma tem UMA ideia do comeco ao fim, no molde dos videos que bombaram:
gancho do Luca > dor concreta > Jeff com uma metafora > virada > foda-se da mesma historia > a Pina muda e o mundo muda > o Luca volta > fecho.
mae = id do sucesso que serviu de molde. O robo usa primeiro os moldes que mais rendem."""
from cenas import V, conv, aviso, LU, QN, Q, R, T, P, F, N
GANCHO = 'Taca o foda-se pro Luca, caralho!'
# variacoes do bordao: sempre "Taca o foda-se" + Luca + "caralho". Saem em 1 a cada 3 videos.
VARIA = {'pedestal2': 'pro pedestal do Luca', 'querer2': 'pro sumiço do Luca', 'detetive': 'pro "tá" do Luca', 'sol2': 'pro humor do Luca', 'corda': 'e solta o Luca', 'oculos': 'e esquece o Luca',
         'mesa': 'pras migalhas do Luca', 'textao': 'e não explica nada pro Luca', 'jardim': 'pra demora do Luca', 'mochila': 'pro Luca e pro resto', 'jurado': 'pra opinião do Luca', 'podio2': 'pras curtidas do Luca',
         'gaveta': 'pro online do Luca', 'etiqueta': 'pras dúvidas do Luca', 'montanha': 'pro drama do Luca', 'espelho2': 'e para de esperar o Luca', 'casa': 'pro "oi, sumida" do Luca', 'radio': 'e tira o Luca da cabeça', 'coroa': 'e não corre atrás do Luca', 'filme': 'e tira o Luca do seu filme'}
PONTE = 'Até que ela foi falar com o Jeff, o cara mais inteligente do mundo.'
CARTAS = 'Quer saber o que as cartas dizem sobre a sua pessoa? Tira suas três de graça no link da bio.'
QUERER, PEDESTAL, SECAS, ENDEUSAR, SOL, OPCAO, OUTRA, CONTROLE, SENSACAO, SERIO, CABECA = ('7709332359698533652', '7708817892329999637', '7710436307608096021', '7711147170564443413', '7710096167429803284',
    '7710307497713650965', '7710407078510136628', '7709990367390616884', '7711775793508125973', '7710805577189854465', '7721952208450768129')
H = {}


def hist(id, nome, tema, mae, dor, jeff, virada, fodas, muda, volta, falei, fecho, cena):
    H[id] = dict(h=id, n=nome, tema=tema, mae=mae, p=[['Gancho', GANCHO], ['Dor', dor], ['Jeff entra', PONTE], ['Jeff explica', jeff], ['Virada', virada],
        ['Foda-se', 'Então taca o foda-se, caralho! ' + ' '.join(f + '? Foda-se!' for f in fodas)], ['Pina muda', 'E a Pina tacou. ' + muda], ['Luca volta', volta], ['Fecho', ['Eu falei. ' + falei, fecho + '. Taca o foda-se, porra!']]])
    d, j, p, l = cena; V[id] = dict(d=[d], j=[j], p=[p], l=[l])


def roteiro(id, cta=True, varia=False):
    z = dict(H[id]); g = f'Taca o foda-se {VARIA[id]}, caralho!' if varia else GANCHO; z['p'] = [[k, (' '.join([t[0]] + ([CARTAS] if cta else []) + [t[1]]) if k == 'Fecho' else g if k == 'Gancho' else t)] for k, t in z['p']]
    z['x'] = ' '.join(t for _, t in z['p']); z['idx'] = dict(g=1, d=0, j=0, l=0); return z


hist('pedestal2', 'Tira ele do pedestal', 'superior', PEDESTAL,
 'A Pina colocou o Luca num pedestal tão alto que já doía o pescoço. Ele mandava um oi, ela tremia. Ele sumia, ela achava que a culpa era dela. E quanto mais alto ele ficava, menor ela se sentia.',
 'Pina, sabe quem botou ele lá em cima? Você. Quem coloca alguém acima assume que tá embaixo. E de baixo, qualquer cara comum parece um deus.',
 'Desce ele de lá. O topo é seu, porra.', ['Demorou pra responder', 'Foi seco', 'Tá se achando'],
 'Subiu no lugar que sempre foi dela e olhou lá de cima. Sabe o que ela viu? Um cara normal, que esquece aniversário e queima miojo. O Luca não encolheu. Foi ela que cresceu.',
 'Uma semana depois ele mandou: você tá diferente, posso te ver? E ela: vou ver se encaixo.', 'De cima, a vista muda.', 'Sobe no seu lugar',
 (dict(b=N, o='pedestal', t=['TÃO ALTO', 'ELA TREMIA', 'A CULPA ERA DELA?', 'CADA VEZ MENOR']), dict(o='pedestal', t='QUEM BOTOU ELE LÁ?'), dict(b=R, e='confiante', a='cintura', x='coroa', t=['O TOPO É DELA', 'UM CARA NORMAL', 'QUEIMA MIOJO', 'ELA CRESCEU']), dict(tela=conv(('l', 'você tá diferente'), ('l', 'posso te ver?'), ('eu', 'vou ver se encaixo')), t='UMA SEMANA DEPOIS')))

hist('querer2', 'Para de querer ele', 'desapego', QUERER,
 'A Pina queria o Luca. Acordava querendo, almoçava querendo, dormia querendo. Olhava o celular cem vezes por dia. E quanto mais ela queria, mais longe ele ficava.',
 'Pina, você fica querendo o seu próprio celular? Não, né? Ele já tá na sua mão. Quem fica querendo assume que não tem. E a vida só concorda: beleza, então continua sem.',
 'Para de querer. Já é seu, porra.', ['Não mandou mensagem', 'Viu e não falou', 'Sumiu o fim de semana'],
 'Parou de pedir e foi viver como quem já tem. O café ficou mais gostoso, a rua ficou mais bonita, até a segunda-feira ficou leve. O mundo era o mesmo. Ela é que parou de olhar pra ele com fome.',
 'Três dias depois o celular tocou. Era o Luca: não paro de pensar em você. Ela leu, sorriu e terminou o café.', 'Não é querer, é assumir.', 'Toma o que já é seu',
 (dict(b=QN, tela=conv(('eu', 'oi'), ('eu', 'tá aí?'), ('eu', 'saudade'), status='visto por último hoje'), t=['QUERENDO', '100 VEZES POR DIA', 'MAIS LONGE', 'E MAIS LONGE']), dict(o='coracao', t='QUERER = NÃO TER'), dict(b=R, e='feliz', a='cima', t=['COMO QUEM JÁ TEM', 'A RUA MAIS BONITA', 'O MESMO MUNDO', 'OUTRO OLHAR']), dict(tela=conv(('l', 'não paro de pensar em você')), t='TRÊS DIAS DEPOIS')))

hist('detetive', 'Ele só respondeu "tá"', 'foda-se', SECAS,
 'O Luca mandou um tá. Só isso. Tá. E a Pina abriu uma investigação: ele tá bravo ou tá ocupado? Mandou print pras amigas e perdeu a noite inteira por causa de duas letras.',
 'Pina, você tá procurando amor dentro de duas letras. Quem investiga tudo assume que tem alguma coisa errada. E quem procura problema sempre acha um.',
 'Fecha esse caso. Você não é detetive, porra.', ['Respondeu seco', 'Mandou só figurinha', 'Demorou seis horas'],
 'Largou a lupa e levantou a cabeça. Aí ela viu: tinha sol, tinha amiga chamando, tinha um bolo inteiro na cozinha. Tava tudo ali o tempo todo. Ela só tava olhando perto demais daquela tela.',
 'No dia seguinte o Luca mandou um áudio de três minutos. E ela respondeu: tá.', 'Quem tá em paz não procura pista.', 'Arquiva esse caso',
 (dict(b=QN, tela=conv(('eu', 'oi, tudo bem? pensei em você hoje'), ('l', 'tá')), t=['"TÁ"', 'BRAVO OU OCUPADO?', 'PRINT PRAS AMIGAS', 'DUAS LETRAS']), dict(o='lupa', t='AMOR EM 2 LETRAS?'), dict(b=R, e='feliz', a='cintura', t=['LARGOU A LUPA', 'TINHA SOL', 'TINHA AMIGA', 'TAVA TUDO ALI']), dict(tela=conv(('l', 'áudio 3:07'), ('eu', 'tá')), t='DIA SEGUINTE')))

hist('sol2', 'Você é o sol', 'superior', SOL,
 'A vida da Pina girava em volta do Luca. Se ele acordava bem, o dia dela era bom. Se ele tava estranho, acabou o dia. Ela nem perguntava mais como ela tava. Só queria saber dele.',
 'Pina, você virou planeta de um cara que nem estrela é. Quem gira em volta do outro assume que é menor. Sai dessa órbita.',
 'O sol é você. Ele que gire, porra.', ['Acordou de mau humor', 'Ficou frio do nada', 'Não deu bom dia'],
 'No dia seguinte acordou e perguntou: e eu, como é que eu tô? Tava bem. Tava ótima. Botou a música dela, a roupa dela, o plano dela. E tudo que era bom começou a chegar mais perto.',
 'Na sexta o Luca apareceu: o que você vai fazer hoje? E ela: já tô fazendo. Se quiser, vem.', 'Sol não corre atrás de ninguém.', 'Volta pro seu centro',
 (dict(b=T, o='sol', t=['GIRANDO NELE', 'O HUMOR DELE', 'ACABOU O DIA', 'E ELA?']), dict(o='sol', t='SAI DESSA ÓRBITA'), dict(b=Q, e='feliz', a='cima', t=['E EU, COMO TÔ?', 'TAVA ÓTIMA', 'O PLANO DELA', 'TUDO CHEGOU PERTO']), dict(b=R, luca='nada', t='"SE QUISER, VEM"')))

hist('corda', 'Solta essa corda', 'desapego', CONTROLE,
 'A Pina segurava o Luca igual quem segura uma corda. Puxava de manhã, puxava de noite, puxava até dormindo. A mão já tava machucada. E do outro lado ele fazia força pra fugir.',
 'Pina, olha a sua mão. É você que tá se machucando. Quem segura com força assume que vai perder. O que é seu não precisa de nó.',
 'Solta essa corda. Agora, porra.', ['E se ele for embora', 'Saiu sem avisar', 'Não sabe no que vai dar'],
 'Abriu a mão. E não caiu nada, não acabou nada. Só ficou leve. Com a mão livre ela dançou, viajou, abraçou as amigas. O mundo ficou enorme de uma hora pra outra.',
 'E sem ninguém puxando, o Luca parou de correr. Voltou andando: senti sua falta. E ela: eu tava logo ali, vivendo.', 'O que é seu vem sem puxar.', 'Abre essa mão',
 (dict(b=T, o='corda', t=['PUXAVA', 'E PUXAVA', 'MÃO MACHUCADA', 'ELE SÓ FUGIA']), dict(o='corda', t='OLHA A SUA MÃO'), dict(b=P, e='feliz', a='cima', t=['ABRIU A MÃO', 'NÃO CAIU NADA', 'LEVE', 'MUNDO ENORME']), dict(b=R, luca='flor', t='"SENTI SUA FALTA"')))

hist('oculos', 'Limpa essa lente', 'mundo', SENSACAO,
 'A Pina acordava e via tudo cinza. A rua era triste, o trabalho era chato, casal feliz dava raiva. Tudo lembrava o Luca. E ela falava: esse mundo é uma merda sem ele.',
 'Pina, o mundo tá normal. Sujo tá o seu óculos. Quem olha tudo com falta assume que só existe falta. Você não vê o mundo como ele é. Você vê como você tá.',
 'Limpa essa lente, porra.', ['Ele tá feliz sem você', 'Postou foto rindo', 'Nem perguntou de você'],
 'Tirou o Luca da frente do olho e olhou de novo. A mesma rua tinha flor. O mesmo trabalho tinha gente rindo com ela. Não mudou nada lá fora. Mudou quem tava olhando.',
 'E o Luca, que passava por ela todo dia, parou: nossa, você sempre foi assim? E ela: sempre. Você que não viu.', 'Você muda, o mundo muda.', 'Troca essa lente',
 (dict(b=N, o='oculos', t=['TUDO CINZA', 'TUDO CHATO', 'TUDO ERA ELE', 'SEM ELE...']), dict(o='oculos', t='LENTE SUJA'), dict(b=R, e='feliz', a='cintura', x='oculos', t=['OLHOU DE NOVO', 'TINHA FLOR', 'TINHA RISADA', 'MUDOU QUEM OLHA']), dict(b=R, luca='nada', t='"VOCÊ QUE NÃO VIU"')))

hist('mesa', 'Para de aceitar migalha', 'superior', OPCAO,
 'A Pina se contentava com pouco. Meia mensagem, meio carinho, meia hora no domingo. O Luca dava migalha e ela agradecia como se fosse banquete. E ainda falava: pelo menos ele lembrou.',
 'Pina, você tá pedindo resto num restaurante que é seu. Quem aceita migalha assume que não merece o prato. E a vida te serve do jeito que você senta na mesa.',
 'Senta na cabeceira. A dona é você, porra.', ['Só chamou de madrugada', 'Só tem meia hora', 'Não promete nada'],
 'Levantou o queixo e parou de agradecer pelo mínimo. E olha que engraçado: quando ela mudou o jeito de sentar, todo mundo mudou o jeito de servir. No trabalho, na família, na rua.',
 'O Luca chegou com jantar, flor e o sábado inteiro livre. E ela olhou o cardápio com calma, sem pressa nenhuma.', 'Quem se serve bem não aceita resto.', 'Levanta essa régua',
 (dict(b=QN, o='migalha', t=['MEIA MENSAGEM', 'MEIA HORA', 'E ELA AGRADECIA', '"ELE LEMBROU"']), dict(o='migalha', t='O RESTAURANTE É SEU'), dict(b=F, e='confiante', a='cintura', x='coroa', t=['QUEIXO PRA CIMA', 'CHEGA DO MÍNIMO', 'SENTOU DIFERENTE', 'TODO MUNDO MUDOU']), dict(b=F, luca='flor', t='O SÁBADO INTEIRO')))

hist('textao', 'Apaga esse textão', 'superior', SERIO,
 'A Pina escreveu um textão pro Luca. Trinta e sete linhas explicando por que ela merecia ser amada. Leu, releu, botou coração, tirou coração. Três da manhã e ela ali, com o dedo no enviar.',
 'Pina, isso não é mensagem, é currículo. Quem precisa se explicar assume que ninguém vê o seu valor. E o seu valor tá na cara.',
 'Apaga essa porra. Você não tá em entrevista.', ['Ele não entendeu', 'Não deu valor', 'Vai achar que você desistiu'],
 'Apagou linha por linha. E a cada linha que sumia, ela respirava melhor. No fim sobrou a tela branca e uma paz estranha. Dormiu oito horas. Acordou e o problema de ontem não tinha nem nome.',
 'Meio-dia, quem mandou textão foi o Luca. Trinta e oito linhas. E ela leu só a primeira, porque tava na praia.', 'Quem sabe o que vale não explica.', 'Apaga esse textão',
 (dict(b=QN, tela=conv(('eu', 'Luca, eu preciso te falar uma coisa...'), ('eu', 'eu sou legal, eu cozinho, eu te escuto...'), ('eu', 'e tem mais...'), status='rascunho: 37 linhas'), t=['37 LINHAS', 'COM CORAÇÃO?', '3 DA MANHÃ', 'DEDO NO ENVIAR']), dict(o='curriculo', t='ISSO É CURRÍCULO'), dict(b=P, e='feliz', a='cima', t=['LINHA POR LINHA', 'RESPIROU', 'TELA BRANCA', 'QUE PROBLEMA?']), dict(tela=conv(('l', 'Pina, eu preciso te falar uma coisa...'), ('l', 'e tem mais...'), ('l', 'e outra coisa...'), status='38 linhas'), t='MEIO-DIA')))

hist('jardim', 'Para de desenterrar', 'desapego', QUERER,
 'A Pina plantou o amor do Luca e não deixava a terra em paz. De manhã cavava pra ver se nasceu. De tarde cavava de novo. De noite chorava em cima do buraco: por que não cresce?',
 'Pina, porque você não para de desenterrar. Quem confere toda hora assume que não vai nascer. Planta, rega e vai viver.',
 'Tira a mão dessa terra, porra.', ['Não nasceu hoje', 'Não deu sinal', 'Tá demorando'],
 'Lavou a mão e foi cuidar do resto do jardim. Tinha amizade precisando de água. Tinha sonho morrendo de sede. Ela regou tudo, menos a ansiedade. E um dia acordou no meio de um monte de flor.',
 'No meio das flores tava o Luca, todo sem jeito: posso ficar? E ela: pode, mas não pisa na grama.', 'O que você solta, cresce.', 'Para de desenterrar',
 (dict(b=T, o='broto', t=['PLANTOU', 'CAVOU', 'CAVOU DE NOVO', 'POR QUE NÃO CRESCE?']), dict(o='broto', t='DEIXA EM PAZ'), dict(b=R, e='feliz', a='cintura', o='flores', t=['LAVOU A MÃO', 'REGOU A AMIZADE', 'REGOU O SONHO', 'CHEIO DE FLOR']), dict(b=R, luca='flor', t='NÃO PISA NA GRAMA')))

hist('mochila', 'Larga essa mochila', 'foda-se', PEDESTAL,
 'A Pina carregava tudo. O silêncio do Luca, o boleto, a cara feia da chefe, a opinião da tia. Cada coisa era uma pedra na mochila. Ela andava curvada e perguntava por que a vida era tão pesada.',
 'Pina, abre essa mochila. Metade dessas pedras nem é sua. Quem carrega tudo assume que não pode soltar. A vida não tá pesada. Você é que não larga.',
 'Joga essa porra no chão.', ['O Luca não respondeu', 'A tia falou', 'A chefe fechou a cara'],
 'Tirou uma pedra, tirou outra, tirou todas. Endireitou as costas e, pela primeira vez em meses, olhou pra frente em vez de olhar pro chão. Tinha um céu ali. Sempre teve.',
 'Na mesma semana a chefe elogiou, a tia cansou e o Luca ligou: tô com saudade. E ela, levinha: oi, quem é mesmo?', 'Leve, a vida anda.', 'Larga essas pedras',
 (dict(b=T, o='mochila', t=['O LUCA', 'O BOLETO', 'A CHEFE, A TIA', 'TUDO NAS COSTAS']), dict(o='mochila', t='NEM É SUA'), dict(b=P, e='feliz', a='cima', t=['UMA PEDRA', 'TODAS', 'OLHOU PRA FRENTE', 'TINHA UM CÉU']), dict(tela=aviso(('Chefe', 'ficou ótimo, parabéns!'), LU('tô com saudade'), hora='18:40'), t='NA MESMA SEMANA')))

hist('jurado', 'Demite esse jurado', 'superior', ENDEUSAR,
 'A Pina vivia num show de calouros e o Luca era o jurado. Postava foto, esperava a nota. Contava piada, esperava a nota. Respirava e olhava pra ele: e aí, passei?',
 'Pina, quem deu essa cadeira pra ele? Foi você. Quem espera nota assume que pode ser reprovada. Ele não é jurado. É só um cara com opinião.',
 'Demite esse jurado, porra.', ['Não curtiu', 'Não elogiou', 'Achou exagero'],
 'Desligou a luz da bancada e cantou do jeito dela, toda desafinada e feliz. E sabe quando o povo levantou pra aplaudir? Quando ela parou de cantar pra eles. O palco era o mesmo. A dona é que mudou.',
 'E o Luca, lá do fundo: canta mais uma? E ela: o show acabou, mas pode continuar aplaudindo.', 'Quem se aprova não precisa de nota.', 'Demite esse jurado',
 (dict(b=F, o='cadeira', t=['O JURADO', 'ESPERANDO A NOTA', 'E DE NOVO', '"PASSEI?"']), dict(o='cadeira', t='QUEM DEU A CADEIRA?'), dict(b=F, e='feliz', a='cima', t=['DO JEITO DELA', 'DESAFINADA E FELIZ', 'APLAUSOS', 'A DONA DO PALCO']), dict(b=F, luca='nada', t='"CANTA MAIS UMA?"')))

hist('podio2', 'Prêmio não corre', 'superior', OUTRA,
 'O Luca curtiu a foto de outra. E a Pina entrou numa corrida que só existia na cabeça dela. Comparou cabelo, corpo, risada, até o cachorro da menina. Correu a noite inteira e terminou em último.',
 'Pina, para e olha pro lado. Não tem ninguém nessa pista. Quem se compara assume que pode perder. Só que você não tá na corrida. Você é o prêmio.',
 'Sai dessa pista e sobe no pódio, porra.', ['Curtiu a foto dela', 'Comentou foguinho', 'Ela é bonita'],
 'Fechou o perfil da menina e abriu a janela. Se olhou no espelho sem procurar defeito. E aí ficou até engraçado: a outra era só uma moça vivendo a vida dela. Não era ameaça. Nunca foi.',
 'Naquela noite o Luca mandou: vi sua foto e travei. E ela nem lembrava qual foto era.', 'Prêmio não corre.', 'Sobe nesse pódio',
 (dict(b=QN, tela=dict(tipo='perfil', nome='a_outra', status='842 fotos'), t=['ELE CURTIU', 'COMPAROU TUDO', 'ATÉ O CACHORRO', 'EM ÚLTIMO']), dict(o='podio', t='CADÊ A OUTRA?'), dict(b=Q, e='confiante', a='cintura', o='espelho', t=['FECHOU O PERFIL', 'SEM DEFEITO', 'NÃO ERA AMEAÇA', 'NUNCA FOI']), dict(tela=conv(('l', 'vi sua foto e travei')), t='NAQUELA NOITE')))

hist('gaveta', 'Para de vigiar o online', 'desapego', CABECA,
 'Visto por último às onze e quarenta. A Pina sabia a hora que o Luca dormia, acordava e respirava. Ele ficava online e o coração dela disparava. Ele saía e ela continuava ali, olhando a tela apagada.',
 'Pina, você sabe tudo do dia dele e nada do seu. Quem vigia assume que vai ser enganada. E não existe vigia em paz.',
 'Apaga essa tela. Acende você, porra.', ['Tá online e não falou', 'Ficou acordado até tarde', 'Tá falando com alguém'],
 'Deixou o celular na gaveta e saiu. No começo a mão coçou. Depois ela esqueceu. Viu o pôr do sol inteiro, sem tirar uma foto. Fazia meses que o céu ficava laranja e ela não sabia.',
 'Quando abriu a gaveta, tinha onze mensagens do Luca. A última dizia: cadê você? E ela riu: aqui, ué. Vivendo.', 'Quem vive não vigia.', 'Guarda esse celular',
 (dict(b=QN, tela=conv(status='visto por último às 23:40'), t=['23:40', 'ONLINE', 'OFFLINE', 'TELA APAGADA']), dict(o='agenda', t='E O SEU DIA?'), dict(b=P, e='feliz', a='cima', t=['CELULAR NA GAVETA', 'ESQUECEU', 'O PÔR DO SOL', 'CÉU LARANJA']), dict(tela=aviso(LU('oi'), LU('tá aí?'), LU('Pina?'), LU('cadê você?'), hora='20:15'), t='11 MENSAGENS')))

hist('etiqueta', 'Sai da promoção', 'superior', SERIO,
 'A Pina vivia em liquidação. Baixava o preço pra caber no Luca. Topava qualquer horário, ria de piada sem graça, falava que tava tudo bem quando não tava. E mesmo de graça, ele ficava em dúvida.',
 'Pina, ninguém valoriza o que vive em promoção. Quem se dá desconto assume que vale pouco. O problema nunca foi o cliente. Foi a etiqueta.',
 'Arranca essa etiqueta, porra.', ['Achou você difícil', 'Disse que você mudou', 'Ficou em dúvida'],
 'Falou o primeiro não da vida dela. Depois falou outro. Achou que o mundo ia acabar, e foi o contrário: todo mundo começou a tratar ela melhor. Porque ela se tratou melhor primeiro.',
 'O Luca mandou: sábado, onde você quiser, na hora que você quiser. E ela escolheu domingo.', 'O mundo lê a sua etiqueta.', 'Sai dessa promoção',
 (dict(b=T, o='etiqueta', t=['LIQUIDAÇÃO', 'QUALQUER HORÁRIO', '"TÁ TUDO BEM"', 'E ELE EM DÚVIDA']), dict(o='etiqueta', t='OLHA A ETIQUETA'), dict(b=R, e='confiante', a='cintura', t=['O PRIMEIRO NÃO', 'E MAIS UM', 'NÃO ACABOU O MUNDO', 'SE TRATOU MELHOR']), dict(tela=conv(('l', 'sábado, onde você quiser'), ('l', 'na hora que você quiser'), ('eu', 'domingo')), t='ELA ESCOLHE')))

hist('montanha', 'Olha o tamanho desse problema', 'mundo', SENSACAO,
 'Pra Pina, tudo era o fim do mundo. O Luca demorou, fim do mundo. O Luca foi seco, fim do mundo. Ela tava tão dentro do problema que o problema virou o planeta inteiro.',
 'Pina, sobe essa montanha comigo. Agora olha lá embaixo. Tá vendo aquele pontinho? É o seu problema. Quem fica dentro do problema assume que ele é gigante. Daqui de cima, ele cabe na unha.',
 'Ele nunca foi grande. Você que tava embaixo, porra.', ['Demorou', 'Foi seco', 'Nem ligou'],
 'Ficou lá em cima, com o vento na cara, e viu tudo que cabia na vida dela: praia, amiga, trabalho, um sonho velho esquecido no canto. O Luca era uma parte. Uma partezinha. E tava tudo bem.',
 'Quando ela desceu, ele tava lá embaixo esperando: posso subir com você na próxima? E ela: se aguentar o ritmo.', 'De cima, tudo fica pequeno.', 'Sobe mais um pouco',
 (dict(b=N, o='montanha', t=['FIM DO MUNDO', 'FIM DO MUNDO', 'DE NOVO', 'O PLANETA INTEIRO']), dict(o='montanha', t='SOBE COMIGO'), dict(b=P, e='feliz', a='cima', t=['VENTO NA CARA', 'QUANTA COISA CABE', 'UM SONHO VELHO', 'UMA PARTEZINHA']), dict(b=R, luca='nada', t='SE AGUENTAR O RITMO')))

hist('espelho2', 'O mundo é espelho', 'mundo', ENDEUSAR,
 'A Pina fazia de tudo pro Luca notar ela. Cortou o cabelo, trocou a roupa, postou no horário dele. E nada. Ela gritava com o espelho: muda! E o reflexo gritava de volta: muda você!',
 'Pina, o mundo é espelho. Ele nunca sorri primeiro. Quem espera o reflexo mudar assume que não manda na imagem. Sorri você, que ele obedece.',
 'Para de esperar. Começa você, porra.', ['Ele não reparou', 'Não elogiou', 'Fingiu que não viu'],
 'Se olhou e falou: caramba, eu me namorava. E saiu rindo. O porteiro sorriu. A moça do café sorriu. Até o cachorro da vizinha, que odiava todo mundo, abanou o rabo. Ela não pediu nada. Ela só começou.',
 'E o Luca veio falar: não sei o que é, mas não consigo parar de te olhar. E ela: eu sei o que é.', 'O reflexo só obedece.', 'Sorri primeiro',
 (dict(b=Q, o='espelho', t=['CORTOU O CABELO', 'TROCOU A ROUPA', 'E NADA', '"MUDA VOCÊ!"']), dict(o='espelho', t='ELE NÃO SORRI 1º'), dict(b=R, e='feliz', a='cintura', t=['EU ME NAMORAVA', 'O PORTEIRO SORRIU', 'ATÉ O CACHORRO', 'ELA COMEÇOU']), dict(b=R, luca='flor', t='"EU SEI O QUE É"')))

hist('casa', 'Tranca essa porta', 'superior', OPCAO,
 'O Luca entrava e saía da vida da Pina como quem entra em shopping. Sem bater, sem avisar, sem fechar a porta. Sumia um mês, voltava com um oi. E ela deixava a luz acesa toda noite, vai que ele vem.',
 'Pina, isso não é amor, é porta sem tranca. Quem deixa tudo aberto assume que qualquer visita serve. A casa é sua. Quem decide quem entra é você.',
 'Fecha essa porta, porra.', ['Sumiu de novo', 'Voltou com um oi', 'Achou ruim'],
 'Trancou a porta e foi arrumar a casa pra ela. Pintou a parede, botou música, chamou quem faz bem. E descobriu uma coisa: a casa nunca foi vazia. Ela é que só olhava pra porta.',
 'Um dia bateram. Era o Luca, de flor na mão, pedindo licença. E ela: entra, mas limpa o pé.', 'Respeito começa na porta.', 'Vira dona da casa',
 (dict(b=QN, o='porta', t=['ENTRA E SAI', 'SEM AVISAR', '"OI, SUMIDA"', 'A LUZ ACESA']), dict(o='porta', t='CADÊ A TRANCA?'), dict(b=Q, e='feliz', a='cima', t=['TRANCOU', 'BOTOU MÚSICA', 'QUEM FAZ BEM', 'NUNCA FOI VAZIA']), dict(b=R, luca='flor', t='PEDINDO LICENÇA')))

hist('radio', 'Desliga essa rádio', 'foda-se', CABECA,
 'A cabeça da Pina era um rádio ligado numa estação só: Luca FM. De manhã: será que ele me ama? De tarde: será que tem outra? De madrugada, reprise. Ela não dormia mais. Só ouvia.',
 'Pina, você sabe que dá pra trocar de estação, né? Quem escuta o medo o dia inteiro assume que ele é notícia. Não é. É só barulho. E a mão no botão é a sua.',
 'Desliga essa rádio, porra.', ['Será que ele volta', 'Será que tem outra', 'E se der errado'],
 'Girou o botão e veio um silêncio bom. Dentro do silêncio ela ouviu passarinho, ouviu a risada da mãe, ouviu a própria vontade. O mundo tava falando com ela fazia tempo. Só não dava pra escutar.',
 'Na quinta o celular vibrou. Luca: sonhei com você. E ela respondeu na sexta, porque tinha dormido cedo.', 'Cabeça quieta, vida anda.', 'Troca essa estação',
 (dict(b=QN, o='radio', t=['LUCA FM', 'SERÁ? SERÁ?', 'REPRISE', 'SEM DORMIR']), dict(o='radio', t='É SÓ BARULHO'), dict(b=Q, e='feliz', a='cintura', t=['SILÊNCIO BOM', 'PASSARINHO', 'A RISADA DA MÃE', 'O MUNDO FALANDO']), dict(tela=conv(('l', 'sonhei com você'), ('eu', 'bom dia! dormi cedo')), t='QUINTA-FEIRA')))

hist('coroa', 'Pega essa coroa', 'superior', PEDESTAL,
 'A Pina tinha uma coroa e vivia tirando ela pra correr atrás do Luca. Corria pro ônibus, corria na chuva, corria de salto. A coroa caía no chão e ela falava: depois eu pego.',
 'Pina, rainha nenhuma corre atrás de plebeu. Quem corre atrás assume que ficou pra trás. Para, respira e pega essa coroa do chão.',
 'Cabeça erguida, senão ela cai, porra.', ['Foi sem olhar pra trás', 'Não te esperou', 'Achou que você ia atrás'],
 'Botou a coroa e andou devagar. Só isso: devagar. E reparou que o mundo abria caminho. A fila andava, a porta abria, todo mundo escutava quando ela falava. Era o mesmo mundo. Outra postura.',
 'E quem vinha correndo agora era o Luca, sem fôlego: espera, Pina! E ela: eu não tô fugindo. Só parei de correr.', 'Rainha não corre.', 'Pega essa coroa',
 (dict(b=T, o='coroa', t=['CORRENDO', 'NA CHUVA', 'DE SALTO', '"DEPOIS EU PEGO"']), dict(o='coroa', t='PLEBEU, PINA?'), dict(b=R, e='confiante', a='cintura', x='coroa', t=['DEVAGAR', 'ABRINDO CAMINHO', 'TODO MUNDO ESCUTA', 'OUTRA POSTURA']), dict(b=R, luca='nada', t='"ESPERA, PINA!"')))

hist('filme', 'Você não é figurante', 'superior', SOL,
 'No filme da Pina, o ator principal era o Luca. Ela ia contar o dia dela e só falava dele. O que ele fez, o que ele disse, com quem ele tava. Ela era figurante na própria vida.',
 'Pina, corta! Cadê você nesse filme? Quem só fala do outro assume o papel de figurante. E figurante ninguém procura no fim da história.',
 'Troca o elenco. A principal é você, porra.', ['Ele faltou na cena', 'Tá em outro filme', 'Saiu sem dar tchau'],
 'Reescreveu o roteiro: ela na praia, ela rindo, ela ganhando. O Luca virou participação especial. E o mais louco: o cenário era o mesmo de antes. Só que agora a câmera tava nela.',
 'Duas semanas depois o Luca pediu: ainda tem vaga nesse filme? E ela: manda o teste.', 'Quem é principal não disputa cena.', 'Volta pro seu filme',
 (dict(b=T, o='claquete', t=['O PRINCIPAL: LUCA', 'SÓ FALAVA DELE', 'E ELA?', 'FIGURANTE']), dict(o='claquete', t='CORTA!'), dict(b=P, e='feliz', a='cima', x='oculos', t=['NOVO ROTEIRO', 'ELE: PARTICIPAÇÃO', 'MESMO CENÁRIO', 'A CÂMERA NELA']), dict(tela=conv(('l', 'ainda tem vaga nesse filme?'), ('eu', 'manda o teste')), t='DUAS SEMANAS DEPOIS')))
