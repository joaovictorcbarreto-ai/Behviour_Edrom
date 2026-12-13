[README (1).md](https://github.com/user-attachments/files/36294389/README.1.md)
# Desafio individual EDROM - Behaviour

Candidato: João Victor de Carvalho Barreto

Soluções em Python, sem ROS. Cada desafio tem: o que foi feito, como medi, onde falha, até que nível cheguei e como usei IA.

| Desafio | Arquivo | Situação |
|---|---|---|
| 1 - Interpretador da bola | `modelos/desafio1_bola.py` | Feito |
| 2 - Interpretador de queda | `modelos/desafio2_queda.py` | Feito |
| 3 - Máquina de estados | `modelos/desafio3_maquina.py` | Feito |
| 4 - Dois robôs | `modelos/desafio4_papeis.py` | Feito |
| 5 - Quatro robôs | `modelos/desafio5_quatro.py` | Feito |

Como rodar: `pip install -r requirements.txt` e depois `python conferir.py N` (N = 1 a 5).
Gráfico do desafio 1: `python graficos/grafico_erro_distancia.py`.
Gráficos do desafio 2: `python graficos/grafico_queda_tempo_alarmes.py` e `python graficos/grafico_queda_confiabilidade.py`.
Gráficos dos desafios 4 e 5: `python graficos/grafico_bola_posicao.py` e `python graficos/grafico_papeis_histerese.py`.

---

## Exatidão alcançada nos dados do kit da equipe

Resultados do `conferir.py` com os dados fornecidos no kit, comparando o ponto de partida (código inicial da equipe) com a solução final. São números **nos dados do kit**: o enunciado avisa que o código também será executado em dados que não vi, então eles são o mínimo esperado e não uma garantia de generalização.

| Desafio | Medida | Ponto de partida | Final |
|---|---|---|---|
| 1 - Bola | `bola_vista` correto | 96,0% | **99,4%** |
| 1 - Bola | `lado` correto | 97,3% | **98,8%** |
| 1 - Bola | `perto` correto | 58,1% | **99,5%** |
| 1 - Bola | erro médio da distância | não implementada | **0,14 m** (mediano: 0,05 m) |
| 2 - Queda | acerto por leitura | 93,6% | **95,7%** |
| 2 - Queda | quedas detectadas | 6 de 6 | 6 de 6 |
| 2 - Queda | tempo para detectar (médio) | +0,26 s | **−0,14 s** (antes do rótulo) |
| 2 - Queda | alarmes falsos | 0 | 0 |
| 2 - Queda | lado errado | 1 | 1 (queda do episódio 3: o gabarito contradiz o sensor) |
| 3 - Máquina de estados | passos corretos | 17,0% | **100%** (460 de 460) |
| 4 - Dois robôs | atacante = robô mais perto da bola | 89,5% | **97,1%** |
| 4 - Dois robôs | exatamente um atacante | 100% | 100% |
| 4 - Dois robôs | trocas de papel por minuto | 6,7 | **5,3** (o gabarito troca 5,3) |
| 4 - Dois robôs | erro da posição da bola | não estimada | **0,15 m** (0,13 m quando alguém vê; estimativa em 99% do tempo) |
| 5 - Quatro robôs | atacante = robô mais perto da bola | 78,0% | **94,3%** |
| 5 - Quatro robôs | exatamente um atacante | 100% | 100% |
| 5 - Quatro robôs | trocas de papel por minuto | 34,5 | **6,5** (o gabarito troca 7,5) |
| 5 - Quatro robôs | erro da posição da bola | não estimada | **0,11 m** (estimativa em 100% do tempo) |

**Checagem extra no Desafio 3.** O `conferir.py` aceita um passo de atraso nas trocas de ação. Além do número dele, contei os passos que coincidem **exatamente** com o gabarito, sem usar essa tolerância:

| Cenário | Passos idênticos ao gabarito |
|---|---|
| 1 - bola longe, depois perto | 80 de 80 |
| 2 - bola some por 4 s e volta | 100 de 100 |
| 3 - queda de frente durante a caminhada | 100 de 100 |
| 4 - queda de costas durante a busca | 100 de 100 |
| 5 - depois de levantar, a bola já está visível | 80 de 80 |

Total: 460 de 460. Nos cenários 3, 4 e 5, a espera de 1,5 s depois de levantar durou 15 passos, igual ao gabarito. Também testei 11 situações que o kit não tem (queda durante a espera de 1,5 s; queda com a bola perto; bola que some com a bola perto; queda permanente; bola que some por 1 passo; começar já caído; bola que some durante a espera; tempo irregular; entradas contraditórias; valor inesperado em `queda`; queda e bola perto ao mesmo tempo); o comportamento delas está descrito na seção do Desafio 3.

---

## Desafio 1 - Interpretador da bola

**Nível alcançado:** O PDF não define os três níveis, então descrevo o que realizei. Usei o princípio de máquinas de estado nos Desafios 1, 2 e 3. No Desafio 1, usei o modelo de câmera pinhole, um modelo clássico de robótica e visão computacional, para calcular o lado e a distância da bola a partir do tamanho da caixa em pixels, e organizei a decisão de confiar ou não no detector em três estados (`VISTA`, `PERDIDA` e `AUSENTE`). Para descartar caixas com anomalia, calculei a razão entre a altura e a largura da caixa (uma bola é redonda, então a razão deve ficar perto de 1) e escolhi o limite a partir de testes com os dados do kit. A memória de 3 quadros foi a que deu o melhor custo-benefício entre acerto e taxa de erro: as falhas do detector duram no máximo 2 quadros, e valores maiores fazem o robô acreditar em informação antiga. Cheguei até a análise do erro em função da distância e à explicação de onde a solução falha.

**Falhas do Desafio 1, em resumo:**
1. **Longe, o erro é maior.** A bola ocupa poucos pixels, e um erro pequeno na caixa vira muitos centímetros (cerca de 2 cm perto de 1 m e 40 cm perto de 3,5 m).
2. **Caixas anômalas.** Em 47 quadros do episódio 5, a caixa vem maior que a bola e fora da imagem, e o robô estima a bola uns 57 cm mais perto do que ela está. O filtro da razão reduz o dano, mas não elimina. Não sei a causa.
3. **Viés.** O robô tende a estimar a bola mais perto do que ela está, e isso piora com a distância.
4. **Valores fixos.** A conta depende do tamanho da bola (0,14 m), da altura da câmera (0,45 m), da abertura (70°) e da imagem (640 px). Se algum deles mudar, a fórmula deixa de valer.

### O que a solução faz

A cada quadro, o programa faz duas coisas em sequência:

1. **Máquina de estados** (decide quanto confiar no detector): `VISTA` (o detector achou a bola), `PERDIDA` (o detector falhou há pouco, mantém a última resposta) e `AUSENTE` (falhou por mais de 3 quadros seguidos). O estado inicial é `AUSENTE`, pois o campo de visão começa sem nada detectado.
2. **Cálculo** (função `interpretar_caixa`, só roda em `VISTA`):
   - **Lado:** o centro da caixa vira ângulo (`atan`), e "centro" vale até 10° para cada lado.
   - **Distância:** modelo pinhole. `F = 320 / tan(35°) ≈ 457 px` e `Z = F × 0,14 / tamanho_em_pixels` (distância em linha reta). Depois, Pitágoras com a altura da câmera: `d = √(Z² − 0,45²)`.
   - **Tamanho em pixels:** média de largura e altura quando a razão altura/largura está em 1 ± 15% (a bola é redonda); só a altura quando a caixa foge disso.
   - **Perto:** distância no chão até 0,5 m.

### Decisões e por quê

| Decisão | Valor | Justificativa |
|---|---|---|
| Memória do detector | 3 quadros | Nos dados, as falhas do detector com a bola visível duram no máximo 2 quadros; 3 dá margem de 1. Memória maior faz o robô acreditar em informação velha (com 20 quadros o `bola_vista` correto cai para 96%, com 100 cai para 83%). O custo de processamento é o mesmo para qualquer valor. |
| Tolerância da razão | ±15% | Pega 46 das 47 caixas anômalas e rejeita 51 caixas boas. Limite apertado rejeita caixas boas demais; largo demais deixa passar as ruins. A faixa é simétrica porque a bola é redonda (não ajustei só ao lado em que o kit tem problema). |
| Altura da câmera na correção | 0,45 m | É o valor dado no enunciado e trata a bola como um ponto no chão. Testei também 0,38 m (câmera até o centro da bola, que é fisicamente mais correto, já que a bola tem 0,14 m de diâmetro): com o código final, 0,38 m reduz o viés (de −8,5 cm para −5,4 cm), mas piora o erro médio da distância (de 0,136 m para 0,145 m), o erro mediano (de 0,046 m para 0,075 m) e o acerto de `perto` (de 99,5% para 98,0%). Como o desafio avalia a distância no chão e o `perto`, fiquei com o valor que mede melhor nos dados do kit, e registro que a diferença de 7 cm é pequena perto do erro de cerca de 14 cm da própria medida. Com outros dados, 0,38 m pode ser a melhor escolha. |

### Resultados (`conferir.py 1`)

| | Ponto de partida | Final |
|---|---|---|
| `bola_vista` correto | 96,0% | 99,4% |
| `lado` correto | 97,3% | 98,8% |
| `perto` correto | 58,1% | 99,5% |
| Erro médio da distância | não implementada | 0,14 m (mediano: 0,05 m) |

Gráfico do erro em função da distância real: `graficos/erro_distancia.png`.

### Por que o erro cresce com a distância

O erro do detector é de cerca de 2 px na caixa, em qualquer distância. Mas, como `Z = F × 0,14 / tamanho`, um erro de 2 px vale `Z² × 2 / (F × 0,14)` metros, ou seja, cresce com o quadrado da distância. Medido: cerca de 2 cm perto de 1 m e cerca de 40 cm perto de 3,5 m.

### Onde a solução falha

1. **O erro cresce com a distância** (ver acima).
2. **Caixas anômalas:** em 47 quadros do episódio 5, todos do lado direito, a caixa vem inflada (largura ≈ 2,1× e altura ≈ 1,6× o esperado) e com coordenadas fora da imagem (até 1260 px numa câmera de 640 px). O robô estima a bola em média 57 cm mais perto. É erro sistemático: a média de vários quadros não corrige. O filtro da razão reduz o dano, mas não elimina, porque a altura também vem inflada. Não sei a causa.
3. **Viés:** mesmo sem as caixas anômalas, o robô tende a estimar a bola mais perto do que ela está, e isso piora com a distância (cerca de 0 cm até 1 m; cerca de 17 cm entre 3 e 4 m). Com as caixas anômalas, o viés médio geral é de 8,5 cm. Não investiguei a causa.
4. **Premissas da fórmula:** o cálculo depende de bola de 0,14 m, câmera a 0,45 m, abertura de 70° e imagem de 640 px. Se algum desses valores mudar no robô real, a fórmula deixa de valer.

### Uso de IA neste desafio

- **Pedi:** explicação do desafio, a fórmula da distância, uma primeira versão do código, testes de variações (largura, altura, média; valores de memória) e o gráfico.
- **Defini:** a estrutura em máquina de estados (FSM) do código, a razão entre altura e largura para descartar caixas anômalas e a memória de 3 quadros do detector. A altura da câmera de 0,45 m (testei também 0,38 m).
- **Aceitei:** o código gerado a partir da estrutura que defini e os resultados obtidos. Os valores foram bons, mas o banco de dados é pequeno, então com outros dados os resultados podem mudar (foi informado que o código será testado com outros valores).
- **Descartei ou refinei, com evidência:**
  - A hipótese de que, na borda, a largura ficava errada mas a altura continuava confiável. Os dados mostraram que a caixa inteira vem inflada, então usar só a altura reduz o erro (0,82 m para 0,57 m) mas não o resolve.
  - A hipótese de "caixa cortada pela borda": uma caixa cortada seria menor, mas nos dados ela vem maior e fora da imagem.
  - A primeira varredura de memória teve resultados inconsistentes por cache do Python; refeita limpando o cache.
- **Conferi por conta própria:** rodei o `conferir.py 1` no meu computador na versão inicial e os números bateram com os do Claude. Nas versões seguintes, analisei os resultados e os gráficos e pedi explicação do código e das decisões.

---

## Desafio 2 - Interpretador de queda

**Nível alcançado:** O PDF não define os três níveis, então descrevo o que realizei. Também usei uma máquina de estados finita (FSM) como base, porque deixa o código mais limpo e mais fácil de refatorar no futuro. Estimei o ângulo do tronco juntando acelerômetro e giroscópio e usei a velocidade de giro (`gy`) para antecipar a queda. Escolhi 35° como ângulo de antecipação porque combina antecipação com uma boa margem contra alarmes falsos: nos testes, de 20° a 50° não houve alarme falso, e 35° detecta a queda 0,14 s antes do início do rótulo. O lado da queda vem do **sinal** do ângulo do tronco (positivo é frente, negativo é costas), que coincide com o sinal de `ax` e o de `gy`; já o ângulo estar **aumentando ou diminuindo** diferencia **caindo** de **levantando**. A histerese funciona assim: o robô só passa a "caído" quando o ângulo ultrapassa 60° por 2 leituras seguidas (ou pela antecipação), e só volta para "em pé" quando o ângulo fica abaixo de 25° por 5 leituras seguidas. Usei limites diferentes para entrar e para sair para o estado não ficar oscilando perto de um único limite. Cheguei até o gráfico de tempo para detectar × alarmes falsos e à análise da confiabilidade da curva com apenas 6 quedas.

**Falhas do Desafio 2, em resumo:**
1. **Poucos dados.** São só 6 quedas em 3 episódios, e os parâmetros foram escolhidos olhando esses mesmos dados.
2. **Sem esbarrões nem tropeços no kit.** Os "0 alarmes falsos" dizem pouco sobre esses casos.
3. **Sensor alinhado ao tronco.** Se estiver desalinhado, o ângulo fica deslocado e os limites perdem o sentido.
4. **Queda do episódio 3.** O gabarito diz "costas", mas o sensor mostra "frente"; o código segue o sensor.
5. **Saída antecipada de "caído".** O limite de 25° faz o robô voltar a "em pé" cerca de 0,33 s antes do fim do rótulo.

### O que a solução faz

Estima o **ângulo do tronco** (positivo = para a frente) juntando acelerômetro e giroscópio (filtro complementar, peso 0,98 no giroscópio): `ângulo = atan2(−ax, az)` corrigido pela integral de `gy`. O gabarito (`rotulo_real`) não é usado como entrada.

**Saída** (3 rótulos, o que o `conferir.py` lê): `em_pe`, `caido_frente`, `caido_costas`.
- **Entrada em caído:** |ângulo| acima de 60° por 2 leituras seguidas, **ou** antecipação: |ângulo| acima de 35° e |`gy`| acima de 1,5 rad/s, girando para o mesmo lado, por 2 leituras.
- **Saída de caído (histerese):** |ângulo| abaixo de 25° por 5 leituras seguidas.
- **Lado:** sinal do ângulo no momento da queda (positivo = frente), fixo até o robô levantar.

**Situação** (atributo `situacao`, só informativo): `parado`, `andando` (desvio padrão de `gy` em 1 s acima de 0,2 rad/s), `caindo` (|ângulo| subindo mais de 10°/s), `caido` e `levantando`. Esta última é a regra em que **ângulo, `ax` e `gy` se opõem ao que eram na queda**, na janela de 0,5 s (ângulo diminuindo 10° ou mais, `ax` se afastando de ±10 em 1 m/s² ou mais, `gy` no sentido contrário). Depois que dispara, ela trava até o ângulo parar de diminuir, porque sem isso `ax` e `gy` (ruidosos) deixavam buracos na marcação nas 6 levantadas.

### Sentido dos sinais nos dados do kit

| Queda | `ax` | Ângulo | Pico de `gy` |
|---|---|---|---|
| de frente | negativo (≈ −10,7) | positivo (≈ +61°) | positivo (+3,6 a +4,0) |
| de costas | positivo (≈ +10,7) | negativo (≈ −61°) | negativo (−3,3 a −4,8) |

O ângulo calculado cruza 60° no mesmo instante em que o gabarito começa o rótulo de queda (diferença de 0,00 s nas 6 quedas). Por isso o ângulo sozinho nunca detecta antes de 0 s: para antecipar é preciso a velocidade (`gy`), que passa de 1,5 rad/s cerca de 0,3 s antes.

### Decisões e por quê

| Decisão | Valor | Justificativa |
|---|---|---|
| Ângulo de antecipação (parâmetro principal) | **35°** | Combina antecipação com margem de segurança. De 20° a 50° não há alarme falso no kit, então 35° fica no meio dessa faixa. Menos que isso detectaria mais cedo (−0,32 s a 0°), mas deixaria o detector dependente só do `gy`: com limite de `gy` baixo (0,5 rad/s), 0° gera 386 alarmes falsos. Mais que isso perde a antecipação (a 60° o atraso é +0,01 s). |
| Limite de `gy` na antecipação | 1,5 rad/s | Os passos chegam a ±0,7 rad/s. Valor redondo, sem ajuste fino. |
| Limite de entrada / saída | 60° / 25° | 60° é a definição do enunciado. A histerese evita oscilar perto de um único limite. |
| Leituras seguidas na entrada | 2 | No código inicial, sem espera (1 leitura) há 130 alarmes falsos; com 2 leituras seguidas, 0. As 130 excursões acima do limiar duram sempre 1 leitura. A espera original de 21 leituras custava 0,26 s de atraso sem ganho aparente nos dados. |

### Resultados (`conferir.py 2`)

| | Código inicial | Final |
|---|---|---|
| Acerto por leitura | 93,6% | 95,7% |
| Quedas detectadas | 6 de 6 | 6 de 6 |
| Tempo para detectar | +0,26 s | −0,14 s |
| Alarmes falsos | 0 | 0 |
| Lado errado | 1 | 1 (ver "O que mais você encontrou?") |

Gráficos: `graficos/queda_tempo_alarmes.png` (tempo para detectar × alarmes falsos, variando o ângulo de antecipação, com o limite de `gy` também variado para expor o risco) e `graficos/queda_confiabilidade.png` (atraso de cada queda e intervalo de 95% por bootstrap). Gráficos de apoio: `graficos/exploracao_queda_ep1.png` (sinais crus do IMU no episódio 1, com as faixas de queda do gabarito) e `graficos/situacao_queda_ep1.png` (ângulo estimado, `ax`, `gy` e a situação do robô).

Das 368 leituras erradas: 226 vêm da queda do episódio 3 (gabarito contradiz o sensor), 99 da saída antes do fim do rótulo (limite de saída de 25°, cerca de 0,33 s por queda) e 43 da antecipação, que o enunciado conta como detecção antecipada mas o acerto por leitura penaliza.

### Onde a solução falha

1. **Poucos dados:** são 6 quedas em 3 episódios, todas parecidas entre si. Os parâmetros foram escolhidos olhando estes mesmos dados, então há risco de ajuste ao kit.
2. **Sem esbarrões nem tropeços:** o kit só tem picos de passo (130, todos de 1 leitura). Os 0 alarmes falsos dizem pouco sobre esbarrões reais.
3. **Sensor alinhado ao tronco:** a conta supõe o sensor montado alinhado com o tronco; se estiver desalinhado, o ângulo fica deslocado e os limites perdem o sentido.
4. **Saída antecipada do estado caído:** o limite de 25° faz o robô voltar a `em_pe` cerca de 0,33 s antes de o rótulo terminar.
5. **Saturação do sensor (±19,6 m/s²):** o código limita os valores, mas não houve saturação nos dados, então esse caminho não foi testado.
6. **Rolar no chão sem levantar:** a regra de `levantando` não foi testada contra isso, porque o caso não existe nos dados.

### Quão confiável é a curva

A faixa de incerteza do bootstrap é estreita (a 35°: atraso médio de −0,14 s, intervalo de 95% entre −0,16 e −0,13 s), mas isso só mostra que as 6 quedas do kit se comportam de forma parecida. Não prova que quedas reais (mais lentas, de lado, com apoio) teriam o mesmo atraso. A curva mostra robustez no kit, não generalização.

A organização em máquina de estados permite refinar por partes (limites, estados novos, regras de situação) sem reescrever o resto.

### Uso de IA neste desafio

- **Pedi:** explicação do desafio, análise dos sinais, código da versão 1, varreduras de parâmetros e os gráficos.
- **Defini:** a estrutura em máquina de estados finita (FSM), que deixa o código mais limpo e fácil de refatorar no futuro, o ângulo de antecipação de 35° e a regra de `levantando` (ângulo, `ax` e `gy` se opondo ao que eram na queda).
- **Aceitei:** o código gerado a partir da estrutura que defini e os resultados obtidos. Os valores foram bons, mas o banco de dados é pequeno, então com outros dados os resultados podem mudar (foi informado que o código será testado com outros valores).
- **Testei e refinei, com evidência:**
  - Minha hipótese inicial de que o `gy` era um movimento de recuperação do robô: os dados mostraram um pulso de rotação do tronco, de um lado só, que começa cerca de 0,3 s antes do rótulo.
  - A espera de 20 leituras do código inicial: os dados mostraram que 2 leituras seguidas já zeram os alarmes falsos.
  - Regra de `levantando` com "2 de 3 sinais": descartada, porque marcava levantando antes de o ângulo sair dos 80°. A regra de 3 de 3 com trava ficou contínua nas 6 levantadas.
  - Um bootstrap com intervalo estreito não foi tratado como prova de confiabilidade.
- **Conferi por conta própria:** analisei os resultados e os gráficos e pedi explicação das decisões. Depois rodei o `conferir.py 2` por conta própria no meu computador.

## Desafio 3 - Máquina de estados

**Nível alcançado:** O PDF não define os três níveis, então descrevo o que realizei. Usei uma máquina de estados finita do tipo **Moore**, em que a ação depende só do estado em que a máquina está: dado um estado, sei exatamente qual ação sai, e um mesmo estado nunca produz duas ações diferentes. Escolhi Moore porque é a que eu domino e consigo explicar. A máquina hierárquica (estado pai com filhos) seria o ideal para muitos comportamentos, mas ainda não tenho conhecimento suficiente dela, e prefiro não entregar o que não sei defender. Usei 6 estados em vez de 5 porque tratei a espera de 1,5 s depois de levantar como um estado próprio (`espera_pos_levantar`). O código segue uma ordem de prioridade: a primeira coisa que ele lê é a queda; se houve queda, o robô precisa se reestabelecer (levantar), e se não houve, ele age conforme a situação (bola vista, longe ou perto). Cheguei até a máquina passando nos 5 cenários do kit e à análise do que ela não trata bem.

**Falhas do Desafio 3, em resumo:**
1. **Escala.** A máquina é plana, então cada estado novo obriga a revisar as transições dos outros, e a quantidade de estados e de transições cresce rápido. A regra de queda só ficou simples por valer de qualquer estado. Uma máquina hierárquica resolveria isso, porque a regra de queda seria escrita uma única vez no estado pai.
2. **Conflito de transições.** Quando duas regras valem ao mesmo tempo (por exemplo, caído e bola perto), quem decide é a ordem em que o código as lê. Com muitos estados, essa ordem fica difícil de manter sem erro.
3. **Saída compartilhada.** `parado` e `espera_pos_levantar` produzem a mesma ação (`parar`), então só pela ação não dá para saber em qual dos dois estados a máquina está.
4. **Não valida a entrada.** O código não confere se os valores recebidos são os esperados. Se chegar uma `queda` com um valor que não existe (por exemplo, `caido_lado`), ele a trata como se o robô estivesse em pé e responde `andar`, em vez de avisar que a entrada é inválida.

### Tipo escolhido: máquina de estados finita do tipo Moore

Escolhi uma **máquina finita plana do tipo Moore**, em que a **ação depende só do estado atual** (e não da entrada). Formalmente: `Q` (estados), `delta` (transição: estado + entradas → próximo estado), `q0` (estado inicial) e `lambda` (saída: estado → ação). No código, `lambda` é o dicionário `SAIDA` e `delta` é o método `_proximo_estado`; a cada passo a máquina calcula o próximo estado e devolve a ação desse estado.

**Por que esta e não outra:** o problema tem poucos estados e comportamentos simples, então uma máquina plana é a mais fácil de ler, testar e explicar. O custo, que eu conheço, é a escala (ver "Onde a máquina falha"). Uma máquina hierárquica (estado pai com filhos) ou uma árvore de comportamento seria a escolha melhor para muitos comportamentos, mas está além do que eu domino hoje.

### Estados e ações

| Estado | Ação (saída) | Significado |
|---|---|---|
| `parado` (q0) | `parar` | bola perto: não precisa andar |
| `procurar` | `procurar` | não vê a bola |
| `andar` | `andar` | vê a bola e ela está longe |
| `levantar_frente` | `levantar_frente` | caiu de frente |
| `levantar_costas` | `levantar_costas` | caiu de costas |
| `espera_pos_levantar` | `parar` | acabou de levantar: fica parado 1,5 s |

`parado` e `espera_pos_levantar` têm a **mesma ação** (`parar`), mas são estados **diferentes**, porque o que acontece depois é diferente (um só sai quando a bola muda, o outro sai por tempo). Esse é o preço de usar Moore: uma máquina de Mealy, que põe a saída nas transições, poderia usar menos estados.

### Transições

| De | Condição | Para |
|---|---|---|
| **qualquer estado** | `queda = caido_frente` | `levantar_frente` |
| **qualquer estado** | `queda = caido_costas` | `levantar_costas` |
| `levantar_*` | `queda = em_pe` | `espera_pos_levantar` |
| `espera_pos_levantar` | passou menos de 1,5 s | `espera_pos_levantar` |
| `parado`, `procurar`, `andar` e `espera_pos_levantar` (depois dos 1,5 s) | bola não vista | `procurar` |
| idem | bola vista e perto | `parado` |
| idem | bola vista e longe | `andar` |

A regra de queda tem prioridade máxima e vale de qualquer estado. O temporizador de 1,5 s usa o `t` da entrada (reinicia a cada entrada num estado novo).

```mermaid
stateDiagram-v2
    [*] --> parado
    parado --> procurar: sem bola
    parado --> andar: bola longe
    procurar --> parado: bola perto
    procurar --> andar: bola longe
    andar --> parado: bola perto
    andar --> procurar: sem bola
    levantar_frente --> espera_pos_levantar: em pe
    levantar_costas --> espera_pos_levantar: em pe
    espera_pos_levantar --> espera_pos_levantar: menos de 1,5 s
    espera_pos_levantar --> parado: apos 1,5 s e bola perto
    espera_pos_levantar --> andar: apos 1,5 s e bola longe
    espera_pos_levantar --> procurar: apos 1,5 s e sem bola
    note right of parado
        De QUALQUER estado, queda = caido_frente
        leva a levantar_frente, e caido_costas
        leva a levantar_costas (prioridade maxima).
    end note
```

### Resultado (`conferir.py 3`)

| | Código inicial | Final |
|---|---|---|
| Passos corretos | 17,0% | 100% (460 de 460) |

Os 5 cenários passam, e passam **sem usar a tolerância de 1 passo** que o `conferir.py` permite: as ações coincidem exatamente com o gabarito, e a espera após levantar dura os 15 passos esperados.

### Como a máquina trata cada cenário

1. **Bola visível e longe, depois perto:** `andar` até a bola ficar perto, depois `parar`.
2. **Bola some por 4 s e volta:** `procurar` assim que a bola some, `andar` quando ela volta.
3. **Queda de frente durante a caminhada:** `levantar_frente` enquanto caído, `parar` por 1,5 s, depois `andar`.
4. **Queda de costas durante a busca:** `levantar_costas`, `parar` por 1,5 s, depois volta a `procurar`.
5. **Depois de levantar a bola já está visível:** `levantar_costas`, `parar` por 1,5 s, depois `andar`.

Também testei situações que o kit não tem: queda durante a espera de 1,5 s (a máquina levanta de novo e reinicia a espera), mudança de queda de frente para costas, começar já caído, bola que some durante a espera (depois da espera, `procurar`), e `t` irregular (a espera termina no primeiro passo com 1,5 s ou mais).

### Onde a máquina falha

1. **Escala (a limitação principal):** a máquina é plana, então cada comportamento novo exige revisar as transições de todos os estados. A regra de queda só ficou simples porque a tratei como regra global; sem isso, ela teria que ser repetida em cada estado. Com muitos comportamentos, o número de estados e de transições cresce rápido. Uma máquina hierárquica resolveria isso, por exemplo com um estado pai "em pé" (com parado, procurar e andar dentro) e a regra de queda escrita uma vez só.
2. **Sem filtro de oscilação:** se `bola_vista` piscar por um passo, a saída pisca (testei: `andar, procurar, andar`). Aqui isso é aceitável porque a entrada vem do interpretador do Desafio 1, que já segura a bola por 3 quadros; mas esta máquina, sozinha, não se protege.
3. **`lado` não é usado:** nenhuma ação esperada depende dele (nem `procurar` nem `andar` viram para um lado). Um comportamento como "alinhar com a bola" exigiria estados novos.
4. **Sem tempo-limite na queda:** se a entrada ficar `caido_*` para sempre (por exemplo, o robô não consegue levantar), a máquina fica em `levantar_*` sem desistir nem pedir ajuda.
5. **Depende do `t` da entrada:** se o tempo voltar para trás ou pular muito, o temporizador de 1,5 s se comporta mal.
6. **Saída compartilhada (custo de Moore):** `parado` e `espera_pos_levantar` produzem a mesma ação (`parar`), então só pela ação não dá para saber em qual dos dois estados a máquina está. Não afeta este desafio, mas exigiria ações novas se os dois comportamentos precisassem se diferenciar. Como a ação só sai depois de o estado ser decidido, um erro na transição se propaga direto para a saída.
7. **Conflito de transições resolvido só pela ordem dos `if`s:** quando duas regras valem ao mesmo tempo, quem decide é a ordem no código. Testei: caído de frente com bola perto dá `levantar_frente` (a regra de queda vem primeiro) e `bola_vista = False` com `perto = True` (entrada contraditória) dá `procurar`. Com muitos estados, manter essa ordem fica difícil.
8. **Não valida a entrada:** um valor inesperado em `queda` (por exemplo `caido_lado`) é tratado como robô em pé e a máquina responde `andar`.

### "Se a equipe pedir mais dois comportamentos, o que muda?"

Para cada comportamento novo: (1) incluir o estado em `Q`; (2) incluir a ação dele em `SAIDA`; (3) acrescentar as condições de entrada e de saída em `_proximo_estado`; (4) revisar as transições dos estados que podem levar a ele e a regra de queda. Os passos 1 e 2 são mecânicos, e o 3 e o 4 crescem com o número de estados, que é onde uma máquina hierárquica ajudaria.

### Uso de IA neste desafio

- **Pedi:** a implementação completa, com o tipo de máquina definido por mim (Moore finita), dando autonomia para o resto.
- **Defini:** o tipo de máquina (Moore, finita e plana, que é a que domino) e a prioridade da regra de queda sobre as demais. Deleguei a implementação e pedi que me explicassem o código e as decisões, para conseguir defendê-las.
- **Aceitei:** a implementação gerada a partir da estrutura que defini e os resultados obtidos nos 5 cenários. Os valores foram bons, mas o banco de dados é pequeno, então com outros dados os resultados podem mudar (foi informado que o código será testado com outros valores).
- **Testei:** os 5 cenários do kit (100%, sem tolerância) e 11 casos extras criados para o relatório.
- **Conferi por conta própria:** analisei os resultados dos 5 cenários e os testes extras e pedi explicação do código. Depois rodei o `conferir.py 3` por conta própria no meu computador.

## Desafio 4 - Dois robôs: quem vai na bola

**Nível alcançado:** O PDF não define os três níveis, então descrevo o que realizei. Estimei a posição da bola no campo juntando as medidas dos dois robôs: cada robô mede a bola em relação a si mesmo (distância e ângulo), e, com a posição e a direção do robô (`theta`), essa medida é convertida para o mapa do campo. A medida de quem está mais perto da bola pesa mais, porque o erro cresce com a distância. O atacante é o robô mais perto da bola estimada e o outro fica como defensor; assim o robô mais próximo vai atrás da bola, com menos passos e em menos tempo. Uma histerese evita que os papéis troquem por pequenas diferenças de distância. O código também detecta quando o `theta` de um robô chega em graus em vez de radianos (acontece com o r2 no episódio 4) e o converte. Cheguei até a estimativa da posição da bola, com o gráfico de posição estimada × real, e à análise de onde a solução falha.

**Falhas do Desafio 4, em resumo:**
1. **Bola chutada fora da vista.** Quando a bola anda rápido e nenhum robô a vê, a estimativa fica na posição antiga, e o erro chega a 2 ou 3 m. A previsão por velocidade reduz um pouco o erro, mas não resolve.
2. **Empates.** Quando os dois robôs estão quase à mesma distância da bola (menos que o erro da medida), não há como saber qual é o mais perto, e o papel pode ficar uns segundos com o robô "errado".
3. **A maioria precisa acertar.** O código descarta leituras que discordam das outras, então, se os robôs errarem do mesmo jeito, ele confirma o erro. Só detecta o erro de unidade do `theta`, não outros erros de localização. Não sei como resolver isso, e fica como falha. Como nos outros desafios, o espaço amostral é pequeno, então os valores não são universais e não se pode ter certeza de êxito.
4. **Parâmetros ajustados ao kit.** Os valores escolhidos vêm de apenas 6 episódios.

### O que a solução faz

O código de decisão é o mesmo nos Desafios 4 e 5 (copiado nos dois arquivos para cada um funcionar sozinho). A cada passo:

1. **Pose confiável, tudo em radianos.** Logo na entrada, antes de qualquer conta, o `theta` de cada robô é padronizado em radianos entre −π e π e checado por continuidade: se ele dá um salto impossível (mais de 0,8 rad em 0,1 s; o giro normal do kit nunca passa de 0,36) e o valor convertido de graus para radianos fica contínuo, o robô é tratado como "mandando graus" até voltar ao normal (ver "O que mais você encontrou?").
2. **Medida → mapa.** Cada robô mede a bola em relação a si mesmo (distância e ângulo). Para colocar no mesmo mapa é preciso saber onde o robô está e para onde olha: `bola_x = x + d·cos(θ + ângulo)` e `bola_y = y + d·sin(θ + ângulo)`.
3. **Confiança por distância.** O erro da posição cresce com a distância da bola; ajustei `σ = 0,10 + 0,08·d` m (nos dados, o erro mediano vai de 0,09 m a menos de 1 m até 0,43 m entre 4 e 5 m).
4. **Quando discordam: consenso.** Leituras que concordam entre si (a menos de 3 desvios combinados) formam um grupo; vale o maior grupo, e em empate o mais perto da estimativa anterior. A posição é a **média ponderada por 1/σ²** (quem está mais perto pesa mais).
5. **Leitura isolada e longe do passado.** Fica em espera por 1 passo: só é aceita se se repetir (a bola andou de verdade); se não se repetir, era um erro pontual.
6. **Suavização** com peso 0,6 para a leitura nova, sem suavizar quando há consenso longe do passado (a bola foi chutada).
7. **Memória e previsão.** Sem ninguém ver a bola, o time declara a posição por até 0,5 s (depois, `None`). Nesse intervalo a posição segue a velocidade estimada da bola, freando (constante de 0,5 s, no máximo 1,5 m de deslocamento). Para decidir quem vai na bola, usa a última posição por até 3 s.
8. **Papéis.** O atacante é o robô mais perto da **posição estimada da bola**, com cada robô posicionado **em relação à bola** (a bola é a origem), **vendo a bola ou não**. Isso é só um jeito de escrever a mesma distância que no mapa: mudar o referencial não altera quem está mais perto (verifiquei: diferença de 0,0 m). O código inicial tratava o robô que não vê a bola como infinitamente longe. Há histerese: outro robô só toma o papel se estiver mais de 0,2 m mais perto, por 2 passos seguidos. Robô sem mandar pose há mais de 1 s não pode ser atacante. Sem bola estimada, o atacante é mantido.

### Decisões e por quê

| Decisão | Valor | Justificativa |
|---|---|---|
| Histerese | 0,2 m e 2 passos | Escolhida pelo critério, não pelo máximo do kit: o erro da diferença entre duas distâncias é de uns 0,15 m, e com esses valores as trocas por minuto ficam iguais às do gabarito (5,3 e 6,5 contra 5,3 e 7,5). Sem histerese o acerto sobe um pouco (97,9% e 95,4%), mas as trocas viram 10,3 e 35,0 por minuto. Ver `graficos/papeis_histerese.png`. |
| Portão do consenso | 3 desvios | Valor convencional; duas leituras que discordam além disso não são tratadas como a mesma bola. |
| Memória da posição declarada | 0,5 s | Compromisso: com 0 s o erro médio é menor (0,12 m) mas a estimativa cobre só 96% do tempo; com 1 s ou mais cobre 100%, mas o erro sobe para 0,18–0,19 m, porque a bola costuma andar enquanto ninguém a vê. |
| Previsão de movimento | constante de 0,5 s, no máximo 1,5 m | Quando ninguém vê a bola, a posição declarada segue a velocidade estimada, freando. No Desafio 4 o erro médio cai de 0,152 m para 0,145 m (ganho pequeno, só atenua a bola fora de vista). Com memória de 1 s, de 0,178 m para 0,164 m. |
| Suavização | 0,6 | Reduz o erro em ~0,04 m (sem suavizar: 0,19 m e 0,15 m), sem atrasar muito a bola em movimento. |
| Velocidade máxima da bola no portão temporal | 5 m/s | A bola no kit tem mediana de 0,01 m/s, 95% dos passos abaixo de 2,8 m/s e máximo de 10,3 m/s. O valor de 5 m/s é um meio-termo. |

### Resultados (`conferir.py 4`)

| | Ponto de partida | Final |
|---|---|---|
| Exatamente um atacante | 100% | 100% |
| Atacante = robô mais perto | 89,5% | **97,1%** |
| Trocas de papel por minuto | 6,7 | **5,3** |
| Erro da posição da bola | não estimada | **0,15 m** (0,13 m só quando algum robô vê; 99% do tempo) |

Gráfico exigido: `graficos/bola_posicao_d4.png` (posição estimada e real ao longo do tempo, episódio 4, com as leituras individuais do r1 e do r2).

### Quanto cada peça contribui (testado no kit)

Retirei uma peça de cada vez (colunas: acerto, trocas/min e erro da bola no Desafio 4; depois o mesmo no Desafio 5):

| Versão | D4 acerto | D4 trocas | D4 erro | D5 acerto | D5 trocas | D5 erro |
|---|---|---|---|---|---|---|
| solução final | 97,1% | 5,3 | 0,15 m | 94,3% | 6,5 | 0,11 m |
| sem correção de unidade (graus) | 97,0% | 5,3 | 0,16 m | 94,3% | 6,5 | 0,11 m |
| sem consenso nem portão temporal | 97,2% | 5,3 | 0,17 m | 94,8% | 7,0 | 0,14 m |
| sem suavização | 97,7% | 5,7 | 0,19 m | 93,1% | 7,5 | 0,15 m |
| sem histerese | 97,9% | 10,3 | 0,15 m | 95,4% | 35,0 | 0,11 m |
| sem memória da posição declarada | 97,1% | 5,3 | 0,12 m* | 94,3% | 6,5 | 0,11 m |
| sem previsão de movimento | 97,1% | 5,3 | 0,152 m (final: 0,145 m) | 94,3% | 6,5 | 0,11 m |

\* com cobertura de 96% (a estimativa fica vazia quando ninguém vê a bola).

O que isso mostra: **no kit, a correção de unidade e o consenso têm efeito pequeno**, porque o robô r1 quase sempre também vê a bola e já corrige o r2. Quem mais pesa é a suavização (no erro) e a histerese (nas trocas, que é onde o ponto de partida do Desafio 5 mais falhava). O valor da correção de unidade e do consenso aparece nos testes de robustez abaixo.

### Testes de robustez (situações que o kit não tem)

- **Leituras erradas injetadas** (8% das leituras com erro de 3 a 6 m): erro médio de 0,14 m (D4) e 0,11 m (D5) com a solução completa, contra 0,22 m e 0,20 m com uma média ponderada simples de todas as leituras (já com a correção de unidade).
- **Um robô para de mandar dados** (todos os campos `None`, por 20 s): sempre exatamente um atacante, e o robô mudo nunca foi atacante depois de 1,5 s calado.
- **`NaN` no lugar de `None`:** mesmo resultado.
- **`theta` em graus durante um episódio inteiro, em um robô:** erro de 0,14 m (normal: 0,13 m).

### Onde a solução falha

1. **Bola chutada fora da vista:** quando a bola anda rápido e ninguém a vê, a estimativa fica na posição antiga e o erro chega a 2 a 3 m (visto no episódio 4, perto de 16 s, 31 s e 58 s). A previsão por velocidade que acrescentei reduz um pouco o erro (0,152 m para 0,145 m), mas não resolve: se ninguém vê a bola, a posição real continua desconhecida.
2. **Empates:** em 6% dos passos (D4) e 19% (D5), os dois robôs mais próximos estão a menos de 0,3 m de diferença, que é menos do que o erro de medida. Nesses casos nenhuma regra acerta sempre, e a histerese pode manter o papel com o robô "errado" por alguns segundos. Posicionar cada robô em relação à bola não resolve: a distância é a mesma que no mapa. Mesmo com a bola real e sem histerese, o acerto máximo seria de 99,5% (D4) e 96,5% (D5).
3. **Consenso supõe que a maioria acerta:** se a maioria dos robôs erra a própria pose do mesmo jeito, o consenso confirma o erro. A correção só detecta erro de unidade no `theta`, não outros erros de localização. Não sei como resolver isso, e fica registrado como falha. Como nos outros desafios, o espaço amostral é pequeno (6 episódios no Desafio 4 e 2 no Desafio 5), então os valores não são universais e não se pode ter certeza de êxito em dados novos.
4. **Detecção de graus por continuidade:** se um robô começa mandando graus com um valor pequeno (por exemplo, 0°), é impossível saber a unidade até o primeiro giro grande.
5. **Parâmetros ajustados ao kit:** σ, a velocidade máxima da bola e as margens vêm destes 6 episódios (D4) e 2 episódios (D5).
6. **Histerese e acerto:** o acerto "robô mais perto" está limitado por escolha minha de preferir poucas trocas.

### Uso de IA neste desafio

- **Pedi:** o Desafio 4 e o 5 completos, mais a explicação das funcionalidades usadas para coordenar vários robôs.
- **Defini:** o critério de papéis (o atacante é o robô mais perto da bola), a padronização do `theta` em radianos desde a entrada e o robô posicionado em relação à bola. Analisei como a combinação das leituras muda de 2 para 4 robôs.
- **Aceitei:** o código gerado a partir dessa estrutura e os resultados obtidos. Os valores foram bons, mas o banco de dados é pequeno, então com outros dados os resultados podem mudar (foi informado que o código será testado com outros valores).
- **Testei e verifiquei, com evidência:**
  - A hipótese de que os erros grandes de posição vinham do ruído de medida: na verdade vinham de `theta` em graus no r2 (181 leituras com erro maior que 1 m caíram para 1 depois da conversão).
  - A escolha dos parâmetros da histerese: o `certo` do Desafio 5 oscilava muito (85,7% a 95,7%) com mudanças pequenas; a causa eram os empates (19% dos passos com menos de 0,3 m de folga), então escolhi pelo critério (trocas iguais às do gabarito) e não pelo máximo.
  - Um teste "sem cada peça": correção de unidade e consenso têm efeito pequeno no kit (reportado acima), e o efeito aparece nos testes com leituras erradas injetadas.
  - A hipótese de que colocar cada robô em relação à bola como referência eliminaria os empates e o erro com a bola fora de vista: testei e a distância de cada robô até a bola é idêntica nos dois referenciais (diferença de 0,0 m, mesma escolha do mais perto), então os empates continuam. Mantive o referencial na bola no código por clareza, e a previsão de movimento (que é uma mudança de fato) reduziu um pouco o erro com a bola fora de vista (0,152 m para 0,145 m).
- **Conferi por conta própria:** analisei os resultados, os gráficos e a comparação de 1 a 4 robôs nos mesmos dados, e pedi explicação das decisões. Depois rodei os `conferir.py 4` e `5` por conta própria no meu computador.

## Desafio 5 - Quatro robôs

**Nível alcançado:** O PDF não define os três níveis, então descrevo o que realizei. O Desafio 5 usa o mesmo código do Desafio 4, estendido para quatro robôs, com exatamente um atacante. Quanto mais robôs veem a bola, menor o erro do cálculo da posição da bola: nos mesmos dados, o erro vai de 0,21 m com 1 robô para 0,16 m com 2, 0,13 m com 3 e 0,11 m com 4, e com 4 robôs sempre há alguém vendo a bola. Em compensação, mais robôs significam mais pares de robôs a distâncias parecidas da bola, então há mais empates (de 12% para 19% do tempo) e mais trocas de atacante (de 2,8 para 6,5 por minuto). O que mantém as trocas baixas é a histerese, e não o número de robôs. Para decidir em qual leitura confiar, o código junta as leituras que concordam entre si e dá mais peso a quem está mais perto da bola. Cheguei até a estimativa da posição da bola e a escolha do atacante com os quatro robôs, com o gráfico opcional da posição estimada × real.

**Falhas do Desafio 5, em resumo:**
1. **Empates.** Com mais robôs há mais pares quase à mesma distância da bola, e nesses casos não há como saber qual é o mais perto.
2. **Só dois papéis.** A saída pedida é atacante ou defensor, então não distingo seguir a bola, ficar atrás, ala e gol.
3. **Poucos dados.** São só 2 episódios de 60 s. Como nos outros desafios, o espaço amostral é pequeno, os valores não são universais e não se pode ter certeza de êxito em dados novos.
4. **Herda as falhas do Desafio 4:** bola chutada fora da vista e a maioria dos robôs precisar acertar.

O código é o mesmo do Desafio 4 (a classe `DecisorQuatro` recebe os quatro robôs e devolve `(papeis, bola_x, bola_y)`, com exatamente um atacante).

### Resultados (`conferir.py 5`)

| | Ponto de partida | Final |
|---|---|---|
| Exatamente um atacante | 100% | 100% |
| Atacante = robô mais perto | 78,0% | **94,3%** |
| Trocas de papel por minuto | 34,5 | **6,5** (o gabarito troca 7,5) |
| Erro da posição da bola | não estimada | **0,11 m** (estimativa em 100% do tempo) |

Gráfico opcional: `graficos/bola_posicao_d5.png`.

### O que muda quando mais robôs veem a bola

- **Há mais informação:** nos dados, o número de robôs que veem a bola varia de 1 a 4 (r1 vê 94% do tempo, r2 72%, r3 56% e r4 39%), e sempre pelo menos um vê. Para comparar de forma justa, rodei o código nos mesmos dados do Desafio 5 usando só alguns robôs (média de todas as combinações):

  | Robôs usados | Erro da posição da bola | Alguém vê a bola | Trocas de atacante por minuto | Tempo com empate (2 mais perto a menos de 0,3 m) |
  |---|---|---|---|---|
  | 1 | 0,205 m | 65,3% | 0,0 | não se aplica |
  | 2 | 0,156 m | 86,3% | 2,8 | 11,8% |
  | 3 | 0,126 m | 95,5% | 4,8 | 16,2% |
  | 4 | 0,108 m | 100% | 6,5 | 19,4% |

  Mais robôs reduzem o erro e a chance de ninguém ver a bola, mas aumentam os empates e as trocas (que se mantêm baixas por causa da histerese). Comparar o erro do Desafio 4 (0,15 m) com o do Desafio 5 (0,11 m) não é justo, porque são conjuntos de dados diferentes.
- **Em quem confiar:** a pergunta do enunciado é "mais leituras, mas também mais leituras erradas". Resolvi com o consenso: leituras que concordam entre si formam um grupo, o maior grupo vence, e dentro dele quem está mais perto pesa mais. Com 4 robôs o consenso é mais forte, porque um erro isolado fica em minoria. No kit o Desafio 5 tem poucas leituras erradas (erro máximo de 1,5 m, contra 7,4 m no Desafio 4), então o efeito aparece mais nos testes com leituras erradas injetadas (0,11 m contra 0,20 m numa média simples).
- **A instabilidade dos papéis piora:** com mais robôs há mais pares de robôs a distâncias parecidas da bola. O ponto de partida trocava de atacante 34,5 vezes por minuto; a histerese baixou para 6,5.

### Onde a solução falha

1. **Empates:** em 19% dos passos, os dois robôs mais próximos estão a menos de 0,3 m de diferença. Por isso o acerto "robô mais perto" varia entre 85,7% e 95,7% conforme a histerese, e o teto, com a bola real, é 96,5%.
2. **Só dois papéis:** a saída pedida é atacante ou defensor, então não distingo os papéis descritos no enunciado (seguir a bola, ficar atrás, ala e gol); todos os não atacantes são `defensor`.
3. **Poucos dados:** são só 2 episódios de 60 s, então o acerto é pouco confiável como estimativa de generalização. Como nos outros desafios, o espaço amostral é pequeno, os valores não são universais e não se pode ter certeza de êxito em dados novos.
4. As falhas do Desafio 4 (bola chutada fora da vista, consenso com maioria errada, parâmetros ajustados ao kit) continuam valendo aqui.

### Funcionalidades usadas para coordenar vários robôs ao mesmo tempo

| Funcionalidade | O que faz | No código |
|---|---|---|
| Referencial comum | Converte a medida de cada robô (em relação a si) para o mapa do campo | `_candidatos` |
| Fusão de sensores (percepção cooperativa) | Junta várias medidas da mesma bola em uma só posição | `_escolher` e a média ponderada |
| Ponderação por confiança | Medida de quem está mais perto pesa mais (erro cresce com a distância) | `SIGMA_BASE` e `SIGMA_POR_METRO` |
| Consenso e rejeição de outliers | Ignora leituras que discordam da maioria ou que pulam longe do passado | grupo de consenso, portão temporal e confirmação |
| Filtro temporal | Suaviza a posição e segura a última por pouco tempo | `ALFA`, `MEMORIA_SAIDA`, `MEMORIA_PAPEL` |
| Modelo de mundo compartilhado | Todos usam a mesma posição estimada da bola, mesmo quem não a vê | `_EstimadorBola` |
| Alocação de papéis | Escolhe um único atacante: o mais perto da bola estimada | `_Atacante` |
| Histerese | Evita trocar de papel por pequenas diferenças | `MARGEM_TROCA` e `PASSOS_TROCA` |
| Tolerância a falhas | Robô mudo, valores `NaN` e `theta` em unidade errada não quebram o time | `_ok`, `POSE_VELHA`, `_theta_rad` |

---

## O que mais você encontrou?

- **Caixas fora da imagem:** 47 caixas, todas no episódio 5 (t entre 15,1 s e 29,9 s) e do lado direito, com `x_max` entre 757 e 1260 px numa câmera de 640 px, inflada em relação ao esperado. Nenhuma caixa normal passa de 633 px. Causa desconhecida; hipóteses: bola parcialmente fora de vista, defeito intencional dos dados sintéticos, ou efeito de projeção longe do centro.
- **Viés de distância:** o robô estima a bola em média mais perto do que ela está, e o viés cresce com a distância.
- **Queda do episódio 3 (desafio 2):** o gabarito diz `caido_costas`, mas o sensor mostra os sinais de uma queda de frente (`ax` ≈ −10,6, ângulo +63°, pico de `gy` +4,0). As outras quedas de costas têm `ax` ≈ +10,7. Provável erro do gabarito ou do sensor; o código segue o sensor. Isso explica o "lado errado em 1" do `conferir.py` e 226 das 368 leituras erradas.
- **Esbarrões ausentes (desafio 2):** nos dados em pé há 130 excursões acima de 6 m/s², e todas duram exatamente 1 leitura (0,02 s): são passos. Não há esbarrão nem tropeço.
- **Espera do código inicial (desafio 2):** a regra de 20 leituras seguidas é bem mais conservadora do que os dados exigem; 2 leituras já zeram os alarmes falsos.
- **`lado` no desafio 3:** nos 5 cenários, nenhuma ação esperada depende de `lado`.
- **`theta` em graus (desafio 4):** a partir de t = 30,0 s do episódio 4, o `r2_theta` passa de 1,87 para 102,33 (e vai até 329), valores que só fazem sentido em graus; o enunciado diz radianos. Convertendo, as leituras do r2 com erro maior que 1 m caem de 181 para 1, e o erro médio das leituras do r2 nesse episódio cai de 2,13 m para 0,29 m. Até t = 59,3 s.
- **`theta` acumulado:** o `theta` não é limitado a ±π; vai de −17,7 a +11,6 rad nos dados. Por isso "|θ| maior que 2π" não indica graus (1038 linhas do r1 estão assim e são radianos válidos).
- **Robô que não vê a bola (desafios 4 e 5):** o código inicial o trata como infinitamente longe, então o atacante muda quando a visão muda. O código inicial do Desafio 5 troca de atacante 34,5 vezes por minuto, e o próprio gabarito troca só 7,5.
- **Teto de acerto:** com a bola real e a pose medida, sem histerese, o acerto "robô mais perto" seria de 99,5% (D4) e 96,5% (D5); o resto é empate.
- **Leituras erradas:** o Desafio 4 tem 197 leituras com erro maior que 1 m (181 delas são o `theta` em graus); o Desafio 5 tem só 13, com máximo de 1,5 m.
- **Fora do alcance nominal:** r1 tem 11 leituras além de 5 m e r2 tem 31; o enunciado avisa que o ruído pode passar do alcance.
- **Falhas do detector:** quando a bola está visível, duram no máximo 2 quadros; quando a bola sai de vista de verdade, ficam fora por 76 quadros em mediana (máximo 161).
