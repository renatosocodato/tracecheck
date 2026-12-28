# VELMA · A troca importa mais quando a pergunta muda de alvo?

**A resposta dependeu das posições trocadas.** Ao inverter os registos 3 e 5, o Qwen2.5 7B passou de 6/8 para 1/8 pares corretos quando a pergunta incidia nesses registos. Na mesma lista permutada, perguntar pela outra amplitude deu 6/8 acertos, contra 4/8 no respetivo controlo cronológico. A inversão dos registos 4 e 6 reduziu os acertos nas duas consultas.

## Duas perguntas sobre a mesma permutação

Na [décima ronda](../../round10/VELMA/README.md), as trocas relevantes e exteriores diferiam em posição e distância. Aqui, cada família D01–D08 contém duas amplitudes repetidas em posições intercaladas, 3 e 5 para uma e 4 e 6 para a outra. Cada troca individual desloca os registos duas posições. Conservámos a amplitude A da ronda anterior e copiámos a amplitude central B para uma leitura vizinha. Esta alteração estende a visita a quatro leituras na faixa. As comparações desta ronda mantêm os mesmos oito registos dentro de cada família.

Em cada apresentação, apenas o número na pergunta muda entre consultas de A e B para a mesma regra. Um par completo exige os dois tempos cronologicamente corretos em pedidos independentes de *earliest* e *latest*. A coluna final subtrai a mudança observada na consulta da outra amplitude à mudança na consulta da amplitude trocada. Cada mudança usa o seu próprio controlo cronológico.

| Posições trocadas | Consulta da amplitude trocada | Consulta da outra amplitude | Diferença das mudanças em pontos percentuais |
|---|---:|---:|---:|
| 3 e 5 | 6 → 1 em 8 | 4 → 6 em 8 | −87,50 |
| 4 e 6 | 4 → 1 em 8 | 6 → 2 em 8 | +12,50 |

Ao retirar uma família de cada vez, a diferença variou de −100 a −71,43 pontos na troca 3–5 e de 0 a +28,57 na troca 4–6. Assim, a penalização adicional pela relevância da troca concentrou-se na primeira configuração. A amplitude A ocupava 3 e 5 em seis das oito famílias. Agrupando pela identidade da amplitude trocada, a diferença foi de −75 pontos para A e zero para B. A posição e a identidade do valor continuam parcialmente associadas.

## Onde se perderam os acertos

| Apresentação | *Earliest* /16 | *Latest* /16 | Pares completos /16 | Respostas na ocorrência contrária /32 |
|---|---:|---:|---:|---:|
| Cronológica | 11 | 12 | 10 | 0 |
| Só a amplitude pedida foi invertida | 3 | 12 | 2 | 10 |
| Só a outra amplitude foi invertida | 13 | 10 | 8 | 3 |
| Ambas invertidas | 3 | 9 | 3 | 10 |

Com igual peso para as duas trocas, inverter a amplitude pedida custou seis pares sem ganhos face à inversão da outra amplitude (−37,50 pontos, de −42,86 a −28,57 por omissão). A perda face à ordem cronológica foi de oito pares. O total de acertos em *latest* manteve-se em 12/16, enquanto *earliest* caiu para 3/16. Nos 16 pares com inversão apenas da amplitude pedida, houve duas inversões completas, cinco escolhas repetidas de uma ocorrência e sete pares com alguma resposta fora dos dois alvos. Os dois pares corretos pertenciam a D01.

| Pares corretos em duas consultas por família | Cronológica | Só a pedida | Só a outra | Ambas |
|---|---:|---:|---:|---:|
| D01 | 2 | 2 | 2 | 2 |
| D02 | 1 | 0 | 0 | 0 |
| D03 | 1 | 0 | 2 | 0 |
| D04 | 0 | 0 | 1 | 0 |
| D05 | 1 | 0 | 1 | 0 |
| D06 | 2 | 0 | 1 | 0 |
| D07 | 2 | 0 | 0 | 0 |
| D08 | 1 | 0 | 1 | 1 |

A interação entre inverter a amplitude pedida e inverter a outra foi +18,75 pontos (de +7,14 a +28,57 por omissão). O baixo acerto após a troca relevante deixa pouca margem para perdas adicionais. O contraste não estabelece compensação entre operações internas. As oito famílias são de diagnóstico, sete selecionadas anteriormente por um erro de 10 s. Os intervalos por omissão descrevem a sensibilidade a esta seleção.

**Próximo discriminador.** Trocar A e B entre os dois conjuntos de posições dentro de cada família, mantendo os tempos e repetindo as duas perguntas. Se a assimetria permanecer em 3 e 5, a posição ganha suporte. Se acompanhar A, distinguir a identidade numérica do facto de A coincidir com um limite da faixa. Esta ronda não permite separar essas explicações.

## Execução local

[Desenho prévio](design.md) · [Reprodução offline](reproduction.md) · [Respostas e tokens](raw.jsonl) · [Casos](cases.json) · [Pares](joint.json) · [Resultados por família](summary.json)

As 128 chamadas produziram inteiros válidos. Foram 24 320 tokens de entrada, 384 de saída incluindo terminadores e 93,73 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os quatro testes passaram. A repetição da pontuação reproduziu as três tabelas byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
