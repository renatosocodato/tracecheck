# SIEVE — Series Identification by Evaluating Visit Estimates

*Data Mining and Knowledge Discovery* · Plano de investigação · [Artigo 4 do portefólio](../README.md#p4) · TraceCheck `4503740`

![Apoio unânime em 14 de 15 zeros e 2 de 5 valores não nulos.](figures/SIEVE.svg)

## Que séries vale a pena examinar primeiro?

Nas [trajetórias públicas](../../P6/Lab/examples/ATTRIBUTION.md), a adaptação reteve intensidades de duas sequências a cada vinte fotogramas. Das [20 afirmações avaliáveis](../../P6/Final/Resultados.md), 16 receberam apoio das três convenções. A proporção caiu de 14/15 entre afirmações de duração zero para 2/5 nas restantes, uma diferença descritiva de 53,3 pontos percentuais. Quatro registos com uma única observação ficaram sem duração. As duas sequências limitam a interpretação desta diferença. Além disso, três estimativas podem apoiar a mesma afirmação dentro da tolerância e ainda assim diferir entre si.

O [exemplo sintético de sete observações](../../P6/Final/Resultados.md) mostra diretamente a diferença entre estimadores. Manter cada leitura até à seguinte dá 6 s, somar os intervalos entre extremos observados de cada visita dá 2 s e interpolar linearmente dá 4,5 s. A pergunta é se podemos localizar casos semelhantes numa coleção grande antes de calcular as três durações para todas as séries.

## Um limite que se pode tentar refutar

Para cada série com tempos estritamente crescentes e faixa fechada fixa, definir o desacordo D como a maior duração menos a menor. Recuperar os identificadores com D > τ, onde τ é uma tolerância temporal fixada por aplicação. Registar separadamente os casos sem duração. A referência será a enumeração exata das três convenções, com verificação independente em aritmética racional para casos de fronteira.

A hipótese motivada pela diferença entre 6 e 2 s é que o tempo acumulado nas saídas permite reconhecer divergências cedo. Seja L a soma das durações dos intervalos que começam dentro da faixa e terminam fora. L é a diferença entre manter a leitura e contar apenas intervalos com ambos os extremos dentro. Seja U a soma das durações dos intervalos que mudam de categoria entre abaixo, dentro e acima. Incluem-se saltos que atravessam toda a faixa. Nos outros intervalos as três contribuições coincidem. Como cada contribuição está entre zero e a largura temporal do intervalo, **L ≤ D ≤ U**.

O índice guardará L e U por série e faixa. Aceitar se L > τ, excluir se U ≤ τ e calcular D nos restantes casos, por U decrescente. Usar arredondamento conservador e cálculo exato em caso de dúvida. Uma segunda implementação deve explorar a identidade D = max(L, duração linear − duração por extremos), pois a duração por extremos nunca ultrapassa a linear. Acumular apenas os segmentos que mudam de categoria e comparar esta passagem exata com o índice. A primeira comparação proposta confronta estas decisões com a enumeração. Uma única classificação incorreta suspende a garantia e exige localizar o intervalo responsável. Se tudo coincidir, medir a fração resolvida sem interpolação. Se nenhum caso for resolvido, interromper a construção para essa faixa e medir apenas o custo da enumeração.

A explicação alternativa é que basta separar as durações nulas ou ordenar pelo maior intervalo. Uma leitura mais radical dispensa o próprio índice. Se a passagem pelos dados dominar o custo, calcular D diretamente e guardar os valores ordenados poderá vencer até em consultas repetidas. Essa comparação decide se a contribuição reside na pesquisa ou apenas na caracterização das visitas.

## Experiências propostas

1. **Verificação controlada.** Construir 1 200 séries independentes, 100 por combinação de duas cadências (regular e irregular), três padrões (sem visita, visita única e visitas múltiplas) e dois comprimentos (64 e 512 leituras). Acrescentar 60 casos determinísticos com extremos na fronteira, saltos completos e D = τ. Incluir séries constantes e saídas com L > τ como controlos negativo e positivo. Medir omissões e inclusões indevidas.
2. **Transferência.** Procurar oito coleções externas de origens independentes, duas para desenvolvimento e seis reservadas, até 5 000 séries por coleção. Agrupar coleções com aquisição comum antes da divisão. Manter experiências, filmes, sinais e janelas derivados na mesma partição. Excluir do teste as duas sequências já exploradas. Fixar por metadados três faixas em unidades nativas e uma tolerância primária em unidades de tempo, critérios de exclusão, código, sementes e comparadores antes de abrir o teste. Sem origens independentes disponíveis, manter o estudo exploratório.
3. **Custo completo.** Comparar enumeração vetorizada, D pré-calculado e ordenado, amostragem aleatória estratificada pela duração de manutenção nula ou positiva e ordenação pelo maior intervalo. Cobrar a identificação dos estratos. Medir uma consulta e lotes de 30 tolerâncias por faixa, incluindo atualização após acrescentar os últimos 10% das leituras. Limitar preparação, seleção e avaliação a 48 horas de CPU e 16 GiB de memória, com cinco repetições por cenário. Registar tentativas interrompidas e cobertura atingida.

## Como decidir

Medir por coleção o tempo até recuperar 95% dos casos verdadeiros, incluindo leitura, construção, atualização, consulta e verificação. Reportar também tempo até recuperação integral, memória máxima e latências individuais das consultas repetidas. Coleções sem positivos informam custo e falsos positivos. A recuperação fica indefinida. Separar zeros e positivos da convenção de manutenção e repetir com pesos iguais onde ambos os estratos tenham divergências.

Para a consulta única, estimar a média geométrica da razão de tempos SIEVE/comparador mais rápido por coleção, entre os rivais de recuperação integral, incluindo a passagem exata por transições. Fazer as estratégias de ordenação percorrerem toda a coleção se necessário. Reamostrar 10 000 vezes as origens emparelhadas para intervalos percentis de 95% e retirar cada origem à vez. Usar a mediana das cinco repetições técnicas. Se algum método ficar aquém de 95%, assinalar o tempo censurado e suspender a conclusão global sobre rapidez. Com seis origens, mostrar todos os contrastes individuais. Propor como ganho útil uma redução de 20%. Um intervalo inteiramente abaixo de 0,80 com recuperação final completa sustentaria essa vantagem. Acima de 0,80, abandonar essa magnitude de ganho. Se atravessar o limite, deixar a decisão aberta. Se a vantagem desaparecer após padronização, restringir a conclusão à composição observada.

## Figuras e alcance

- **Figura 1.** A, intensidade por tempo com faixa e visitas. B, duração por convenção. C, apoio unânime por estrato com numeradores e denominadores.
- **Figura 2.** A, D por L e por U com diagonais. B, fração aceite, excluída ou recalculada por τ e cadência.
- **Figura 3.** A, recuperação acumulada por segundo desde a leitura. B, mesma curva por estrato e com pesos comuns. C, razão de tempos por origem e carga de consultas.

SIEVE procura séries que distinguem convenções. Os artigos 1 e 2 tratam da verificação de afirmações e da suficiência das observações. Os artigos 3 e 5 estudam a escolha da regra e a consulta ao utilizador. A intensidade ilustrativa não identifica estados moleculares. O próximo passo é verificar os limites nos saltos completos e nas igualdades antes de medir qualquer vantagem externa.
