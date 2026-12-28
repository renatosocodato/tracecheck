# LIMEN · Cinco limiares irregulares podem exigir seis janelas

Na [sexta ronda](../../round6/bound/README.md), cinco opções bastavam para cinco limiares uniformemente centrados. A prova geral deixava uma opção adicional quando os espaçamentos variavam. **Essa sexta opção é necessária no pior caso com cinco limiares irregulares.** A política continua a fazer apenas duas consultas distintas de custo unitário por percurso.

![Custo das cinco continuações possíveis](result.svg)

## Um sinal e seis janelas contíguas

Divida o sinal em doze intervalos A a L. A velocidade máxima é 2 unidades/s, a faixa fechada é [3,6] e os treze nós têm amplitude 19/6. As durações em segundos são os seguintes numeradores divididos por 6.

| A | B | C | D | E | F | G | H | I | J | K | L |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 12 | 3 | 2 | 5 | 13 | 15 | 14 | 2 | 1 | 1 | 1 | 4 |

É preciso pelo menos 1/12 s para atingir a fronteira inferior a partir de cada nó. A [construção por excursões](../../runs/LIMEN/README.md) permite todas as residências entre 1/6 s e a duração de cada intervalo. O total admissível vai de 2 a 73/6 s. Os limiares físicos são **39, 67, 105, 131 e 145 divididos por 12**, em segundos. A origem conhecida é 1/3 s. Uma resposta i significa residência na célula fechada [i + 1/3, i + 4/3] s. Ambas as respostas são admissíveis na fronteira.

A primeira janela é ABCDE. A tabela mostra o máximo de limiares indecidíveis depois da segunda leitura. Cada coluna é uma possível segunda janela.

| Índice inicial | BCDEFG | EFGH | EFGHIJK | CDEFGHI | DEFGHIJ |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 | 1 | 1 |
| 1 | 1 | 2 | 2 | 2 | 2 |
| 2 | 2 | 1 | 2 | 2 | 2 |
| 3 | 2 | 2 | 1 | 2 | 2 |
| 4 | 2 | 2 | 2 | 1 | 2 |
| 5 | 2 | 2 | 2 | 2 | 1 |

Cada leitura de 1 a 5 obriga a uma continuação diferente para garantir quatro decisões. Qualquer outra janela inicial deixa duas indecisões no pior caso, mesmo no catálogo completo. Restringir as opções nunca pode melhorar esse custo. Assim, remover qualquer janela elimina a garantia de quatro decisões. A melhor dupla fixa garante três.

## Verificação do limite

Para cada par de janelas, subtraia as residências mínimas. Sejam a, b, c e d as larguras das partes exclusiva da primeira, exclusiva da segunda, partilhada e exterior. Para células com limites inferiores p e q já transladados e largura 1, a parte comum varia de l = max(0,p−a,q−b) a u = min(c,p+1,q+1). Se l > u, o par é impossível. Caso contrário, o total acima do mínimo tem extremos

```
L = max(l, p, q, p+q−u)
U = d + min(u+a+b, p+1+b, q+1+a, p+q+2−l).
```

Para obter L, minimize h + max(0,p−h) + max(0,q−h) entre l e u. A função decresce até ao menor dos dois cortes, mantém-se constante até ao maior e depois cresce. O argumento para U é simétrico. Somam-se 2 s aos extremos para comparar com os limiares físicos. A folha deixa uma afirmação indecidível quando o limiar é estritamente maior que o mínimo e não excede o máximo.

[run.py](run.py) enumerou os 57 subconjuntos de pelo menos duas opções, reotimizando a primeira escolha e todas as continuações. O [certificado](certificate.json) contém as 458 folhas do catálogo completo, os custos condicionais e os ótimos. Um segundo método calculou as mesmas folhas por [diferenças de somas acumuladas](../../round4/LIMEN/run.py). Os tempos do certificado e das tabelas estão em unidades de 1/600 s.

Para cinco limiares, a [contagem por blocos ativos](../../round6/bound/README.md) dá no máximo 5−r+2 opções para custo ótimo r entre 1 e 4. Nos casos triviais bastam duas. Portanto, seis é também um limite superior. A construção não determina se m+1 é necessário para todos os outros valores de m.

## Sensibilidade à calibração e aos limiares

- À origem de 1/3 s, cada limiar dista pelo menos 1/12 s de todos os extremos das folhas. Qualquer deslocamento individual ou simultâneo de módulo estritamente inferior a 1/12 s preserva a tabela.
- Com os limiares irregulares fixos, [variar a origem](phase.csv) em [0,1) s exige seis opções exatamente em [7/24, 3/8) s. Em [5/24, 1/4) s, quatro opções bastam e são necessárias. No resto do período uma dupla fixa é ótima. No controlo com os cinco limiares nos centros de partes iguais do mesmo domínio, bastam duas opções em todo o período para este sinal e catálogo.
- Estes intervalos são exatos. As fronteiras de viabilidade e de comparação dos extremos com cada limiar provêm de expressões afins de declive inteiro entre −2 e 2. Os termos constantes são múltiplos de 10 unidades de 1/600 s, incluindo os limiares uniformes. Portanto, as mudanças só podem ocorrer em múltiplos de cinco unidades. A tabela testa cada fronteira e pontos interiores por amostragem de uma em uma unidade.
- I, J e K tinham residência fixa. Ao [prolongar os três intervalos](sensitivity.csv) em 1/60 s cada, mantendo a origem e os limiares físicos, as seis opções continuam necessárias. Com 1/30 s cada, a vantagem desaparece. São perturbações discretas.

## Como surgiu o exemplo

A procura exploratória [probe.cpp](probe.cpp) procura leituras que exijam continuações diferentes usando o critério de corte anterior. As [contagens](search_counts.txt) indicam limiares, unidades por célula, configurações que atingiram o filtro de grupos e candidatos guardados. A procura para após três candidatos por condição ou esgotado o orçamento. Os [candidatos](candidates.txt) descrevem opções locais. Cada linha contém m, resolução, larguras da primeira janela e do complemento, fase, limiares, leituras privadas e máscaras de cobertura com parâmetros c, d e fase da segunda janela. O filtro não garante um sinal físico comum nem exclui outra primeira janela.

A primeira solução local de cinco limiares com seis unidades por célula motivou a construção acima. Escolhemos intervalos contíguos que realizam as fases por translação dos mínimos e recuámos cada limiar meia unidade da malha inicial para evitar coincidência com extremos e manter o último limiar no interior. A procura e as perturbações são exploratórias. A demonstração depende do exemplo explícito e da contagem anterior.

```sh
c++ -O3 -std=c++17 probe.cpp -o probe
./probe > novos.txt 2> contagens.txt
diff candidates.txt novos.txt
diff search_counts.txt contagens.txt
python3.12 -B run.py
```
