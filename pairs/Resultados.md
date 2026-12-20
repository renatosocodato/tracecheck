# A mesma regra, duas durações

Na primeira trajetória, a última leitura dentro da faixa ocorre aos 59 s. A leitura seguinte, já fora, ocorre aos 63 s. Manter cada valor até à leitura seguinte acrescenta quatro segundos aos 30 s entre a primeira e a última observação na faixa. O Qwen2.5 7B identificou a regra de retenção na instrução em inglês e aceitou tanto 30 como 34 s, nas duas ordens das opções.

Nos [96 pares](Pairs.html), o 7B acertou a regra e os dois vereditos uma vez na ordem A e nenhuma na B. O 0.5B não completou nenhum par. A diferença na ordem A foi de 1,04 pontos percentuais, com intervalo de reamostragem de 95% de 0 a 3,13. Ao retirar a família F16, desapareceu. Cada uma das 16 famílias contém três regras em duas línguas.

Mantendo a regra escolhida em cada resposta do 7B e calculando a duração exata, o sistema completou 71 pares em A e 66 em B. Ainda aceitou 15 e 20 alegações falsas, respetivamente, entre 96. O E5 + Ridge com cálculo exato completou 63 pares, 32 em inglês e 31 em português. O seletor lexical completou 64, 32 em cada idioma. O primeiro absteve-se em 26 das 192 decisões e o segundo em 62. Todas as instruções tinham uma regra definida.

Nas 57 comparações em que o 7B escolheu a regra correta nas quatro leituras, aceitou ambas as durações nas duas ordens em 46. Quando se fixou a duração e mudou a regra, completou 14 dos 32 pares de dupla aceitação em A e nenhum dos 32 de dupla rejeição.

Uma única visita por trajetória permite [resolver os pares por um atalho](../RELEASE.md) quando se conhece a regra. A leitura mais segura é que separar a escolha da regra do cálculo melhora a verificação nestes exemplos. Continua em aberto como o modelo chegou aos vereditos.
