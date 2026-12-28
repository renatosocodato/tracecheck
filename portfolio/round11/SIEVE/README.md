# SIEVE — Series Identification by Evaluating Visit Estimates

[Décima primeira ronda](../../plans/SIEVE.md) · [Leitura e desenho anteriores às medições](DESIGN.md) · TraceCheck `e9c8b88`

## Quando compensa alternar entre inserção e reordenação?

**Para o mesmo lote de 100 entradas, reordenar venceu nas nove condições com uma lista anterior de 100 elementos e em nenhuma com uma lista de 1 200.** A dimensão anterior altera a escolha mesmo quando se controlam a posição relativa e os empates. A regra de alternância escolheu o método estático com menor tempo mediano em 230 de 252 condições (91,3%) nos dois processos. Esse acerto local não garantiu menor tempo total. Aos 90 pedidos, nenhuma das seis ordens mostrou vantagem mediana repetida da regra sobre o índice imediato.

A [ronda anterior](../../round10/SIEVE/README.md) mostrou vantagem da reordenação nos 25 lotes observados com pelo menos 100 entradas. A nova grelha delimita essa leitura. Um lote desse tamanho pode ser pequeno em relação à lista que seria necessário percorrer.

## Posição, dimensão e empates

I insere cada novo par por bisseção à direita dos empates. T acrescenta o lote e aplica a ordenação estável nativa. A regra A usa T quando o lote b tem pelo menos 16 entradas e 8b ≥ n, onde n é o tamanho anterior. Usa I nos restantes casos. Fixámos a regra antes da medição e mantivemo-la nas duas execuções.

A tabela conta as condições em que T teve menor mediana das diferenças emparelhadas de parede face a I, entre nove combinações de posição e empate. As contagens foram iguais nas duas execuções.

| Lista anterior | b = 4 | 16 | 32 | 64 | 100 | 200 | 450 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0 | 0 | 6 | 9 | 9 | 9 | 9 |
| 400 | 0 | 0 | 0 | 6 | 8 | 9 | 9 |
| 800 | 0 | 0 | 0 | 0 | 6 | 9 | 9 |
| 1 200 | 0 | 0 | 0 | 0 | 0 | 6 | 9 |

Cada lote entrou depois de 25%, 50% ou 75% da lista. Usámos valores racionais distintos baralhados na mesma lacuna, valores iguais entre si nessa lacuna ou valores iguais à chave imediatamente anterior. T venceu em 29/84 condições com valores distintos e 42/84 em cada regime de empate. Por posição, venceu em 38, 38 e 37 das 84 condições, respetivamente. A concentração em uma única lacuna por lote limita a transferência para posições dispersas.

Nos mesmos 22 desacordos em ambas as execuções, A escolheu T quando I tinha menor mediana. Em 16 desses casos os valores eram distintos. A diferença mediana entre A e a operação selecionada foi +0,120 e +0,121 µs por lote, incluindo a chamada de decisão. Face ao melhor método estático de cada célula, identificado depois da medição, foi +0,222 e +0,156 µs. O maior excesso mediano por célula chegou a 107,43 e 70,86 µs. A comparação por célula serve de referência descritiva. O método mais rápido de cada célula não é conhecido antecipadamente.

## Percursos completos

Os três híbridos partilham a implementação de consulta. A calcula a regra sobre o conjunto de candidatos já disponível, incluindo quando está vazio. Pedidos atendidos pela memória dispensam essa decisão. Nos 85 lotes não vazios dos 14 regimes, A escolheu I 58 vezes e T 27. S calcula todos os desacordos D na construção e ordena-os de imediato. Todos devolvem cópias dos conjuntos de identificadores com D acima da tolerância.

As diferenças abaixo incluem construção e consulta. Valores negativos favorecem A. Cada célula apresenta a primeira e a segunda execução. Calculámos primeiro diferenças dentro de cada bloco, depois medianas nos oito blocos por ordem e por fim a mediana das seis ordens. A fase de consulta inclui cálculo, decisão, manutenção e cópias.

