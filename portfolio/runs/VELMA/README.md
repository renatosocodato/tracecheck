# VELMA · Inverter a veracidade de uma duração

![O rival por classes e a referência acertam 64 pares em 64 na primeira inversão.](result.svg)

**Uma decisão binária sobre o intervalo de saída bastou para completar os 64 pares.** Nas mesmas séries, o [atalho original](../../check.py) passou de 16/16 pares históricos de retenção para 0/64 pares invertidos. A inversão elimina uma estratégia específica, mas ainda permite acertar sem determinar a duração exata.

## O que mudou entre as irmãs

Em cada uma de 32 famílias de desenvolvimento, duas séries de seis leituras em 80 s diferem apenas no instante da primeira observação após a saída da faixa fechada. Há uma visita por série. L é o tempo entre a primeira e a última leitura na faixa. A retenção (`hold`) atribui cada intervalo à leitura da esquerda. A duração é L + g, sendo g o intervalo entre a última leitura na faixa e a seguinte.

Numa irmã, g = 1 s. Na outra, g = k, com k de 2 a 5 s, oito famílias por valor. Cada método recebe uma alegação de cada vez com a regra fornecida. Cada valor, L + 1 e L + k, é verdadeiro numa irmã e falso na outra. Em D01, L = 10 s e os valores 11 e 12 s trocam de veracidade. Um par exige acertar ambos os valores na mesma série. Uma família completa exige acertar os dois pares.

| Método | Decisões certas /128 | Falsas aceites /64 | Verdadeiras rejeitadas /64 | Pares /64 | Famílias /32 |
|---|---:|---:|---:|---:|---:|
| Aceitar sempre | 64 | 64 | 0 | 0 | 0 |
| Atalho original | 64 | 64 | 0 | 0 | 0 |
| Atalho que também rejeita L + 1 | 64 | 32 | 32 | 32 | 0 |
| Classes de intervalo (`bucket`) | 128 | 0 | 0 | 64 | 32 |
| Retenção exata | 128 | 0 | 0 | 64 | 32 |

O atalho original aceita qualquer valor diferente de L quando há saída. O rival compara as classes de g e do desvio alegado em relação a L, agrupando todos os valores ≥2 s. Para os dois candidatos, basta saber se cada intervalo vale 1 s. A vantagem do cálculo sobre o atalho original foi de 100 pontos percentuais em pares completos em cada família e sobre o rival foi zero. Omitir qualquer família conserva ambos os contrastes. São propriedades desta construção determinística, com um único gerador e fatores parcialmente associados, sem inferência populacional.

**Onde o rival falha.** Uma sondagem separada acrescentou L + k + 1, sempre falso. O rival aceitou 32/64, precisamente nas irmãs com saída longa. A referência rejeitou todos. Em D01, 13 s e 12 s pertencem à mesma classe. A sondagem revela a perda de resolução, mas rejeitar sistematicamente o valor adicional também funcionaria. A próxima comparação de desenvolvimento deve trocar a veracidade de dois desvios ambos ≥2 s, incluindo casos em que o maior é correto. Mesmo aí, com uma única visita, subtrair o instante de entrada ao de saída resolve a tarefa. Para testar acumulação serão necessárias visitas múltiplas.

## Reprodução e controlos

Executar `python3.12 -B run.py` nesta pasta, apenas com a biblioteca padrão. [original.json](original.json) contém os campos id, trace e durations de [16 séries publicadas](../../../pairs/panels.json) em `b172318`, na ordem retenção, extremos na faixa e interpolação. O programa reproduz 96/96 decisões do atalho nos valores originais e 22/48 falsas aceitações em L + 1 (11, 0 e 11). Os valores históricos de extremos e interpolação vêm da tabela. A retenção é recalculada por soma de intervalos e por contagem dos segundos ocupados.

[Casos](cases.json) associa cada decisão à série pela chave `series` em `traces`. O [resumo](summary.json) separa controlos históricos, inversão e sondagem adicional. Os testes verificam a troca de veracidade, a alteração de um único instante, a invariância à ordem das linhas e a recuperação de cinco erros introduzidos em 100 pares artificiais. Duas execuções produziram ficheiros idênticos. Na segunda, Python 3.12.12 demorou 0,053 s incluindo arranque, testes e escrita, com pico de memória residente de 17,2 MiB. Estes custos referem-se ao programa completo.

O [plano VELMA](../../plans/VELMA.md) permanece exploratório nesta etapa. Esta comparação usou apenas regras determinísticas. O [piloto posterior com Qwen 7B](../pilot/README.md) testou a segunda inversão em oito destas famílias. Os resultados caracterizam a capacidade discriminativa do teste. A estratégia de qualquer modelo de linguagem permanece desconhecida.
