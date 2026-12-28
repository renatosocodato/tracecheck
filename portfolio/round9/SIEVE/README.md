# SIEVE — Series Identification by Evaluating Visit Estimates

[Nona ronda de desenvolvimento](../../plans/SIEVE.md) · [Leitura e desenho registados antes das medições](DESIGN.md) · TraceCheck `dd7da41`

## O que custa avaliar uma série?

**O número de transições e o número de séries avaliadas contribuíram separadamente para o custo de consulta.** Mantendo 900 transições e os mesmos 75 identificadores positivos, distribuí-las por 450 séries em vez de 150 acrescentou 3,47 e 4,78 µs por série adicional ao custo relativo do híbrido. Mantendo o número de séries, cada transição adicional custou entre 1,10 e 1,66 µs nas quatro estimativas medianas de parede.

**Incluindo a construção, o híbrido foi mais rápido na mediana ao primeiro pedido e o imediato aos 30 e 90 pedidos**, nas seis ordens da [ronda anterior](../../round8/SIEVE/README.md) e nos dois processos. Os trios emparelhados mostraram o limite desta conclusão. Uma diferença de trabalho observável na consulta pode ficar encoberta pela variabilidade do custo de construir os índices.

## Controlo com a mesma resposta

HYc calcula o desacordo D quando os limites deixam uma série indecisa e transfere o resultado para uma lista ordenada. ISc calcula e ordena todos os D durante a construção. Ambos guardam as respostas e devolvem cópias. Definimos Δ como tempo de HYc menos tempo de ISc. Cada estimativa abaixo é uma diferença de Δ dentro do mesmo bloco, dividida pelo número adicional de operações. Valores positivos indicam maior custo relativo de HYc.

| Comparação na consulta | Unidade | Mediana 1 [mín., máx.] | Mediana 2 [mín., máx.] | Contrastes positivos |
|---|---|---:|---:|---:|
| 150 séries, 300 → 900 transições | µs/transição | 1,28 [0,99 a 2,13] | 1,66 [1,03 a 2,39] | 8/8 e 8/8 |
| 450 séries, 900 → 2 700 transições | µs/transição | 1,40 [−0,03 a 1,74] | 1,10 [0,47 a 1,77] | 7/8 e 8/8 |
| 900 transições, 150 → 450 séries | µs/série | 3,47 [1,62 a 12,88] | 4,78 [1,40 a 10,31] | 8/8 e 8/8 |

Cada condição contém 600 séries de 64 leituras com a mesma grelha temporal. As indecisas alternam entre o exterior e o valor 2 na faixa [0, 4], com duas travessias de duração 6 ou seis de duração 2. Em ambas, L = 6 e U = 12. A τ = 6, as mesmas 75 séries com valor exterior −1 dão D = 8. As outras indecisas usam −2 e dão D = 6, excluído pela desigualdade estrita. As restantes séries são constantes.

A estimativa por série inclui a remoção dos limites, a comparação e a inserção ordenada. A distribuição das transições pelas séries também muda. Estes custos são incrementos específicos desta implementação. Ao incluir a construção, o contraste por transição mudou de sinal entre processos nos dois tamanhos. Parte da integração ocorre antes do pedido em ISc.

## Mesmo número de avaliações, ordens opostas

Entre os 4 060 trios das 30 tolerâncias, selecionámos por contagem o par com maior separação de transições sob igualdade de avaliações e volume de resposta. Nos [1 200 sinais completos](../../runs/SIEVE/README.md), ambos exigiram 384 avaliações e devolveram 448 identificadores somados nos três pedidos. As tolerâncias 4, 11 e 11,5 exigiram 2 480 transições. As tolerâncias 6,5, 7 e 14 exigiram 3 000.

| Ordem | Δ adicional de consulta para 520 transições, ms | Δ adicional com construção, ms |
|---|---:|---:|
| Crescente | +0,19 / +0,43 | +1,66 / −0,22 |
| Decrescente | +0,80 / +1,67 | −0,41 / +0,37 |

As células mostram a primeira e a segunda execução. Na ordem crescente, o contraste de consulta foi positivo em 4/8 e 5/8 blocos. Na decrescente, em 6/8 nos dois processos. Inverter a ordem mantendo as mesmas séries e transições finais alterou Δ de consulta em −0,09 e −0,46 ms no trio mais leve e +0,88 e +0,62 ms no mais pesado. Todos os intervalos entre extremos incluíram zero. A composição das respostas por pedido e a sequência de inserções continuam a variar. A direção mediana é compatível com o controlo, mas o efeito isolado da ordem permanece incerto.

## Estabilidade do custo acumulado

Repetimos três vezes cada uma das seis permutações originais. Cada sequência terminou com 795 avaliações, 3 846 transições integradas e 23 922 identificadores devolvidos. A tabela mostra a mediana das seis medianas emparelhadas de parede, em ms, e a frequência de menor custo total de HYc nos 48 pares técnicos. Inclui construção, consultas, memória e cópia.

| Pedidos | Δ total 1 / 2 | Pares favoráveis a HYc 1 / 2 |
|---:|---:|---:|
| 1 | −4,68 / −4,60 | 40 / 39 |
| 6 | −1,76 / −1,09 | 28 / 25 |
| 30 | +2,43 / +2,32 | 15 / 10 |
| 90 | +2,39 / +2,33 | 15 / 11 |

Aos 90 pedidos, as diferenças correspondentes de CPU foram +2,19 e +2,62 ms. A mediana não implica vitória em cada par. A grelha de quatro leituras não localiza uma inversão universal. O próximo teste deve manter fixas as contribuições lineares e a ordem de exposição, comparando inserção individual com fusão em lote para medir quanto do custo por série provém da manutenção da lista.

## Reprodução offline

Executámos oito blocos por condição em cada processo, com índices novos, ordem dos métodos alternada e condições baralhadas por bloco. Mantivemos os sinais completos sem atualização para isolar a ordem. Os dois processos usaram as mesmas séries sintéticas de desenvolvimento. As 17 792 consultas devolveram os conjuntos exatos da referência racional por subdivisão. As contagens foram obtidas fora do relógio e coincidiram entre processos. Os processos consumiram 21,97 e 22,64 s de CPU, 23,58 e 23,87 s de parede e no máximo 69,7 MiB residentes em macOS com Python 3.12.12. A carga concorrente não foi isolada.

| Execução | Eventos | Trabalho | Pares | Resumo | Contrastes |
|---|---|---|---|---|---|
| 1 | [JSONL](first/timing.jsonl) | [CSV](first/work.csv) | [CSV](first/pairs.csv) | [CSV](first/summary.csv) | [CSV](first/contrasts.csv) |
| 2 | [JSONL](repeat/timing.jsonl) | [CSV](repeat/work.csv) | [CSV](repeat/pairs.csv) | [CSV](repeat/summary.csv) | [CSV](repeat/contrasts.csv) |

Os eventos registam CPU e parede em ns. Os pares e resumos usam ms e os contrastes µs após divisão por `divisor`. As fases são resumidas separadamente. Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO`. O programa recusa sobrescrever pastas existentes.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat --check
python3.12 -B run.py --measure nova
```
