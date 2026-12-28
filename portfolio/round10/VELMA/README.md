# VELMA · Inverter os alvos ou perturbar os extremos da lista?

**Inverter apenas os dois registos da amplitude procurada reduziu os pares corretos de 11/16 para 2/16. Trocar apenas os registos exteriores preservou 9/16.** A inversão dos alvos bastou para produzir a maior perda de exatidão e para introduzir escolhas da ocorrência contrária. A perturbação exterior também alterou respostas, mas nenhum desses erros isolados selecionou a outra ocorrência.

## A mesma série em quatro ordens

Na [nona ronda](../../round9/VELMA/README.md), a permutação conjunta reduziu os acertos de 11/16 para 0/16. Retomámos as oito famílias de diagnóstico, sete selecionadas por um erro anterior de 10 s e D01 como comparação. Cada família contribuiu duas versões dos tempos exteriores. Os dois tempos da amplitude procurada permaneceram fixos. Cada par exige respostas corretas a *earliest* e *latest* em pedidos separados, segundo a ordem cronológica.

Em C, os registos aparecem por ordem cronológica. Em T, trocam de posição apenas as duas ocorrências da amplitude procurada. Em E, trocam entre si os registos 1 e 2 e os registos 7 e 8. TE reúne ambas as alterações. Cada troca transporta o tempo e a amplitude juntos.

| Apresentação | *Earliest* /16 | *Latest* /16 | Pares /16 | Pares com tempos originais /8 | Pares com tempos alterados /8 |
|---|---:|---:|---:|---:|---:|
| C · Cronológica | 13 | 13 | 11 | 5 | 6 |
| T · Só alvos | 6 | 8 | 2 | 1 | 1 |
| E · Só extremos | 9 | 14 | 9 | 5 | 4 |
| TE · Ambas | 2 | 8 | 0 | 0 | 0 |

**Comparação emparelhada.** Face a C, a troca T perdeu nove pares e não ganhou nenhum (−56,25 pontos percentuais, de −64,29 a −50,00 ao omitir uma família). A troca E perdeu três e ganhou um (−12,50 pontos, de −21,43 a 0). Diretamente contra E, T perdeu sete pares sem ganhos (−43,75 pontos, de −50,00 a −35,71). As amplitudes por omissão descrevem a sensibilidade a estas oito famílias já expostas.

## A natureza dos erros mudou

Com T, 14/32 respostas individuais escolheram a ocorrência contrária, contra 0/32 com C e 0/32 com E. Em TE foram 18/32. Contudo, apenas quatro dos 16 pares em T inverteram as duas respostas de acordo com a ordem textual. Em seis, o modelo escolheu a mesma ocorrência nas duas perguntas. Em quatro, pelo menos uma resposta ficou fora dos alvos. Os dois pares corretos pertenciam a D01. Uma preferência invariável pela ordem textual não explica este conjunto.

| Pares corretos por família, em dois possíveis | C | T | E | TE |
|---|---:|---:|---:|---:|
| D01 | 2 | 2 | 2 | 0 |
| D02 | 2 | 0 | 2 | 0 |
| D03 | 2 | 0 | 2 | 0 |
| D04 | 1 | 0 | 0 | 0 |
| D05 | 2 | 0 | 2 | 0 |
| D06 | 0 | 0 | 0 | 0 |
| D07 | 2 | 0 | 0 | 0 |
| D08 | 0 | 0 | 1 | 0 |

A perda ao acrescentar T foi de nove pares tanto com os extremos intactos como com os extremos trocados. A interação média na escala de acerto foi zero (TE − T − E + C, de −14,29 a +14,29 pontos por omissão). Em D01, só a combinação eliminou os acertos. Em D07, cada alteração isolada bastou. Em D06, nenhuma condição produziu um par correto. A média não estabelece independência entre os efeitos.

## Limite e próximo discriminador

T troca dois alvos separados por uma leitura. E troca dois pares adjacentes nas margens. Relevância, distância e localização da perturbação continuam parcialmente confundidas. O diagnóstico sustenta uma sensibilidade à ordem dos alvos nestas apresentações. Não identifica uma operação interna nem estima a prevalência do erro.

**Próximo teste.** Manter as mesmas posições de troca e alternar qual de duas amplitudes repetidas é pedida. Comparar a mesma permutação quando atinge as ocorrências consultadas e quando atinge apenas as da outra amplitude. Se o erro acompanhar a amplitude pedida, a relevância dos registos distingue as condições. Se acompanhar as posições, testar a dependência da organização local da sequência.

## Execução local

[Desenho prévio](design.md) · [Reprodução offline](reproduction.md) · [Respostas e tokens](raw.jsonl) · [Casos](cases.json) · [Pares](joint.json) · [Resultados por família](summary.json)

As 128 chamadas produziram inteiros válidos. Os 64 pedidos comuns à nona ronda reproduziram todos os tokens de resposta. Foram 24 320 tokens de entrada, 384 de saída incluindo terminadores e 92,99 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os quatro testes passaram. A repetição da pontuação reproduziu as três tabelas byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
