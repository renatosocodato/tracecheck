# TraceCheck • P6-final

Demonstração local de Renato Socodato, 16 de dezembro de 2026. Resultados do candidato 0.3.0-rc.1 preservados na versão 0.3.0. [Abrir a demonstração](TraceCheck-Final.html) · [Reprodução](README.md) · [Demonstração matemática](Theorem.md)

## A interpretação muda antes da conta

Uma afirmação de seis segundos recebe três respostas com as mesmas sete observações. Manter cada leitura até à seguinte dá 6 s. Somar os intervalos entre extremos observados de cada visita dá 2 s. Interpolar linearmente dá 4,5 s. A pergunta original continua a exigir clarificação. O motor indica quais as regras que mudam a resposta e devolve os intervalos usados em cada soma.

Nas [trajetórias públicas](../Lab/examples/ATTRIBUTION.md) adaptadas pelo RhoDyn, 16 das 20 afirmações avaliáveis recebem apoio das três convenções. **Catorze dessas 16 unanimidades correspondem a duração zero.** A concordância é de 14/15 entre afirmações de zero e 2/5 entre as restantes. Esta decomposição exploratória mostra como a composição da amostra influencia a leitura da percentagem global. Os quatro registos com uma observação ficam sem duração. A intensidade é ilustrativa e não identifica um estado molecular.

## O que se pode reconstruir entre amostras

Com observações exatas, faixa fechada [3,6] e velocidade máxima de duas unidades por segundo, qualquer duração entre 3 e 16 s é possível no exemplo sintético. O programa constrói uma trajetória que satisfaz a afirmação e outra que a contradiz. Recalcula a duração, verifica os declives e confirma todas as observações. As duas passam 5 s no interior estrito da faixa. A diferença entre 6 e 16 s resulta do tempo nas fronteiras. Mudar a definição da faixa muda a interpretação.

Uma trajetória pode permanecer na fronteira ou sair e voltar entre quaisquer duas observações. A construção explícita mostra por que uma sequência finita de medições pontuais, mesmo adaptativa, não garante reduzir a largura sob estas hipóteses. Isto admite reduções em casos individuais. Entre os seis pontos médios candidatos, 7,5 s oferece a maior redução média, 2,4 s, se as amplitudes viáveis nesse instante forem equiprováveis. A hipótese uniforme é um cenário de cálculo, sem calibração empírica.

Um sensor ideal que acumule tempo dentro da faixa muda a informação disponível. No intervalo de 5 a 10 s, um erro limitado a ±0,5 s reduz a largura desse intervalo de 4 para no máximo 1 s. A largura global passa de 13 para no máximo 10 s. O cálculo pressupõe um instrumento com essa capacidade e erros limitados. Não avaliámos um instrumento físico.

## Comparações recuperadas

O [estudo original](../Lab/Resultados.md) permanece intacto. A extensão preencheu 1 053 leituras em falta, incluindo duas tentativas anteriores sem vetor válido, e repetiu 18 controlos. As 18 escolhas coincidiram. As 1 071 avaliações adicionais consumiram 185 943 tokens apresentados e cerca de 42 minutos de inferência local. A concordância dos controlos apoia a comparabilidade, sem eliminar potenciais efeitos da interrupção. Todos os resultados combinados são posteriores ao protocolo inicial.

Na leitura histórica só havia 91 instruções completas com 7B, das quais 54 certas. Atribuir todos os casos incompletos a erros ou a acertos permitia entre 54 e 283 acertos em 320. Para a recuperação de exemplos havia 132 pares completos com 7B, com 72 acertos para vizinhos próximos e 57 para o controlo. Os limites correspondentes eram 72–180 e 57–165 em 240. O modelo menor tinha 320 instruções completas na primeira tarefa e zero pares completos na segunda.

