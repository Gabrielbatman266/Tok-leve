/* Gerador de roteiros da Pina. Cada historia tem partes que combinam entre si; o motor escolhe pelo que rendeu no perfil. */
(function(G){
const H=[
{id:'digitando',n:'Digitando… e parou',t:'pessoa',g:['Para de olhar o "digitando", porra!','Taca o foda-se pro "digitando" do Luca, caralho!','Sabe por que ele digita, digita e não manda nada?'],
d:['A Pina abriu a conversa e lá estava: Luca digitando. Ela sentou, prendeu a respiração e esperou. Parou. Voltou. Parou de novo. Quarenta minutos olhando três pontinhos.','O Luca começou a digitar e a Pina largou a panela no fogo. Três pontinhos. Sumiu. Três pontinhos. Sumiu. Queimou o arroz e a mensagem não veio.'],
j:['Pina, você tá assistindo três pontinhos como se fosse final de novela. Quem fica esperando a resposta assume que a vida só começa quando ela chega.','Pina, você parou a sua vida inteira por três bolinhas. Quem vive em pausa assume que é o outro que segura o controle.'],
v:['Você não é plateia. Você é a história.','O controle é seu. Aperta o play nessa porra.'],
f:['Digitou e apagou','Ficou online e não falou','Mandou só um oi','Demorou dois dias','Pensou demais'],
p:['Virou o celular pra baixo, colocou música alta e refez o arroz. Dançando.','Saiu da conversa, tomou um banho demorado e dormiu cedo pela primeira vez em semanas.'],
l:['No dia seguinte tinha um áudio do Luca. Quatro minutos. Ela ouviu no ônibus, na velocidade dois.','De manhã tinha sete mensagens dele. A última dizia: você tá brava comigo? Ela nem tinha visto.'],
z:['Para de esperar os três pontinhos','Aperta o play na sua vida'],c:['Pina no escuro, rosto iluminado pelos três pontinhos','Jeff segura um controle remoto gigante','Celular vibrando sozinho enquanto a Pina dança']},
{id:'exvoltou',n:'O ex dele voltou a aparecer',t:'ego',g:['Para de se comparar com a ex dele, porra!','Taca o foda-se pra ex do Luca, caralho!','Sabe por que a ex dele não sai da sua cabeça?'],
d:['A ex do Luca curtiu uma foto dele. Uma. A Pina foi no perfil dela, desceu até dois mil e dezoito, sabia o nome do cachorro, da prima e da dentista.','A Pina descobriu que o Luca ainda seguia a ex. Pronto. Mudou o cabelo, mudou a roupa, mudou até o jeito de rir pra ficar parecida com ela.'],
j:['Pina, você tá concorrendo a uma vaga que a outra já perdeu. Quem se compara assume que é a segunda opção.','Pina, você tá virando cópia de um filme que ele já parou de assistir. Quem imita assume que a original é a outra.'],
v:['Você não é a próxima. Você é a única.','Não existe versão dois de você. Existe você, caralho.'],
f:['Ele ainda segue a ex','Ela curtiu a foto','A ex é bonita','A família gosta dela','Eles ficaram cinco anos'],
p:['Fechou o perfil da menina, colocou a roupa que ela gostava antes de conhecer o Luca e saiu rindo do próprio cabelo.','Parou de investigar, voltou a ouvir as músicas dela e postou uma foto sem pensar em quem ia ver.'],
l:['O Luca respondeu em um minuto: você tá diferente. E ela: não, eu voltei.','Na mesma noite o Luca perguntou se podia passar lá. Ela tava ocupada sendo ela.'],
z:['Fecha esse perfil','Para de ser cópia'],c:['Pina de detetive com mural de fotos e linha vermelha','Jeff apaga um cartaz de filme antigo','Pina no espelho com a própria roupa, brilhando']},
{id:'aniversario',n:'Ele esqueceu o aniversário',t:'desapego',g:['Para de esperar ele lembrar, porra!','Taca o foda-se pro esquecimento do Luca, caralho!','Sabe por que dói tanto quando ele esquece?'],
d:['Era aniversário da Pina. Bolo, amigas, balão. E ela na cozinha atualizando a conversa do Luca. Onze e cinquenta e nove da noite. Nada.','No aniversário da Pina ligou a avó, a vizinha e até o banco. Só faltou o Luca. E de cento e doze parabéns ela só enxergou o que não veio.'],
j:['Pina, tinha uma festa inteira pra você e você ficou olhando a cadeira vazia. O que você olha cresce.','Pina, você entregou a sua festa pra quem nem apareceu. Quem dá esse poder assume que vale o que o outro lembra.'],
v:['Vira essa cadeira de costas. O presente é você, porra.','A festa é sua. Você decide quem é importante.'],
f:['Ele esqueceu','Lembrou no dia seguinte','Mandou só um emoji','Disse que tava corrido','Nem perguntou da festa'],
p:['Voltou pra sala, cortou o primeiro pedaço do bolo e deu pra ela mesma.','Desligou o celular, subiu na cadeira e cantou parabéns de novo, dessa vez olhando pra quem tava lá.'],
l:['Meia-noite e vinte a campainha tocou. Luca, com um bolo torto na mão. Ela disse: já comi. Mas entra, tem café.','Dois dias depois o Luca apareceu pedindo desculpa. Ela riu: relaxa, foi a melhor festa da minha vida.'],
z:['Para de olhar a cadeira vazia','Corta o seu bolo primeiro'],c:['Festa colorida ao fundo, Pina sozinha na luz do celular','Jeff gira uma cadeira vazia','Pina com o primeiro pedaço de bolo e a campainha tocando']},
{id:'ocupado',n:'Tô corrido essa semana',t:'pessoa',g:['Para de aceitar migalha, porra!','Taca o foda-se pro "tô corrido" do Luca, caralho!','Sabe por que ele nunca tem tempo pra você?'],
d:['"Tô corrido essa semana." O Luca mandou isso na segunda. E na outra segunda. E na outra. A Pina já deixava a agenda vazia só pro caso de ele aparecer.','A Pina desmarcou o cinema, a manicure e a própria mãe porque o Luca disse talvez. Sexta, nove da noite, ela pronta no sofá. Ele: hoje não vai dar.'],
j:['Pina, você deixou a sua agenda em branco esperando um rabisco dele. Quem fica disponível o tempo todo assume que o tempo dele vale mais.','Pina, talvez não é convite. Talvez é migalha com cobertura. E quem vive de migalha esquece que é dona da padaria.'],
v:['Enche essa agenda de você.','Você não espera vaga. Você é a vaga mais disputada, caralho.'],
f:['Tá corrido','Desmarcou de novo','Falou talvez','Sumiu na sexta','Disse que te avisa'],
p:['Remarcou o cinema, abraçou a mãe e deixou o talvez sem resposta.','Encheu a semana: segunda dança, terça amiga, quarta ela, quinta ela de novo.'],
l:['Na sexta o Luca disse: consegui um tempo. E a Pina: que bom. Eu tô corrida essa semana.','De repente a agenda dele abriu. Quinta, sexta, sábado. E ela escolhendo se cabia.'],
z:['Enche a sua agenda','Para de viver de talvez'],c:['Calendário vazio com teias de aranha','Jeff atrás do balcão de uma padaria dourada','Agenda da Pina cheia e o Luca numa fila']},
{id:'conselho',n:'Pediu conselho pra todo mundo',t:'ansiedade',g:['Para de pedir opinião pra todo mundo, porra!','Taca o foda-se pra opinião dos outros, caralho!','Sabe por que você pergunta pra dez pessoas a mesma coisa?'],
d:['O Luca mandou "blz". A Pina mandou print pra seis amigas, pra prima e pra moça do salão. Oito opiniões diferentes. E ela mais perdida ainda.','A Pina montou um grupo só pra analisar o Luca. Uma disse corre. Outra disse some. A tia disse reza. Três da manhã e ela sem dormir.'],
j:['Pina, você entregou o volante pra oito pessoas e tá reclamando que o carro bate. Quem pergunta pra todo mundo assume que não sabe.','Pina, você fez uma assembleia pra decidir a sua vida. Quem vive de votação esquece quem é que manda.'],
v:['Pega esse volante de volta.','Assembleia encerrada. Quem decide é você, porra.'],
f:['A amiga falou que não vai dar certo','A tia deu palpite','A prima achou estranho','O grupo inteiro discorda','Ninguém acredita'],
p:['Saiu do grupo, respirou e, pela primeira vez, escutou ela mesma.','Apagou os prints, colocou o celular no silencioso e decidiu: é meu e pronto.'],
l:['Uma semana depois o Luca apareceu na porta. O grupo inteiro digitando. E ela nem contou pra ninguém.','O Luca chamou ela pra viajar. As amigas perguntaram o que ela fez. Ela: parei de perguntar.'],
z:['Pega o seu volante','Encerra essa assembleia'],c:['Oito balões de fala espremendo a Pina','Jeff no banco do passageiro entregando o volante','Grupo explodindo de notificação e a Pina em silêncio']},
{id:'sinal',n:'Procurando sinal em tudo',t:'ansiedade',g:['Para de procurar sinal, porra!','Taca o foda-se pros sinais, caralho!','Sabe por que nenhum sinal te acalma?'],
d:['Onze e onze no relógio: é o Luca. Borboleta na janela: é o Luca. O ônibus atrasou: é o Luca. A Pina via sinal em tudo, menos nela.','A Pina pediu um sinal pro universo. Veio. Ela pediu outro pra confirmar. Veio. Pediu mais um, só pra garantir. Já tava no décimo quarto.'],
j:['Pina, você pediu a pizza e fica ligando pra saber se eles anotaram. Quem confere toda hora assume que não vai chegar.','Pina, você já tem a passagem na mão e continua perguntando se o avião existe. Quem procura prova assume a dúvida.'],
v:['O pedido já foi feito. Vai pôr a mesa, caralho.','Você não precisa de sinal. Você é o sinal.'],
f:['Não apareceu sinal','Deu onze e doze','A carta veio virada','Sonhou coisa estranha','A dúvida voltou'],
p:['Tapou o relógio e foi viver a tarde dela.','Parou de conferir. Arrumou a casa, a cama e o sorriso, como quem já sabe o final.'],
l:['A campainha tocou. Era o Luca. Que horas eram? Ela nem olhou.','O celular acendeu: Luca. E o sinal? Ela nem precisou.'],
z:['Para de ligar pra pizzaria','Você já sabe o final'],c:['Relógios marcando 11:11 flutuando em volta da Pina','Jeff com caixa de pizza e nota fiscal','Mesa posta, campainha tocando, relógio coberto']},
{id:'segredo',n:'Ele não assume a Pina',t:'ego',g:['Para de ser segredo, porra!','Taca o foda-se pra quem te esconde, caralho!','Sabe por que ele não te assume?'],
d:['Seis meses com o Luca e ninguém sabia que a Pina existia. Na rua ele andava três passos na frente. No story, só a mão dela. Cortada.','O Luca apresentou a Pina pros amigos: essa aqui é uma amiga. Ela sorriu. E passou a noite inteira cabendo naquela palavra.'],
j:['Pina, você tá pedindo pra ele te assumir e nem você se assumiu ainda. O mundo repete o que você acredita de si.','Pina, você aceitou morar no rodapé da página dele. Quem aceita o rodapé assume que não merece o título.'],
v:['Se assume primeiro. O resto copia.','Sai do rodapé. Você é a capa dessa porra.'],
f:['Ele não postou','Chamou de amiga','Não contou pra mãe','Pediu discrição','Cortou você da foto'],
p:['Parou de andar atrás, postou o próprio rosto inteiro e saiu com quem falava o nome dela em voz alta.','Olhou no espelho e disse: eu me assumo. Naquele dia ela andou no meio da calçada.'],
l:['Na festa seguinte o Luca pegou na mão dela na frente de todo mundo: essa é a Pina. E ela: eu sei quem eu sou.','Um mês depois ele postou a foto dos dois. Rosto inteiro. Ela curtiu e foi dormir.'],
z:['Se assume primeiro','Sai do rodapé'],c:['Foto cortada em que só aparece a mão da Pina','Jeff arranca o rodapé de uma revista','Capa de revista com a Pina gigante']},
{id:'mudou',n:'Mudou tudo por ele',t:'ego',g:['Para de se diminuir por homem, porra!','Taca o foda-se pro gosto do Luca, caralho!','Sabe por que quanto mais você muda, menos ele te vê?'],
d:['O Luca disse que não gostava de risada alta. A Pina parou de rir. Não gostava de vermelho. Ela jogou o batom fora. Um dia ela se olhou no espelho e não tinha ninguém.','A Pina odiava futebol, trilha e comida japonesa. Pelo Luca virou torcedora, atleta e viciada em sushi. E ele: você tá meio sem graça.'],
j:['Pina, você foi se apagando pra ele te enxergar. Ninguém se apaixona por espaço em branco.','Pina, você reformou a casa inteira pro visitante e ficou sem quarto. Quem se molda assume que o original não presta.'],
v:['Pega a caneta de volta e se desenha inteira, caralho.','Desfaz essa reforma. O original vale mais.'],
f:['Ele acha exagerado','Não gosta do batom','Reclamou da risada','Queria você mais quieta','Preferia outra cor'],
p:['Passou o batom vermelho, riu alto no elevador e não pediu desculpa por nada.','Largou a trilha no meio, comeu o que gostava e voltou a ser engraçada. Inclusive sem querer.'],
l:['O Luca parou no meio da rua: nossa, o que mudou? E ela, rindo alto: nada. Voltou.','Ele apareceu com um batom vermelho de presente. Ela já tinha três.'],
z:['Para de se apagar','Pega o seu batom de volta'],c:['Pina ficando transparente, só o contorno','Jeff entrega uma caneta vermelha','Pina colorida rindo alto e a rua inteira olhando']},
{id:'saudade',n:'Oi, sumida',t:'desapego',g:['Para de responder "oi sumida", porra!','Taca o foda-se pro "oi sumida" do Luca, caralho!','Sabe por que ele só volta quando você tá quase esquecendo?'],
d:['Toda vez que a Pina começava a ficar bem, o celular acendia: oi, sumida. E ela largava a paz no chão e corria. Um dia de atenção. Três semanas de silêncio.','O Luca voltava de vinte em vinte dias, igual conta de luz. Oi, sumida. E a Pina pagava. Com o sono, com o domingo, com a cabeça.'],
j:['Pina, você deixou a porta aberta e chama de amor cada vez que ele vem buscar um copo d\'água. Quem abre pra qualquer um assume que ninguém fica.','Pina, você paga essa conta todo mês e a luz nem é sua. Quem aceita visita rápida assume que não merece morada.'],
v:['Troca essa fechadura. Entra quem fica.','Corta essa luz e acende a sua, porra.'],
f:['Mandou oi sumida','Disse que sonhou com você','Sentiu saudade só de madrugada','Sumiu outra vez','Perguntou se você esqueceu dele'],
p:['Leu, sorriu e voltou pro filme. No domingo ela dormiu até tarde, com a paz do lado.','Deixou a mensagem lá, fechada, e foi terminar a pintura que tava parada desde março.'],
l:['Dessa vez o Luca não mandou oi, sumida. Mandou: posso te ver no sábado, às oito? Com dia, hora e nome.','Na semana seguinte ele voltou. Sem oi, sumida. Com um convite de verdade. E ela foi ver se queria.'],
z:['Troca essa fechadura','Entra quem fica'],c:['Conta de luz com a cara do Luca','Jeff trocando a fechadura','Porta nova, Luca do lado de fora com flores']},
{id:'virada',n:'Virada do ano',t:'desapego',temp:[12,20,1,8],g:['Para de levar esse homem pro ano novo, porra!','Taca o foda-se e vira esse ano, caralho!','Sabe qual pedido estraga a sua virada?'],
d:['Dez, nove, oito. Todo mundo gritando e a Pina com sete uvas na boca pedindo a mesma coisa do ano passado: que o Luca volte.','A Pina fez a lista do ano novo. Um: Luca. Dois: Luca. Três: beber mais água. Era a mesma lista do ano anterior, só que mais amassada.'],
j:['Pina, você tá entrando no ano novo com a mala do ano velho. Quem pede de novo assume que ainda não tem.','Pina, isso não é pedido, é cobrança atrasada. Quem repete a lista assume a mesma história.'],
v:['Larga essa mala na praia. Você já chegou, caralho.','Rasga a lista. Escreve: já é meu.'],
f:['Ele não mandou feliz ano novo','Passou com outra','A lista antiga falhou','Não pulou sete ondas','Todo mundo beijou menos você'],
p:['Cuspiu as uvas, abraçou as amigas e gritou zero mais alto que todo mundo.','Rasgou a lista, entrou no mar de roupa e saiu de lá outra mulher.'],
l:['Meia-noite e quatro: Luca. Queria estar aí. Ela viu no dia dois.','Dia três de janeiro o Luca bateu na porta: pensei em você a virada inteira. E ela: que virada boa, né?'],
z:['Larga essa mala no ano velho','Entra no ano já tendo'],c:['Fogos no céu e a Pina com uma mala enorme','Jeff de branco rasgando uma lista','Pina no mar, celular aceso esquecido na areia']},
{id:'terapia',n:'Já ensaiou a conversa mil vezes',t:'ansiedade',g:['Para de ensaiar conversa no banho, porra!','Taca o foda-se pro roteiro na sua cabeça, caralho!','Sabe por que você já brigou com ele mil vezes e ele nem sabe?'],
d:['No banho, a Pina discutiu com o Luca, ganhou, perdoou e casou. Ele nem tava lá. Saiu do chuveiro cansada de uma briga que nunca aconteceu.','A Pina ensaiou a conversa no espelho, no ônibus e na fila do pão. Tinha resposta pra tudo. O Luca só tinha perguntado se ela tava bem.'],
j:['Pina, você tá gravando um filme de terror e reclamando do medo. O que você ensaia, você vive.','Pina, você decorou todas as falas da derrota. Quem ensaia perder assume que já perdeu.'],
v:['Troca o roteiro. Ensaia o final feliz.','Corta! Quem dirige essa porra é você.'],
f:['A cabeça criou outra briga','Veio pensamento ruim','Imaginou ele com outra','Acordou ansiosa','O medo voltou'],
p:['No banho seguinte ela cantou. Desafinada, alto, sem ninguém pra convencer.','Quando a cena ruim voltou, ela riu e disse: essa eu já cortei.'],
l:['Naquela noite o Luca ligou e a conversa foi leve. Nenhuma fala do ensaio serviu.','O Luca disse: com você é fácil. E ela pensou no trabalho que dava antes.'],
z:['Troca esse filme','Ensaia o final feliz'],c:['Pina no chuveiro discutindo com o xampu','Jeff com claquete de cinema','Pina na cadeira de diretora']},
{id:'bateria',n:'Ela com 1% de bateria',t:'ego',g:['Para de gastar a sua bateria com esse homem, porra!','Taca o foda-se antes de descarregar, caralho!','Sabe por que você vive cansada?'],
d:['A Pina acordava com cem por cento. Lia a última mensagem do Luca: setenta. Pensava no que responder: quarenta. Relia de noite: um por cento.','O celular da Pina tava sempre carregado, porque o Luca podia ligar. Ela, não. Ela tava no vermelho desde terça.'],
j:['Pina, você é o carregador e tá tentando sugar energia de uma tomada desligada. Quem vive buscando força no outro assume que não tem a própria.','Pina, tem um aplicativo aberto aí dentro chamado Luca, rodando o dia inteiro. Quem deixa ele aberto assume que precisa dele pra funcionar.'],
v:['Se liga em você. A tomada é aí dentro.','Fecha esse aplicativo, porra.'],
f:['Ele não respondeu','Visualizou de madrugada','Respondeu com um ok','Tá sem tempo','Mudou o jeito de falar'],
p:['Fechou a conversa, tomou sol na varanda e cochilou no meio da tarde sem culpa.','Desligou o celular às oito e jantou olhando pra própria comida.'],
l:['Quando ligou, tinha cinco chamadas do Luca. Ela tava com cem por cento.','O Luca apareceu: você tá com uma energia diferente. E ela: é minha.'],
z:['Se carrega primeiro','Fecha esse aplicativo'],c:['Bateria caindo a cada mensagem','Jeff com uma tomada na mão','Pina brilhando com 100%']},
{id:'guardachuva',n:'Sofrendo por antecipação',t:'ansiedade',g:['Para de sofrer pelo que nem aconteceu, porra!','Taca o foda-se pro "e se", caralho!','Sabe quanto do seu medo aconteceu de verdade?'],
d:['Fazia sol. E a Pina andando de guarda-chuva aberto, porque vai que o Luca muda de ideia. Vai que ele conhece alguém. Vai que.','O Luca marcou um encontro pra sábado. Na quarta a Pina já tinha sofrido o término, a saudade e a próxima dele.'],
j:['Pina, você tá se molhando com uma chuva que só cai na sua cabeça. Quem espera a tempestade assume que não merece o sol.','Pina, você paga todo dia o seguro de uma tragédia que não veio. Quem vive no "e se" assume o pior final.'],
v:['Fecha esse guarda-chuva. Tá sol.','Troca o e se. E se der certo, caralho?'],
f:['E se ele sumir','E se ele mudar','E se der errado','E se for mentira','E se ele conhecer outra'],
p:['Fechou o guarda-chuva no meio da rua e tomou um sorvete de duas bolas.','No sábado ela foi. Sem ensaio, sem plano B, com o vestido que mais gostava.'],
l:['O Luca chegou com flor e com sol. Ela quase não reparou no céu.','O Luca segurou a mão dela e disse: fica. E o "e se" não apareceu.'],
z:['Fecha o guarda-chuva','E se der certo'],c:['Pina de guarda-chuva num dia de sol','Jeff apontando pro céu azul','Sorvete e sol']},
{id:'fila',n:'Esperando a vez na fila dele',t:'ego',g:['Sai da fila desse homem, porra!','Taca o foda-se pra essa fila, caralho!','Sabe por que nunca chega a sua vez?'],
d:['Primeiro o Luca tinha o trabalho. Depois os amigos. Depois o futebol. Depois a mãe. E a Pina lá no fim, com a senha noventa e oito na mão.','O Luca dizia: calma, sua hora vai chegar. A Pina esperou três meses em pé, sorrindo, pra não perder o lugar.'],
j:['Pina, essa fila só anda se você ficar nela. Quem espera a vez assume que tem alguém na frente.','Pina, você pegou senha pra entrar na sua própria casa. Quem pede lugar assume que não é dona.'],
v:['Não tem fila. Tem você e o resto.','Rasga essa senha, porra.'],
f:['Ele tem outras prioridades','Pediu mais um tempo','Falou calma','Você ficou por último','Ele esqueceu de chamar'],
p:['Rasgou a senha, virou as costas e foi sentar na janela de um café. Mesa pra uma.','Marcou o que ela queria, no horário dela, e não avisou ninguém.'],
l:['Meia hora depois tinha uma fila na porta do café. O Luca era o primeiro.','O Luca ligou: consigo te ver hoje? E ela: deixa eu olhar a minha agenda.'],
z:['Sai dessa fila','Você não pega senha'],c:['Fila enorme com a Pina no fim','Jeff rasgando a senha','Luca na fila da Pina']},
{id:'rota',n:'Passando na rua dele por acaso',t:'pessoa',g:['Para de passar na rua dele, porra!','Taca o foda-se pro endereço do Luca, caralho!','Sabe por que você sempre dá a volta pelo bairro dele?'],
d:['A padaria da Pina ficava a duas quadras. Mas ela ia na do bairro do Luca. Quarenta minutos de ônibus por um pão francês e uma chance de esbarrar nele.','A Pina sabia o horário do Luca na academia, no mercado e no cachorro. Era tudo coincidência. Todo dia.'],
j:['Pina, o seu mapa só tem um endereço, e nem é o seu. Quem corre atrás assume que o destino tá longe.','Pina, você fica recalculando a rota da vida dele. Quem persegue assume que o outro tá fugindo.'],
v:['Coloca o seu endereço nessa porra.','Para o carro. O destino é você.'],
f:['Ele não tava lá','Mudou de academia','Passou e não viu','Tava com os amigos','Nem olhou pro lado'],
p:['Desceu no próprio ponto, comprou o pão da esquina e descobriu que era melhor.','Mudou o caminho e achou uma livraria, um cachorro e uma vontade nova de viver.'],
l:['Na quinta, quem tava na padaria dela? O Luca. Quarenta minutos de ônibus. Por acaso.','O Luca parou ela na rua: que coincidência! E ela: pra você, né?'],
z:['Muda o endereço','O destino é você'],c:['Mapa com um alfinete só','Jeff trocando o endereço do GPS','Luca na padaria da Pina']},
{id:'verde',n:'Parada no sinal verde',t:'desapego',g:['Para de pedir permissão pra viver, porra!','Taca o foda-se e atravessa, caralho!','Sabe o que você tá esperando pra ser feliz?'],
d:['A Pina só ia viajar quando o Luca voltasse. Só ia cortar o cabelo quando ele voltasse. Só ia rir quando ele voltasse. O sinal abriu faz seis meses.','Convite pra festa: depois. Aula de dança: depois. A vida buzinando atrás e a Pina parada, esperando o Luca decidir.'],
j:['Pina, o sinal tá verde e você tá esperando alguém descer do carro pra te avisar. Quem espera ele chegar assume que a vida ainda não começou.','Pina, você colocou a sua felicidade no nome dele e agora pede autorização. Quem pede licença assume que não é dela.'],
v:['Tá verde. Vai, porra.','A felicidade é sua. Assina você.'],
f:['Ele não voltou','Ainda não decidiu','Falou que vai pensar','Ninguém te convidou','Não era o plano'],
p:['Cortou o cabelo na segunda, dançou na terça e na sexta tava na praia.','Entrou na aula de dança pisando no pé de todo mundo. E gargalhando.'],
l:['O Luca viu a foto da praia: posso ir da próxima? E ela, com o pé na areia: vou pensar.','No sábado o Luca apareceu na aula de dança. Pisou no pé dela. Os dois riram.'],
z:['Atravessa que tá verde','Assina a sua felicidade'],c:['Semáforo verde e a Pina parada','Jeff buzinando','Pina na praia']},
{id:'porta',n:'Batendo na porta aberta',t:'desapego',g:['Para de implorar pelo que já é seu, porra!','Taca o foda-se e entra, caralho!','Sabe por que você não recebe o que pede?'],
d:['A Pina pedia o Luca de manhã, no almoço e antes de dormir. Vela, carta, caderno, áudio de meia hora pro universo. E cada pedido saía mais desesperado.','Trinta e três vezes no caderno. A Pina escrevia: o Luca me ama. E na linha de baixo: será?'],
j:['Pina, você tá esmurrando uma porta que já tá aberta. Quem continua batendo assume que tá do lado de fora.','Pina, você entrega o pedido e puxa de volta pra conferir. Quem pergunta será responde não.'],
v:['Gira a maçaneta. Entra.','Apaga o será. Deixa só o é, caralho.'],
f:['Não veio hoje','A vela apagou','Esqueceu de afirmar','Sentiu medo','Bateu dúvida'],
p:['Fechou o caderno, abriu a janela e foi arrumar a casa ouvindo música.','Dormiu sem pedir nada. Pela primeira vez, só agradeceu.'],
l:['Tocou a campainha. O Luca: a porta tava aberta. E ela: sempre teve.','O Luca mandou: acordei com vontade de te ver. Ela nem lembrava do caderno.'],
z:['Entra que tá aberta','Apaga o será'],c:['Pina esmurrando uma porta entreaberta','Jeff empurra a porta com um dedo','Pina entrando em casa']},
{id:'story',n:'Postou story só pra ele ver',t:'pessoa',g:['Para de postar story pra um homem só, porra!','Taca o foda-se pra quem viu, caralho!','Sabe por que você conta quem viu o seu story?'],
d:['Quarenta e duas fotos pra postar uma. A Pina escolheu a música, a legenda e o horário do Luca. Postou. Cento e oitenta pessoas viram. Ela só procurou uma.','A Pina postou um story misterioso, com uma taça e uma mão que era a dela mesma. O Luca viu em quatro segundos. E não falou nada.'],
j:['Pina, você montou um show pra uma cadeira só, e a plateia inteira aplaudindo. Quem vive pra ser vista assume que não se vê.','Pina, você virou propaganda de uma vida que você não tá vivendo. Quem precisa provar assume que é mentira.'],
v:['Olha pra plateia. Olha pra você.','Vive primeiro. Posta se sobrar tempo, porra.'],
f:['Ele não viu','Viu e não reagiu','Curtiu o de outra','Parou de seguir','Silenciou você'],
p:['Apagou o story, foi pra rua e esqueceu o celular em casa. Foi a melhor noite do ano. Sem uma foto.','Postou o próprio pé sujo de areia, sem música e sem legenda. E foi nadar.'],
l:['O Luca respondeu o pé sujo: onde você tá? Quero ir. Ela viu três horas depois.','No dia seguinte o Luca mandou: sumiu dos stories. E ela: tava vivendo.'],
z:['Para de atuar pra uma cadeira só','Vive primeiro'],c:['Lista de quem viu o story','Jeff num teatro vazio','Pina na praia sem celular']},
{id:'cartas',n:'Tirou carta até sair a que queria',t:'tarot',g:['Para de perguntar a mesma coisa pro tarot, porra!','Taca o foda-se pra pergunta e escuta a carta, caralho!','Sabe por que a carta nunca fala o que você quer?'],
d:['A Pina perguntou pras cartas se o Luca voltava. Não gostou. Embaralhou. Perguntou de novo. Na décima vez o baralho já tava pedindo socorro.','Três cartas na mesa. A Pina queria ouvir Luca. Saiu ela, ela e ela. Aí ela disse que o baralho tava com defeito.'],
j:['Pina, você tá brigando com o espelho porque ele mostrou você. A carta não falou dele porque a resposta não tá nele.','Pina, você quer que a carta decida o que é seu. Quem pergunta dez vezes assume que a resposta é não.'],
v:['A carta é você. Vira essa porra e se olha.','Para de perguntar se ele vem. Pergunta quem você é.'],
f:['Saiu a carta errada','Não falou do Luca','A resposta demorou','Você não entendeu','Deu medo de olhar'],
p:['Guardou o baralho, foi no espelho e, pela primeira vez, gostou da resposta.','Deixou uma carta só na mesa: a rainha. E saiu de casa como ela.'],
l:['Na mesma semana o Luca chamou. E a Pina nem lembrava mais qual era a pergunta.','O Luca voltou perguntando o que tinha mudado. Ela mostrou a carta. Era ela.'],
z:['Você é a carta','Para de embaralhar'],c:['Pilha enorme de cartas e um baralho suando','Jeff vira um espelho no formato de carta','Pina coroada como a rainha da carta']}
];
const LEI=['E o universo só confirma.','E aí o universo fala: beleza, então é assim.','O que você assume, a vida repete.','E a realidade só obedece.'];
const PONTE=['Até que ela foi falar com o Jeff, o cara mais inteligente do mundo.'];
const VOLTA=['Eu falei. Já deu certo.','Eu falei. Não é querer, é assumir.','Eu falei. O de fora corre atrás do de dentro.'];
const CTA={nao:'',cartas:'Quer saber o que as cartas dizem sobre a sua pessoa? Tira suas três de graça no link da bio.',consultoria:'Quer ir mais fundo? Faz uma consultoria comigo, tá no link da bio.'};
const ABRE=[['Ordem "Para de…"',/^(para|pare) de\b/],['"Taca o foda-se…"',/^tac[ao]\b/],['"Sabe por quê…"',/^sabe\b/]];
const esc=(a,r)=>a[Math.floor(r()*a.length)];
function sorte(s){return ()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const limpo=s=>s.replace(/ ([dn]?)essa porra/g,(m,x)=>({d:' disso',n:' nisso'})[x]||' isso').replace(/aca o foda-se/g,'iga o dane-se').replace(/Tiga/g,'Liga').replace(/\btiga/g,'liga').replace(/Então taca!?,? ?caralho/g,'Então liga o dane-se').replace(/E a Pina tacou\./g,'E a Pina fez isso.').replace(/Foda-se/g,'Dane-se').replace(/foda-se/g,'dane-se').replace(/,? (caralho|porra)(?=[!.?,])/gi,'').replace(/ (dessa|nessa|essa) porra/g,m=>({' dessa porra':' disso',' nessa porra':' nisso',' essa porra':' isso'})[m]).replace(/\s+([.!?,])/g,'$1');

/* o que deu certo: compara as partes dos videos da Pina, sem contar repostagens */
function aprender(M,L){
  const P=L.filter(v=>v.base!=null&&/\b(pina|luca)\b/.test(v.n)),u=P.filter(v=>!v.repN),f=a=>a.length?Math.pow(10,M.med(a.map(v=>v.y-v.base))):0;
  const par=(k,t)=>{const s=u.filter(t),n=u.filter(v=>!t(v));return {k,n:s.length,forca:f(s),sem:f(n),ns:n.length}};
  const ab=ABRE.map(a=>({k:a[0],n:u.filter(v=>a[1].test(v.n)).length,forca:f(u.filter(v=>a[1].test(v.n)))}));
  const g=f(u)||1,peso=ab.map(a=>(a.n*Math.min(4*g,a.forca||g)+4*g)/(a.n+4));
  return {total:P.length,unicos:u.length,ab,peso,partes:[par('Passa de 1:15',v=>v.d>75),par('Convite para o link da bio no fim',v=>/link da bio/.test(M.norm(v.fim||v.x))),par('Sequência "X? Foda-se!"',v=>(M.norm(v.x+' '+(v.fim||'')).match(/foda se/g)||[]).length>=4)],...falando(M,L,f),
    top:[...u].sort((a,b)=>b.v-a.v).slice(0,5),wpm:148}}
function falando(M,L,f){
  const J=L.filter(v=>v.base!=null&&v.n&&!v.repN&&!/\b(pina|luca)\b/.test(v.n)),jeff={};
  const fj=(G.JEFFS||[]).map(h=>{const s=J.filter(v=>h.r.test(v.n.slice(0,130))),g=f(s)||1;jeff[h.id]=(s.length*Math.min(4,g)+8)/(s.length+8);return {k:h.n,n:s.length,forca:g,melhor:Math.max(0,...s.map(v=>v.v))}}).filter(z=>z.n>5).sort((a,b)=>b.forca-a.forca);
  return {jeff,fj,topJ:[...J].sort((a,b)=>b.v-a.v).slice(0,6)}}

/* nivel cresce ate passar de 1:05: abaixo de 1 minuto o perfil rende menos */
function um(h,a,o,r){
  const s=a.peso.reduce((x,y)=>x+y,0);let q=r()*s,i=0;while(i<2&&(q-=a.peso[i])>0)i++;
  const F=[...h.f].sort(()=>r()-.5),A=r()<.5?0:1,B=r()<.5?0:1,g=h.g[i],li=r()<.5?0:1,l=h.l[li],lei=esc(LEI,r),vo=esc(VOLTA,r),ex1=esc(['Presta atenção: você não corre atrás do que já é seu.','Escuta: quem sabe que é seu não fica conferindo.','Olha pra mim: ninguém implora pelo que já tem.','E para de pedir licença pra ser feliz.','Você só esqueceu disso por causa de um homem que nem arruma a cama.'],r),ex2=esc(['Leve. Inteira. Sem pressa nenhuma.','Sem plano, sem teste, sem olhar pra trás.','E pela primeira vez a cabeça dela ficou quieta.','Não era fingimento. Ela tinha esquecido mesmo.','Ocupada demais sendo ela.'],r);let z;
  for(let n=o.longo?3:0;n<4;n++){
   const f=F.slice(0,n?4:3).map(x=>x+'? Foda-se!').join(' ');
   z=fim(h,[['Gancho',g],['Dor',h.d[A]+(n>2?' E quanto mais ela esperava, menor ela ficava.':'')],['Jeff entra',PONTE[0]],['Jeff explica',h.j[B]+' '+lei],['Virada',h.v[B]+(n>1?' '+ex1:'')],
    ['Foda-se',(i==1?'Então taca, caralho! ':'Então taca o foda-se, caralho! ')+f],['Pina muda','E a Pina tacou. '+h.p[A]+(n>1?' '+ex2:'')],['Luca volta',l],['Fecho',vo+(CTA[o.cta]?' '+CTA[o.cta]:'')+' '+h.z[B]+'. Taca o foda-se, porra!']],a,o,'Pina');
   if(z.d>=65)break}
  z.idx={g:i,d:A,j:B,l:li,f:F.slice(0,4)};return z}
function jeff(h,a,o,r){
  const m=x=>[...x].sort(()=>r()-.5),E=m(h.e),X=m(h.x),Q=m(h.p),g=esc(h.g,r),z=esc(h.z,r);let R;
  for(let n=o.longo?2:0;n<3;n++){
   const b=[['Gancho',g],['Explica',E[0]],['Exemplo',X[0]],['Aprofunda',E[1]]];if(n)b.push(['Outro exemplo',X[1]]);b.push(['O que fazer',Q[0]]);
   if(n>1)b.push(['Reforça','E se amanhã a dúvida voltar, normal. '+Q[1]]);b.push(['Fecho',z+(CTA[o.cta]?' '+CTA[o.cta]:'')]);
   R=fim(h,b,a,o,'Você falando');if(R.d>=65)break}
  return R}
function fim(h,b,a,o,fmt){
  const p=b.map(([k,t])=>[k,o.limpo?limpo(t):t]),x=p.map(z=>z[1]).join(' ');
  return {h:h.id,n:h.n,p,x,fmt,c:h.c||['Você olhando pra câmera, bem de perto, no gancho','Palavra-chave grande na tela no exemplo','Corte seco antes de "o que fazer"'],d:Math.round(x.split(/\s+/).length/a.wpm*60)}}

/* monta varios, joga fora os parecidos com o que ja foi postado ou usado, e fica com o melhor de cada historia */
function gerar(M,MD,o){
  const r=sorte(o.semente),a=aprender(M,MD.L),d=new Date(o.t*1000),m=d.getMonth()+1,dia=d.getDate(),us=(o.usados||[]).map(x=>M.toks(M.norm(x)));
  const val=h=>!h.temp||(m==h.temp[0]&&dia>=h.temp[1])||(m==h.temp[2]&&dia<=h.temp[3]);
  const JF=G.JEFFS||[],fm=o.fmt||'',rec=o.recentes||[];let hs=[...(fm=='jeff'?[]:H),...(fm=='pina'?[]:JF)].filter(h=>val(h)&&(!o.tema||h.t==o.tema));const ineditas=hs.filter(h=>!rec.includes(h.id));if(ineditas.length)hs=ineditas;const R=[];
  for(const h of hs){let best=null;for(let k=0;k<8;k++){const z=(h.e?jeff:um)(h,a,o,r),t=M.toks(M.norm(z.x));if(us.some(q=>M.parecido(q,t)>.72))continue;
     const p=M.prever(MD,{t:o.t,d:z.d,x:z.x});if(!best||p.c>best.pt)best={...z,pt:p.c,baixo:p.baixo,alto:p.alto,ch:p.chance(5000)}}
   if(best){best.nota=best.pt+(h.temp?.1:0)+((o.aprendido||{})[h.id]||0)+(h.e?.35*Math.log10(a.jeff[h.id]||1):0)-(o.recentes||[]).filter(i=>i==h.id).length*.12+r()*.04;R.push(best)}}
  R.sort((x,y)=>y.nota-x.nota);const n=o.n||5;if(fm)return R.slice(0,n);
  const P=R.filter(z=>z.fmt=='Pina'),J=R.filter(z=>z.fmt!='Pina'),j=Math.min(J.length,Math.max(2,n-P.length));return [...P.slice(0,n-j),...J.slice(0,j)].sort((x,y)=>y.nota-x.nota)}
function pedido(M,MD,fm){const a=aprender(M,MD.L),li=L=>L.map(v=>`- ${v.v} views, ${v.d} s: ${v.x}${v.fim?' […] '+v.fim:''}`).join('\n');
 const pina=`FORMATO PINA (animação, 150 a 220 palavras)
Personagens: Pina (protagonista), Luca (o cara que ela idolatra), Jeff (mentor, "o cara mais inteligente do mundo").
Estrutura que deu certo: ordem curta com palavrão; dor concreta com o Luca e um detalhe específico; "até que ela foi falar com o Jeff, o cara mais inteligente do mundo"; UMA metáfora ligada à lei da suposição ("quem X assume que Y"); virada; sequência "X? Foda-se!"; "e a Pina tacou" com ações pequenas e visuais; o Luca volta e a Pina está tranquila; "eu falei, já deu certo"; fecho com a metáfora do começo.
Os que mais renderam:
${li(a.top)}`,jf=`FORMATO JEFF FALANDO (primeira pessoa, 200 a 450 palavras)
Aberturas que renderam no perfil: ${a.fj.map(z=>`${z.k} (${z.forca.toFixed(1)}x o normal)`).join('; ')}.
Estrutura: gancho; explicação simples; um exemplo do dia a dia; o que fazer hoje; "já deu certo". Sem prometer cura nem dinheiro garantido.
Os que mais renderam (começo e fim):
${li(a.topJ)}`;
 return `Escreva 5 roteiros novos para o meu TikTok sobre lei da suposição, em português do Brasil. Histórias e exemplos inéditos, sem repetir as falas abaixo. As 2 primeiras frases precisam prender até o segundo 5.\n\n${fm=='jeff'?jf:fm=='pina'?pina:pina+'\n\n'+jf}`}
G.Roteiros={H,aprender,gerar,pedido,limpo};
})(typeof window!=='undefined'?window:globalThis);
