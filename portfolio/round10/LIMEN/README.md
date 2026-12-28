# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Quanto tempo é preciso resolver para preservar o catálogo?

**Na família alinhada desta ronda, são necessários e suficientes 3n + 6 passos na parte do horizonte que excede n − 1 segundos**, com n = ⌈H⌉ e m = n + 2 limiares. A política mede duas janelas e precisa de ter as m disponíveis para garantir no máximo uma afirmação indecidível. A [construção anterior](../../round9/horizon/README.md) alinha todos os seus tempos originais pela primeira vez em 8n + 17 passos. A nova construção altera a posição dos limiares e dos nós, preservando H e m.

Por exemplo, para H = 5,01 s e m = 8, bastam 24 passos nos últimos 0,01 s, ou Δ = 1/2400 s. Com 23 passos a família alinhada deixa duas afirmações indecidíveis no pior caso e uma dupla fixa já atinge esse ótimo. **O limite é desta família.** Outras posições dos nós, dos limiares e das janelas permanecem possíveis.

## Desenho e resultados

O [desenho prévio](DESIGN.md) fixou H = n − 1 + 1/d, com n de 1 a 6 e d em {1, 2, 100}. Em cada comparação fixámos também m = n + 2, a largura de célula em 1 s e Δ = 1/(dk) s. O inteiro k conta os passos na folga de H. Variámos k de 1 a 8n + 17, acrescentando o dobro e o quádruplo deste último valor. A trajetória continua contínua, com faixa fechada [3,6] e velocidade máxima 2. A grelha restringe os tempos programáveis. As durações de residência podem assumir valores entre pontos da grelha.

Comparámos arredondar os instantes cumulativos interiores, arredondar também os limiares físicos e a origem do sensor, e reconstruir a instância na grelha. Nos dois arredondamentos mantivemos as amplitudes originais e recalculámos a residência admissível de cada intervalo. Quando um intervalo terminal cresce para além de h, pode deixar de permanecer sempre na faixa. Excluímos geometrias impossíveis e limiares repetidos ou exteriores. As duas regras de desempate coincidiram porque 8n + 17 é ímpar e as coordenadas em passos não atingem meios inteiros.

| Construção | Válidas em 846 | Uma indecisão e m janelas necessárias | Duas indecisões e duas janelas suficientes | Perdas de k para k + 1 |
|---|---:|---:|---:|---:|
| Arredondar só os instantes | 516 | 342 | 174 | 33 |
| Arredondar também limiares e origem | 516 | 90 | 426 | 36 |
| Reconstruir na grelha | 585 | 567 | 18 | 0 |

Cada linha conta uma vez cada configuração. Nos dois métodos de arredondamento, as 330 exclusões por método incluem pelo menos um intervalo colapsado. Na reconstrução há 261 configurações inválidas. As contagens descrevem esta enumeração, sem interpretação probabilística. Refinar de k para k + 1 muda o alinhamento. Por exemplo, com n = 1, arredondar todos os tempos preserva a construção em k = 15 e perde-a em 16. Nenhum dos 78, 36 e 153 refinamentos disponíveis de k para 2k que partiram de um sucesso perdeu a garantia, respetivamente. Isto não prova monotonia do arredondamento em todas as grelhas encaixadas.

## Construção e prova do limite

Usamos agora **passos Δ como unidade**. Uma célula mede Q = dk passos. O horizonte tem (n − 1)Q + k passos. Fixar todos os nós em 3 + Δ, com Δ expresso em segundos. A dura o tempo restante após reservar n + 3 passos para B e um passo para cada um dos n intervalos seguintes. Pela [fórmula de residência](../../../P6/Lab/math/Residence.md), cada intervalo contribui no mínimo um passo. Escrevemos as residências de A e B como 1 + x e 1 + z.

    0 ≤ x ≤ W = (n − 1)Q + k − 2n − 4
    0 ≤ z ≤ Z = n + 2
    residência total = n + 2 + x + z

A origem comum é n + 2. X mede A. Cada Yⱼ mede B e os j − 1 intervalos seguintes, ou seja, z + j, para j de 1 a n + 1. Os cortes em z são 1, …, n + 1, em ordem inversa. Definir

    x₀ = 0,   xᵢ = n + 1 + (i − 1)Q para 1 ≤ i ≤ n,   xₙ₊₁ = W
    tᵢ = xᵢ + i + 1 para 0 ≤ i ≤ n + 1.

Os limiares físicos são (n + 2 + tᵢ)Δ segundos. O último coincide com H. A última largura W − xₙ vale k − 3n − 5. Para k ≥ 3n + 6 é positiva e inferior a Q.

