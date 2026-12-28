# VELMA · Consultar tempos em listas e em pares explícitos

**Quando a pergunta forneceu uma amplitude única, o Qwen2.5 7B recuperou o tempo correto em 32/32 séries na entrada e em 32/32 na última leitura na faixa com pares explícitos.** Em listas paralelas acertou 14/32 e 15/32, respetivamente. Quando a pergunta forneceu o índice, a exatidão já estava próxima do máximo nas listas. Pedir ao modelo que identificasse o índice de entrada produziu um resultado diferente, com menos cinco acertos nos pares.

## A mesma série em dois formatos

Na [sexta ronda](../../round6/VELMA/README.md), a consulta por amplitude foi menos precisa na entrada do que no último ponto da visita. Reutilizámos a irmã 0 de D01–D08, com entrada na posição 3 ou 4. Em cada posição comparámos duas e três leituras na faixa fechada. Para reduzir a contagem, substituímos a leitura central por outra exterior após a saída. Mantivemos oito amostras e preservámos a entrada, a última leitura na faixa, a saída e a duração sob retenção. A intervenção também muda o perfil de amplitudes e a posição ordinal do último ponto.

Apresentámos os oito tempos seguidos das oito amplitudes ou agrupámos cada tempo com a amplitude correspondente. Cada número conservou a etiqueta `time` ou `signal`. Os separadores indicavam os grupos. O tokenizador confirmou comprimento idêntico em cada uma das 192 comparações. Cada pergunta foi feita num contexto independente.

| Pedido | Listas /32 | Pares /32 | Ganhos / perdas | Pares menos listas, pontos percentuais |
|---|---:|---:|---:|---:|
| Tempo da entrada pela amplitude | 14 | 32 | 18 / 0 | +56,25 |
| Tempo da entrada pelo índice | 32 | 32 | 0 / 0 | 0 |
| Último tempo na faixa pela amplitude | 15 | 32 | 17 / 0 | +53,13 |
| Último tempo na faixa pelo índice | 31 | 31 | 1 / 1 | 0 |
| Tempo da entrada sem pista | 21 | 28 | 9 / 2 | +21,88 |
| Índice da entrada sem pista | 15 | 10 | 1 / 6 | −15,63 |

**Contraste principal.** Na entrada, o ganho dos pares pela amplitude excedeu o ganho pelo índice em 56,25 pontos, com amplitude de 50,00 a 64,29 ao omitir uma família de cada vez. No último ponto, o contraste foi +53,13 pontos (50,00 a 60,71). O erro absoluto médio pela amplitude caiu de 6,06 s e 11,56 s para zero. A proximidade dos valores é compatível com uma consulta local mais fácil. O teto do controlo por índice impede estimar quanto uma melhoria geral também poderia contribuir.

## O que muda com uma leitura adicional

Nas listas, passar de duas para três leituras na faixa reduziu os acertos pela amplitude de 8 para 6 em 16 entradas e de 10 para 5 em 16 últimos pontos. Nos pares, ambas as consultas permaneceram em 16/16 nas duas contagens. Sem pista, o tempo de entrada passou de 9 para 12 acertos nas listas e manteve 14 nos pares. Nos pares houve um ganho e uma perda, apesar da média constante.

A posição continuou a limitar a identificação do índice. Na posição 3 houve 0/16 acertos em cada formato. Na posição 4 houve 15/16 nas listas e 10/16 nos pares. Já o tempo direto de entrada na posição 3 foi correto em 13/16 séries com pares. Acertar o tempo não exige que um pedido independente de índice seja bem-sucedido.

## A referência também é sensível ao formato

Uma [comparação posterior](prior.py) restringiu as duas rondas às 16 séries numericamente idênticas com três leituras na faixa. Só a alteração da apresentação das listas já acompanhou uma mudança de 4 para 12 acertos no tempo direto de entrada. O modelo devolveu o último tempo na faixa em 12/16 pedidos anteriores e em 0/16 nas novas listas. Em sentido inverso, consultar esse último tempo pela amplitude caiu de 16 para 5 acertos. A versão anterior usava outras etiquetas e delimitadores. A vantagem dos pares aplica-se à comparação emparelhada desta ronda. Não estabelece superioridade sobre qualquer lista.

**Próximo discriminador.** Manter as etiquetas e a extensão, inverter a ordem dentro dos pares e variar a distância entre tempo e amplitude. Introduzir amplitudes repetidas com uma regra explícita de primeira ou última ocorrência. Se a vantagem desaparecer quando a correspondência local deixa de ser única, limitar a conclusão à consulta por coincidência única. As oito famílias já expostas não permitem inferir transferência nem identificar o algoritmo interno.

## Execução local

[Desenho prévio](design.md) · [Reprodução](reproduction.md) · [Respostas e tokens](raw.jsonl) · [Comparações](joint.json) · [Resultados por família](summary.json)

As 384 chamadas produziram inteiros válidos. Foram 58 944 tokens de entrada, 1 065 de saída incluindo terminadores e 261,56 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os três testes passaram, incluindo a reconstrução segundo a segundo da ocupação. A repetição da pontuação reproduziu as três tabelas byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