| Regra escolhida | Acertos / 320 | Inglês / 160 | Português / 160 |
|---|---:|---:|---:|
| Regras lexicais específicas do vocabulário | 225 | 104 | 121 |
| Classificador portátil | 195 | 100 | 95 |
| Qwen 7B, primeira ordem | 176 | 90 | 86 |
| Qwen 7B, média de cinco ordens | 168 | 83 | 85 |
| Qwen 0,5B, média de cinco ordens | 98 | 46 | 52 |

A diferença 7B menos 0,5B foi de 21,88 pontos percentuais, com intervalo de 95% de 16,25 a 27,50. A escolha mudou com a ordem das opções em 261/320 instruções com 7B e 320/320 com 0,5B. O filtro calibrado do 7B aceitou 52 instruções e encaminhou indevidamente quatro casos que exigiam clarificação ou estavam fora do âmbito.

Em 24 famílias, o 7B acertou 124/240 com os exemplos mais próximos e 106/240 com exemplos aleatórios emparelhados por idioma. Diferença de 7,50 pontos, intervalo de 0,83 a 14,17. No 0,5B foram 72 e 62 acertos, diferença de 4,17 pontos, intervalo de 0 a 8,75. A seleção de exemplos altera a tarefa e não se compara diretamente com a classificação por definições. [Resultados completos](results/recovery.json).

## Transferência

Após fixar código e tolerâncias, o Fable 5.2 propôs cinco casos de decaimento exponencial e quatro de reconstrução de um valor em falta. Os nove concordaram com as referências, incluindo um conjunto incompatível. Por exemplo, com valor inicial 100 e leitura 50 ± 10 no instante 2, o modelo exponencial com taxa entre 0,1 e 0,5 admite valores de 16 a 36 no instante 4. A conclusão depende do modelo. Uma restrição só de velocidade deixa um intervalo muito mais largo.

O Fable participou também no desenho. Há separação entre implementação e autoria dos casos, sem replicação externa independente. A inversão analítica, a grelha de 100 001 taxas e a verificação de caminhos testam a implementação. A transferência do desempenho linguístico para novas tarefas continua por estabelecer.

## O que acrescenta a revisão multiagente

As 1 600 avaliações novas usam o mesmo Qwen 0,5B em cinco contextos separados por instrução. Há três revisões que recebem a primeira proposta e um leitor que não a vê. A decisão conjunta exige acertar a regra e o veredito, ou identificar corretamente a razão para não decidir. A concordância sem resposta conta como abstenção. Os tempos somam as chamadas de modelo necessárias ao ramo, reutilizando as leituras comuns. Excluem a pessoa, a verificação numérica e o carregamento. Não houve custo de API para a inferência local.

| Política | Acertos / 320 | Corrige | Estraga | Adia | Inglês / Português | Segundos de modelo |
|---|---:|---:|---:|---:|---:|---:|
| Primeira proposta | 35 | 0 | 0 | 27 | 16 / 19 | 111 |
| Segundo leitor, sem ver a proposta | 38 | 34 | 31 | 67 | 22 / 16 | 223 |
| Autorrevisão | 29 | 15 | 21 | 62 | 13 / 16 | 231 |
| Revisão neutra | 33 | 18 | 20 | 55 | 18 / 15 | 234 |
| Crítica dirigida | 29 | 17 | 23 | 60 | 15 / 14 | 235 |
| Exigir concordância | 4 | 0 | 31 | 305 | 0 / 4 | 223 |
| Crítica e cálculo exato | 60 | 43 | 18 | 60 | 26 / 34 | 235 |
| Cálculo e esclarecimento ideal | 289 | 254 | 0 | 109 | 150 / 139 | 346 |

Correções e regressões têm como referência a primeira proposta. A crítica ficou 1,25 pontos abaixo da revisão neutra, intervalo de −3,75 a +1,25. O cálculo exato após a crítica acrescentou 9,69 pontos, intervalo de 7,19 a 12,19. Os intervalos usam 10 000 reamostragens emparelhadas de famílias. A ablação reutiliza o corpus sintético que já conhecíamos. Não houve ajuste das respostas depois da avaliação.

