# Leitura e desenho antes da enumeração

Na [ronda 9](../../round9/horizon/README.md), as 96 instâncias de horizonte fixo exigiram n+2 janelas com m=n+2 limiares. A construção contínua usa passos h e h/2. Um intervalo que passe a durar mais de h pode deixar de ser inteiramente ocupado. O arredondamento também pode deslocar uma fronteira para cima de um limiar. A perda pode assim resultar de erro na geometria da construção ou da própria restrição temporal.

Fixar em cada comparação n=1 a 6, d em {1,2,100}, H=n−1+1/d, m=n+2 e largura da célula 1 s. Grelha de passo Δ=1/(dk) s, com k de 1 a 8n+17 e ainda 2 e 4 vezes esse último valor. São k passos na folga de H. Manter duas consultas distintas, o catálogo X e Y aninhadas e o sinal contínuo de velocidade máxima 2 da ronda anterior. A resolução limita tempos programáveis, não quantiza a residência latente.

1. Arredondar os tempos cumulativos interiores ao ponto mais próximo, resolvendo meios passos para baixo e para cima. Manter H e os nós físicos. Comparar conservar os limiares e a origem com arredondá-los à mesma grelha. Assinalar intervalos colapsados, violações de velocidade e limiares repetidos ou exteriores. Não ajustar nem eliminar limiares para salvar o caso.
2. Enumerar as células fechadas e reotimizar todas as primeiras janelas, continuações e subconjuntos de pelo menos duas opções. Reportar separadamente o ótimo, o menor catálogo que o preserva e a sobrevivência conjunta de custo um e n+2 opções indispensáveis. Procurar reversões entre resoluções vizinhas, sem confundir grelhas não encaixadas com refinamento por inclusão.
3. Testar uma reconstrução inteiramente alinhada. Fixar os nós em 3+Δ, as caudas em Δ, a largura de B em (n+2)Δ, a origem em (n+2)Δ e atribuir a duração restante a A. Somar (i+1)Δ a cada fronteira de X e repor o mínimo total. Testar a suficiência de k≥4n+6, localizar o primeiro k viável nesta família e testar os lados das fronteiras. Se a construção falhar, preservar o contraexemplo e restringir o limite.
4. Verificar por caminhos mínimos entre prefixos e por enumeração independente dos catálogos. Registar os custos computacionais e limites. Não inferir impossibilidade universal de uma busca nesta família. Sem geração de reservas.

### Extensão após observação da primeira enumeração

A transição observada entre 3n+5 e 3n+6 passos de folga antecedeu o limite suficiente proposto. Verificar a igualdade física do último limiar com a duração total e o efeito de mover apenas a origem do quantizador em −Δ, −Δ/8, +Δ/8 e +Δ na primeira configuração sobrevivente. Os oitavos de passo são diagnósticos de calibração fora da grelha programável. Preservar todos os nós e limiares. Contar também as perdas entre k e 2k quando ambos foram observados.
