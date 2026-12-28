# LIMEN · Três limiares e quatro janelas

**Com três limiares, quatro opções podem ser indispensáveis se e só se H > 3.** A duração H está em larguras de célula. Três é o ínfimo, sem mínimo atingido. No ponto H = 3 bastam três opções. A [décima ronda](../../round10/joint/README.md) tinha excluído quatro apenas até H = 2.

O enunciado mantém a caixa de residências independentes, o catálogo finito de janelas contíguas de soma, a grelha conhecida de células fechadas e duas consultas adaptativas distintas de igual custo. A política determinista minimiza o número máximo de perguntas «total ≥ limiar» indecidíveis. A construção permite resoluções arbitrariamente finas e escolhe a origem comum. O [teste de erro de calibração](../LIMEN/README.md) usa outro contrato.

![Custo de cada continuação nas três leituras](result.svg)

## A fronteira decisiva também separa o par vizinho

Na prova anterior, exigir m+1 opções implica custo um, m grupos de respostas e um par central s,t que é o único ativo nas duas células [b−1,b] e [b,b+1]. Subtraídos os mínimos, X tem extensão W e o exterior tem extensão Z. Temos W ≥ m−2 e b < s < t ≤ b+Z. Cada uma dessas duas leituras exige uma continuação que falha na outra. Para m ≥ 3 existe ainda um grupo vizinho à esquerda ou à direita.

Escreva a,c,d para as extensões exclusivas de X, comuns a X e Y e exteriores a ambas. Pelo [critério de corte](../../round6/bound/README.md), na leitura [p,p+1] de X uma fronteira q de Y separa um par ativo u,v se

    min(u,u−p+c) ≤ q < max(v−d−a,v−d−p−1).

Suponha t−s ≤ 2. Mostramos que uma continuação central serve também no grupo vizinho, poupando uma opção.

- **Vizinho à esquerda.** A continuação da célula esquerda falha na direita, logo precisa de um corte dependente da esquerda, s ≤ q < t−d−b. Na última leitura do grupo anterior, p ≤ b−2. O par anterior u,s satisfaz u ≤ b−1 porque já saiu de atividade na célula central esquerda. A fronteira q−1 é maior que u e menor que s−d−b+1 ≤ s−d−p−1. Se s,t ainda estiver ativo, o próprio q continua a servir.
- **Vizinho à direita.** O corte da célula direita satisfaz s−b+c ≤ q < t−d−a. Na primeira leitura do próximo grupo, p ≥ b+1. O par t,v só entra depois da célula direita, pelo que v > b+1+Z ≥ t+1. A fronteira q+1 satisfaz q+1 ≥ t−p+c e q+1 < v−d−a. Se s,t ainda estiver ativo, q continua a servir.

Os índices ativos são consecutivos e monótonos, de modo que nessas leituras só há os dois pares indicados. A regra de reutilização da sexta ronda estende a escolha ao grupo vizinho inteiro. A contradição dá **Z > t−s > 2**. Para m=3, W ≥ 1 implica H ≥ W+Z > 3. Para m=4 o mesmo argumento melhora a condição necessária para H > 4, sem provar suficiência.

## Uma família que se aproxima de três por cima

Escolha N inteiro ≥ 16. Cada passo dura 1/N s e a célula mede N passos. A origem comum é 12 passos. Use a faixa [3,6], velocidade máxima 2 e todos os nós em 3+1/N. São 21 intervalos A a U com mínimo de residência de um passo cada. As durações em passos são

    A…H     I      J     K      L…P     Q     R…T     U
    8×1     N+10   5     N+12   5×1     2     3×1     N+1

A duração total é 3+46/N. Some 21 aos limiares normalizados 1, N+5, 3N+9. X cobre A…J. As três continuações F, L, R cobrem J…T, J…P, J…M, respetivamente. Após subtração dos mínimos, X tem fronteiras 2 e N+2 no seu domínio [0,N+13]. O exterior mede 2N+12. As fases de F, L, R são 1, 5, 8 módulo N.

Na primeira célula só o primeiro par está ativo. Nas outras duas só o segundo par está ativo. Para cada combinação a tabela dá o intervalo de cortes úteis, fechado à esquerda e aberto à direita. A negrito está a única coluna cuja fase admite uma fronteira.

| Resposta de X | F | L | R |
|---|---|---|---|
| [0,2] | **[1,3)** | [1,2) | [1,2) |
| [2,N+2] | [N+5,N+7) | **[N+5,N+6)** | [N+5,N+6) |
| [N+2,N+13] | [7,N) | [7,N−1) | **[7,N−1)** |

Começar por L ou R e receber a célula que contém zero deixa o primeiro par indecidível após a primeira resposta de X. Com outra continuação em vez de X, fixar todas as variáveis exceto I no mínimo ainda permite variar o total de 0 a N+9. Começar por F e receber [N+1,2N+1] falha com a segunda resposta de X. De facto, na escala normalizada J = 4, K = N−3, Q = 0, I = U = 0 dá total N+1, e J = 4, K = N+11, Q = 0, I = N−2, U = N dá 3N+13. Ambas as configurações cabem nas mesmas células de X e F. Para qualquer outra segunda janela fixe J+K = N+2 e Q = 0. I e U somam livremente de 0 a 2N+9 e atravessam o segundo par. Assim retirar qualquer opção impede o custo um.

Para H > 3 escolha N suficientemente grande e preencha o tempo restante com intervalos de duração no máximo 1/N s, mantendo os nós e acrescentando a residência determinista aos limiares. As janelas não mudam. O limite superior de quatro vem da [oitava ronda](../../round8/limit/README.md).

## Verificação

O [desenho inicial](DESIGN.md) precedeu a procura. A [reconstrução por somas acumuladas](run.py) reotimiza todas as ordens e remoções em [sete escalas](physical.csv), até H = 3,000046. O [teste local](neighbors.py) enumera vértices inteiros de caixas com células de 2 a 4 passos, contando ambos os índices nas fronteiras. Os extremos são exatos pela integralidade das restrições de duas somas. Para cada continuação exclusiva compara o par vizinho mais restritivo na célula adjacente, quando ativo. Em [120 comparações](neighbors.csv), 36 tinham amplitude central exatamente igual a duas células e todas admitiram reutilização. As 22 impossibilidades de reutilização ocorreram acima de duas células. São verificações locais, sem interpretação de frequência.

Executar nesta pasta com Python 3.12.

```sh
python3.12 -B run.py
python3.12 -B neighbors.py
```

O próximo caso é m=4. Para atingir o ínfimo quatro seria preciso impedir a reutilização simultaneamente à esquerda e à direita numa mesma realização física.
