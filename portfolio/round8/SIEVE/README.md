# SIEVE — Series Identification by Evaluating Visit Estimates

[Plano](../../plans/SIEVE.md) · [Sétima ronda](../../round7/SIEVE/README.md) · Desenvolvimento sintético sobre `96e3545`

## O que determina a inversão de custo?

**Com seis pedidos distintos em ambas as sequências, antecipar a exposição das séries indecisas aumentou o custo relativo de consulta do híbrido em 5,96 e 6,09 ms nas duas execuções.** A ordem antecipada obrigou a calcular D pela primeira vez em 793 séries, contra 179 na tardia. A diferença teve o mesmo sentido nos doze contrastes emparelhados. O número de pedidos e o número de tolerâncias distintas são insuficientes para explicar o custo.

A inversão do custo total foi menos estável. Na primeira execução sem atualizações, o imediato ordenado (ISc) recuperou o custo de construção ao terceiro pedido na ordem antecipada e ao 27.º na tardia. Na segunda execução, o híbrido (HYc) terminou ligeiramente à frente nas duas ordens, por 0,21 e 0,28 ms. O trabalho que cada pedido desencadeia ajuda a explicar o custo de consulta, mas não permite fixar um ponto universal de inversão.

## Seis pedidos, seis tolerâncias diferentes

Séries completas, três ciclos da mesma permutação. As contagens e os tempos acumulam os primeiros seis pedidos. O tempo de consulta é a mediana das diferenças de parede HYc − ISc dentro de seis pares, em ms, sem construção. Valores positivos favorecem ISc.

| Ordem | Séries refinadas | Transições integradas | IDs devolvidos com repetições | Execução 1 | Execução 2 |
|---|---:|---:|---:|---:|---:|
| Original | 614 | 2 176 | 3 373 | 7,29 | 5,44 |
| Crescente | 342 | 696 | 4 096 | 2,71 | 2,47 |
| Decrescente | 234 | 2 246 | 58 | 4,48 | 3,37 |
| Aleatória | 783 | 3 790 | 2 136 | 7,34 | 8,00 |
| Antecipada | 793 | 3 836 | 1 958 | 7,79 | 8,26 |
| Tardia | 179 | 604 | 3 724 | 1,58 | 1,87 |

O contraste antecipada menos tardia usa diferenças entre os pares de cada repetição antes de calcular a mediana. Os extremos foram 3,20 a 17,90 ms e 5,50 a 9,33 ms. A leitura aos seis pedidos é exploratória.

A ordem decrescente resolveu menos séries do que a crescente, mas integrou mais de três vezes tantas transições e teve maior custo relativo mediano. O número de séries expostas também é insuficiente. Uma explicação é que resolver séries com várias visitas custa mais. A composição das respostas, a inserção ordenada e a integração variam em conjunto, pelo que a contribuição de cada operação continua por identificar.

## Separar repetições de novas exposições

Cada sequência contém exatamente três cópias das 30 tolerâncias da ronda anterior. Em `cycles`, repetimos a permutação completa três vezes. Em `blocks`, repetimos cada tolerância três vezes antes de avançar. Sem atualizações, ao fim de 90 pedidos, as doze sequências resolveram as mesmas 795 séries e integraram 3 846 transições. Os restantes 60 segmentos de transição puderam ficar por integrar. As doze sequências tiveram 30 pedidos sem resposta guardada e 60 reutilizações.

A inversão sustentada é o primeiro pedido a partir do qual a mediana emparelhada do custo acumulado HYc − ISc permanece positiva até ao pedido 90. Inclui construção, consultas, cópia, manutenção e invalidação. A tabela mostra quantas das 12 sequências por regime apresentaram essa inversão, em cada execução.

| Atualizações | Parede 1 | Parede 2 | CPU 1 | CPU 2 |
|---|---:|---:|---:|---:|
| 0 | 10 | 8 | 12 | 12 |
| 1 | 8 | 11 | 9 | 12 |
| 5 | 6 | 1 | 7 | 1 |

Com cinco atualizações, os ciclos originaram 90 pedidos sem resposta guardada e os blocos apenas 30. Os blocos também alteram a versão do sinal em que cada tolerância aparece. O contraste com atualizações combina, portanto, reutilização e exposição a versões diferentes.

**Análise exploratória com construção comum.** Para avaliar a sensibilidade ao custo inicial, substituímos a diferença de construção de cada sequência pela mediana das doze diferenças sem atualização (−7,43 e −6,78 ms). Somámos este valor à curva mediana de consulta. Nos dois processos e nas seis ordens, agrupar as repetições atrasou a inversão. Na ordem crescente, passou do pedido 21 para o 61 em ambas as execuções. Esta padronização descreve um cenário calculado. Os tempos observados permanecem nas curvas originais.

## Desenho e reprodução

Reutilizámos os [1 200 sinais de desenvolvimento](../../runs/SIEVE/README.md) e os índices com memória da [sexta ronda](../../round6/SIEVE/run.py). A ordem original começa por 4, 0, 2 e 8 e continua pelos restantes múltiplos de 0,5 até 14,5. A permutação aleatória usa a semente 808. As ordens antecipada e tardia escolhem sucessivamente a tolerância que maximiza ou minimiza o número de novas séries com L ≤ τ < U, com desempate pela ordem original. Usam os sinais completos para construir um contraste diagnóstico, sem cobrar essa preparação aos índices. Não são políticas de seleção em tempo real.

Distribuímos os pedidos igualmente por uma, duas ou seis versões. Com atualizações, as últimas 6 de 64 ou 51 de 512 leituras chegam num ou cinco lotes. Cada processo alternou os métodos em seis pares por condição. As [contagens](work.csv) foram obtidas separadamente. `unique_ids` conta séries refinadas pela primeira vez, `refinements` inclui novos refinamentos após atualização e `integrated` soma as transições efetivamente integradas por HYc. Cruzar os dados por `updates, order, mode, q`.

Todas as **77 760 consultas cronometradas** coincidiram com os identificadores da referência racional independente. Os testes verificam permutações, empates, integridade dos índices, cópias, invalidação e contagens. A primeira execução incluiu a geração das contagens e consumiu 31,06 s de CPU e 35,75 s de parede. A segunda reutilizou as contagens e consumiu 32,33 e 34,03 s. O máximo residente foi 77,3 MiB em macOS com Python 3.12.12. A carga concorrente não foi isolada. As duas execuções são repetições técnicas sem avaliação externa.

| Execução | Eventos em ns | Curvas em ms | Resumo |
|---|---|---|---|
| Primeira | [JSONL](timing.jsonl) | [CSV](curves.csv) | [CSV](summary.csv) |
| Segunda | [JSONL](repeat.jsonl) | [CSV](repeat_curves.csv) | [CSV](repeat_summary.csv) |

Em `sustained`, 0 indica ausência de inversão sustentada e −1 indica que HYc não começou à frente. As colunas `crossed` e `initial_HY` contam inversões individuais e pares inicialmente favoráveis a HYc. As medianas de fase não são aditivas.

Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO`. Os tempos existentes são protegidos contra sobrescrita.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat.jsonl --check
python3.12 -B run.py --measure nova.jsonl --work novas_contagens.csv --summary novo_resumo.csv --curves novas_curvas.csv
```

O próximo teste deve emparelhar sequências com igual número de séries expostas e dimensão de resposta semelhante, mas números diferentes de transições por série. Se o custo acompanhar as transições sob esse controlo, a integração passa a ser o alvo prioritário de otimização.
