# TraceCheck · Nona ronda experimental

[Décima ronda](../round10/README.md) · [Planos](../plans/README.md) · [Oitava ronda](../round8/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/dd7da417df61d10c7f8fd2e4e1db01ea8f23352c)

## LIMEN · Duração fixa e calibração conhecida

Para duas consultas adaptativas, o maior número de janelas que é necessário disponibilizar é **⌈H⌉ + 2**, com H igual à duração dividida pela largura da célula. O resultado permite variar o número de limiares e escolher durações arbitrariamente pequenas. A construção usa as duas respostas periféricas que antes dispensavam uma continuação específica.

![Limite em função da duração](horizon/result.svg)

[A demonstração e os 96 exemplos](horizon/README.md) deixam aberta a questão de quantos limiares são estritamente necessários para atingir esse máximo.

## LIMEN · Calibração desconhecida

No [problema com cinco limiares](LIMEN/README.md), as três políticas garantem três decisões e empatam em custo máximo. Quando a janela BC devolve 2, perguntar imediatamente custa a e adiar custa em média b vezes a probabilidade de precisar da pergunta final. As duas opções de segunda janela, D e CD, têm probabilidades condicionais qD e qCD. Se o índice 2 tem probabilidade positiva e b > 0, perguntar cedo minimiza o custo médio quando a/b ≤ min(qD,qCD).

![Preços de empate sob três distribuições sintéticas](LIMEN/result.svg)

O empate muda de 1/7 para 8/11 conforme as frequências sintéticas. Para escolher entre D e CD em operação, importa medir ambas nas mesmas trajetórias com BC = 2.

## VELMA · A ordem dos registos altera a resposta temporal

Em 128 consultas ao Qwen2.5 7B, a formulação temporal explícita acertou ambos os tempos em 11/16 pares por ordem cronológica e 0/16 após permutação. Nos oito casos permutados com tempos exteriores alterados, cinco respostas a *earliest* seguiram a primeira ocorrência da amplitude no texto e nenhuma devolveu o antigo mínimo de 10 s.

![Acertos conjuntos por formulação e intervenção](VELMA/result.svg)

O [painel de oito famílias](VELMA/README.md) foi selecionado para investigar sete erros anteriores. A intervenção trocou simultaneamente os dois alvos e os registos exteriores. Permutá-los separadamente distinguirá o efeito da ordem relativa entre alvos do efeito da desordem global.

## SIEVE · O custo por série persiste com a integração fixa

Com 900 transições e os mesmos 75 identificadores positivos, passar de 150 para 450 séries acrescentou 3,47 e 4,78 µs por série ao custo relativo de consulta do híbrido. Com construção incluída nas seis ordens originais, o híbrido teve menor tempo mediano ao primeiro pedido e o imediato aos 30 e 90 pedidos, nos dois processos. Ao sexto pedido a escolha dependeu da ordem.

![Diferenças no custo de consulta por transição e por série](SIEVE/result.svg)

[As 17 792 consultas](SIEVE/README.md) coincidiram com a referência. Os tempos dependem da implementação e da carga local. Comparar inserção individual e fusão em lote sobre as mesmas avaliações ajudará a separar o custo de manter a lista ordenada.

## Reprodução offline

Executar `python3.12 -B portfolio/round9/verify.py` na raiz do repositório em Unix. A [verificação](verify.py) recalcula as políticas, os exemplos de horizonte fixo e a pontuação das respostas, verifica as duas séries de medições de SIEVE e regenera as [quatro figuras](plots.py) numa cópia temporária. Preserva as gerações do modelo e os tempos originais. A ronda não testa transferência para famílias independentes.
