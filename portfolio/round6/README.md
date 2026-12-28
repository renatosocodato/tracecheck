# TraceCheck · Sexta ronda experimental

[Sétima ronda experimental de LIMEN, VELMA e SIEVE](../round7/README.md)

[Planos](../plans/README.md) · [Quinta ronda](../round5/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/8300680aae85cee171bcd7534d5535e07a09dbfb)

## LIMEN · O limite exato para duas consultas

Com cinco limiares no centro de cinco partes iguais da extensão admissível, cinco janelas bastam sempre para preservar a garantia adaptativa ótima e há casos que exigem as cinco. O resultado estende-se a m ≥ 5 limiares com o mesmo espaçamento relativo. Cada percurso usa apenas duas janelas distintas. A demonstração pressupõe uma caixa de residências independentes, células fechadas de largura comum, calibração conhecida e minimização do número de indecisões no pior caso.

![Limite superior e exemplos que o atingem](bound/result.svg)

[A demonstração](bound/README.md) agrupa respostas da primeira consulta que podem partilhar a continuação. O limite coincide com a [construção da quinta ronda](../round5/options/README.md). O teste do critério de separação cobre 8 826 370 comparações. O algoritmo de agrupamento foi testado em 4 000 configurações adicionais. Para limiares irregulares, fica por determinar se a opção adicional admitida pela demonstração é necessária.

### Quando revelar a calibração

Nos dois exemplos com origem inicialmente desconhecida, revelá-la entre as consultas igualou a garantia de a conhecer desde o início. Nas quatro uniões abaixo, o agente garante três decisões em cinco com revelação intermédia e apenas duas com revelação no fim. Quando a região M é possível, a continuação precisa de usar também o índice recebido na primeira medição.

![Decisões garantidas segundo o momento da revelação](LIMEN/result.svg)

[Regiões, políticas e verificação independente](LIMEN/README.md) · O resultado diz respeito aos dois exemplos. O próximo teste deve determinar se uma única comparação da origem com um corte escolhido após a primeira resposta permite recuperar o ganho.

## VELMA · Localizar a entrada e recuperar o tempo

O Qwen2.5 7B acertou o instante de entrada em 13/64 perguntas diretas, 39/64 com a amplitude fornecida e 56/64 com o índice correto. Fornecer o índice recuperou 43 acertos sem perder nenhum. A diferença variou de 62,5 a 75 pontos percentuais ao omitir uma família de cada vez. O próprio modelo acertou o índice em 23/64 pedidos separados.

![Recuperação do tempo com duas pistas](VELMA/result.svg)

Ao adiantar em 1 s a última leitura na faixa, mantendo a entrada fixa, o instante devolvido como entrada acompanhou essa leitura em 15/32 pares. Uma parte dos erros acompanha a mudança de um instante irrelevante para a resposta correta. As pistas alteram a formulação e a informação disponível. O ganho com o índice fornecido não estabelece o desempenho de uma sequência que use o índice produzido pelo modelo. [Desenho e respostas de VELMA](VELMA/README.md)

## SIEVE · Guardar respostas e construir o índice

Com tolerância fixa e memória de respostas nos dois métodos, o híbrido teve menor tempo total mediano em 24/24 condições na primeira execução e em 23/24 na segunda. A construção mais barata compensou consultas geralmente mais demoradas. A figura inclui também os ciclos de tolerâncias diferentes. Cada comparação contabiliza a cópia da resposta e, quando há atualizações, a invalidação da memória.

![Cargas com menor tempo total por comparação](SIEVE/result.svg)

As 138 240 consultas cronometradas coincidiram com a referência racional. [Tempos e contrastes de SIEVE](SIEVE/README.md) · Para medir quando a vantagem de consulta do imediato compensa a construção mais cara, o próximo ensaio deve começar com índices já construídos e memória de respostas vazia.

## Reprodução local

Em Unix com Python 3.12 e um compilador C++17, executar na raiz do repositório.

```sh
python3.12 -B portfolio/round6/verify.py
```

A [verificação](verify.py) trabalha numa cópia temporária. Repete o teste do corte, os cálculos de LIMEN, a pontuação das 384 respostas de VELMA e as verificações de SIEVE. Regenera os contrastes e as [quatro figuras](plots.py). A inferência e os tempos originais ficam preservados. Os oito grupos de VELMA e as 1 200 séries de SIEVE foram reutilizados para desenvolvimento. A transferência para novos sinais permanece em aberto.
