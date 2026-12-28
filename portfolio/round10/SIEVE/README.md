# SIEVE — Series Identification by Evaluating Visit Estimates

[Décima ronda de desenvolvimento](../../plans/SIEVE.md) · [Leitura e desenho anteriores à medição](DESIGN.md) · TraceCheck `c88e8f7`

## Quando compensa juntar as inserções?

**A fusão explícita encareceu a manutenção nos 60 lotes com menos de 100 entradas.** Nos 25 lotes maiores, venceu a inserção individual em apenas dez, em cada execução. A alternativa de acrescentar o lote e usar a ordenação adaptativa nativa venceu nos 25 lotes maiores em ambos os processos. Essa poupança local não alterou a escolha aos 90 pedidos. O índice imediato ordenado teve menor tempo total mediano do que os três híbridos nas seis ordens ensaiadas.

### Mesmos eventos, mesma lista inicial

A [nona ronda](../../round9/SIEVE/README.md) encontrou um custo adicional por série mesmo fixando o número de transições. Aqui reproduzimos separadamente cada um dos 85 eventos não vazios que alteraram a lista exata. Comparamos quatro implementações.

- **I** insere cada par de duração e identificador por bisseção à direita dos empates.
- **M** ordena os novos pares por duração e funde as duas sequências com `heapq.merge`, preservando a precedência das entradas antigas.
- **T** acrescenta os novos pares à lista e chama a ordenação estável adaptativa de Python.
- **S** calcula e ordena todos os desacordos D na construção. É a referência de custo total.

As três primeiras usam os mesmos limites, cálculo racional e memória de respostas. D é a amplitude das três estimativas de duração. Nos ensaios isolados, copiámos a lista inicial antes do relógio e incluímos a preparação dos pares, a ordenação e a manutenção. Cada tempo por evento é a média de 12 repetições internas para lotes abaixo de 100 ou três para os restantes. A tabela mostra a mediana das diferenças emparelhadas de parede em µs por evento, primeiro entre oito blocos e depois entre eventos. Valores positivos favorecem I. Cada célula apresenta a primeira e a segunda execução.

| Entradas novas | Eventos | M − I, µs | Vitórias de M | T − I, µs | Vitórias de T |
|---|---:|---:|---:|---:|---:|
| 1–9 | 13 | +113,31 / +112,34 | 0 / 0 | +42,47 / +44,19 | 0 / 0 |
| 10–99 | 47 | +83,58 / +88,24 | 0 / 0 | +15,90 / +16,52 | 9 / 10 |
| 100–450 | 25 | +15,92 / +15,15 | 10 / 10 | −51,51 / −53,26 | 25 / 25 |

A diferença de CPU para T nos lotes maiores foi −51,50 e −53,33 µs. A cópia integral da sequência durante a fusão pode consumir a poupança das inserções evitadas. A ordenação nativa também beneficia da implementação em C. A dimensão prévia da lista, os empates e as posições das inserções variam entre eventos. O corte em 100 foi escolhido antes das medições para resumir regimes e não identifica o ponto ótimo de troca.

## Construção e percurso completo

Nos quatro controlos de pedido único, com 150 ou 450 avaliações e duas ou seis transições por série, M reduziu o tempo mediano de consulta face a I nas quatro condições de cada execução. Ao incluir a construção, manteve vantagem em três e quatro condições. Nos quatro trios de tolerâncias emparelhados, M venceu I no total em duas condições na primeira execução e nenhuma na segunda. Nos seis percursos longos, M perdeu na fase de consulta das seis ordens em ambos os processos.

Cada percurso longo contém três ciclos das mesmas 30 tolerâncias sobre os 1 200 sinais completos, com 795 avaliações, 3 846 transições e 23 922 identificadores devolvidos por método híbrido. A tabela mostra diferenças de parede em ms aos 90 pedidos. Calculámos as diferenças dentro de cada bloco, seguidas da mediana por ordem e da mediana das seis ordens. A construção, a materialização das respostas e as cópias estão incluídas no total.

