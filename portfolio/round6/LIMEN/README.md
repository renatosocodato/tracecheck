# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Quando precisa o agente de conhecer a calibração?

**Revelar a origem do sensor entre as duas consultas recupera uma decisão em cinco nas quatro uniões de regiões da quinta ronda.** O agente garante três decisões, tantas como se conhecesse a origem antes de medir. Se só a conhecer no fim, garante duas. A primeira janela pode ser sempre D. A calibração muda a segunda escolha e, em algumas respostas, também o veredito.

A [quinta ronda](../../round5/LIMEN/README.md) deixou em aberto se o agente precisava de saber a origem para escolher a primeira janela. Mantivemos os dois [sinais sintéticos](../../round4/LIMEN/README.md), as cinco afirmações de residência, duas consultas distintas de custo unitário e uma origem δ comum. O índice i indica uma residência em [i + δ, i + δ + 1] s. Ambas as respostas são válidas numa fronteira. A política determinista minimiza, no pior caso, quantas afirmações ficam indecidíveis. Não atribuímos custo adicional à revelação.

## Comparação dos quatro momentos

Para quatro intervalos de duração 1, 1, 2 e 3 s, com nós 3, 3, 3, 3 e 4, as janelas são D, BC e CD. Os limiares são 1,15, 2,45, 3,75, 5,05 e 6,35 s. Usamos E para 0,225 ≤ δ < 0,35, M para 0,45 ≤ δ < 0,525 e R para 0,75 ≤ δ < 0,875, em segundos.

A tabela apresenta **indecisões máximas em cinco**, com menos a indicar melhor desempenho. No controlo sem índice, o agente conhece δ entre consultas e escolhe a segunda janela sem usar o primeiro índice. Pode usar ambas as leituras no veredito.

| Origens possíveis | Antes | Entre | No fim | Nunca | Entre, sem índice |
|---|---:|---:|---:|---:|---:|
| E ou R isoladamente | 2 | 2 | 2 | 2 | 2 |
| M isoladamente | 2 | 2 | 2 | 2 | 3 |
| E ∪ M | 2 | 2 | 3 | 3 | 3 |
| E ∪ R | 2 | 2 | 3 | 3 | 2 |
| M ∪ R | 2 | 2 | 3 | 3 | 3 |
| E ∪ M ∪ R | 2 | 2 | 3 | 3 | 3 |
| Apenas 0,25 e 0,80 s | 2 | 2 | 3 | 3 | 2 |
| Período inteiro [0, 1) | 3 | 3 | 3 | 3 | 3 |

Assim, em E ∪ R basta adaptar a escolha à calibração. Com M incluída, a primeira leitura também tem valor. Para três intervalos, as quatro condições deixam uma indecisão quando 0,5 ≤ δ < 0,75 e duas no período inteiro. Na região favorável, ignorar o primeiro índice deixa duas.

## Critério e política

Seja c(x,δ) o custo ótimo quando a primeira janela x já está escolhida e o agente conhece δ antes de escolher a segunda. Para cada primeiro índice viável, minimizar sobre as continuações o pior custo entre as segundas respostas compatíveis. O maior desses mínimos é c(x,δ). Uma folha com extremos L e U custa o número de limiares τ com L < τ ≤ U.

Se a origem pertence a H, o custo antes é K = max sobre δ em H do mínimo de c(x,δ) sobre x. Entre consultas, o custo é o mínimo sobre x do máximo de c(x,δ) sobre δ em H. **Há igualdade se e só se alguma primeira janela satisfizer c(x,δ) ≤ K em todo H.** Essa janela permite escolher uma continuação ótima para cada origem e índice. Reciprocamente, qualquer política que atinja K tem de começar por uma janela com essa propriedade. No fim, a continuação já teve de ser escolhida sem δ. Sem revelação, reunimos também os valores de verdade compatíveis por folha.

Em E ∪ M ∪ R, D e BC satisfazem o critério. A seguinte política para D atinge o limite inferior de duas indecisões.

1. Medir D e guardar o índice i.
2. Medir CD se a origem estiver em M e i = 0 ou se estiver em R e i = 1. Em todos os restantes casos medir BC.
3. Decidir apenas as afirmações que têm o mesmo valor de verdade em todas as trajetórias compatíveis com as leituras e a informação recebida.

A política vale em qualquer subconjunto destas regiões. Fora delas existe uma origem com custo conhecido de três sempre que H a inclui, e uma dupla fixa garante três no período inteiro. No caso de três intervalos, a política oculta da ronda anterior já atingia o custo conhecido em qualquer H. A igualdade entre revelação antecipada e intermédia fica assim demonstrada para qualquer H não vazio destes dois exemplos.

## Quanta informação é necessária?

A igualdade motivou um teste exploratório com **uma única mensagem após a primeira consulta**, sem revelação adicional no fim. Comunicar apenas E, M ou R basta. Verificámos a política acima reunindo, em cada folha, os valores de verdade possíveis em toda a região comunicada.

Duas mensagens possíveis não bastam para E ∪ M ∪ R, mesmo se o código depender do primeiro índice. Considerem-se as origens 0,25, 0,50 e 0,80 s. Começar por CD já custa três no pior caso mesmo com revelação intermédia exata. Para D e BC, o índice zero é possível nas três origens. Com dois símbolos, duas origens partilham a mesma mensagem nesse ramo. Para cada um dos três pares, qualquer segunda janela deixa pelo menos três indecisões em alguma folha quando se unem os vereditos compatíveis. O [certificado](policies.json) regista estes custos em `20+40`, `20+64` e `40+64`. Logo o mínimo é três símbolos neste protocolo. Uma instrução binária para escolher a segunda janela é suficiente se a calibração exata for depois disponibilizada para decidir.

## Reprodução e alcance

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py`. Fora do repositório, acrescentar `--root` com a raiz de TraceCheck aos dois comandos. A revisão 8300680 fornece o [modelo físico](../../round4/LIMEN/run.py), a [avaliação da informação disponível](../../round5/LIMEN/run.py) e a [implementação independente](../../round5/LIMEN/test_limen.py).

- [Regiões](regions.csv) contém os quatro momentos, a primeira janela ótima e o controlo sem índice. F designa uma dupla escolhida em conjunto e A permite usar a primeira resposta. Uma dupla comprometida antes de conhecer δ tem o mesmo custo com revelação intermédia e final.
- [Comparações](replay.csv) acrescenta a condição intermédia aos 6 480 intervalos e 6 320 pares de partes anteriores. Os índices pares 2k representam k/40 s e os ímpares 2k+1 o intervalo aberto seguinte. A [partição exata](../../round5/LIMEN/README.md) preserva todas as possibilidades de decisão. A revelação intermédia igualou a antecipada em todas as linhas e melhorou a final nos 220 pares entre regiões distintas.
- [Políticas](policies.json) guarda custos por primeira janela, duplas, continuações por índice e certificados para mensagens parciais. O segundo método usa Floyd–Warshall, enumera diretamente as continuações nas 160 partes e verifica o critério por interseção nas 12 800 comparações.

Duas execuções finais em CPython 3.12.12 consumiram 0,56 e 0,57 s de CPU, com dados idênticos byte a byte. A verificação independente consumiu cerca de 0,87 s. Nenhuma reserva foi gerada ou consultada.

A conclusão depende dos dois sinais e da origem comum às duas medições. O próximo teste é limitar a revelação a uma comparação ordenada da origem com um único corte, escolhido após a primeira leitura, e medir o custo de disponibilizar ou omitir a calibração no veredito.
