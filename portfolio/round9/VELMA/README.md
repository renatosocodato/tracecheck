# VELMA · A primeira ocorrência no tempo e no texto

**Com a pergunta temporal explícita (*earliest/latest*), o Qwen2.5 7B acertou as duas ocorrências em 11/16 pares apresentados cronologicamente e em 0/16 após permutar os registos.** Cada família contribuiu duas versões dos tempos exteriores. Ao alterar esses tempos e separar a ordem textual da cronológica, o erro mais comum foi escolher a outra ocorrência da amplitude pedida. A antiga resposta de 10 s desapareceu.

## O que o teste separa

Na [oitava ronda](../../round8/VELMA/README.md), 20 dos 21 erros com *first* devolveram 10 s. O menor tempo era também o primeiro no texto. Selecionámos deliberadamente um caso com esse erro em cada uma das sete famílias onde ocorreu. Em D01, que não apresentou esse erro, mantivemos um caso correto. A configuração de ordem dos campos e distância foi preservada dentro de cada família. Este painel caracteriza a resposta à intervenção em casos já observados. Não estima a frequência espontânea do erro.

A amplitude procurada ocorre duas vezes. Para alterar os extremos, avançámos 1 s no relógio todas as leituras anteriores à entrada e passámos o tempo final de 90 para 89 s. Os alvos e a duração ficaram fixos. Para permutar, trocámos entre si os dois primeiros registos, os dois últimos e os dois que contêm a amplitude pedida, mantendo cada tempo ligado à sua amplitude. A correção segue o relógio. A formulação *first/last* admite também uma leitura pela ordem do texto, pelo que damos prioridade a *earliest/latest*.

## O que substituiu os 10 segundos

Com os tempos alterados e o texto permutado, o mínimo global era 11 s, o primeiro registo mostrava 12 s e 10 s estava ausente. As cinco respostas possíveis abaixo eram distintas em cada série.

| Resposta a *earliest* | Famílias | Interpretação descritiva |
|---|---|---|
| Ocorrência cronologicamente mais tardia | D01, D02, D03, D05, D08 | Primeira ocorrência da amplitude no texto |
| Ocorrência cronologicamente mais precoce | D07 | Alvo correto |
| 11 s | D06 | Mínimo global |
| 12 s | D04 | Primeiro registo global |
| 10 s | Nenhuma | Antigo mínimo |

Com *latest*, quatro famílias escolheram o alvo correto e quatro a ocorrência cronologicamente anterior. Apenas D03 e D05 inverteram **as duas** respostas de acordo com o texto. D01, D02 e D08 devolveram o tempo mais tardio nas duas perguntas e D07 devolveu o mais precoce nas duas. D04 e D06 deram um extremo global em *earliest*. Uma regra única de escolha textual não explica todo o painel.

Sem permutar, mas substituindo os tempos exteriores, cinco dos sete casos selecionados por erro em *first* recuperaram o alvo e dois acompanharam o mínimo de 10 para 11 s. Com os tempos originais em ordem cronológica, trocar apenas *first* por *earliest* também recuperou cinco dos sete casos. A ausência de 10 s nos pedidos iniciais com tempos alterados enfraquece a hipótese de uma resposta fixa independente dos dados. Não exclui uma preferência pelo número quando está visível.

## Acertos emparelhados

Cada célula mostra quantas das oito famílias acertaram ambas as perguntas, apresentadas em contextos independentes.

| Tempos exteriores | Apresentação | *First/last* | *Earliest/latest* |
|---|---|---:|---:|
| Originais | Cronológica | 1/8 | 5/8 |
| Alterados | Cronológica | 4/8 | 6/8 |
| Originais | Permutada | 0/8 | 0/8 |
| Alterados | Permutada | 0/8 | 0/8 |

Nas 32 comparações emparelhadas por fator, a permutação perdeu 16 pares e não ganhou nenhum (−50,00 pontos percentuais, −57,14 a −42,86 ao omitir uma família). A formulação temporal ganhou seis pares (+18,75 pontos, +14,29 a +21,43) e a alteração dos tempos ganhou quatro (+12,50 pontos, +10,71 a +14,29), sem perdas. Estes ganhos ocorreram apenas na ordem cronológica. As amplitudes por omissão descrevem a sensibilidade a oito famílias reutilizadas.

**Próximo discriminador.** Cruzar a troca exclusiva dos dois registos-alvo com a troca exclusiva dos registos exteriores. A permutação atual alterou ambos e quebrou a ordenação temporal da lista. Se inverter só os alvos reproduzir a escolha da outra ocorrência, a ordem relativa entre correspondências será suficiente para produzir esse erro. Se trocar apenas registos exteriores também reduzir a exatidão, investigar a dependência da sequência global. O mecanismo interno continua por identificar.

## Execução local

[Desenho anterior à inferência](design.md) · [Reprodução offline](reproduction.md) · [Texto e tokens](raw.jsonl) · [Casos](cases.json) · [Pares](joint.json) · [Resultados por família](summary.json)

As 128 chamadas produziram inteiros válidos. Os 16 pedidos repetidos reproduziram os tokens da ronda anterior. Foram 24 320 tokens de entrada, 383 de saída incluindo terminadores e 91,71 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os quatro testes passaram, incluindo a verificação de ocupação após ordenação cronológica. A repetição da pontuação reproduziu as três tabelas byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
