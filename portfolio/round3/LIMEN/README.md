# LIMEN — Limits of Inference from Measurements at Exact Nodes

## A vantagem adaptativa tem uma margem positiva?

Nos dois exemplos da segunda ronda, adaptar a segunda medição garante uma decisão adicional em cinco. **Só o exemplo de quatro intervalos tolera todas as perturbações suficientemente pequenas dos limiares.** Nesse caso, qualquer deslocamento máximo inferior a 0,05 s preserva o ganho. A perda já ocorre a 0,05 s. No exemplo de três intervalos, um aumento arbitrariamente pequeno do quarto limiar elimina a vantagem.

Fixámos os nós, o catálogo, duas consultas distintas de custo unitário e as células fechadas [i + 0,5, i + 1,5] s da [comparação anterior](../../round2/coverage/README.md). O sinal contínuo tem velocidade máxima 2 unidades/s, faixa fechada [3,6] e excursões exteriores livres. F e A são os mínimos, entre duplas fixas e políticas adaptativas deterministas respetivamente, do número máximo de afirmações indecidíveis. Reotimizámos ambas as políticas em cada ponto. A margem refere-se à vantagem entre ótimos.

| Configuração | Durações (s) | Amplitudes nodais | Catálogo | F | A | Distância à perda |
|---|---|---|---|---:|---:|---|
| [Três intervalos](../../round2/LIMEN/README.md) | 1, 4, 2 | 3, 3, 3, 3 | C, AB, BC | 2 | 1 | Ínfimo 0 s, sem mínimo |
| [Quatro intervalos](../../round2/coverage/witness.json) | 1, 1, 2, 3 | 3, 3, 3, 3, 4 | D, BC, CD | 3 | 2 | Mínimo 0,05 s |

## Regiões locais exatas

Seja Δⱼ a alteração do limiar j. As condições seguintes são necessárias e suficientes no cubo fechado |Δⱼ| ≤ 0,1 s. A distância é o máximo dos cinco deslocamentos absolutos.

**Três intervalos.** Os limiares de referência são 0,5 s, 1,5 s, 3 s, 4,5 s e 6 s. O ganho persiste se e só se o primeiro deslocamento for não positivo e os deslocamentos estritamente positivos, se existirem, formarem um sufixo. Com o símbolo − a incluir zero, os padrões admissíveis são `-----`, `----+`, `---++`, `--+++` e `-++++`. Aumentar apenas o quarto limiar deixa duas indecisões para ambas as políticas. Aumentar também o quinto recupera a vantagem.

**Quatro intervalos.** Os limiares são 1,15 s, 2,45 s, 3,75 s, 5,05 s e 6,35 s. O ganho persiste se e só se **τ₂ ≤ 2,5 s e τ₄ > 5 s**. Baixar τ₄ para 5 s faz ambos os ótimos passarem a três indecisões. Elevar τ₂ para 2,5 s preserva a vantagem, mas ultrapassar esse valor perde-a com os restantes limiares fixos.

**Prova local.** Uma folha com residência em [L,U] deixa a afirmação D ≥ τ indecidível exatamente para L < τ ≤ U. Todos os extremos são múltiplos de 0,5 s. No primeiro cubo, os cinco limiares atravessam uma fronteira cada, originando 32 combinações. No segundo, só τ₂ e τ₄ atravessam fronteiras, originando quatro combinações. A enumeração exata dessas células dá os cinco padrões e a única combinação vencedora acima. Os [testes](test_limen.py) verificam as duas caracterizações.

As 486 linhas da [malha anterior](../../round2/coverage/perturb.csv) foram reproduzidas sem divergências. No primeiro exemplo, os cinco padrões contam 32 + 16 + 8 + 4 + 2 = 62 pontos em 243 porque zero e −0,1 pertencem ao mesmo lado. No segundo há 2 × 2 × 27 = 108 em 243. As frações de volume contínuo local são **5/32 e 1/4**, respetivamente. A malha discreta atribui massa às fronteiras.

## Uma exclusão estrutural antes de escolher limiares

Fixar a primeira janela x. Se, para cada resposta i, todo intervalo de duração de largura positiva obtido ao consultar y estiver contido em algum intervalo obtido ao consultar z com a mesma resposta i, então y é sempre pelo menos tão favorável como z no pior caso. A resposta à segunda consulta pode diferir entre as folhas comparadas.

**Prova.** De [L,U] ⊆ [L′,U′] segue-se (L,U] ⊆ (L′,U′]. Cada limiar indecidível na primeira folha também o é na segunda. Tomar o máximo sobre as respostas de y conserva a desigualdade face ao máximo de z. Se y dominar todas as alternativas, escolher sempre y após x iguala a melhor continuação adaptativa para qualquer conjunto de limiares. A existência de uma primeira janela sem essa dominância é, portanto, necessária para um ganho estrito.

