# SIEVE — Series Identification by Evaluating Visit Estimates

![Resolução pelos limites nas mesmas 1 200 séries para quatro tolerâncias.](result.svg)

[Plano científico](../../plans/SIEVE.md) · Desenvolvimento sintético · TraceCheck `b172318`

## Quando bastam as entradas e saídas?

Com tolerância τ = 4, os limites resolveram **1 061 de 1 200 séries (88,4%)** sem calcular a duração linear. Aceitaram 326 e excluíram 735. A passagem exata pelas transições encontrou mais 12 positivas nas 139 séries indecisas, completando as 338 da referência. O erro padrão de Monte Carlo da fração resolvida foi 0,85 pontos percentuais, mantendo os 12 estratos equiponderados e usando a variância amostral dos indicadores dentro de cada estrato. Esta incerteza descreve apenas o gerador.

| Padrão | Regular 64 | Regular 512 | Irregular 64 | Irregular 512 |
|---|---:|---:|---:|---:|
| Sem visita | 100/100 | 100/100 | 100/100 | 100/100 |
| Uma visita | 100/100 | 100/100 | 62/100 | 71/100 |
| Várias visitas | 79/100 | 86/100 | 78/100 | 83/100 |

Cada célula mostra séries decididas pelos limites. Com uma visita regular, entrada e saída somam exatamente 4, o que permite excluir todas. A cadência irregular deixou 67 de 200 por resolver, embora nenhuma excedesse a tolerância. Sem os 400 controlos sem visita, a resolução global desce para 661/800 (82,6%).

**Os limites perdem informação.** As séries 17232209 e 17232273 têm 64 leituras regulares, duas visitas e os mesmos limites [4, 8]. A primeira dá D = 4 e a segunda D = 503/105. Só a segunda satisfaz D > 4. A geometria das travessias pode mudar a decisão mesmo com tempos de transição idênticos em duração.

| τ | Resolvidas em 1 200 | Positivas | D = τ | Transições nas séries indecisas, de 3 906 |
|---:|---:|---:|---:|---:|
| 0 | 1 200 | 800 | 400 | 0 |
| 2 | 879 | 512 | 231 | 654 |
| 4 | 1 061 | 338 | 46 | 438 |
| 8 | 1 022 | 160 | 51 | 1 182 |

A τ = 8, as séries indecisas concentram 30,3% das transições apesar de representarem apenas 14,8% dos casos. A vantagem computacional continua aberta. O rival exato percorre cada série uma vez e só interpola transições. A triagem pode exigir uma segunda leitura. O próximo teste deve cronometrar ambos, incluindo a construção do índice e o custo de voltar aos sinais.

## Método e testes

Executar `python3.12 -B run.py` nesta pasta. Apenas biblioteca padrão. O programa recria [cases.csv](cases.csv) e [summary.csv](summary.csv). Cada identificador numérico é a semente da série. As quatro tolerâncias reutilizam a mesma série. O ensaio escolheu 4 como duas vezes o intervalo médio previsto e 0, 2 e 8 para sensibilidade, em unidades sintéticas.

Cada série começa e termina fora de [0, 4]. Sortear sem reposição duas mudanças por visita, com zero ou uma visita nos dois primeiros estratos e 2–6 visitas equiprováveis no estrato múltiplo. Em cada trecho exterior, manter o lado sorteado e variar a distância inteira à fronteira de 1 a 6. Dentro da faixa, sortear inteiros de 0 a 4. Intervalos regulares valem 2 e irregulares são uniformes em {1, 2, 3}. Os saltos completos pertencem aos controlos determinísticos. A sua prevalência em sinais reais permanece desconhecida.

A referência soma manutenção à esquerda, intervalos com ambos os extremos dentro e tempo linear por subdivisão nos cruzamentos e teste do ponto médio. D é a amplitude das três somas. L acumula saídas e U todas as mudanças entre abaixo, dentro e acima. Aceitar quando L > τ, excluir quando U ≤ τ. Nos restantes casos, o rival calcula D como o máximo entre o tempo das saídas e a contribuição linear nas transições, por interseção dos intervalos de valores com a faixa. Toda a comparação usa inteiros e frações exatas. As colunas de duração admitem frações p/q.

Os testes verificam duplicados sintéticos, número de visitas, L ≤ D ≤ U, identidade do rival e decisões finais. Dez trajetórias fixas em seis escalas têm D especificado independentemente, incluindo constantes, fronteiras, visita isolada e saltos nos dois sentidos. A τ = 4 houve cinco igualdades nestes 60 controlos, todas excluídas. Nenhuma violação dos limites, discrepância do rival, omissão ou inclusão indevida nas 5 040 decisões. Os controlos não entram nas estimativas acima.

Duas execuções produziram CSV idênticos. A primeira demorou 1,84 s reais e 1,74 s de CPU em Python 3.12.12. A repetição atingiu 24,7 MiB de memória residente máxima em macOS. O custo inclui geração, cálculo de todas as alternativas, testes e escrita. Não mede aceleração entre métodos. Nenhuma coleção externa ou amostra reservada foi criada ou consultada.

## Custo observado em memória

Como os limites deixam uma fração pequena de séries indecisas a τ = 4, medimos o custo de calcular os limites e voltar a percorrer as séries indecisas. O rival percorre todas as séries uma vez e calcula diretamente nas transições. Ambos devolvem todas as decisões na mesma ordem. Fixámos cinco repetições, alternando a ordem dos métodos. Cada linha mede uma consulta ao conjunto de 1 200 séries já em memória, sem reutilizar índices. A preparação dos sinais é comum e está fora do relógio.

| τ | Direto (ms) | Triagem (ms) | Razão emparelhada dos tempos de parede, mediana [mín., máx.] |
|---:|---:|---:|---:|
| 0 | 19,80 | 16,81 | 0,849 [0,699, 0,890] |
| 2 | 18,84 | 22,65 | 1,184 [1,136, 1,375] |
| 4 | 19,10 | 18,96 | 1,001 [0,817, 1,065] |
| 8 | 19,56 | 20,59 | 1,063 [0,801, 1,273] |

Cada coluna de tempo mostra a mediana das cinco medições. A mediana das razões é calculada dentro dos pares. Em τ = 4, a razão mediana de CPU também foi 1,001. Em τ = 2 a triagem demorou mais em todas as repetições. Mesmo em τ = 0, a razão mediana ficou acima da meta de 0,80. As diferenças são específicas das implementações Python, da máquina e da carga local, que incluía inferência concorrente. As repetições técnicas não medem variabilidade entre coleções. O ganho de 20% em coleções externas continua por testar. Antes disso, comparar a reutilização dos limites com D já calculado e ordenado para várias consultas.

Executar `python3.12 -B timing.py` para ler as [medições preservadas](timing.csv) ou `python3.12 -B timing.py nova_medicao.csv` para medir novamente sem sobrescrever o original. O programa mostra os tempos em ms para ambos os relógios, identificados pelos nomes das colunas em nanossegundos.
