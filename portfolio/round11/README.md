# TraceCheck · Décima primeira ronda experimental

[Décima segunda ronda](../round12/README.md) · [Planos](../plans/README.md) · [Décima ronda](../round10/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/e9c8b88b05f43020c194428f330f48d045ff527d)

## LIMEN · A duração crítica para três limiares

Com três limiares, quatro janelas disponíveis podem ser indispensáveis para duas consultas adaptativas **se e só se H > 3**, medindo H em larguras de célula. Na fronteira H = 3, bastam três. A [demonstração](duration/README.md) usa a reutilização de um corte numa célula vizinha e constrói exemplos que se aproximam de três por cima. A calibração é conhecida e a resolução temporal é livre.

![Custo das três escolhas de continuação](duration/result.svg)

As sete escalas testadas reproduziram a mesma matriz, incluindo H = 3,000046. Para quatro limiares, obter cinco opções necessárias exige H > 4. A suficiência permanece em aberto.

### Tolerância a um erro comum de calibração

Noutra família, com n = ⌈H⌉ e n+2 limiares, a [construção por pares adjacentes](LIMEN/README.md) suporta desvios entre −Δ/4 e +Δ/4 mesmo sem revelar a origem. A parte do horizonte que excede n−1 exige 6n+4 passos com nós variáveis e 6n+10 com nós constantes. Estes mínimos pressupõem uma atribuição fixa dos cortes aos pares. Importa testar se revelar a origem permite mudar essa atribuição e reduzir o espaçamento.

![Resolução necessária nas duas construções tolerantes](LIMEN/result.svg)

## VELMA · Duas perguntas sobre a mesma lista

Ao trocar os registos 3 e 5, os acertos conjuntos passaram de 6/8 para 1/8 quando a pergunta incidiu na amplitude trocada e de 4/8 para 6/8 quando incidiu na outra. Trocar os registos 4 e 6 prejudicou as duas perguntas. A diferença entre as mudanças foi de −87,5 e +12,5 pontos percentuais, respetivamente.

![Pares corretos por posição e pergunta](VELMA/result.svg)

Nas [128 consultas](VELMA/README.md) ao Qwen2.5 7B, a amplitude A ocupava 3 e 5 em seis das oito famílias reutilizadas. Trocar as amplitudes de posição dentro de cada família permitirá distinguir um efeito da posição de uma preferência pelo valor. A visita nesta ronda tem quatro leituras na faixa, o que impede atribuir a diferença entre rondas apenas à permutação.

## SIEVE · Acertar na escolha local e reduzir o tempo total

Para lotes de 100 entradas, reordenar venceu em nove de nove condições com lista inicial de 100 elementos e em zero de nove com 1 200. A regra de alternância escolheu o método estático mais rápido em 230/252 condições por execução. Incluindo construção e decisão, o índice imediato teve menor tempo mediano em 11 das 12 comparações aos 90 pedidos.

![Tempo relativo ao índice imediato](SIEVE/result.svg)

[As 35 584 consultas](SIEVE/README.md) coincidiram com a referência. A pequena inversão na ordem crescente não se repetiu. Para avaliar o valor de estimar os empates, importa variar a dispersão das inserções mantendo fixos os tamanhos da lista e do lote, cobrando também o tempo da estimativa.

## Reprodução offline

Executar `python3.12 -B portfolio/round11/verify.py` na raiz do repositório em Unix. A [verificação](verify.py) trabalha numa cópia temporária, reconstrói as instâncias matemáticas, recalcula os acertos e verifica os eventos e resumos das duas execuções de SIEVE. As [quatro figuras](plots.py) usam as respostas e os tempos originais. A ronda não avalia transferência para novas famílias ou coleções externas.