**Controlo adicional exploratório.** Aplicando o mesmo cálculo à revisão neutra, o resultado passou de 33 para 58, um ganho de 7,81 pontos, intervalo de 5,00 a 10,63. Com o cálculo fixo, a crítica superou a revisão neutra por apenas 0,63 pontos, intervalo de −2,19 a 3,44. A primeira proposta com cálculo acertou 59. O efeito observado é compatível com a correção da aritmética. Não há vantagem demonstrada do crítico. As regras lexicais com o mesmo cálculo acertaram 225/320 pelo mesmo critério conjunto. O vocabulário da tarefa era conhecido ao construir essas regras.

**O esclarecimento ideal revela uma falha de seleção.** O utilizador simulado forneceu a intenção correta em todas as 282 perguntas. Sobram 7 acertos em 38 decisões sem consulta, com 19 decisões indevidas perante pedidos ambíguos ou fora do âmbito. Escolher 282 perguntas ao acaso, com a mesma resposta perfeita e os mesmos 60 acertos prévios, daria em média 282 + 38 × 60/320 = 289,125 acertos. Os 289 observados não demonstram uma triagem melhor. É uma comparação de valores esperados calculada após observar os resultados.

**Decisão de engenharia.** Manter explícita a regra escolhida pela pessoa. Usar o cálculo verificado e apresentar contraexemplos quando houver interpretações incompatíveis. A concordância dos leitores não autoriza uma decisão automática. A hipótese a testar num conjunto novo é se um pedido de esclarecimento baseado nas consequências numéricas das alternativas reduz os erros com menos perguntas. Comparar com seleção aleatória ao mesmo orçamento e respostas humanas reais, separando famílias antes do ensaio.

[Ablação](results/ablation.json) · [Controlos posteriores](results/controls.json) · [Decisões por caso](results/decisions.json)

## Extensão Frontier · mesma afirmação, instruções diferentes

No ensaio anterior, escolher a duração calculada mais próxima sem ler a instrução produziu 184 acertos em 192 casos definidos e nenhum nos 128 pedidos que exigiam esclarecimento ou recusa. Havia um atalho disponível. Não sabemos se o modelo o utilizou.

Na extensão, as cinco instruções de cada bloco partilham a mesma trajetória, afirmação e ordem de opções. A regra numérica acerta só uma categoria por bloco, totalizando 64 em 320. O controlo lexical que lê a instrução recupera 225 categorias. Os dois desenhos têm composições distintas de afirmações corretas e incorretas. As mesmas famílias foram reutilizadas.

O modelo Qwen 0,5B efetuou 640 leituras em duas ordens e 64 repetições, com 194 073 tokens apresentados e cerca de 200 segundos de avaliação local. As repetições reproduziram todos os logits. A deslocação de quatro posições mudou 275/320 decisões conjuntas, 85,94% com intervalo de 95% de 75,63 a 95,00%, incluindo 221 mudanças de categoria. As mesmas letras foram escolhidas em 81 casos. A sensibilidade a esta permutação é direta. O mecanismo que a produz continua por identificar.

| Resultado | A | B |
|---|---:|---:|
| Regra e veredito certos | 31/320 | 36/320 |
| Categoria certa | 59/320 | 64/320 |
| Ambos certos quando o veredito deve mudar | 0/32 | 0/32 |
| Ambos certos quando o veredito deve manter-se | 0/32 | 0/32 |
| Decisão indevida em pedidos sem regra ou fora do âmbito | 112/128 | 113/128 |

Os pares de cada tipo representam 16 famílias em duas línguas. A ausência de pares completos limita a comparação. Não estima uma probabilidade populacional nula. Nos exemplos definidos, uma regra exata pode corrigir aritmética sem corrigir a interpretação. Na família 2, uma afirmação de 5 s é correta pelos extremos observados e incorreta pela retenção, que dá 14 s. Na família 20, a afirmação de 13 s é incorreta tanto pelos extremos observados (6 s) como por interpolação (12,5 s).

