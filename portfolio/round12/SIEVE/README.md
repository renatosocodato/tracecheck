# SIEVE — Series Identification by Evaluating Visit Estimates

[Décima segunda ronda](../../plans/SIEVE.md) · [Leitura e desenho anteriores às medições](DESIGN.md) · TraceCheck `92864a7`

## Compensa estimar a dispersão e os empates?

**Nos percursos completos, a estimativa não alterou nenhuma das 85 decisões de manutenção.** A nova regra B examinou as primeiras oito chaves em seis lotes. Em todos encontrou três ou quatro repetições e classificou a dispersão como baixa. Tanto B como a [regra anterior A](../../round11/SIEVE/README.md) escolheram 58 inserções e 27 reordenações. O ensaio mede o custo de tomar essas decisões, mas não permite atribuir uma vantagem a mudanças de estratégia que nunca ocorreram.

Na grelha controlada, B reduziu o custo de manutenção face a A nas condições em que examinou o lote. Uma comparação exploratória revelou que a simples inserção individual foi ainda mais rápida na mediana dessas condições. A evidência favorece testar uma regra mais simples antes de acrescentar outra estimativa.

## O que muda ao dispersar as posições?

I insere cada par por bisseção à direita dos empates. T acrescenta o lote e aplica a ordenação estável nativa. A tabela conta as condições em que T foi mais rápido pela mediana das diferenças emparelhadas de parede, entre seis combinações de multiplicidade e coincidência com a lista anterior. Cada célula apresenta as duas execuções.

| Lista anterior | Lote | Uma posição | Duas posições | Dez posições |
|---:|---:|---:|---:|---:|
| 400 | 100 | 5 / 6 | 2 / 0 | 0 / 0 |
| 400 | 200 | 6 / 6 | 6 / 6 | 5 / 6 |
| 800 | 100 | 0 / 0 | 0 / 0 | 0 / 0 |
| 800 | 200 | 6 / 6 | 4 / 6 | 0 / 0 |
| 1 200 | 100 | 0 / 0 | 0 / 0 | 0 / 0 |
| 1 200 | 200 | 0 / 0 | 1 / 0 | 1 / 0 |

**Com 800 entradas e lote de 200, T venceu nas seis condições concentradas e em nenhuma das seis dispersas por dez posições**, em ambos os processos. Ao contrário, com lista de 400 e lote de 200, T conservou a vantagem em quase toda a grelha. A dispersão modifica a escolha em função da relação entre os tamanhos. O número de vitórias de T para multiplicidades 1, 2 e 10 foi 13, 13 e 10 em 36 na primeira execução e 12 em 36 para cada uma na segunda. Estas contagens agregadas não excluem efeitos locais dos empates.

Fixámos a posição média à direita em 50% da lista. Usámos uma lacuna central, duas a 25 e 75% ou dez de 5 a 95%. Dentro de cada lacuna, as chaves racionais apareciam uma, duas ou dez vezes. A primeira chave distinta coincidia ou não com o elemento anterior. A ordem dos identificadores foi permutada oito vezes por célula, com a mesma permutação nos controlos correspondentes.

## O custo de decidir

A usa T quando b ≥ 16 e 8b ≥ n, onde b é o tamanho do lote e n o da lista. B mantém I quando A escolhe I e mantém T se A escolhe T e 4b ≥ n. Na faixa restante, B usa T se as primeiras oito chaves contiverem no máximo seis valores distintos e não atingirem simultaneamente os dois quartos exteriores da lista. O teste usa como limites as chaves nas posições de índices n div 4 − 1 e 3n div 4, contando a partir de zero. É uma aproximação à dispersão. Pode não distinguir posições próximas das fronteiras.

A sondagem incidiu sobre 36 das 108 células, com oito permutações por célula. Das 288 decisões, B escolheu I em 219 e T em 69. A escolheu T em todas. Usando como referência descritiva o método estático de menor mediana por célula, B coincidiu com essa escolha em 205 e 215 decisões, contra 24 e 8 para A. O método de menor mediana e a mediana das diferenças emparelhadas podem divergir.

