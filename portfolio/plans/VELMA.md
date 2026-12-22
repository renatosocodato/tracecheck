# VELMA — Verdict Evaluation in Language Models for Arithmetic

*Nature Machine Intelligence* · Plano científico · [Artigo 1 do portefólio](../README.md#p1) · TraceCheck `4503740`

![O cálculo exato aumenta os pares completos de 1 para 71 e de 0 para 66 em 96.](figures/VELMA.svg)

## Quando é possível acertar sem calcular?

Na [série F01](../../pairs/panels.json), decorreram 30 s entre a primeira e a última leitura na faixa. Manter a última leitura até à amostra seguinte acrescenta 4 s. Perante a instrução inglesa de retenção, o Qwen2.5 Instruct 7B escolheu a regra correta e aceitou tanto 30 como 34 s nas duas ordens do menu. Nos [resultados originais](../../pairs/Resultados.md), entre os 57 pares com regra correta nas quatro respostas, 46 reproduziram esta dupla aceitação em ambas as ordens.

O [protocolo](../../pairs/protocol.md) exige regra e veredicto corretos nas duas alegações, apresentadas separadamente. Ao conservar a regra escolhida em cada resposta e substituir o veredicto por cálculo exato, a [reanálise exploratória](../README.md#evidência-que-muda-a-escolha) encontrou os seguintes efeitos.

| Menu | Pares completos em 96 | Ganho em pontos percentuais (intervalo de 95%) | Falsas aceitações após cálculo |
|---|---:|---:|---:|
| A | 1 → 71 | +72,92 (63,54 a 81,25) | 15/96 |
| B | 0 → 66 | +68,75 (59,38 a 77,08) | 20/96 |

A distribuição exata de reamostragem emparelhada descreve a sensibilidade à composição de 16 famílias construídas. Cada série contém uma visita à faixa, três regras e duas línguas. O contraste original de dimensão do modelo foi muito menor. Em A, a vantagem de 1,04 pontos sobre o 0.5B desapareceu ao retirar F16.

## Três explicações que o teste deve separar

**Dificuldade de cálculo.** O ganho ao substituir o veredicto sugere que o modelo pode reconhecer a convenção sem conseguir obter a duração. Se esta explicação dominar, fornecer a regra deverá deixar erros na produção livre do número, sobretudo quando há várias visitas. Uma produção numérica exata acompanhada de aceitação indiscriminada enfraqueceria esta leitura.

**Tendência para aceitar.** As 46 duplas aceitações sugerem que apresentar uma alegação pode alterar a decisão. Se inverter a pergunta ou permutar as opções inverter o erro mantendo a quantidade fixa, o efeito dependerá da apresentação. Se a assimetria persistir nas duas polaridades, a posição da opção será insuficiente para a explicar.

**O próprio teste pode dispensar a operação que pretende medir.** Conhecendo a regra, o [atalho estrutural](../check.py) identifica se ela pede a duração menor L. Caso contrário, aceita qualquer número diferente de L. Acertou 96/96 verificações sem duplicar traduções, mas aceitou L + 1 s, sempre falso, em 11/16 casos de retenção, 11/16 de interpolação e 0/16 de extremos ambos na faixa. Estes 22/48 erros pertencem ao atalho. Nenhum modelo respondeu a esses itens. O contraexemplo exclui a necessidade de calcular a duração maior para passar o teste original. Resta descobrir que estratégias a avaliação consegue distinguir.

## Experiência proposta

Construir 160 famílias independentes de séries sintéticas, 32 para desenvolvimento e 128 reservadas. Cada família terá duas séries irmãs com uma ou várias visitas, e duas grandezas sobre as mesmas amostras. Medir a duração na faixa e a integral do sinal, esta última por retângulos à esquerda, à direita ou trapézios. Usar aritmética racional e verificar as respostas com duas implementações independentes.

**Primeira comparação.** Para a retenção numa visita única, fixar L e variar o instante de saída de modo que L + 1 s seja verdadeiro numa irmã e falso na outra. Trocar os papéis dos dois valores entre séries. Assim, rejeitar sempre o desvio também custa um acerto. Incluir valores interiores quando três convenções divergem e conservar casos com extremos concordantes como controlo. Equilibrar magnitude, precisão, frequência, sinal do desvio e posição por regra. Antes de consultar modelos, comparar o atalho com a referência. Se coincidirem, redesenhar apenas no desenvolvimento. Se divergirem, avançar para os modelos. Sem suporte comum, retirar a atribuição à posição relativa e descrever os casos acessíveis.

Cruzar regra fornecida ou inferida com português e inglês, Qwen2.5 7B e Llama 3.1 8B Instruct. Fixar versões, instruções, descodificação, exclusões, margens e código antes de gerar o teste selado. Reservar geradores de trajetórias e moldes linguísticos distintos dos usados em desenvolvimento. Manter irmãs, traduções, grandezas e formatos juntos. Se houver ascendência comum entre famílias, agrupá-las pela origem. Sem origens independentes inéditas, encerrar a confirmação.

**Orçamento máximo.** 160 famílias × 2 séries × 2 grandezas × 3 regras × 2 línguas × 2 condições de regra × 2 modelos = 15 360 combinações. Por combinação, apresentar dois valores em dois menus e duas polaridades, depois pedir uma estimativa livre e um programa sem revelar os candidatos. Total de 153 600 chamadas, incluindo desenvolvimento, sem repetições, até 256 tokens de saída por chamada e 15 360 execuções isoladas de até 2 s. Aplicar os mesmos limites por modelo e registar custo e latência por par.

Comparar cada veredicto direto com a execução exata da mesma regra escolhida. Comparar também número livre e programa gerado após converter ambos em veredictos por igualdade exata. Nestes formatos sem candidato, exigir também o identificador da regra e usar uma resposta para julgar os dois valores. Nas chamadas diretas, registar a regra separadamente por valor. Reportar a diferença de informação disponível entre formatos. Restringir o atalho original às séries de visita única do seu domínio. Para as demais, usar como rival barato uma tabela de frequências por regra, precisão e valor, construída apenas no desenvolvimento. Aplicar o rival disponível, uma regra de aceitação constante e a referência ao mesmo identificador de regra em cada comparação. Reservar a regra verdadeira para a condição fornecida e para pontuar. Contar abstenções, programas inválidos e tempos excedidos como erros.

## Estimativa e decisão

Estimar primeiro o ganho emparelhado em pares completos por família, com pesos iguais por regra e língua. Mostrar falsas aceitações e rejeições por 100 alegações de cada classe, transições individuais e exatidão numérica. Usar 10 000 reamostragens conjuntas por origem, intervalos percentis de 95% e omissão sucessiva de cada origem. Verificar se o avaliador recupera cinco erros introduzidos por 100 pares e preserva respostas sob permutação equivalente.

Propor cinco pontos como margem prática, um par em vinte. Com a regra fornecida, o executor correto atinge o teto por construção. Esse contraste mede a distância ao teto. Para avaliar o sistema completo, exigir limite inferior acima dessa margem com regra inferida em cada uma das quatro combinações de grandeza e linhagem para sustentar transferência entre as duas grandezas. Aplicar intervalos simultâneos por máximos dos desvios absolutos das quatro estimativas em cada reamostragem. Se algum limite superior ficar abaixo da margem, rejeitar a transferência útil conjunta. Um intervalo contido em ±5 pontos com controlos sensíveis delimita o ganho nesse regime. Uma inversão entre formatos restringe a conclusão ao formato. Se o intervalo atravessar a margem, publicar a incerteza e reservar novas origens antes de rever a hipótese. Mesmo com transferência, o algoritmo interno permanece em aberto.

## Figuras e fronteira editorial

1. **Contraexemplo.** A, sinal de F01 por tempo (s). B, decisão por valor (30, 31, 34 s), distinguindo respostas observadas e calculadas.
2. **Execução externa.** A, ganho por família em pontos, menus A e B. B, pares ganhos e perdidos por regra.
3. **Discriminação.** A, falsas aceitações versus falsas rejeições por método. B, ganho por número de visitas, separado por formato, grandeza e linhagem.

VELMA avalia a validade do teste sob convenções definidas. A reconstrução temporal, a aprendizagem da abstenção, a descoberta de séries e o esclarecimento humano pertencem aos [artigos 2–5](../README.md#p2). Sem transferência, conservar o estudo técnico da vulnerabilidade.