A diferença de precisão conjunta entre B e A foi +1,56 pontos percentuais, intervalo de −2,81 a +5,94. O intervalo descritivo de referência ao permutar A e B por família foi −4,69 a +4,69. Qualquer letra fixa acerta exatamente 40 casos. Num controlo posterior, 10 000 permutações das respostas entre as cinco intenções dentro de cada família, iguais nas duas línguas, deram intervalos centrais de 26 a 42 acertos em A e 29 a 43 em B. Este controlo preserva as frequências das letras e não exclui efeitos de posição. Com regras lexicais e cálculo exato, 9/32 pares de mudança e 12/32 de manutenção ficaram completos numa análise exploratória.

O protocolo foi fixado localmente, sem carimbo temporal externo. Estes resultados descrevem este modelo, este formato e esta permutação. Uma replicação requer famílias inéditas. [Desenho](Matched.md) · [Controlos](Controls.md) · [Resultados](results/matched.json) · [Análise posterior](results/position.json)

## P7.2 · O que muda com o 7B e com E5 + Ridge

A comparação reutiliza 32 famílias bilingues conhecidas. Os 704 pedidos por modelo incluem as mesmas 320 instruções em duas ordens e 64 repetições. As duas reconstituições das sequências de tokens coincidiram. O registo histórico guardava o número de tokens e a assinatura dos pedidos. Todas as repetições reproduziram as pontuações originais em ambos os modelos. O prefixo guardado com 229 leituras do 7B foi preservado integralmente.

| Modelo e ordem | Regra certa | Regra e veredito certos | Par de mudança completo | Par de manutenção completo | Decisão indevida |
|---|---:|---:|---:|---:|---:|
| 0,5B A | 59/320 | 31/320 | 0/32 | 0/32 | 112/128 |
| 0,5B B | 64/320 | 36/320 | 0/32 | 0/32 | 113/128 |
| 7B A | 140/320 | 59/320 | 4/32 | 0/32 | 109/128 |
| 7B B | 142/320 | 56/320 | 2/32 | 0/32 | 105/128 |

O resultado principal é a resolução completa dos pares na ordem A. O 7B acertou os dois elementos de quatro pares de mudança, uma diferença de +12,50 pontos percentuais, intervalo de 95% de 0 a 31,25. Nenhum modelo resolveu os pares de manutenção sem auxílio. Há 16 famílias em cada contraste e duas línguas por família. O efeito de piso impede concluir equivalência ou ausência de capacidade fora destes exemplos.

Nos itens individuais, o ganho conjunto do 7B foi de 8,75 pontos em A (2,50 a 15,00) e 6,25 em B (0,94 a 11,25). A mudança de ordem alterou 209 decisões do 7B e 275 do 0,5B. A diferença foi de −20,63 pontos (−32,82 a −7,50). O 7B manteve 26 decisões corretas nas duas ordens e o 0,5B manteve quatro. Entre as 209 alterações do 7B houve 30 correções, 33 regressões e 146 trocas entre respostas erradas.

Qualquer letra fixa acerta 40 casos. As permutações dentro de cada família, iguais nas duas línguas, deram intervalos centrais de 19–39 e 17–36 acertos para o 7B em A e B. Os intervalos correspondentes foram 26–42 e 29–43 para o 0,5B. Este controlo conserva as frequências das letras e não exclui efeitos de posição.

Na análise posterior, o ganho na seleção da regra foi de 25,31 pontos em A (20,31 a 30,63) e 24,38 em B (20,00 a 28,75). Perante 128 pedidos ambíguos ou fora de âmbito, a diferença na frequência de decisões indevidas foi de −2,34 pontos em A (−10,16 a 6,25) e −6,25 em B (−15,63 a 3,91). A melhoria na seleção de regras não assegurou deferimento adequado.

