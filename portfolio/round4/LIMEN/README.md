# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Quanto pode mudar a origem do sensor?

**Com quatro intervalos, a margem de 0,05 s nos limiares é máxima apenas na origem de 0,5 s.** Deslocar a origem para a direita em 0,025 s já elimina a vantagem adaptativa. Para a esquerda, o ganho ainda existe após 0,05 s de deslocamento, mas a margem nos limiares cai a zero. Com três intervalos, a origem anterior estava precisamente no início da região de ganho. Mudar a origem para 2/3 s eleva a margem de zero para 1/6 s.

Mantivemos os dois [exemplos da terceira ronda](../../round3/LIMEN/README.md), incluindo os cinco limiares físicos. O sensor devolve o índice i quando a residência na janela pertence a [i + δ, i + δ + 1] s. Ambas as respostas são possíveis nas fronteiras. A origem δ é comum às duas leituras, conhecida pelo agente e periódica módulo 1 s. Para cada δ reotimizámos a dupla fixa e a política adaptativa determinista, ambas com duas janelas distintas de custo unitário. F e A são os respetivos números máximos de afirmações indecidíveis após otimização. Menos é melhor.

| Exemplo | Tempos e nós | Limiares em segundos | Origens com ganho | F → A | Primeira janela vencedora |
|---|---|---|---|---|---|
| 3 | (1, 4, 2) s e (3, 3, 3, 3) | 0,5 · 1,5 · 3 · 4,5 · 6 | 0,5 ≤ δ < 0,75 | 2 → 1 | AB |
| 4 | (1, 1, 2, 3) s e (3, 3, 3, 3, 4) | 1,15 · 2,45 · 3,75 · 5,05 · 6,35 | 0,45 ≤ δ < 0,525 | 3 → 2 | D ou BC |

Os catálogos são {C, AB, BC} e {D, BC, CD}. No primeiro, fora da região de ganho, ambos deixam duas indecisões. No segundo, ambos deixam duas para 0,225 ≤ δ < 0,35 e 0,75 ≤ δ < 0,875, e três nas restantes origens sem ganho. Portanto, **no segundo exemplo, se a origem puder ser escolhida livremente, uma dupla fixa alcança o melhor resultado adaptativo global**. A vantagem é condicional à calibração comum. No primeiro exemplo, nenhuma origem permite à dupla fixa deixar apenas uma indecisão.

## Como a fronteira muda a decisão

Uma folha de residência possível [L,U] deixa indecidíveis os limiares em (L,U]. No exemplo de quatro intervalos, perto de δ = 0,45, as respostas D = 0 e CD = 2 têm L = 2 + δ. Ao atingir 2,45 s, o segundo limiar passa a estar garantido. A folha deixa de bloquear três decisões. No outro extremo, D = 1 e BC = 0 têm U = 4 + 2δ perto de δ = 0,525. Ao atingir 5,05 s, o quarto limiar já fica indecidível. A mesma transição ocorre com D = 0 e BC = 1. Estas folhas eliminam as duas primeiras escolhas vencedoras. Os índices descrevem células do sensor, não durações pontuais.

## Margem exata em função da origem

Após calcular F e A com os limiares originais, medimos a distância ρ ao empate mais próximo sob deslocamentos independentes dos limiares, usando o máximo dos cinco deslocamentos absolutos. Para cada novo vetor voltámos a otimizar ambas as políticas. A coluna final indica se já existe empate exatamente à distância ρ. Fora das regiões de ganho, ρ é zero e o empate já existe.

| Intervalos | Origem δ em segundos | ρ em segundos | Perda atingida |
|---|---|---|---|
| 3 | 0,5 ≤ δ < 2/3 | δ − 0,5 | Não |
| 3 | 2/3 ≤ δ < 0,75 | 1,5 − 2δ | Sim |
| 4 | 0,45 ≤ δ < 0,5 | δ − 0,45 | Não |
| 4 | 0,5 ≤ δ < 0,525 | 1,05 − 2δ | Sim |

