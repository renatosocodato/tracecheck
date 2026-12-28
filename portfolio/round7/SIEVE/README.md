# SIEVE — Series Identification by Evaluating Visit Estimates

[Plano](../../plans/SIEVE.md) · [Sexta ronda](../../round6/SIEVE/README.md) · Desenvolvimento sintético sobre `c6c8e6d`

## Quando se recupera o custo de ordenar todos os valores?

**Com os índices já construídos e a memória de respostas vazia, o índice imediato ordenado (ISc) gastou menos tempo de consulta do que o híbrido (HYc) nas 18 condições das duas medições**, pela mediana das diferenças emparelhadas de parede na primeira passagem. Ao incluir a construção e as atualizações, só o ciclo de 30 tolerâncias favoreceu ISc de forma repetida nos três regimes de atualização. O número de pedidos que compensou a construção mais cara variou entre medições.

A diferença entre os índices diminuiu quando apagámos as respostas e repetimos os mesmos pedidos sem reconstruir o índice. Nas séries completas com ciclo de 30, a vantagem de consulta de ISc passou de 8,22 para 0,46 ms na primeira medição e de 9,37 para 0,57 ms na segunda. O híbrido conserva as durações que já calculou. A redução é compatível com o custo de resolver séries pela primeira vez. A ordem fixa das passagens também permite efeitos de aquecimento.

### Ciclo de 30 tolerâncias

Cada célula dá a primeira e a segunda medição. O custo é HYc menos ISc, em ms de parede, com mediana de oito pares. Valores positivos favorecem ISc. A inversão sustentada é o primeiro pedido após o qual a diferença acumulada mediana permanece estritamente positiva até ao pedido 90, incluindo esse primeiro pedido. O custo acumulado desta comparação inclui construção, atualizações e primeira passagem.

| Atualizações | Pedidos por versão | Inversão sustentada | Pares com inversão entre os que começaram a favor de HYc | Custo acumulado aos 90 pedidos | Só consultas após reinício |
|---:|---:|---:|---:|---:|---:|
| 0 | 90 | 9 / 21 | 6 de 7 / 6 de 8 | +3,14 / +2,03 | +0,46 / +0,57 |
| 1 | 45 | 14 / 19 | 7 de 8 / 6 de 8 | +2,84 / +6,04 | +1,31 / +1,56 |
| 5 | 15 | 21 / 4 | 3 de 7 / 5 de 7 | +1,53 / +6,03 | +1,27 / +1,97 |

Com cinco atualizações, a primeira medição favoreceu ISc no pedido 4, mas só conservou essa direção a partir do 21. As diferenças individuais aos 90 pedidos variaram de −29,94 a +28,68 ms. A mediana por pedido pode mudar de par ao longo da sequência. A sua inversão não é a mediana das inversões individuais. Em CPU, a curva mediana cruzou de forma sustentada nos pedidos 9, 21 e 4, respetivamente, nas duas execuções. Estes pontos descrevem a sequência ensaiada. Não estabelecem um limiar geral de troca de índice.

### Quando a vantagem inicial persiste

Com τ fixo em 0, 2, 4 ou 8, HYc conservou a vantagem acumulada aos 90 pedidos em 11 das 12 condições na primeira medição e nas 12 da segunda. A exceção foi τ = 8 sem atualização. A curva mediana inverteu logo no primeiro pedido, embora nenhum dos quatro pares que começou com HYc à frente tenha terminado a favor de ISc. Com um ciclo de quatro tolerâncias, a inversão no pedido 4 sem atualização ou com uma atualização também não se repetiu. Não extrapolámos cruzamentos além da janela observada.

## Como separar os custos

Usámos os [1 200 sinais sintéticos](../../runs/SIEVE/README.md) em memória e os [índices com memorização](../../round6/SIEVE/run.py) da sexta ronda. O ciclo curto percorre 4, 0, 2 e 8. O longo acrescenta os restantes múltiplos de 0,5 de 0 a 14,5 em ordem crescente. Distribuímos 90 pedidos igualmente por uma, duas ou seis versões dos sinais. Com atualizações, as últimas 6 de 64 ou 51 de 512 leituras chegam num ou cinco lotes. A sequência continua de uma versão para a seguinte.

Cada par começa com índices novos. Em cada versão medimos a primeira passagem com memória vazia, apagamos apenas as respostas e repetimos a mesma sequência sobre o índice já utilizado. A atualização seguinte invalida a memória e incorpora o segmento novo. A repetição pode afetar o estado de aquecimento da máquina. A medição inclui a cópia de cada resposta. Os pedidos de confirmação de identidade e a preparação comum dos sinais ficam fora dos relógios.

Os [perfis acumulados](curves.csv) separam cinco quantidades em ms. `first` e `replay` somam apenas consultas nas respetivas passagens. `ready` inclui a primeira passagem e as atualizações. `total` acrescenta a construção. `actual` soma todas as fases, incluindo remoção das respostas e segunda passagem, até ao pedido correspondente da repetição. É o custo efetivamente medido para os dois percursos, com 180 pedidos no fim. As curvas representam medianas das diferenças dentro de cada par. Nos resumos e pares, `sustained` igual a 0 significa ausência de inversão sustentada até 90 e −1 indica que HYc não começou à frente.

## Verificação e reprodução offline

Os dois processos alternaram a ordem dos métodos e baralharam as condições em cada uma das oito repetições. As **103 680 consultas cronometradas** devolveram os identificadores da referência racional independente. Os testes cobrem empates, cópias alteradas pelo consumidor, invalidação, reinício e cruzamentos transitórios. A primeira execução consumiu 22,94 s de CPU e 26,44 s de parede. A segunda consumiu 23,84 e 27,42 s. O máximo residente foi 74,25 MiB em macOS com Python 3.12.12. As repetições são técnicas, com carga local não isolada. Não houve teste externo.

| Execução | Eventos brutos | Diferenças acumuladas | Pares individuais | Resumo |
|---|---|---|---|---|
| Primeira | [JSONL](timing.jsonl) | [CSV](curves.csv) | [CSV](pairs.csv) | [CSV](summary.csv) |
| Segunda | [JSONL](repeat.jsonl) | [CSV](repeat_curves.csv) | [CSV](repeat_pairs.csv) | [CSV](repeat_summary.csv) |

Cada linha JSONL identifica atualizações, sequência, repetição, posição e método. Cada evento regista fase, versão, CPU e parede em ns. As consultas acrescentam tolerância, número de identificadores e empates. Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO`. O programa recusa sobrescrita.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat.jsonl --check
python3.12 -B run.py --measure nova.jsonl --summary novo_resumo.csv --curves novas_curvas.csv --pairs novos_pares.csv
```

O próximo teste deve permutar a ordem das mesmas 30 tolerâncias e comparar o custo acumulado no momento da primeira exposição de cada série indecisa. Se o cruzamento acompanhar essas exposições em vez do número de pedidos, a diversidade das consultas explicará melhor o custo de amortização.