### O papel do classificador supervisionado

O E5 multilingue representa a instrução num vetor. O Ridge aprende a categoria em 80 instruções de oito famílias separadas das 32 avaliadas. O cálculo exato é aplicado depois. Com a regra correta fornecida, o cálculo reproduziu as 192 respostas definidas. Por construção, o acerto conjunto assistido coincide com a seleção correta da categoria.

| Leitor seguido de cálculo exato | Acertos | Mudança | Manutenção | Decisões indevidas |
|---|---:|---:|---:|---:|
| E5 + Ridge | 217/320 | 15/32 | 12/32 | 24/128 |
| Regras lexicais | 225/320 | 9/32 | 12/32 | 4/128 |
| Qwen 7B A | 140/320 | 12/32 | 12/32 | 109/128 |
| Qwen 7B B | 142/320 | 11/32 | 13/32 | 105/128 |

O E5 recuperou 109 regras em inglês e 108 em português. Resolveu mais seis pares de mudança do que o controlo lexical, diferença de 18,75 pontos (−6,25 a 43,75). Em itens individuais, ficou 2,50 pontos abaixo (−8,75 a 3,75). Estas comparações exploratórias não estabelecem uma superioridade geral. A regressão foi reconstruída com vetores guardados e reproduziu as 320 categorias anteriores. Oito vetores, selecionados por assinatura nas duas línguas e nos dois conjuntos, foram recalculados com coincidência exata.

Os dois modelos Qwen receberam 194 073 tokens cada. O tempo acumulado de avaliação foi de 3 958 s para o 7B e 200 s para o 0,5B, excluindo o carregamento. Os tempos provêm de execuções separadas na mesma máquina. Não se compara a velocidade do E5 com base em vetores previamente calculados. O estudo descreve estes dois modelos e uma permutação específica. Não isola o efeito causal do número de parâmetros.

[Protocolo](Compare.md) · [Resultados emparelhados](results/comparison.json) · [Contraste E5](results/ridge_pairs.json) · [Diagnóstico adicional](results/review_deltas.json)

## O que explica o ganho do 7B?

Acertos conjuntos por tipo de resposta esperada nas mesmas 320 instruções. Adiar exige acertar também o motivo.

| Modelo e ordem | Aceitar (64) | Rejeitar (128) | Adiar (128) | Total |
|---|---:|---:|---:|---:|
| 0,5B A | 11 | 12 | 8 | 31 |
| 7B A | 31 | 12 | 16 | 59 |
| 0,5B B | 18 | 10 | 8 | 36 |
| 7B B | 30 | 10 | 16 | 56 |

A diferença líquida de 28 acertos em A e 20 em B veio das aceitações corretas e dos motivos de adiamento. Totais iguais de rejeições corretas podem envolver instruções diferentes. Todos os 32 pares de manutenção exigiam duas rejeições. Sem pares de dupla aceitação, o resultado de 0/32 não caracteriza a manutenção em geral.

Na análise exploratória posterior, restringimos a comparação às 108 instruções com duração definida em que o 7B escolheu a regra correta nas duas ordens. As colunas indicam em que ordens o modelo aceitou a afirmação.

| Afirmação | Famílias | Instruções | Ambas | Só A | Só B | Nenhuma |
|---|---:|---:|---:|---:|---:|---:|
| Incorreta | 30 | 73 | 56 | 9 | 8 | 0 |
| Correta | 19 | 35 | 22 | 7 | 6 | 0 |

A concordância repetiu erros mesmo com a regra correta. As famílias podem contribuir para ambas as linhas e incluem instruções relacionadas. Estas frequências condicionais não estimam um viés geral do modelo.

Com cálculo exato, E5 + Ridge recuperou 127/192 regras definidas e acertou 90/128 motivos de adiamento. O controlo lexical obteve 113/192 e 112/128. As decisões indevidas foram 24 e quatro, respetivamente. Adiar pelo motivo errado também perde o acerto conjunto.
