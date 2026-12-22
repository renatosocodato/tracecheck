# LIMEN · Quando a adaptação ajuda com os limiares originais

A primeira comparação com três intervalos não separou as políticas sob limiares regularmente espaçados. Aqui mantivemos os limiares a 10, 30, 50, 70 e 90% da extensão admissível e acrescentámos um quarto intervalo. Encontrámos um caso em que adaptar a segunda medição garante **três decisões em cinco**, contra duas para a melhor dupla fixa.

## O que mudou

As janelas possíveis são A, B, C, D, AB, BC e CD. Cada letra representa um intervalo consecutivo. Mantivemos duas consultas de custo unitário, a faixa fechada [3,6], o limite de velocidade de duas unidades/s, amplitudes nodais em {3,4} e ambas as grelhas do [estudo de três intervalos](../LIMEN/README.md).

1. Com durações individuais de 1 ou 2 s, comparámos o catálogo completo com a remoção de uma janela de cada vez. Houve igualdade entre os ótimos adaptativo e fixo em todas as 1 024 configurações com origem de grelha incluída, para cada um dos oito catálogos. Remover AB piorou o ótimo em 445 configurações. O mesmo ocorreu removendo CD. Assim, perder cobertura pode piorar o resultado sem favorecer a adaptação.
2. Após esta igualdade, uma busca exploratória por conjuntos de janelas revelou o caso abaixo. Enumerámos então os 35 catálogos de três janelas com durações de 1, 2 ou 3 s. Houve 192 ganhos de uma decisão em 181 440 comparações. A origem zero deu 48 e a origem 0,5 s deu 144. Nenhum ganho apareceu na parte com durações de até 2 s. A mudança simultânea de duração e catálogo não permite atribuir o efeito a um só fator. As contagens descrevem a malha enumerada.

## Um exemplo verificável

Durações (1, 1, 2, 3) s, nós (3, 3, 3, 3, 4), origem 0,5 s, catálogo {D, BC, CD}. O tempo total na faixa pode variar de 0,5 a 7 s. Os limiares são 1,15, 2,45, 3,75, 5,05 e 6,35 s. A célula i cobre [i + 0,5, i + 1,5] s, incluindo ambas as extremidades. Perguntamos primeiro pela residência no intervalo D.

| Índice recebido | −1 | 0 | 1 | 2 |
|---|---:|---:|---:|---:|
| Indecisões máximas ao consultar BC | 2 | 3 | 2 | 2 |
| Indecisões máximas ao consultar CD | 2 | 2 | 3 | 3 |

Consultar CD se o índice for zero e BC caso contrário deixa no máximo duas indecisões. Nenhuma política pode garantir menos. Para D e BC há uma resposta conjunta (0,0) compatível com totais de 1 a 4 s. Para D e CD, ou BC e CD, a resposta (1,3) admite de 3,5 a 6,5 s. São três limiares indecidíveis em cada par fixo. O [certificado](witness.json) inclui todos os ramos, os limites contínuos e o custo por primeira janela. Confirmámos os extremos por caminhos mínimos entre somas prefixas e o ótimo por enumeração direta das políticas. A [construção por intervalos](../../runs/LIMEN/README.md) realiza qualquer duração admissível, incluindo os extremos.

## Sensibilidade dos dois exemplos

Variámos cada limiar em −0,1, 0 ou +0,1 s de forma independente, preservando as consultas, os nós e a grelha. A vantagem manteve-se em **62 de 243** combinações no exemplo de três intervalos com limiares irregulares e **108 de 243** neste exemplo de quatro intervalos. Contamos a configuração original em cada conjunto. Nos outros casos os ótimos coincidiram. Não são probabilidades de sucesso. A utilidade da adaptação depende da localização dos limiares dentro das regiões de incerteza.

Executar na ordem indicada, com Python 3.12 e biblioteca padrão. Os dois primeiros programas consumiram cerca de 1,4 e 14,7 s de CPU na execução integrada. Não foram geradas famílias de confirmação.

- [four.py](four.py) recria [four.csv](four.csv). Cada sufixo indica a janela removida, exceto full.
- [triples.py](triples.py) recria [triples.csv](triples.csv) e o certificado. Cada linha lista as vitórias como catálogo, custo fixo e custo adaptativo. As restantes comparações são empates.
- [perturb.py](perturb.py) recria [perturb.csv](perturb.csv). Os deslocamentos são dados em décimos de segundo e o cálculo usa unidades inteiras de 0,05 s.
