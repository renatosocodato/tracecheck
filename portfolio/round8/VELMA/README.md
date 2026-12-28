# VELMA · Primeira ou última ocorrência de uma amplitude repetida

**O Qwen2.5 7B acertou as duas regras em 37/64 pares com amplitude repetida e em 49/64 controlos com os mesmos tempos corretos.** Repetir a amplitude custou 17 pares e recuperou cinco, uma diferença de −18,75 pontos percentuais (−23,21 a −14,29 ao omitir uma família de cada vez). Nenhum dos 31 erros individuais com repetição consistiu em escolher a outra ocorrência.

## Como distinguir uma consulta de uma escolha entre ocorrências

Na [sétima ronda](../../round7/VELMA/README.md), a amplitude única permitiu recuperar os dois tempos consultados em todos os pares explícitos. Reutilizámos D01–D08, irmã 0, três leituras na faixa fechada e entrada na posição 3 ou 4. Conservámos os oito tempos e a duração sob retenção. A amplitude procurada aparecia só na entrada (A), só na última leitura na faixa (B) ou em ambas (AB). Na condição AB, a primeira e a última ocorrência distam duas posições. A última ainda pertence à faixa.

Em pedidos independentes, perguntámos pelo tempo da primeira e da última ocorrência. Cada par AB exige os dois tempos corretos na mesma série. O controlo correspondente junta a primeira ocorrência em A à última em B, preservando a pergunta e o tempo correto em cada comparação. Nas condições únicas também pedimos a regra oposta, que deveria devolver o mesmo número.

| Pergunta | Controlo único | Repetida | Ganhos / perdas | Diferença em pontos percentuais |
|---|---:|---:|---:|---:|
| Primeira ocorrência | 50/64 | 43/64 | 5 / 12 | −10,94 |
| Última ocorrência | 63/64 | 54/64 | 0 / 9 | −14,06 |
| Ambas corretas | 49/64 | 37/64 | 5 / 17 | −18,75 |

Em cada controlo único, o modelo conservou a mesma resposta nas duas regras em 50/64 pares, todos corretos. Assim, a mudança de palavra já afetou a consulta sem repetição. Nas séries AB, as duas respostas foram corretas em 19/32 pares com entrada na posição 3 e em 18/32 com entrada na posição 4. Os acertos variaram de 2 a 7 em oito pares por família. As oito famílias são de desenvolvimento e as variantes partilham a mesma origem.

## A distância depende da ordem dos campos

O tokenizador confirmou 190 tokens em cada pedido. Movemos o campo constante `sample status valid` do fim de cada registo para entre os dois valores. A distância entre os primeiros algarismos passou de 5 para 9 tokens. A posição do segundo campo e a separação entre valores de registos vizinhos também mudaram.

| Primeiro campo | Distância | Controlo correspondente | Ambas corretas em AB | Primeira em AB | Última em AB |
|---|---:|---:|---:|---:|---:|
| Tempo | 5 | 6/16 | 7/16 | 10/16 | 10/16 |
| Tempo | 9 | 14/16 | 10/16 | 13/16 | 12/16 |
| Amplitude | 5 | 15/16 | 12/16 | 12/16 | 16/16 |
| Amplitude | 9 | 14/16 | 8/16 | 8/16 | 16/16 |

Em AB, aumentar a distância ganhou quatro pares e perdeu cinco (−3,13 pontos, de −7,14 a +3,57 por omissão). A média esconde direções opostas conforme a ordem. Apresentar a amplitude primeiro ganhou nove pares e perdeu seis (+9,38 pontos, +3,57 a +14,29). O ganho foi maior nos controlos (+28,13 pontos). Estes resultados não sustentam uma penalização uniforme da distância. A pergunta e o campo adicional também mudaram face à ronda anterior, pelo que a comparação entre rondas não isola a repetição.

## Onde surgiram os erros

Em 27/64 pares AB, pelo menos uma resposta ficou fora dos dois tempos possíveis. Não houve inversões completas nem escolha constante da primeira ou da última ocorrência. A [análise posterior](errors.py) mostrou que **20 dos 21 erros com a palavra first devolveram 10 s, o primeiro tempo da série inteira**. O mesmo ocorreu em 24/28 erros nos dois controlos únicos combinados. Com last em AB, cinco dos dez erros devolveram 90 s, o último tempo da série.

Uma possibilidade é que o modelo aplique a regra ordinal à lista inteira antes de restringir a consulta à amplitude. Outra é uma preferência pelos valores 10 e 90, que ocuparam sempre os extremos. Os dados não distinguem essas explicações. Uma troca simples entre as duas ocorrências não explica os erros observados.

**Próximo discriminador.** Variar os tempos exteriores mantendo fixos os dois alvos e separar ordem cronológica de ordem de apresentação. Pedir a ocorrência temporal mais precoce e a mais tardia com registos permutados. Verificar se os erros acompanham os extremos temporais, os extremos do texto ou os valores antigos.

## Execução local

[Desenho prévio](design.md) · [Reprodução](reproduction.md) · [Respostas e tokens](raw.jsonl) · [Comparações](joint.json) · [Resultados por família](summary.json)

As 384 chamadas produziram inteiros válidos. Foram 72 960 tokens de entrada, 1 150 de saída incluindo terminadores e 295,70 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os quatro testes passaram. A pontuação repetida reproduziu as três tabelas byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
