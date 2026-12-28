# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Dois cortes ordenados substituem a calibração exata?

**Sim, se a ordem dos cortes puder depender da primeira leitura.** Na união E ∪ M ∪ R, o agente garante três decisões em cinco sem conhecer a origem exata do sensor. Só dois ramos precisam do segundo bit após a última medição. Um único corte final comum a todos os ramos garante apenas duas decisões.

A [sétima ronda](../../round7/LIMEN/README.md) recuperava a terceira decisão revelando a calibração exata no fim. Mantivemos o exemplo com durações de 1, 1, 2 e 3 s, amplitudes nodais 3, 3, 3, 3 e 4 e limiares de residência de 1,15, 2,45, 3,75, 5,05 e 6,35 s. As duas consultas medem janelas distintas entre D, BC e CD. O índice i significa que a residência está em [i + δ, i + δ + 1] s. A origem δ é comum e pertence a E (0,225 ≤ δ < 0,35), M (0,45 ≤ δ < 0,525) ou R (0,75 ≤ δ < 0,875), em segundos.

Cada bit responde a δ < c. O primeiro só pode ser obtido entre consultas. O segundo só pode ser pedido depois de receber o último índice. A política determinista minimiza primeiro as indecisões no pior caso, depois o número de ramos que pedem o bit final e, em caso de empate, o total de ramos alcançáveis. Um ramo identifica a primeira janela, o índice i, o primeiro bit, a segunda janela e o índice j, antes da eventual pergunta final. Uma comparação constante pode ser omitida.

## Política que atinge o mínimo

Começar por BC. Escolher previamente um corte baixo entre 0,35 e 0,45 s e um alto entre 0,525 e 0,75 s, incluindo os extremos. Por exemplo, usar 0,40 e 0,60 s. O mesmo par serve para toda a árvore.

| Índice i de BC | Primeiro corte | Bit 0 | Bit 1 | Quando pedir o segundo bit |
|---|---|---|---|---|
| −1 | Omitir | D | — | Nunca |
| 0 | Baixo | CD | D | Se CD devolver 0, usar o alto |
| 1 | Alto | CD | D | Se D devolver 2, usar o baixo |
| 2 | Baixo | D | D | Nunca |

Para i = 2, a segunda janela é sempre D. O primeiro bit ajuda a emitir o veredito mesmo sem alterar a medição. Se o agente omitir esse bit e perguntar apenas quando D devolver 1, a árvore passa de 29 para 26 ramos e o número de pedidos finais sobe de dois para três. São contagens de histórias possíveis. Sem uma distribuição de trajetórias e calibrações, não há estimativa de frequência ou de custo médio.

## Porque os dois pedidos são necessários

Mesmo concedendo revelação exata no fim, só BC permite garantir três decisões. A enumeração independente recupera duas continuações obrigatórias. Em i = 0, o agente tem de separar E de M ∪ R. Em i = 1, tem de separar E ∪ M de R. As respostas seguintes deixam três limiares indecidíveis quando se reúnem os valores de verdade das origens compatíveis. Cada linha contém os cinco vereditos por ordem crescente de limiar. S indica aceitação, N rejeição e ? indeterminação.

| Ramo | Antes do bit final | Bit final 1 | Bit final 0 | Cortes finais admissíveis |
|---|---|---|---|---|
| BC = 0, CD = 0 em M ∪ R | ???NN | ??NNN em M | S??NN em R | 0,525 ≤ c ≤ 0,75 |
| BC = 1, D = 2 em E ∪ M | SS??? | SS??N em E | SSS?? em M | 0,35 ≤ c ≤ 0,45 |

Um corte final fixo falha porque os intervalos admissíveis são disjuntos. O primeiro índice basta para selecionar o corte final. O último índice determina se vale a pena pedi-lo. Condicionar também o valor do corte ao último índice não elimina qualquer pedido.

## Comparação de políticas

| Primeiro corte | Segundo corte | Decisões garantidas em E ∪ M ∪ R | Pedidos finais mínimos para garantir três |
|---|---|---:|---:|
| Global | Livre por ramo | 2 | Inviável |
| Por i | Ausente | 2 | Inviável |
| Por i | Global, pedido seletivo | 2 | Inviável |
| Por i | Por i, pedido seletivo | 3 | 2 |
| Por i | Por i e primeiro bit | 3 | 2 |
| Por i | Livre por ramo | 3 | 2 |

Nas três regiões isoladas e nas três uniões aos pares, um corte global entre consultas já garante três decisões sem pedidos finais. O ganho do segundo bit depende de admitir simultaneamente as três regiões.

## Critério e verificação

Para cada ramo, reunir os valores de verdade compatíveis por limiar mantendo a mesma origem nas duas consultas. Se houver no máximo duas indecisões, dispensar a pergunta. Caso contrário, guardar todos os cortes que deixam no máximo duas indecisões de cada lado. Um conjunto vazio exclui o ramo. Quando vários ramos têm de partilhar o mesmo corte, intersectar os conjuntos. Para cada primeira janela e índice, enumerar os cortes iniciais e as duas escolhas de continuação por bit. Somar os mínimos por índice apenas depois de fixar os parâmetros comuns. Os mínimos locais para i = −1, 0, 1 e 2 são 0, 1, 1 e 0 pedidos, com 4, 9, 9 e 7 ramos respetivamente.

A [partição exata](../../round5/LIMEN/README.md) distingue pontos k/40 s e intervalos abertos consecutivos. Um corte interior conserva as mesmas possibilidades de verdade em ambos os lados nessa parte. Cortar de novo a mesma parte não pode resolver uma ambiguidade interna. Os códigos pares 2k representam k/40 s e os ímpares 2k+1 o intervalo aberto seguinte. Os cortes 0 e 1 s incluem decisões constantes.

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py`. Fora do repositório, acrescentar `--root` com a raiz de TraceCheck aos dois comandos. A revisão 96e3545 fornece os [extremos físicos](../../round4/LIMEN/run.py), as [possibilidades de decisão](../../round5/LIMEN/run.py) e a [referência independente](../../round5/LIMEN/test_limen.py).

- [Resultados](results.csv) e [cortes finais globais](fixed.csv) usam campos vazios quando três decisões são inviáveis. A coluna de corte inicial global testa se existe algum corte inicial comum com continuação final livre.
- [Ramos](branches.csv) regista as 676 opções locais viáveis para BC na união completa, incluindo empates e escolhas em lados inacessíveis. [Políticas](policies.json) fornece as continuações e os pedidos finais para cada solução viável.
- O segundo método usa Floyd–Warshall, conjuntos explícitos de valores de verdade e enumeração das continuações, incluindo a exclusão de D e CD mesmo com revelação final exata. Duas execuções finais em CPython 3.12.12 consumiram cerca de 1,30 s de CPU cada, com dados idênticos. Os testes consumiram cerca de 0,60 s.

O resultado caracteriza este exemplo de desenvolvimento. Nenhuma reserva foi gerada ou consultada. O próximo teste é variar o custo relativo de perguntar entre as consultas e no fim, mantendo a garantia de três decisões. A troca entre 29 e 26 ramos dá duas políticas concretas para essa comparação.
