# LIMEN · O que acontece ao acrescentar uma janela?

Na [segunda ronda](../../round2/coverage/README.md), 192 conjuntos de três janelas permitiam garantir mais uma decisão adaptando a segunda consulta. A vantagem poderia surgir também por cooperação entre quatro ou mais janelas, sem nenhum trio suficiente. Para distinguir estas possibilidades, mantivemos cada série e a origem de quantização e enumerámos todos os subconjuntos de pelo menos duas janelas.

| Janelas disponíveis | Casos | Vantagem adaptativa |
|---:|---:|---:|
| 2 | 108 864 | 0 |
| 3 | 181 440 | 192 |
| 4 | 181 440 | 330 |
| 5 | 108 864 | 182 |
| 6 | 36 288 | 44 |
| 7 | 5 184 | 0 |

Em cada um dos 748 casos distribuídos por 118 configurações, houve um trio com os mesmos dois custos ótimos. O número máximo de limiares indecidíveis passou de três para dois em 628 casos e de quatro para três nos restantes 120. Os trios mínimos combinam duas janelas duplas sobrepostas com uma janela simples. A contagem para B+BC+CD e C+AB+BC foi 46 cada, para D+BC+CD e A+AB+BC foi 45 cada e para A+BC+CD e D+AB+BC foi cinco cada. Nenhum conjunto com vantagem continha simultaneamente AB e CD.

## Uma nova opção pode fechar a diferença

Das 2 166 adições possíveis a um conjunto com vantagem, 1 046 mantiveram ambos os custos. Em 968 a política fixa resolveu mais um limiar sem mudança da adaptativa. Nas outras 152, a fixa resolveu mais dois e a adaptativa mais um. Assim, **a igualdade reapareceu em 1 120 adições**. Com durações 1, 1, 2 e 3 s, nós 3, 3, 3, 3 e 4 e origem 0,5 s, D+BC+CD dá custos 3 e 2. Adicionar C mantém os dois valores. Adicionar A, B ou AB produz 2 e 2.

Uma nova dupla fixa tem de alcançar pelo menos o desempenho adaptativo anterior para fechar a diferença, pois a política adaptativa pode ignorar a janela adicional. Nesta malha isso bastou. Fora dela, pode existir uma nova política adaptativa ainda melhor. O [critério por respostas](../LIMEN/README.md) permite testar essa possibilidade. Um caso com vantagem que exija quatro janelas, por exemplo com cinco intervalos e janelas mais longas, refutaria a suficiência geral dos trios.

## Reprodução

Usámos a [mesma função de risco](../../round2/coverage/four.py) e as [5 184 configurações](../../round2/coverage/triples.csv) de quatro intervalos A a D. As durações variam de 1 a 3 s, os nós entre 3 e 4, a faixa é [3,6] e a velocidade máxima é 2 unidades/s. Cada consulta mede uma duração numa das janelas A, B, C, D, AB, BC e CD, em células fechadas de 1 s com origem 0 ou 0,5 s. Os limiares ficam a 10, 30, 50, 70 e 90% da extensão admissível. Duas consultas distintas têm custo unitário. As 622 080 comparações partilham sinais e descrevem uma enumeração finita.

Executar nesta pasta com Python 3.12. [run.py](run.py) regenera [os custos fixa:adaptativa](scores.csv), compara todos os trios com a segunda ronda e grava [os casos com vantagem](gains.csv). [structure.py](structure.py) verifica a suficiência dos trios e as mudanças ao acrescentar uma janela.

```sh
python3.12 -B run.py
python3.12 -B structure.py
```