| Aos 90 pedidos | Consultas, ms | Total, ms | Pares com A mais rápido, de 48 |
|---|---:|---:|---:|
| A − I | −0,453 / −0,243 | −0,143 / −0,070 | 25 / 29 |
| A − T | −0,202 / −0,323 | +0,086 / −0,247 | 21 / 35 |
| A − S | +8,527 / +8,283 | +1,825 / +1,475 | 10 / 9 |

A diferença total de CPU entre A e S foi +1,860 e +1,477 ms. A venceu I e T na mediana em ambas as execuções apenas na ordem que antecipou a exposição das séries indecisas. Nessa ordem, perdeu para S por 3,28 e 1,59 ms. Nos quatro controlos de pedido único, A venceu I no total em todos os casos, mas perdeu para S nos quatro. Nos quatro trios emparelhados, A venceu S no total nos dois processos apesar de ter consultas mais demoradas.

### Quando se inverte a vantagem de construção?

Com as 1 200 séries completas, A foi mais rápido na mediana ao primeiro pedido nas seis ordens. Aos seis pedidos venceu em quatro. Aos 30 e 90 pedidos venceu em zero ordens na primeira execução e numa na segunda. A tabela mostra o primeiro pedido em que S recuperou a diferença de construção e permaneceu à frente até ao pedido 90, na curva mediana de parede.

| Ordem | Execução 1 | Execução 2 |
|---|---:|---:|
| Original | 21 | 23 |
| Crescente | 17 | Sem inversão sustentada |
| Decrescente | 25 | 23 |
| Exposição antecipada | 2 | 4 |
| Exposição tardia | 21 | 23 |
| Aleatória | 3 | 3 |

Na ordem crescente, A − S passou de +2,93 ms [1,59 a 45,08] para −0,026 ms [−7,82 a 1,79]. Os extremos são técnicos. A diferença de construção variou mesmo entre os híbridos que partilham o mesmo algoritmo inicial. O próximo teste deve variar a dispersão das posições dentro de cada lote a n e b fixos e medir se usar uma estimativa barata de empates recupera o próprio custo. A vantagem local só justificará mudar de método se sobreviver à comparação completa com S.

## Reprodução offline

As duas execuções usaram oito blocos com ordem dos regimes baralhada e rotação dos métodos. Na grelha isolada, copiámos a lista antes do relógio e incluímos a formação dos pares. Cada bloco teve seis repetições internas até 64 entradas e duas acima. A referência ordenou por valor e ordem de chegada. No percurso completo, os híbridos coincidiram nas séries, transições, durações e listas ordenadas após cada evento. As 35 584 consultas devolveram os conjuntos da referência racional independente. Não houve atualização dos sinais nem avaliação externa.

Os processos consumiram 34,67 e 32,01 s de CPU, 35,53 e 32,04 s de parede e no máximo 96,5 MiB residentes em macOS com Python 3.12.12. A carga concorrente não foi isolada.

| Processo | Grelha bruta | Diferenças locais | Trabalho | Eventos | Curvas | Resumo |
|---|---|---|---|---|---|---|
| 1 | [CSV](first/maintenance.csv) | [CSV](first/surface.csv) | [CSV](first/work.csv) | [JSONL](first/timing.jsonl) | [CSV](first/curves.csv) | [CSV](first/summary.csv) |
| 2 | [CSV](repeat/maintenance.csv) | [CSV](repeat/surface.csv) | [CSV](repeat/work.csv) | [JSONL](repeat/timing.jsonl) | [CSV](repeat/curves.csv) | [CSV](repeat/summary.csv) |

Os tempos brutos estão em ns, os contrastes da grelha em µs e os percursos em ms. Em cada par subtrai-se o segundo método ao primeiro. `decision` compara A com a operação escolhida e `gap` com a menor mediana estática. `sustained` vale zero se não houver inversão sustentada em relação à construção.

Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO`. As medições exigem uma pasta nova.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat --check
python3.12 -B run.py --measure nova
```