Assim, para quatro intervalos e incerteza simétrica de origem até h < 0,025 s em torno de 0,5 s, a menor margem entre calibrações conhecidas é 0,05 − 2h. Por exemplo, com h = 0,01 s restam 0,03 s. Isto não garante que uma única política sem acesso a δ atinja o mesmo valor.

## Porque a partição é exata

1. A [construção de residência](../../../P6/Lab/math/Residence.md) com faixa fechada [3,6] e velocidade máxima 2 dá, nestes exemplos, limites por intervalo de (x + y − 6)/2 até à duração do intervalo, em segundos. As somas prefixas transformam cada limite e cada consulta numa desigualdade de diferenças. O grafo é viável se nenhum ciclo tiver peso negativo. O caminho mínimo do primeiro ao último nó dá U e o caminho inverso dá −L. As distâncias a partir da origem de cada caminho realizam os respetivos extremos.
2. Basta enumerar caminhos e ciclos simples. Cada um usa no máximo duas medições distintas, logo os seus pesos são afins em δ, com declive inteiro entre −2 e 2 e ordenada múltipla de meio segundo. Mudanças de viabilidade, ordem dos extremos ou comparação com um limiar físico só podem ocorrer nas interseções dessas retas e constantes.
3. Para a margem, cada limiar pertence a uma célula (l,u] entre extremos sucessivos. A distância à célula é o máximo de zero, l − τ e τ − u. Para cinco coordenadas toma-se o máximo dessas distâncias. O raio r é atingido se τ + r > l em todas as coordenadas. Enumerámos as células até 0,2 s, sempre encontrando perda antes do limite. Nesta vizinhança os limiares mantêm a ordem e ficam no domínio admissível.
4. As distâncias candidatas também têm ordenadas múltiplas de 1/20 s e declives inteiros de módulo até 2. A diferença de declives tem módulo máximo 4. Como 240 é divisível por 20 vezes cada inteiro de 1 a 4, todas as transições pertencem à malha de 1/240 s. Avaliámos separadamente cada ponto e cada intervalo aberto. No interior, a ordem de todas as retas é constante. As fórmulas propostas para ρ pertencem à mesma classe e não podem coincidir apenas no ponto médio sem criar outra interseção. Isto verifica as fórmulas em todo o contínuo.

## Reprodução e limites

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py`. Fora do repositório, fornecer `--root` com a raiz de TraceCheck ao primeiro comando. A entrada é o [certificado anterior](../../round3/LIMEN/certificates.json) da revisão 4b2280d.

- [pieces.csv](pieces.csv) contém os intervalos fechados à esquerda e abertos à direita. Dividir os campos em ticks por 480 para obter segundos. O raio é `slope × δ + intercept_tick / 480`.
- [phase.csv](phase.csv) inclui 960 avaliações. Uma linha `open` representa o ponto médio e a margem nesse ponto, uma linha `point` representa a própria fronteira.
- [certificates.json](certificates.json) guarda as folhas em origens selecionadas, com janelas, índices e extremos em ticks. Cada triplo de `loss_cell` indica distância, limite inferior aberto e superior fechado em ticks.

O teste independente usa Floyd–Warshall, enumera diretamente as políticas e verifica cubos imediatamente abaixo, na margem e acima dela. Recuperou os resultados anteriores em δ = 0,5 e confirmou a periodicidade após incluir a célula de índice −2 que toca zero em δ = 1, omitida na primeira versão do teste. Duas execuções finais em CPython 3.12.12 consumiram 0,22 e 0,23 s de CPU com ficheiros idênticos. O teste consumiu cerca de 1,2 s.

Os resultados são exatos para estes dois exemplos de desenvolvimento. Nenhuma reserva foi gerada ou consultada. O próximo teste deve ocultar a origem do agente e manter o mesmo desvio nas duas consultas. Comparar uma política única robusta com as políticas que conhecem δ separará o valor da calibração do valor da adaptação.