| Contraste na faixa de sondagem | Mediana 1, µs | Mediana 2, µs |
|---|---:|---:|
| B menos A | −61,30 | −52,41 |
| B menos I | +12,16 | +9,97 |
| B menos a operação escolhida na mesma permutação | +5,31 | +5,21 |

Os valores são medianas das medianas emparelhadas de parede nas 36 células. O último contraste inclui preparar o lote e voltar a percorrê-lo quando a escolha muda para I. A estimativa correspondente de CPU foi +5,92 e +5,42 µs. A comparação exploratória com I fixo nesta faixa mostra uma alternativa para a melhoria sobre A. A frequência elevada de escolhas de I pode explicar o ganho sem exigir que a sondagem identifique bem os empates.

## Percurso completo

Os quatro híbridos usam os mesmos limites, durações exatas e memória de respostas. S calcula e ordena todos os desacordos D na construção. Repetimos os quatro controlos, os quatro trios e as seis ordens longas da ronda anterior. Nas ordens longas, a sondagem ocorreu cinco vezes, em quatro das seis ordens. A sexta sondagem ocorreu no trio de menor trabalho em ordem decrescente. Nenhuma ativou a mudança de T para I.

Diferenças de parede aos 90 pedidos, em ms, primeiro dentro dos dez blocos emparelhados de cada ordem e depois pela mediana das seis medianas. O total inclui construção, consultas, cópia, decisão e manutenção. Valores negativos favorecem B.

| Contraste | Consultas, 1 / 2 | Total, 1 / 2 | Pares com B mais rápido, de 60 |
|---|---:|---:|---:|
| B − I | −0,463 / −0,157 | −0,125 / −0,556 | 33 / 33 |
| B − T | −0,414 / +0,028 | −0,186 / +0,054 | 31 / 34 |
| B − A | −0,086 / +0,101 | +1,950 / +0,081 | 26 / 29 |
| B − S | +9,139 / +5,524 | +2,566 / +1,276 | 20 / 15 |

B teve menor custo total mediano que S nas seis ordens ao primeiro pedido e em quatro ao sexto. S venceu nas seis aos 30 e 90 pedidos nos dois processos. Aos 90, a diferença mediana de CPU B − S foi +2,66 e +1,05 ms. As diferenças de construção entre híbridos e a carga concorrente local limitam a interpretação de diferenças pequenas. A regra não demonstrou vantagem integral repetida face a todos os comparadores.

## Reprodução offline e alcance

Executámos dois processos separados em macOS com Python 3.12.12. A grelha usa oito blocos, com três repetições internas após cópia da lista fora do relógio. Os percursos usam dez blocos com posições equilibradas e ordem dos regimes baralhada. As **55 600 consultas** coincidiram com a referência racional independente. Os quatro híbridos preservaram os mesmos eventos, transições, durações e ordem dos empates. Os processos consumiram 43,04 e 31,04 s de CPU, 45,46 e 32,22 s de parede e no máximo 75,7 MiB residentes. Não houve atualização dos sinais nem avaliação externa.

| Processo | Grelha bruta | Contrastes locais | Decisões | Eventos | Curvas | Resumo |
|---|---|---|---|---|---|---|
| 1 | [CSV](first/maintenance.csv) | [CSV](first/surface.csv) | [CSV](first/work.csv) | [JSONL](first/timing.jsonl) | [CSV](first/curves.csv) | [CSV](first/summary.csv) |
| 2 | [CSV](repeat/maintenance.csv) | [CSV](repeat/surface.csv) | [CSV](repeat/work.csv) | [JSONL](repeat/timing.jsonl) | [CSV](repeat/curves.csv) | [CSV](repeat/summary.csv) |

Os tempos brutos estão em ns, os contrastes da grelha em µs e os percursos em ms. Em cada par subtrai-se o segundo método ao primeiro. Em `work.csv`, `choice` regista A e `B` a regra nova. Os campos de sondagem ficam vazios quando a regra decide apenas pelas dimensões.

Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO`. As medições exigem uma pasta nova.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat --check
python3.12 -B run.py --measure nova
```

O próximo teste deve cruzar lotes que ativem ambas as decisões da sondagem com percursos completos e incluir a regra que escolhe sempre I na faixa de dúvida. Manter o mesmo número de avaliações e transições por contraste permitirá medir o valor da informação recolhida nas oito chaves.