Após BC no exemplo de três intervalos, AB domina C. Após CD no de quatro, BC domina D. Os [certificados](certificates.json) dão as 22 e 20 inclusões respetivas. A ausência de dominância não basta. No primeiro exemplo, C escapa a esta exclusão mas nunca permite superar a melhor dupla fixa nas regiões enumeradas.

**Como nasce a vantagem.** Ordenados os limiares, uma folha impede pelo menos F decisões se e só se existir um bloco consecutivo de F limiares cujo primeiro excede L e cujo último não excede U. Basta verificar esses dois extremos. Marcar para cada continuação as respostas iniciais que admitem tal bloco. Com duas continuações, uma primeira janela permite garantir menos de F indecisões exatamente quando as marcas são disjuntas. Cada marca obriga a escolher a outra continuação. Isto traduz o [critério de interseção](../../round2/LIMEN/README.md) em condições sobre os extremos físicos.

- Com AB primeiro, C fica marcada em {0,3} e BC em {1,2}. Ao aumentar apenas τ₄, a folha AB = 3, BC = 4 com duração [4,5 s, 6,5 s] passa a conter os dois últimos limiares em (4,5 s, 6,5 s]. O índice 3 fica marcado para ambas.
- Com D primeiro, BC fica marcada em {0} e CD em {1,2}. Ao baixar τ₄ para 5 s, a folha D = 1, BC = 0 com duração [2 s, 5 s] passa a bloquear os limiares 2 a 4. Começar por BC também perde a vantagem. A folha D = 0, BC = 1 marca BC = 1 com D, índice já marcado com CD.

## Espaço contínuo completo dos dois exemplos

Considerámos cinco limiares estritamente ordenados acima da residência mínima e até à máxima. Cada índice b representa ((b−1)/2, b/2] s. Enumerar quíntuplos não decrescentes de índices inclui limiares distintos na mesma célula. Os extremos são exatos porque as restrições de janelas são diferenças de somas prefixas inteiras em meios segundos. Num vértice, restrições ativas ligam cada prefixo à origem, caso contrário uma componente poderia transladar-se. A [construção por excursões](../../runs/LIMEN/README.md) realiza os extremos.

| Intervalos | Células ordenadas | Células com ganho | Primeiras janelas com menos de F indecisões | Fração do volume com ganho |
|---|---:|---:|---|---:|
| 3 | 8 568 | 110 | AB | 7 020 / 537 824 ≈ 1,305% |
| 4 | 6 188 | 25 | D ou BC | 1 910 / 371 293 ≈ 0,514% |

O ganho foi sempre de uma decisão quando positivo. Cada célula tem peso 5! dividido pelo produto dos fatoriais das multiplicidades dos índices, pela ordenação interna das coordenadas. Estes volumes descrevem geometria, sem distribuição experimental presumida. Para calcular a distância a uma célula, tomar a maior distância das coordenadas aos respetivos intervalos fechados. O ínfimo é atingido se cada coordenada mais esse raio ultrapassar o limite inferior aberto. A ordem estrita é preservável porque os centros estão estritamente ordenados e dentro de um mesmo índice se podem escolher valores ordenados arbitrariamente próximos. Minimizar sobre as células sem ganho dá as margens indicadas.

## Reprodução e alcance

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py`. Fora do repositório, fornecer `--root` com a raiz de TraceCheck ao primeiro comando. A revisão b3f3224 fornece os dois exemplos e a malha. [Regiões](regions.csv) contém os índices superiores em meios segundos, os dois custos, primeiras janelas vencedoras, pesos e distâncias. [Reprodução](replay.csv) associa cada deslocamento em décimos de segundo à sua região. No JSON, os ramos registam janelas, respostas e extremos em meios segundos. As inclusões registam resposta inicial, extremos do intervalo contido e do continente.

O cálculo minimax e o teste por blocos coincidiram nas 14 756 regiões. Um teste independente recalculou extremos em quartos de segundo e enumerou as políticas diretamente nas 486 perturbações. Duas execuções finais em CPython 3.12.12 consumiram 1,87 e 1,81 s de CPU com ficheiros idênticos. Os testes consumiram cerca de 0,36 s. Sem divergências ou famílias de confirmação consultadas ou geradas.

A vantagem pode ocupar volume positivo mesmo quando o exemplo escolhido está na fronteira. Os dois casos não estimam a frequência de ganhos noutros sinais. O próximo discriminador é deslocar continuamente a origem do sensor mantendo os limiares físicos fixos e verificar se a margem de 0,05 s sobrevive à alteração das próprias folhas.
