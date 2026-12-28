# TraceCheck · Décima ronda experimental

[Décima primeira ronda](../round11/README.md) · [Planos](../plans/README.md) · [Nona ronda](../round9/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/c88e8f720459ed9224bb957c0ad691e3218df302)

## LIMEN · Duração e número de limiares

Com cinco limiares, células de um segundo e duração superior a três e até cinco segundos, o maior catálogo necessário tem cinco janelas. A combinação dos limites anteriores permitia seis. A [demonstração](joint/README.md) determina o máximo m para m ≥ 3 e m−2 < H ≤ m−2+⌈(m−2)/2⌉, com H em larguras de célula, calibração conhecida e duas consultas adaptativas. Para dois limiares, três opções podem ser indispensáveis mesmo em durações arbitrariamente curtas.

![Pares que admitem continuações exclusivas](joint/result.svg)

Para exigir uma opção adicional, duas leituras centrais teriam de admitir continuações exclusivas em lados opostos. A extensão exterior à primeira janela limita essa possibilidade. A condição necessária deixa em aberto a duração mínima que permite m+1 opções para cada m ≥ 3.

### Resolução temporal

Na [família alinhada](LIMEN/README.md), com n = ⌈H⌉ e m = n+2, são necessários e suficientes 3n+6 passos na parte de H que excede n−1. A discretização foi testada em 4 230 registos, incluindo grelhas inviáveis e desempates. A calibração nominal é sensível a deslocamentos negativos arbitrariamente pequenos. O próximo teste deve impor tolerância bilateral de um quarto de passo.

![Primeiro sucesso observado em cada construção](LIMEN/result.svg)

## VELMA · A troca dos alvos explica a maior perda

O Qwen2.5 7B acertou os dois tempos em 11/16 pares cronológicos, 9/16 ao trocar só os registos exteriores, 2/16 ao inverter só os alvos e 0/16 com ambas as trocas. A inversão isolada dos alvos custou 56,25 pontos percentuais, com perdas de 50 a 64,29 pontos ao omitir uma família de cada vez.

![Acertos por permutação](VELMA/result.svg)

As [128 consultas](VELMA/README.md) reutilizaram oito famílias de diagnóstico. A relevância dos registos, a posição e a distância da troca ainda variam em conjunto. Manter a permutação e alternar a amplitude pedida poderá separar esses efeitos.

## SIEVE · Ganho local e duração do percurso

Nos 25 lotes de 100 a 450 entradas, acrescentar e reordenar a lista poupou 51,51 e 53,26 µs por lote nas medianas dos dois processos. A fusão explícita venceu a inserção individual em apenas dez desses lotes por processo. Aos 90 pedidos, o índice imediato teve menor tempo total mediano do que os três híbridos nas seis ordens.

![Tempo de manutenção isolada](SIEVE/result.svg)

As [35 584 consultas](SIEVE/README.md) devolveram os identificadores da referência racional. Para identificar um ponto de troca entre inserção e reordenação, importa variar separadamente o tamanho da lista e o tamanho do lote, controlando posições e empates. As duas repetições usam a mesma coleção sintética.

## Reprodução offline

Executar `python3.12 -B portfolio/round10/verify.py` na raiz do repositório em Unix. A [verificação](verify.py) trabalha numa cópia temporária, enumera novamente os casos matemáticos, recalcula os acertos, verifica os registos das duas execuções de SIEVE e regenera as [figuras](plots.py). Preserva as respostas originais do modelo e as medições de tempo.
