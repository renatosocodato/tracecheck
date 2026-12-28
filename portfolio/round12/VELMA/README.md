# VELMA · A posição altera o efeito de inverter as ocorrências

**A penalização adicional por inverter a amplitude pedida concentrou-se nas posições 3 e 5, tanto para A como para B.** Há uma ressalva decisiva. Depois de inverter as ocorrências pedidas, o Qwen2.5 7B acertou apenas 1/16 pares em cada conjunto de posições. A assimetria surgiu nas respostas cronológicas e na consulta da outra amplitude perante a mesma inversão.

## O que mudou dentro de cada família

Na [ronda 11](../../round11/VELMA/README.md), A ocupava as posições 3 e 5 em seis das oito famílias. Trocámos A e B nas quatro posições centrais de cada série, mantendo tempos, faixa, ordem física dos registos e formato. A designa um valor na fronteira da faixa e B o ponto médio. Os valores numéricos variam entre famílias. Em cada pedido emparelhado, o novo valor consultado ocupa os mesmos lugares e exige o mesmo tempo correto que o pedido anterior.

Usámos as 128 respostas anteriores e 128 novas. Cada par exige acertar *earliest* e *latest* em pedidos separados. Só na nova atribuição, os acertos foram 10/16 em ordem cronológica, 0/16 ao inverter a amplitude pedida, 7/16 ao inverter a outra e 2/16 ao inverter ambas. Dos 16 pares com inversão apenas da amplitude pedida, oito repetiram a mesma ocorrência e oito incluíram uma resposta fora dos dois alvos. Nenhum inverteu completamente as duas respostas.

## A mesma inversão, duas consultas

Cada linha reúne as oito famílias, com uma observação por família para aquela combinação de amplitude e posição. As setas comparam a ordem cronológica com a inversão indicada. O contraste D subtrai a mudança na consulta da outra amplitude à mudança na consulta da amplitude invertida. Um valor negativo indica uma perda adicional quando a pergunta incide nos registos invertidos.

| Amplitude invertida | Posições | Consulta da invertida | Consulta da outra | D em pontos percentuais |
|---|---|---:|---:|---:|
| A | 3 e 5 | 6 → 1 | 4 → 7 | −100,00 |
| B | 3 e 5 | 7 → 0 | 3 → 2 | −75,00 |
| A | 4 e 6 | 3 → 0 | 7 → 3 | +12,50 |
| B | 4 e 6 | 4 → 1 | 6 → 3 | 0,00 |

**Posição.** Com igual peso para A e B, D foi −87,50 pontos nas posições 3 e 5 e +6,25 nas posições 4 e 6. A diferença emparelhada foi −93,75 pontos, variando de −107,14 a −71,43 ao omitir uma família. É uma diferença entre contrastes, que pode exceder 100 pontos em magnitude. Cinco famílias contribuíram na direção negativa e três tiveram contraste de posição nulo.

A decomposição mostra porquê. Nas posições 3 e 5, a consulta da amplitude invertida passou de 13 para 1 acerto em 16, enquanto a consulta da outra passou de 7 para 9. Nas posições 4 e 6, ambas perderam acertos, de 7 para 1 e de 13 para 6. O desempenho próximo do mínimo após inversão impede concluir que uma posição preserva melhor a leitura dos próprios alvos invertidos.

**Identidade.** A diferença média de D entre A e B foi −6,25 pontos, com amplitude de −21,43 a +7,14 por omissão. O contraste A menos B mudou de −25,00 pontos em 3 e 5 para +12,50 em 4 e 6. A interação foi −37,50 pontos (−71,43 a −14,29). A média pequena não estabelece invariância à identidade.

| Família | D de A em 3–5 | D de A em 4–6 | D de B em 3–5 | D de B em 4–6 |
|---|---:|---:|---:|---:|
| D01 | 0 | −1 | −1 | 0 |
| D02 | −1 | 0 | 0 | +1 |
| D03 | −2 | 0 | −1 | 0 |
| D04 | −1 | +1 | −1 | 0 |
| D05 | −2 | +1 | −1 | +1 |
| D06 | −1 | 0 | −1 | 0 |
| D07 | 0 | 0 | 0 | −1 |
| D08 | 0 | 0 | −1 | −1 |

A tabela familiar apresenta diferenças em unidades de acerto, de −2 a +2. As amplitudes por omissão medem sensibilidade à composição destas oito famílias de diagnóstico. Sete foram originalmente selecionadas por um erro de 10 s. As atribuições provêm de rondas diferentes. A troca modifica também a amplitude vizinha e mantém A na fronteira. O desenho não separa o valor numérico dessa relação com a faixa nem identifica o algoritmo interno.

**Próximo discriminador.** Manter as duas amplitudes e deslocar os limites da faixa para que ambas fiquem no interior, sem alterar a ocupação. Separar o acerto de cada pergunta temporal e incluir uma consulta com a ocorrência indicada pelo índice. Isso permitirá verificar se a assimetria persiste quando a leitura dos alvos sai do piso e se depende de coincidir com a fronteira.

## Execução local

[Desenho prévio](design.md) · [Reprodução offline](reproduction.md) · [Respostas e tokens](raw.jsonl) · [Casos novos](cases.json) · [Pares das duas rondas](joint.json) · [Resultados por família](summary.json)

As 128 chamadas novas produziram inteiros válidos. Foram 24 320 tokens de entrada, 384 de saída incluindo terminadores e 92,78 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os cinco testes passaram. O alinhamento confirmou os 128 pares de enunciados entre rondas. A repetição da pontuação reproduziu as três tabelas byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
