# SIEVE — Series Identification by Evaluating Visit Estimates

![Após 30 consultas, os limites custaram 2,21 e 1,45 vezes o tempo de ordenar D, na primeira execução.](result.svg)

[Plano](../../plans/SIEVE.md) · [Primeira ronda](../../runs/SIEVE/README.md) · Desenvolvimento sintético sobre `d9d403c`

## Quanto custa reutilizar o índice?

**Ao fim de 30 consultas, calcular D nas transições e ordenar uma vez por versão foi mais rápido nas cinco repetições.** Com as séries completas desde o início, os limites L e U custaram 2,21 vezes o tempo de D ordenado. Com uma consulta ao prefixo e atualização, a razão caiu para 1,45. A primeira consulta depois da atualização favoreceu os limites na mediana, com inversão numa repetição. A construção mais barata pode compensar durante poucas consultas.

Tempos acumulados em ms para as 1 200 séries. Cada célula de método mostra as medianas de parede / CPU. A última coluna dá a mediana das cinco razões de parede emparelhadas e os extremos. Q conta consultas à série completa. As linhas com atualização incluem ainda uma consulta anterior ao prefixo.

| Cenário | Q | Direto | D ordenado | Limites | Limites / ordenado |
|---|---:|---:|---:|---:|---:|
| Completo | 1 | 18,71 / 16,20 | 16,41 / 16,41 | 15,35 / 14,49 | 0,96 [0,53–1,32] |
| Completo | 5 | 89,75 / 86,79 | 16,46 / 16,46 | 20,56 / 19,39 | 1,27 [0,62–1,54] |
| Completo | 30 | 616,72 / 575,30 | 16,64 / 16,62 | 36,82 / 35,38 | 2,21 [1,51–2,71] |
| Atualizado | 1 | 30,67 / 29,84 | 25,03 / 22,22 | 16,11 / 15,97 | 0,63 [0,47–1,01] |
| Atualizado | 5 | 119,28 / 110,24 | 25,13 / 22,32 | 18,94 / 18,40 | 0,72 [0,55–1,11] |
| Atualizado | 30 | 617,07 / 575,03 | 25,49 / 22,64 | 37,69 / 36,97 | 1,45 [1,13–1,91] |

Por consulta, dividindo pelo número total de pedidos (30 ou 31), o custo amortizado de parede foi 20,56, 0,55 e 1,23 ms no cenário completo e 19,91, 0,82 e 1,22 ms no atualizado, pela ordem da tabela. Só a atualização custou 6,10 ms para D ordenado e 1,66 ms para os limites. O método direto lê tudo no pedido seguinte.

## O que se reutiliza

A faixa fechada é [0, 4]. D mede a diferença entre a maior e a menor das três durações. Os métodos partilham a deteção de mudanças de categoria. O direto recalcula D em cada pedido. O segundo acumula separadamente o tempo de saída e o excesso linear sobre a duração por extremos, ordena os máximos desses dois termos e usa pesquisa binária. O terceiro percorre os limites de todas as séries em cada consulta, conserva as transições pendentes e só integra as necessárias quando L ≤ τ < U. Guarda a soma exata já integrada. Na atualização, os dois índices incorporam o intervalo de ligação e o segmento novo. O segundo reordena todos os valores.

A τ = 4, os limites adiaram 3 468 das 3 906 integrações no cenário completo. Após 30 consultas restavam apenas 60. Além desta perda de poupança, a pesquisa linear repete comparações mesmo com a soma em memória. Nas 150 consultas individuais deste cenário, sem construção, a latência mediana de parede foi 0,620 ms [0,065–2,609] para os limites e 0,006 ms [0,003–0,020] para D ordenado. Para separar o efeito da pesquisa do custo de interpolação, o próximo ensaio deve cruzar cálculo imediato ou diferido com pesquisa linear ou ordenada, variando a ordem dos pedidos.

## Protocolo e verificação

Reutilizámos os mesmos sinais sintéticos em memória. Reservámos para a atualização as últimas 6 de 64 ou 51 de 512 leituras, arredondando 10%. O prefixo recebeu τ = 4. Nos dois cenários aplicámos 4, 0, 2 e 8, seguidos dos restantes múltiplos de 0,5 entre 0 e 14,5 por ordem crescente. Cada Q é um prefixo da mesma sequência. As cinco repetições começaram com índices vazios e ordem rotativa dos métodos. Os relógios incluem construção, atualização, consultas e materialização do conjunto de identificadores. Geração, referência, testes, contagem de pendências e escrita ficam fora dos tempos por método.

Comparámos os conjuntos completos com a integração racional independente por subdivisão. **Zero discrepâncias em 915 consultas cronometradas.** A τ = 4, recuperámos 297 identificadores no prefixo e 338 após atualização, excluindo respetivamente 63 e 46 empates pela regra estrita D > τ. Os 60 controlos determinísticos também foram testados com consultas repetidas. Nenhuma coleção externa ou amostra de confirmação foi usada.

O processo completo em Python 3.12.12 sobre macOS consumiu 10,01 s de CPU, 10,47 s de parede e 28,9 MiB de memória residente máxima. A carga concorrente local não foi isolada. Os intervalos são extremos técnicos desta execução. A vantagem em coleções externas continua por determinar.

## Reprodução

Na pasta deste estudo, executar com Python 3.12 e biblioteca padrão em sistema Unix. O primeiro comando resume [os tempos preservados](timing.csv), o segundo reconstrói as referências e verifica as respostas e o terceiro cria um ficheiro novo, recusando sobrescrita. A medição limita o processo a 120 s de CPU. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO` aos dois últimos comandos.

```sh
python3.12 -B run.py
python3.12 -B run.py --check
python3.12 -B run.py --measure nova_medicao.csv
```

Em [timing.csv](timing.csv), cada linha corresponde a um evento. `cpu_ns` e `wall_ns` medem esse evento e as colunas `cum_` acumulam desde a construção. `pending` conta transições por integrar. As tolerâncias fracionárias usam a forma p/q.

## Repetição depois da inferência

Repetimos o mesmo ensaio após a conclusão das chamadas ao Qwen, sem controlar a restante carga da máquina. Após 30 consultas, a razão mediana de tempos de parede entre limites e D ordenado foi **1,65 [1,19–2,27]** com as séries completas e **2,22 [1,99–2,34]** com atualização. Ordenar D venceu nas cinco repetições em ambos os cenários, como na execução inicial. Na primeira consulta depois de atualizar, a razão mediana passou de 0,63 para 1,04 [0,76–1,29]. Assim, a vantagem inicial dos limites nesse cenário não foi estável. Não é possível atribuir a mudança à carga de inferência.

Esta execução consumiu 9,97 s de CPU e 10,68 s de parede. Executar `python3.12 -B run.py --check --archive repeat.csv` para verificar os [tempos da repetição](repeat.csv). A figura usa os tempos da primeira execução. As razões são comparações técnicas entre as implementações ensaiadas e não demonstram uma vantagem geral de qualquer estratégia de indexação.
