# VELMA · A resposta acompanha a visita quando ela muda de posição?

**Ao pedir o tempo de entrada, o Qwen2.5 7B devolveu frequentemente o tempo da última leitura na faixa.** Quando essa leitura deixou de ocupar a quarta posição, a resposta coincidiu com a última leitura na faixa em 53/64 séries e com a quarta em apenas 1/64. A diferença de 81,25 pontos percentuais a favor da última leitura manteve-se nas oito famílias e variou entre 78,57 e 89,29 pontos ao omitir uma família de cada vez. A preferência pela quarta posição explica mal estas respostas.

Na [quarta ronda](../../round4/VELMA/README.md), ambas as leituras coincidiam. A quinta ronda separou-as, mas conservou o **valor numérico** do último tempo na faixa em cada irmã. Assim, ainda é possível selecionar esse número por outra propriedade, como o seu lugar entre os intervalos de amostragem. A última amplitude na faixa também coincide sempre com um limite da faixa fechada. O resultado distingue duas descrições do comportamento sem identificar a operação interna.

## Como a visita foi deslocada

Usámos D01–D08, duas irmãs sem o atraso adicional. Subdividimos intervalos exteriores repetindo a amplitude anterior, com duas leituras adicionais após a visita, uma de cada lado ou duas antes. A entrada passou pelas posições 2, 3 e 4, a última leitura na faixa por 4, 5 e 6 e a primeira exterior subsequente por 5, 6 e 7. Os instantes relativos e a duração sob retenção mantiveram-se. Para uniformizar a largura dos números e separar tempos de índices, somámos 10 s aos tempos e 10 unidades às amplitudes e aos limites.

A primeira amplitude na faixa ficou sobre o limite ou avançou uma unidade para o interior. Nas 96 séries resultantes, pedimos separadamente o índice e o tempo de entrada e saída. As listas têm oito leituras e a numeração começa em 1. A alteração do comprimento da série e da instrução impede atribuir diferenças entre rondas apenas à posição.

## O formato da pergunta altera o padrão

As três primeiras colunas numéricas dividem as 64 séries em que as duas leituras divergem. A última coluna exige que a resposta acompanhe a última leitura na faixa nas três posições da mesma irmã e variante.

| Pedido | Quarta | Última na faixa | Outra | Segue a última nas três /32 |
|---|---:|---:|---:|---:|
| Índice de entrada | 28 | 26 | 10 | 0 |
| Tempo de entrada | 1 | 53 | 10 | 18 |
| Índice de saída | 1 | 31 | 32 | 0 |
| Tempo de saída | 1 | 14 | 49 | 2 |

A distribuição completa revela uma alternativa. O modelo respondeu **5 em 90/96 pedidos de índice de saída**. As 31 coincidências com a última posição na faixa entre os 64 casos ocorreram todas quando esta era a quinta. Para o tempo de saída, devolveu o sétimo ou oitavo tempo em 65/96 casos. Nenhuma preferência única explica as quatro perguntas.

O índice de entrada foi sempre 4 ou 5. Os 22 acertos ocorreram todos quando a entrada era a quarta leitura. Excluindo essa posição, houve 0/64 acertos. Para o tempo de entrada, mesmo quando a quarta posição era a correta, o modelo devolveu o tempo da sexta leitura em 31/32 casos.

## Efeito de mover a entrada para o interior

Cada linha compara 48 pares. Só muda uma unidade na primeira amplitude da visita, correspondente a um token. A diferença é interior menos fronteira. Os intervalos mostram a amplitude ao omitir cada família.

| Pedido | Fronteira | Interior | Ganhos / perdas | Diferença em pontos percentuais |
|---|---:|---:|---:|---:|
| Índice de entrada | 14 | 8 | 0 / 6 | −12,50 [−14,29 a −9,52] |
| Tempo de entrada | 11 | 3 | 0 / 8 | −16,67 [−19,05 a −11,90] |
| Índice de saída | 15 | 18 | 3 / 0 | +6,25 [+4,76 a +7,14] |
| Tempo de saída | 5 | 11 | 7 / 1 | +12,50 [+9,52 a +16,67] |

Retirar a coincidência inicial com o limite reduziu os acertos de entrada e aumentou os de saída. A alteração também muda a amplitude do primeiro salto. Este contraste isolado não permite atribuir o efeito à interpretação da inclusão dos extremos.

**Concordância índice–tempo.** O tempo correspondia ao índice devolvido em 32/96 entradas e 10/96 saídas. Ambos estavam corretos em apenas 1/96 e 3/96, respetivamente. Em 21 entradas e 30 saídas só o índice estava correto. Como os pedidos foram independentes, isto não demonstra uma falha sequencial de consulta.

**Próximo discriminador.** Fornecer explicitamente o índice e pedir o tempo correspondente. Em séries adicionais de desenvolvimento, variar a última amplitude entre limite e interior e mover o instante da última leitura na faixa sem mudar a entrada nem a saída. Verificar se a resposta segue o novo tempo, a amplitude na fronteira ou a posição ordinal. Estas oito famílias já expostas não permitem estimar transferência.

## Execução local

[Desenho prévio](design.md) · [Reprodução](reproduction.md) · [Respostas e tokens](raw.jsonl) · [Casos](cases.json) · [Pares índice–tempo](joint.json) · [Resultados por família](summary.json)

As 384 chamadas produziram inteiros válidos. Foram 56 448 tokens de entrada, 960 de saída incluindo terminadores e 197,74 s de avaliação e geração em Metal, excluindo preparação e tokenização. Os quatro testes passaram, incluindo a reconstrução segundo a segundo da ocupação em todas as versões. A pontuação repetida reproduziu os três ficheiros byte a byte. Sem treino, serviços externos ou acesso a famílias reservadas.