| Comparação | Consultas | Total | Pares com menor total para o primeiro método, de 48 |
|---|---:|---:|---:|
| M − I | +1,07 / +0,96 | +1,35 / +1,32 | 18 / 15 |
| T − I | −0,24 / +0,12 | −0,51 / −0,14 | 31 / 21 |
| I − S | +6,30 / +5,67 | +2,35 / +1,29 | 7 / 8 |
| M − S | +7,14 / +6,75 | +2,65 / +2,77 | 5 / 3 |
| T − S | +6,15 / +5,85 | +1,30 / +1,90 | 13 / 7 |

A vantagem total mediana de T sobre I ocorreu em seis das seis ordens na primeira execução e três na segunda. O tempo de construção varia mesmo entre híbridos que partilham a implementação de construção. Um ganho pequeno no total pode assim coexistir com uma fase de consulta mais lenta.

### Em que pedido S recuperou o custo inicial?

Primeiro pedido em que a diferença mediana acumulada de parede passa a favorecer S e permanece a seu favor até ao pedido 90. Os números separados por barra são as duas execuções. A inversão é calculada sobre a curva das medianas por pedido, não sobre a mediana dos pontos individuais.

| Ordem | I contra S | M contra S | T contra S |
|---|---:|---:|---:|
| Original | 21 / 1 | 11 / 4 | 23 / 18 |
| Crescente | 16 / 21 | 15 / 17 | 17 / 15 |
| Decrescente | 21 / 23 | 15 / 21 | 23 / 23 |
| Antecipada | 4 / 3 | 4 / 2 | 4 / 3 |
| Tardia | 19 / 27 | 19 / 19 | 21 / 23 |
| Aleatória | 3 / 3 | 3 / 3 | 3 / 3 |

A antecipação das séries indecisas encurtou a vantagem inicial dos três híbridos face à ordem tardia. O pedido exato de inversão não foi estável em todas as sequências. O próximo teste deve comparar I e T variando separadamente a dimensão da lista anterior e a do lote, com igual distribuição de posições e empates. Uma regra de troca só terá interesse se recuperar o custo de decidir e melhorar o percurso completo face a S.

## Reprodutibilidade

Cada processo executou oito blocos com ordem dos regimes baralhada e posições dos quatro métodos equilibradas. Antes das medições, um teste detetou que a ligação inicial ao código anterior usava o nome da versão com memória para escolher o índice de base. Corrigimos a chamada antes de recolher os tempos. Os três híbridos coincidiram na ordem das avaliações, segmentos integrados, valores e listas após cada consulta, incluindo empates. Todas as **35 584 consultas** devolveram os identificadores da referência racional independente. Não houve atualizações dos sinais, coleções externas ou dados de confirmação.

Os processos consumiram 27,57 e 20,54 s de CPU, 28,14 e 20,61 s de parede e no máximo 73,7 MiB residentes em macOS com Python 3.12.12. A carga concorrente não foi isolada. Os extremos e as inversões individuais estão nos resumos. As repetições medem variabilidade técnica nos mesmos sinais.

| Processo | Eventos | Trabalho | Manutenção | Regimes | Curvas | Resumo |
|---|---|---|---|---|---|---|
| 1 | [JSONL](first/timing.jsonl) | [CSV](first/work.csv) | [CSV](first/maintenance.csv) | [CSV](first/isolated.csv) | [CSV](first/curves.csv) | [CSV](first/summary.csv) |
| 2 | [JSONL](repeat/timing.jsonl) | [CSV](repeat/work.csv) | [CSV](repeat/maintenance.csv) | [CSV](repeat/isolated.csv) | [CSV](repeat/curves.csv) | [CSV](repeat/summary.csv) |

Os tempos brutos estão em ns, primeiro CPU e depois parede, começando pela construção. As curvas e resumos usam ms. `phase_flip` indica sinais opostos entre consultas e total final. `sustained` indica a troca sustentada relativamente à construção, com zero se ausente. `pair_flips` conta blocos individuais com troca. A semente de dispersão das chaves é fixada antes da execução para preservar a ordem dos empates.

Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO`. As medições exigem uma pasta nova.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat --check
python3.12 -B run.py --measure nova
```
