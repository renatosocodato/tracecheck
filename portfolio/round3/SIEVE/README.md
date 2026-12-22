# SIEVE — Series Identification by Evaluating Visit Estimates

[Plano](../../plans/SIEVE.md) · [Segunda ronda](../../round2/SIEVE/README.md) · Desenvolvimento sintético em `b3f3224`

## O que explica o custo de reutilizar as durações?

Ao fim de 30 consultas, **ordenar reduziu o tempo de parede em 30 dos 30 pares com cálculo diferido e em 26 dos 30 com cálculo imediato**. Mantendo a pesquisa ordenada, calcular de imediato foi mais rápido em 25 dos 30 pares. A vantagem observada na segunda ronda combina, portanto, dois efeitos. A escolha de pesquisa contribui para o ganho mesmo quando se mantém o cálculo diferido.

Na sequência original com séries completas, adiar o cálculo poupou 3,87 ms na primeira consulta ordenada e custou mais 3,66 ms ao fim de 30. Com atualização, os valores correspondentes foram 4,11 ms poupados e 1,94 ms adicionais. São medianas de diferenças dentro da mesma repetição. O custo de acumular transições pendentes depende de quantos pedidos chegam depois.

## Comparação fatorial

Cada método devolve o conjunto de identificadores com D > τ na faixa fechada [0, 4]. D é a amplitude das três estimativas de duração. Os quatro métodos usam a mesma deteção de transições, a mesma aritmética exata e o mesmo estado incremental da [implementação anterior](../../round2/SIEVE/run.py).

| Cálculo | Pesquisa linear | Pesquisa ordenada |
|---|---|---|
| Imediato | IL percorre os valores de D já calculados | IS pesquisa D ordenado por bisseção |
| Diferido | DL percorre os limites L e U de cada série | DS pesquisa duas listas ordenadas, L e U |

DS aceita diretamente os identificadores com L > τ. Retira esses identificadores do conjunto com U > τ e calcula D nos restantes candidatos. DL e DS guardam a contribuição linear integrada e só processam as transições ainda pendentes. Os limites mantêm-se após o refinamento. Ambos os métodos ordenados reconstroem as listas após a atualização. A interação inclui o custo de manter dois índices e de formar a diferença de conjuntos em DS.

### Tempos acumulados e interação aos 30 pedidos

Medianas em ms de parede, incluindo construção. A poupança por ordenar é IL − IS ou DL − DS. A interação é (IL − IS) − (DL − DS), calculada em cada repetição antes da mediana. Um valor negativo indica maior poupança por ordenar com cálculo diferido. Os extremos entre parênteses mostram a dispersão das cinco repetições.

| Dados e ordem | IL | IS | DL | DS | Poupança imediata | Poupança diferida | Interação (mín., máx.) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Completos, original | 26,27 | 17,24 | 31,10 | 20,50 | 7,98 | 9,45 | −1,57 (−15,76 a −0,43) |
| Completos, crescente | 22,65 | 16,59 | 30,89 | 25,33 | 5,79 | 11,34 | −4,91 (−6,66 a 5,91) |
| Completos, decrescente | 25,80 | 16,57 | 31,39 | 23,55 | 6,86 | 7,16 | −0,27 (−23,05 a 5,43) |
| Atualizados, original | 24,28 | 20,00 | 31,28 | 22,38 | 3,49 | 10,59 | −7,10 (−24,41 a 3,17) |
| Atualizados, crescente | 23,04 | 18,79 | 40,41 | 30,96 | 4,32 | 10,85 | −5,75 (−18,53 a 5,10) |
| Atualizados, decrescente | 25,16 | 24,30 | 42,86 | 23,60 | 4,52 | 18,09 | −12,94 (−66,12 a 4,40) |

A interação mediana foi negativa também em CPU nas seis condições, de −10,89 a −1,14 ms. Só a ordem original sem atualização manteve o sinal nas cinco repetições de parede. Na ordem decrescente após atualização, DS teve mediana marginal inferior a IS, mas perdeu em três dos cinco pares, com custo adicional emparelhado mediano de 1,73 ms. Preservámos as duas medições de IS acima de 40 ms. A carga concorrente local não foi isolada.

## Desenho e alcance

Reutilizámos os [1 200 sinais de desenvolvimento](../../runs/SIEVE/README.md) em memória. No cenário atualizado, consultar primeiro a τ = 4 sem as últimas 6 de 64 ou 51 de 512 leituras, incorporar essas leituras incluindo o intervalo de ligação e só então iniciar a sequência de 30. A manutenção isolada custou medianas de parede de 2,28, 3,10, 1,62 e 2,18 ms para IL, IS, DL e DS nas 15 medições por método. A sequência original começa por 4, 0, 2 e 8 e continua com os restantes múltiplos de 0,5 entre 0 e 14,5 em ordem crescente. As alternativas ordenam as mesmas 30 tolerâncias nos dois sentidos. Os custos intermédios correspondem a prefixos diferentes. Só a sequência completa iguala a composição.

Cada repetição começou sem índice, com rotação da ordem dos métodos. Cronometrámos construção, consulta, atualização e materialização dos identificadores. Geração, referência e verificação ficaram fora desses tempos. As 3 660 consultas devolveram exatamente os identificadores da referência racional independente por subdivisão, incluindo a exclusão de 46 empates a τ = 4 nas séries completas. Os 60 controlos determinísticos foram verificados antes e depois da atualização, com pedidos duplicados. O processo de medição consumiu 6,55 s de CPU, 6,85 s de parede e 31,7 MiB de memória residente máxima em macOS com Python 3.12.12.

As repetições medem variação técnica nos mesmos sinais. Não houve avaliação externa. Uma explicação alternativa para o custo de DS é voltar a selecionar candidatos já resolvidos. O próximo teste deve transferir cada D calculado para uma lista exata ordenada, retirar o identificador das listas de limites e cobrar a manutenção destas três listas. Se essa variante não recuperar o custo adicional aos 30 pedidos, conservar IS como referência para essa carga.

## Reprodução offline

Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` aos comandos que verificam ou medem.

```sh
python3.12 -B run.py
python3.12 -B run.py --check
python3.12 -B run.py --measure nova.csv --contrasts novos_contrastes.csv
python3.12 -B run.py --archive nova.csv --check
```

O primeiro comando resume [os eventos](timing.csv). A verificação reconstrói as referências, repete cada combinação uma vez e confere a sequência, contagens e somas das cinco repetições. A medição limita a CPU a 150 s e recusa sobrescrita. Em [contrastes](contrasts.csv), os tempos e diferenças estão em nanossegundos por cenário, ordem, número de consultas, relógio e repetição. `defer_L` e `defer_S` medem o custo diferido menos o imediato. No ficheiro de eventos, `cum_` indica acumulação desde a construção.

## Repetição técnica durante a integração

Repetimos a medição com o mesmo código e as mesmas séries para avaliar a sensibilidade à carga local. Aos 30 pedidos, ordenar poupou tempo de parede em 30/30 pares com cálculo diferido e 27/30 com cálculo imediato. Com pesquisa ordenada, o cálculo imediato venceu 20/30 pares. Nas séries completas em ordem original, adiar o cálculo custou mais 2,69 ms na primeira consulta, invertendo o sinal da primeira medição, e mais 9,62 ms aos 30 pedidos. A escolha para uma consulta isolada permanece incerta. Os [eventos](repeat.csv) e [contrastes](repeat_contrasts.csv) estão separados dos originais. A segunda execução demorou 7,74 s de parede e 7,31 s de CPU.