**Suficiência.** Na resposta de X entre xᵢ e xᵢ₊₁, só tᵢ e tᵢ₊₁ podem ser indecidíveis. Os anteriores não excedem xᵢ e os posteriores ultrapassam xᵢ₊₁ + Z. Uma célula de z com extremos l e u deixa ambos indecidíveis se l < i + 1 e u ≥ i + 2. Para evitar essa situação o corte tem de pertencer a [i + 1, i + 2). Só o inteiro i + 1 serve. Cada resposta obriga assim a uma continuação distinta. A igualdade no limite superior de uma folha conta como possibilidade de atingir o limiar.

**Outras primeiras janelas.** Qualquer dupla X,Y falha em alguma resposta de X. Tome nessa folha a resposta de Y. Se a continuação for outro Y, o valor de x continua livre. Quando a primeira resposta de Y é inferior, escolher também a resposta inferior do segundo Y permite todos os totais normalizados de 0 a W + 1, pelo menos. Esse intervalo atravessa t₀ e t₁, mesmo em n = 1. Quando é superior, z = Z é compatível com ambas as respostas superiores e [Z,W + Z] atravessa tₙ e tₙ₊₁. Logo nenhuma ordem iniciada por Y evita duas indecisões. Isto prova também que retirar qualquer opção impede o custo um.

**Necessidade nesta parametrização.** Em k = 3n + 5, W = xₙ. Na resposta [xₙ₋₁,xₙ] de X, o lado superior de qualquer corte em z deixa simultaneamente tₙ e tₙ₊₁ indecidíveis. Começar por Y e receber o lado superior também falha, pelo argumento com z = Z. A dupla X com corte n + 1 limita o custo a dois, pois na célula crítica o lado inferior exclui o último limiar e o superior já decide tₙ₋₁. Em k = 3n + 4 os dois últimos limiares coincidem. Abaixo disso tₙ ultrapassa o horizonte. O limite suficiente inicial de 4n + 6 era conservador porque a última célula pode ter apenas um passo.

## O efeito da fronteira de calibração

No primeiro k sobrevivente, deslocámos apenas a origem por sΔ. Para **−1 < s < 1, a construção sobrevive exatamente quando 0 ≤ s < 1/2**. Os deslocamentos fracionários são diagnósticos de calibração fora da grelha programável.

- Para s negativo, a última célula começa em xₙ + s. Mesmo o corte mais alto, n + 1 + s, fica abaixo do necessário para separar os dois últimos limiares. O lado superior falha para qualquer Y.
- Para 0 ≤ s < 1/2, a escolha i + 1 + s ainda separa cada par. Nas células interiores a folga até ao limiar seguinte é 1 − 2s. Na última é 1 − s. Os outros cortes falham e o argumento para Y inicial continua válido.
- Para 1/2 ≤ s < 1, a primeira célula com o lado inferior de qualquer Y alcança pelo menos x₁ + s + 1 + s ≥ t₁. Mantém também t₀ indecidível. A igualdade em meio passo já basta para perder a garantia. Nos dois regimes de perda, a mesma resposta adversarial de Y impede inverter a ordem.

Os [180 testes de origem](phase.csv) incluem os extremos s = ±1 como controlos adicionais. A margem é assimétrica. A configuração nominal não tolera erro bilateral arbitrariamente pequeno.

## Reprodução e alcance

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py` nesta pasta. Fora do repositório, acrescentar `--root` com a raiz de TraceCheck ao primeiro comando. Apenas biblioteca padrão, sem rede. A entrada é a [tabela da ronda 9](../../round9/horizon/cases.csv), revisão c88e8f7.

Nos [4 230 registos](cases.csv), incluindo os desempates, `roots` dá os custos por primeira janela e `catalog` um catálogo mínimo, com 0 para X e j para Yⱼ. O cálculo direto usa somas em intervalos disjuntos ou aninhados e cobertura mínima das respostas. A verificação independente usa aritmética racional, caminhos mínimos entre prefixos e procura por subconjuntos em tamanho crescente. Recuperou os custos por janela e os tamanhos mínimos em todas as configurações válidas. Duas execuções finais produziram dados idênticos em 0,31 e 0,32 s de CPU. Os testes consumiram cerca de 5,30 s.

A resolução programável e o erro de calibração limitam aspetos diferentes desta construção. O próximo teste é exigir uma tolerância bilateral de Δ/4 e voltar a minimizar k, permitindo variar os nós e os limiares na grelha sem alterar m nem H. Não se geraram nem consultaram reservas.
