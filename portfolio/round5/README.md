# TraceCheck · Quinta ronda experimental

[Sexta ronda experimental de LIMEN, VELMA e SIEVE](../round6/README.md)

[Planos](../plans/README.md) · [Quarta ronda](../round4/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/32f850f71eb5a6859575fe2c566743bd6013f7be)

## LIMEN · Duas medições podem exigir cinco opções

Com cinco limiares e cinco janelas disponíveis, uma política adaptativa garante quatro decisões. Retirar qualquer janela reduz essa garantia para três ou menos. A primeira resposta determina qual das quatro continuações distingue dois limiares próximos. Cada percurso usa apenas duas medições.

![As quatro continuações indispensáveis](options/result.svg)

A [construção e demonstração](options/README.md) estende-se a m limiares, com m ≥ 4. Há catálogos em que garantir m − 1 decisões exige as m opções. A malha de tempos inteiros que motivou a construção não revelou esta possibilidade. Um segundo solucionador confirmou os exemplos de 4 a 12 limiares, inclusive após acrescentar 1 ms a cada intervalo posterior ao segundo. Ainda não sabemos se cinco opções bastam sempre com cinco limiares fixos.

### O que muda quando a calibração é desconhecida?

Nos dois exemplos da ronda anterior, se as origens possíveis formam um intervalo em [0, 1) s, uma política comum alcança a mesma garantia de pior caso que uma política informada. Com origens separadas, conhecer a calibração pode alterar a escolha das janelas. No exemplo de quatro intervalos com origens 0,25 ou 0,8 s, conhecer a origem antes da primeira consulta permite garantir três decisões em vez de duas. Revelá-la após a segunda consulta chega tarde.

![Efeito do momento em que a calibração é conhecida](LIMEN/result.svg)

[Políticas para origem oculta](LIMEN/README.md) · O próximo teste deve revelar a origem entre as consultas para determinar se basta corrigir a segunda escolha.

## VELMA · A última leitura na faixa muda de posição

Quando o quarto instante e o último na faixa eram diferentes, o Qwen2.5 7B devolveu o último em 53/64 pedidos do tempo de entrada e o quarto em 1/64. A diferença de 81,25 pontos percentuais variou de 78,57 a 89,29 ao omitir uma família de cada vez. Quando se pediu o índice de entrada, a diferença quase desapareceu. As duas perguntas produziram respostas corretas em simultâneo numa única série entre 96.

![Posições selecionadas nas quatro perguntas](VELMA/result.svg)

[Respostas e contrastes de VELMA](VELMA/README.md) · A última leitura na faixa conservou o seu tempo e a amplitude no limite da faixa dentro de cada série original. Variar esses atributos em separado e fornecer o índice correto pode distinguir a escolha do ponto da associação entre as duas listas.

## SIEVE · Repetição da tolerância e frequência de atualização

Nas séries completas sem atualização, o híbrido venceu os 16 pares técnicos ao repetir 30 vezes a tolerância 4 e apenas dois pares ao percorrer 30 tolerâncias distintas. Com cinco atualizações, a mediana favoreceu o híbrido nas nove condições em ambas as medições, com grande variação entre pares. As 36 320 consultas cronometradas coincidiram com a referência.

![Diferenças de tempo aos 30 pedidos](SIEVE/result.svg)

[Resultados de SIEVE](SIEVE/README.md) · A comparação entre tolerâncias muda também os identificadores selecionados. O próximo teste deve repetir várias tolerâncias fixas e incluir um concorrente que guarde o conjunto de respostas até à atualização seguinte, cobrando cópia e invalidação.

## Reprodução local

Na raiz do repositório, com Python 3.12 em Unix e um compilador C++17, executar o comando abaixo.

```sh
python3.12 -B portfolio/round5/verify.py
```

A [verificação](verify.py) trabalha numa cópia temporária. Repete a procura de LIMEN, os cálculos de políticas e os testes, pontua as respostas de VELMA, recalcula os resumos de SIEVE e verifica os identificadores. Regenera as [quatro figuras](plots.py). Preserva a inferência e os tempos originais. A única alteração ao solucionador anterior permite durações fracionárias no limite de enumeração dos índices. A reprodução da ronda 4 foi verificada em separado. Os oito grupos de VELMA e os 1 200 sinais de SIEVE são de desenvolvimento e não medem transferência externa.
