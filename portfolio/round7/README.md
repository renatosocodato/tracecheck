# TraceCheck · Sétima ronda experimental

[Oitava ronda experimental de LIMEN, VELMA e SIEVE](../round8/README.md)

[Planos](../plans/README.md) · [Sexta ronda](../round6/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/c6c8e6d4cd3b67da67e81eb5849987d56a386337)

## LIMEN · Cinco limiares irregulares podem exigir seis opções

No exemplo construído, a política adaptativa garante quatro decisões em cinco com apenas duas consultas. Retirar qualquer uma das seis janelas disponíveis reduz a garantia a três decisões, mesmo reotimizando as duas escolhas. A primeira janela é ABCDE. Cada resposta de 1 a 5 exige uma continuação diferente.

![Indecisões por resposta e segunda janela](irregular/result.svg)

O [exemplo físico e os 57 subconjuntos](irregular/README.md) atingem o limite superior da ronda anterior. Com calibração conhecida, o pior caso para cinco limiares passa de cinco opções nos centros de partes iguais para seis quando se permitem espaçamentos irregulares. No mesmo sinal, as seis opções são indispensáveis para origens entre 7/24 s inclusive e 3/8 s exclusive. Fica por determinar se o limite m+1 também é atingido para outros números de limiares.

### Quanto da calibração precisa de ser comunicado?

No exemplo anterior de quatro intervalos, um bit entre consultas distingue quaisquer duas das regiões E, M e R quando só essas duas são possíveis. Com as três regiões reunidas, recuperar a terceira decisão exige escolher o corte de acordo com o primeiro índice e revelar a origem exata no veredito, entre os protocolos binários ensaiados. O bit sozinho deixa duas decisões garantidas.

![Decisões garantidas pelos quatro protocolos](LIMEN/result.svg)

[Política, regiões e cortes admissíveis](LIMEN/README.md) · O próximo teste deve substituir a revelação final por um segundo bit e contar os ramos em que é necessário.

## VELMA · A apresentação ajuda a recuperar o instante?

Quando a pergunta continha uma amplitude única, o Qwen2.5 7B acertou 32/32 tempos de entrada e 32/32 últimos tempos na faixa com pares explícitos. Com listas paralelas, acertou 14/32 e 15/32. O ganho de 56,25 pontos percentuais na entrada variou entre 50 e 64,29 ao omitir uma família. Com o índice da entrada fornecido, ambos os formatos deram 32/32. Pedir ao modelo que identificasse o índice de entrada reduziu os acertos de 15 para 10 com os pares.

![Acertos por formato e número de leituras](VELMA/result.svg)

[Enunciados e análise emparelhada](VELMA/README.md) · O comprimento coincidiu nos 192 pares de enunciados. A sensibilidade das próprias listas a etiquetas e separadores limita a interpretação. Para testar se o ganho depende de uma correspondência local única, repetir amplitudes e distinguir a primeira da última ocorrência.

## SIEVE · Quando a construção do índice imediato compensa

Com índices já construídos, o imediato teve menor tempo mediano de consulta nas 18 condições das duas medições durante a primeira passagem. Ao incluir construção e atualizações, apenas o ciclo de 30 tolerâncias favoreceu o imediato de forma repetida nos três regimes de atualização. Sem atualizações, o tempo acumulado passou a favorecer o imediato até ao fim da sequência a partir do pedido 9 na primeira medição e 21 na segunda.

![Tempo acumulado do híbrido menos o do imediato](SIEVE/result.svg)

[Curvas, dispersão e atualização dos índices](SIEVE/README.md) · As 103 680 consultas cronometradas coincidiram com a referência. A inversão depende da sequência. Permutar as mesmas tolerâncias permitirá distinguir o efeito do número de pedidos do efeito de encontrar novas séries por resolver.

## Reprodução local

Em Unix com Python 3.12 e um compilador C++17, executar na raiz do repositório.

```sh
python3.12 -B portfolio/round7/verify.py
python3.12 -B portfolio/round7/VELMA/prior.py
```

A [verificação](verify.py) repete a procura de LIMEN, os cálculos de políticas e os testes, pontua as 384 respostas de VELMA e confere os resultados de SIEVE. Compara 19 ficheiros regenerados, incluindo as [quatro figuras](plots.py), e as duas saídas da procura exploratória. O segundo comando compara os formatos de listas de duas rondas nas séries numericamente idênticas. A inferência e as medições de tempo originais ficam preservadas. VELMA e SIEVE reutilizam oito famílias e 1 200 sinais de desenvolvimento, respetivamente. A generalização externa permanece em aberto.
