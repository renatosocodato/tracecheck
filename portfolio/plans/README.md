# TraceCheck · Cinco planos de investigação em IA científica

[Décima segunda ronda experimental de LIMEN, VELMA e SIEVE](../round12/README.md)

[Décima primeira ronda experimental de LIMEN, VELMA e SIEVE](../round11/README.md)

[Décima ronda experimental de LIMEN, VELMA e SIEVE](../round10/README.md)

[Nona ronda experimental de LIMEN, VELMA e SIEVE](../round9/README.md)

[Oitava ronda experimental de LIMEN, VELMA e SIEVE](../round8/README.md)

[Sétima ronda experimental de LIMEN, VELMA e SIEVE](../round7/README.md)

[Sexta ronda experimental de LIMEN, VELMA e SIEVE](../round6/README.md)

[Quinta ronda experimental de LIMEN, VELMA e SIEVE](../round5/README.md)

[Quarta ronda experimental de VELMA, LIMEN e SIEVE](../round4/README.md)

[Terceira ronda experimental de VELMA, LIMEN e SIEVE](../round3/README.md)

[Segunda ronda experimental de LIMEN, VELMA e SIEVE](../round2/README.md)

[Primeiros resultados de VELMA, LIMEN e SIEVE](../runs/README.md)

[Portefólio e revistas](../README.md) · [Dados de partida](../../README.md) · [Regenerar as figuras](figures.py)

Uma resposta de 6 s pode ser correta segundo uma convenção, impossível segundo outra e compatível com várias trajetórias físicas. Cada artigo altera uma parte diferente deste problema. As figuras no início dos planos reproduzem dados ou construções já disponíveis em [4503740](https://github.com/renatosocodato/tracecheck/tree/4503740bb481a1dee73f69afc3f3b6aa54e2e104). Os ensaios, orçamentos, margens práticas e painéis seguintes são propostas. Nenhuma reserva de dados foi ainda constituída.

| Via | Observação de partida | Primeiro resultado que muda a decisão |
|---|---|---|
| [01 · VELMA](VELMA.md) | Um atalho acerta todos os itens originais e aceita 22/48 valores falsos adicionais. | Se trocar o valor correto entre séries irmãs não separar o atalho da execução, rever os casos antes de consultar modelos. |
| [02 · LIMEN](LIMEN.md) | Uma sequência de medições pontuais pode conservar os 13 s de incerteza. | Encontrar uma inversão entre reduzir largura e resolver limiares justifica otimizar diretamente a decisão. |
| [03 · TESSA](TESSA.md) | E5 erra 20/83 pares respondidos e o léxico 1/65, com coberturas diferentes. | Comparar margem e familiaridade à mesma cobertura antes de atribuir ganho à combinação. |
| [04 · SIEVE](SIEVE.md) | Três convenções apoiam 14/15 afirmações de zero e 2/5 das restantes. | Um erro nos limites interrompe o estudo de rapidez. Se os limites forem corretos, testar se superam o cálculo direto por transições. |
| [05 · CIRCE](CIRCE.md) | Com respostas perfeitas, 289 acertos ficam junto dos 289,125 esperados ao acaso. | Se a escolha por divergência não superar a regra lexical com respostas ideais, suspender o ensaio humano. |

## Sequência proposta

**Primeiro, separar as explicações com os exemplos de desenvolvimento.** VELMA testa se a estrutura do conjunto revela a resposta. LIMEN procura trajetórias ou políticas que distingam objetivos de medição. SIEVE verifica os limites contra cálculo exato, inclusive em saltos de baixo para cima da faixa. Estes três trabalhos podem avançar em paralelo. Não usar os valores extremos de uma trajetória admissível como se fossem leituras observadas.

**Depois, medir a transferência e o valor da consulta.** TESSA fixa a regra proposta e altera a decisão de responder. CIRCE fixa o seletor e altera os pedidos que recebem informação adicional. Usar a mesma implementação lexical como referência documentada, mantendo separados autores, participantes e tarefas. Se a futura política de TESSA for incorporada em CIRCE, comparar primeiro ambas as políticas de consulta com o seletor original e repetir com o novo seletor. Mudar os dois componentes ao mesmo tempo impediria localizar a origem da diferença.

| Via | Desenvolvimento → teste proposto | Recurso máximo planeado |
|---|---|---|
| VELMA | 32 → 128 famílias sintéticas | 153 600 chamadas e 15 360 execuções de programas |
| LIMEN | 60 → 240 famílias sintéticas | 100 horas de CPU e 16 GiB de memória |
| TESSA | 50 autores + 30 de calibração → 80 autores | 800 horas-pessoa, 120 horas de CPU e 12 de GPU |
| SIEVE | 2 → 6 coleções externas, além dos controlos sintéticos | 48 horas de CPU e 16 GiB de memória |
| CIRCE | 60 famílias → 100 para respostas ideais e 100 para interação | 20 pessoas no piloto e até 100 novas na confirmação, 2 400 consultas humanas no total |

Os valores são tetos de desenho. Exigem avaliação de precisão, viabilidade e recursos antes da execução. Um número maior de traduções, janelas, sementes ou consultas não aumenta o número de origens independentes.

## O que pode ser confirmado

Antes de abrir qualquer teste, identificar as origens comuns entre artigos, separar famílias inteiras e fixar a pergunta, o código, os modelos, as exclusões, os custos, o contraste principal e o critério de decisão. Reservar também a análise de sensibilidade. As 16 famílias bilingues de v0.4.0, os 320 pedidos de v0.3.0 e as trajetórias públicas inspecionadas servem para desenvolvimento. Sem origens inéditas, a conclusão empírica continua exploratória.

Apresentar a estimativa independente mesmo quando inverte a tendência inicial. Se a margem prática ficar dentro do intervalo, mostrar a incerteza e o custo de obter maior precisão. Distinguir um contraexemplo matemático, que pode refutar uma afirmação universal, de uma estimativa de frequência. Só separar artigos quando a resposta sobreviver ao seu próprio controlo. Nenhum destes resultados estabelece o algoritmo interno de um modelo ou identifica um estado molecular.

## Reprodução local

Na raiz do repositório, com CPython 3.12, os seguintes comandos usam apenas a biblioteca padrão e o código incluído.

```sh
python3.12 -B portfolio/check.py
python3.12 -B portfolio/plans/figures.py
```

O primeiro comando reproduz a [reanálise emparelhada](../results.txt). O segundo escreve cinco SVG em [figures](figures/). VELMA e TESSA leem [scores.json](../../pairs/scores.json). LIMEN reconstrói as duas trajetórias do [exemplo de duração](../../P6/Final/examples/duration.json). SIEVE recalcula os veredictos nos [registos adaptados](../../P6/Lab/examples/ATTRIBUTION.md). CIRCE separa os [pedidos consultados e não consultados](../../P6/Final/results/decisions.json). Cada barra representa a fração indicada pelo seu próprio denominador. A [reprodução integral](../../README.md#replay) verifica os resultados de origem com as dependências da distribuição.
