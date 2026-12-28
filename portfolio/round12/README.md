# TraceCheck · Décima segunda ronda experimental

[Planos](../plans/README.md) · [Décima primeira ronda](../round11/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/92864a70a4c712786b49ac968d9cd094969144e2)

## LIMEN · Duração crítica para quatro limiares

Com quatro limiares, podem ser necessárias cinco janelas disponíveis para duas consultas adaptativas **se e só se H > 4**. A duração H é medida em larguras de célula, com calibração conhecida e resolução livre. Em H = 4 bastam quatro janelas. A [demonstração](duration/README.md) usa quatro fases da mesma soma residual. Dois cálculos independentes concordaram nos extremos das 98 folhas em cada uma de oito escalas, até H = 4,000051.

![Custo de cada continuação nas quatro leituras](duration/result.svg)

O próximo caso é o de cinco limiares. A condição H > 5 é necessária. Falta determinar se é suficiente.

### Informação de calibração e resolução

Na [família de grelha](LIMEN/README.md) com n+2 limiares ativos, a contagem obriga a manter a ordem dos cortes mesmo quando o agente conhece a origem. Para tolerar ±¼ de passo, o mínimo na folga do horizonte permanece em 6n+4 passos com nós variáveis e 6n+10 com nós constantes. A prova pressupõe X inicial para n = 1 e admite qualquer primeira janela para n ≥ 2.

![Controlos com menos um limiar](LIMEN/result.svg)

Retirando um limiar, conhecer apenas o sinal do desvio reduziu de duas para uma as indecisões nos 15 controlos. Importa determinar se a magnitude do desvio permite diminuir ainda mais a resolução exigida nesse regime.

## VELMA · A posição e a identidade da amplitude

Nas oito famílias de diagnóstico, trocámos as posições de duas amplitudes dentro de cada família e emparelhámos 128 pedidos novos com os 128 anteriores. Nas posições 3 e 5, inverter a amplitude pedida reduziu os acertos conjuntos de 13/16 para 1/16. Nas posições 4 e 6 a queda foi de 7/16 para 1/16.

![Comparação por posição e amplitude](VELMA/result.svg)

O [contraste corrigido pelos controlos](VELMA/README.md) foi de −93,75 pontos percentuais entre posições, variando de −107,14 a −71,43 ao omitir uma família. É uma diferença entre efeitos. O desempenho final de 1/16 nos dois grupos limita a comparação. Deslocar os limites da faixa e indicar diretamente o índice da ocorrência ajudará a distinguir seleção temporal e leitura do valor.

## SIEVE · Quando a informação adicional muda a escolha

A nova regra B examinou as primeiras oito chaves em seis lotes dos percursos completos e escolheu reordenar nos seis. B e a regra anterior A coincidiram nas 85 decisões de manutenção. Aos 90 pedidos, o índice imediato S teve tempo total mediano inferior ao de B nas seis ordens e nas duas execuções.

![Tempo relativo às duas referências](SIEVE/result.svg)

As [55 600 consultas](SIEVE/README.md) coincidiram com a referência racional. Na grelha controlada, a sondagem melhorou a escolha local face a A, mas a inserção simples foi ainda mais rápida na mediana das condições sondadas. Para medir o valor da informação, o próximo ensaio deve incluir percursos que ativem ambas as decisões e comparar com a inserção sistemática na faixa de dúvida.

## Reprodução offline

Executar `python3.12 -B portfolio/round12/verify.py` na raiz do repositório em Unix. A [verificação](verify.py) trabalha numa cópia temporária, reconstrói os casos matemáticos, confere o alinhamento das perguntas e recalcula a pontuação. Verifica as duas séries de medições de SIEVE e regenera as [quatro figuras](plots.py). Preserva as respostas originais do modelo e os tempos medidos. A ronda não testa transferência para famílias ou coleções externas.
