# VELMA · Identificar a entrada e consultar o tempo correspondente

**O Qwen2.5 7B Instruct recuperou o tempo de entrada em 56/64 séries quando recebeu o índice correto, em 39/64 quando recebeu a amplitude correspondente e em 13/64 quando teve de localizar a entrada sem pista.** O próprio índice de entrada foi identificado em 23/64 pedidos independentes. Nas mesmas séries, a consulta pela amplitude da última leitura na faixa acertou 61/64 vezes. A dificuldade de associar amplitudes a tempos depende do ponto consultado.

## O que se consegue recuperar com cada pista

Usámos a irmã 0 de D01–D08 da [quinta ronda](../../round5/VELMA/README.md). Em séries de oito leituras, a entrada na fronteira da faixa fechada ocupa a posição 3 ou 4. A última leitura ainda na faixa ocupa a posição 5 ou 6. A saída ocorre na leitura seguinte. Cruzámos dois instantes e duas amplitudes da última leitura na faixa, preservando a entrada, a saída e a duração sob retenção. Cada série originou seis pedidos independentes. As duas amplitudes consultadas aparecem uma única vez na lista do sinal.

| Pedido | Entrada 3, última 5 | Entrada 4, última 6 | Acertos | Erro absoluto médio |
|---|---:|---:|---:|---:|
| Índice da entrada sem pista | 0/32 | 23/32 | 23/64 | 1,05 posições |
| Tempo da entrada sem pista | 10/32 | 3/32 | 13/64 | 22,23 s |
| Tempo da entrada pelo índice | 32/32 | 24/32 | 56/64 | 7,47 s |
| Tempo da entrada pela amplitude | 18/32 | 21/32 | 39/64 | 3,09 s |
| Último tempo na faixa pelo índice | 32/32 | 27/32 | 59/64 | 0,36 s |
| Último tempo na faixa pela amplitude | 32/32 | 29/32 | 61/64 | 0,17 s |

Na posição 3, o contraste foi completo. O modelo nunca identificou corretamente o índice de entrada, mas recuperou todos os tempos quando a pergunta lhe forneceu esse índice. No conjunto, fornecer o índice ganhou 43 acertos e perdeu zero face ao pedido direto (+67,19 pontos percentuais, +62,50 a +75,00 ao omitir uma família). Em 14 séries, o modelo acertou o índice e a consulta com índice fornecido, mas errou o tempo direto. Apenas três séries tiveram as três respostas corretas. As respostas independentes não demonstram uma sequência interna de operações.

**A escolha da métrica altera a comparação.** Para a entrada, fornecer o índice em vez da amplitude ganhou 24 acertos e perdeu sete (+26,56 pontos, +16,07 a +35,71 por omissão). Contudo, a inspeção posterior dos oito erros por índice revelou seis respostas de 90 s, o último tempo da lista. Esses erros explicam a maior distância média ao valor verdadeiro. Para a última leitura na faixa, o índice ganhou um acerto e perdeu três face à amplitude (−3,13 pontos, −5,36 a −1,79). A diferença entre os dois alvos é compatível com efeitos de posição ou com a relação entre o valor pedido e os limites da faixa.

## A resposta de entrada acompanha outro instante?

Na ronda anterior, o tempo de entrada devolvido coincidia frequentemente com o da última leitura na faixa. Ao adiantar essa leitura em 1 s e manter a entrada fixa, **em 15/32 pares a resposta de entrada acompanhou exatamente o último instante nas duas versões**. Em nove pares ficou inalterada e nos oito restantes mudou de outra forma. A repetição de um número invariável não explica aqueles 15 pares. Com o índice ou a amplitude da entrada fornecidos, nenhum par acompanhou o último instante. Quando o próprio último instante era pedido, houve acompanhamento exato em 27/32 pares pelo índice e 29/32 pela amplitude.

Mover a amplitude da última leitura uma unidade para dentro reduziu a seleção desse tempo na pergunta direta de entrada de 20/32 para 18/32. A diferença de −6,25 pontos variou de −14,29 a +3,57 ao omitir uma família. A dependência da fronteira permanece incerta. No pedido de índice de entrada, a seleção do último índice subiu de 10/32 para 16/32. O formato da pergunta altera o padrão de erros.

## Limites e próximo teste

A posição de entrada e a posição final variaram juntas. A alteração do instante também redistribui os dois intervalos adjacentes. A formulação e a informação disponível diferem entre perguntas, embora cada pergunta conserve o comprimento entre variantes. As amplitudes únicas permitem procurar uma correspondência literal. As oito famílias já expostas não permitem estimar transferência.

**Próximo discriminador.** Manter o índice de entrada fixo e variar o número de leituras dentro da visita sem mudar a sua duração. Cruzar a consulta por amplitude com listas paralelas e pares explícitos de tempo e amplitude. Uma recuperação seletiva com pares favoreceria a hipótese de dificuldade de alinhamento. Se o erro acompanhar a posição final mesmo com pares, testar a seleção do limite temporal.

## Execução local

[Desenho prévio](design.md) · [Comandos e reprodução](reproduction.md) · [Respostas e tokens](raw.jsonl) · [Casos](cases.json) · [Respostas conjuntas](joint.json) · [Resultados por família](summary.json)

As 384 chamadas produziram inteiros válidos. Os 32 pedidos repetidos da quinta ronda reproduziram todos os tokens de resposta. Foram 55 872 tokens de entrada, 1 081 de saída incluindo terminadores e 211,26 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os três testes passaram, incluindo a verificação segundo a segundo da ocupação. A pontuação repetida reproduziu as três tabelas byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
