# VELMA · Ler os limites e calcular a duração

**O Qwen2.5 7B Instruct acertou as 32 subtrações escritas dentro das séries completas. Em nenhuma das três versões acertou a duração quando a pergunta exigia selecionar os operandos.** Nomear os limites recuperou sobretudo a saída. O destaque genérico nos mesmos lugares recuperou ainda mais saídas, sem recuperar a entrada.

Na [terceira ronda](../../round3/VELMA/README.md), destacar os dois instantes não bastou para calcular a duração. Desta vez pedimos separadamente o primeiro instante dentro da faixa, o primeiro instante exterior após a visita e a duração. Reutilizámos D01–D08, com duas irmãs por família e duas versões por irmã, uma com saída atrasada 5 s. Sob retenção, a diferença entre a quinta e a segunda marcas temporais dá a duração. Cada resposta começou com contexto reiniciado.

## Três perguntas e um controlo de subtração

Cada célula de acerto tem 32 séries. A coluna «Ambos» exige os dois instantes exatos em pedidos independentes. A diferença externa usa esses dois números, sem corrigir nenhum deles.

| Etiquetas | Entrada | Saída | Ambos | Diferença externa | Duração direta | Erro absoluto médio da duração |
|---|---:|---:|---:|---:|---:|---:|
| Seis etiquetas `normal` | 3 | 2 | 0 | 0 | 0 | 15,13 s |
| Dois destaques `marked` | 0 | 31 | 0 | 0 | 0 | 14,03 s |
| `entry` e `exit` | 2 | 27 | 2 | 2 | 0 | 16,69 s |

Nas 96 comparações por série e pergunta, as versões tinham o mesmo comprimento e diferiam apenas nos dois tokens das etiquetas. O destaque genérico conserva informação sobre a posição dos limites. Controla o significado adicional das palavras, mas não elimina a pista espacial. A instrução comum passou a pedir apenas um inteiro para servir as três perguntas.

**Saída.** Face ao neutro, as etiquetas explícitas ganharam 25 acertos e perderam zero (+78,13 pontos percentuais, +75,00 a +82,14 ao omitir uma família). Face ao destaque genérico, ganharam um e perderam cinco (−12,50 pontos, −17,86 a −7,14). A ordenação inverte-se pelo erro absoluto médio, 0,53 s com etiquetas explícitas e 2,06 s com destaque genérico. Um único erro nesta última condição pesa mais do que os cinco erros na primeira.

**Entrada.** As etiquetas explícitas ganharam dois acertos e perderam três relativamente ao neutro (−3,13 pontos, −10,71 a +7,14). Os dois pares de limites corretos ocorreram em D02. Retirar essa família elimina a vantagem de 6,25 pontos da diferença externa sobre a duração direta. Em nenhuma das 96 combinações a duração direta coincidiu com a diferença dos dois números pedidos separadamente. Estas respostas independentes não revelam os operandos internos da resposta direta.

**Deslocamento.** Ao atrasar a saída 5 s, a resposta de saída aumentou exatamente 5 s em 0/16, 15/16 e 11/16 contrastes, respetivamente no neutro, destaque genérico e etiquetas explícitas. A duração direta acompanhou a alteração em 3/16, 4/16 e 2/16. A subtração fornecida acompanhou-a em 16/16, com quatro resultados exatos por família. O controlo manteve a lista neutra integral e repetiu os dois operandos na própria pergunta. Também especificou a operação e mudou a formulação e o comprimento. Mostra que a presença dos restantes números é compatível com subtração exata nessas condições.

## Qual instante foi devolvido?

Na [análise posterior de posição](positions.py), o quarto instante, último dentro da faixa, apareceu em 29/32 respostas de entrada e 29/32 de saída no neutro. Com destaque genérico, a resposta de entrada passou a coincidir com a saída em 20/32 casos. Com etiquetas explícitas, devolveu o quarto instante 15 vezes e o quinto 11 vezes. A seleção de um instante saliente comum às duas perguntas pode explicar parte da assimetria. Também é possível que o modelo confunda a leitura na fronteira da faixa com a transição temporal. A posição é fixa e as oito famílias já tinham sido examinadas. A variação por omissão descreve apenas esta coleção.

**Próximo discriminador.** Deslocar a visita dentro da lista mantendo a duração, cruzando entrada na fronteira com entrada estritamente interior. Pedir primeiro o índice da leitura e em separado o respetivo tempo. Se as respostas seguirem a quarta posição mesmo quando a visita mudar, a posição explica a regularidade melhor do que a seleção do último ponto interior. Se o índice mudar corretamente e o tempo falhar, testar a associação entre listas.

## Execução local

[Desenho prévio](design.md) · [Reprodução e comandos](reproduction.md) · [Respostas brutas](raw.jsonl) · [Comparação por série](joint.json) · [Resultados por família](summary.json)

As 320 chamadas produziram inteiros válidos, com 37 492 tokens de entrada e 951 de saída incluindo terminadores. Avaliação e geração em Metal demoraram 134,52 s, excluindo preparação e tokenização. Os quatro testes passaram e a repetição da pontuação reproduziu as três tabelas byte a byte. Sem treino, chamadas externas ou acesso a famílias reservadas.
