# TraceCheck · Oitava ronda experimental

[Nona ronda](../round9/README.md) · [Planos](../plans/README.md) · [Sétima ronda](../round7/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/96e35459f0b83b1fc702c8c9a9ee025412adfbe2)

## LIMEN · O limite para limiares de posição livre

Para cada m ≥ 2, existe um catálogo que exige m+1 janelas disponíveis para garantir m−1 decisões sobre m limiares. A política mede apenas duas janelas por percurso. A construção atinge o limite superior da sexta ronda. O resultado pressupõe uma caixa de residências independentes, calibração conhecida, células fechadas de largura comum, consultas distintas de igual custo e uma política determinista que minimiza as indecisões no pior caso.

![Leituras que obrigam a escolher continuações distintas](limit/result.svg)

[A demonstração](limit/README.md) constrói as opções a partir de uma mesma soma com diferentes deslocamentos conhecidos. Testámos todas as leituras iniciais para 2 a 20 limiares, enumerámos as duas respostas para 2 a 12 e reconstruímos os sinais para 2 a 6. A duração da construção cresce exponencialmente. Com um horizonte fixo, a possibilidade de atingir o limite permanece em aberto.

### Dois bits de calibração sem revelação exata

No exemplo de quatro intervalos com origem desconhecida nas três regiões da ronda anterior, basta comparar a origem com dois cortes, em ordem escolhida a partir da primeira leitura. A política garante três decisões em cinco. Um único corte final comum garante duas. A segunda pergunta só é necessária em dois dos 29 ramos possíveis da política que minimiza esse número. A contagem não fornece uma probabilidade de utilização.

![Decisões garantidas segundo o segundo corte](LIMEN/result.svg)

[Política completa e verificação independente](LIMEN/README.md) · O próximo contraste deve variar o custo relativo de pedir cada bit e comparar as políticas de 26 e 29 ramos.

## SIEVE · A ordem muda o trabalho de cada consulta

Após seis pedidos distintos sem atualizações, a ordem antecipada exigiu calcular valores exatos para 793 séries e a tardia para 179. A diferença emparelhada no tempo de consulta do híbrido face ao imediato aumentou 5,96 e 6,09 ms, respetivamente na primeira e segunda medição. O sentido repetiu-se nos doze pares. A leitura ao sexto pedido foi exploratória.

![Trabalho e custo após seis pedidos](SIEVE/result.svg)

[Curvas, sequências e contagens de trabalho](SIEVE/README.md) · A ordem decrescente resolveu menos séries do que a crescente, mas integrou mais de três vezes o número de transições. É preciso separar estes custos. As 77 760 consultas cronometradas coincidiram com a referência. A inversão do tempo total, incluindo construção, variou entre medições.

## VELMA · A repetição da amplitude altera a recuperação dos tempos

Nas 384 consultas ao Qwen2.5 7B, o modelo acertou os dois tempos em 37/64 pares com repetição e 49/64 controlos correspondentes. A diferença foi de −18,75 pontos percentuais e variou entre −23,21 e −14,29 ao omitir uma família de cada vez. Nenhum dos 31 erros individuais com repetição devolveu o tempo da outra ocorrência.

![Acertos por ordem dos campos e distância](VELMA/result.svg)

[A análise dos erros](VELMA/README.md) mostrou que 20 dos 21 erros ao pedir a primeira ocorrência devolveram 10 s, o primeiro tempo da série. Variar os tempos exteriores e permutar os registos permitiria separar uma preferência pelo número, pela posição no texto ou pelo extremo cronológico.

## Reprodução

Na raiz do repositório, executar `python3.12 -B portfolio/round8/verify.py` em Unix. O [programa](verify.py) trabalha numa cópia temporária, repete os cálculos de LIMEN, pontua as respostas guardadas de VELMA e verifica as consultas de SIEVE. Compara os resultados regenerados e as [quatro figuras](plots.py) com os ficheiros publicados. A repetição offline preserva as respostas e os tempos originais. A generalização além das oito famílias de desenvolvimento de VELMA e das 1 200 séries sintéticas de SIEVE permanece em aberto.
