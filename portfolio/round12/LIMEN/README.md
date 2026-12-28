# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Conhecer a origem permite aproximar os cortes?

**Com m = n + 2 limiares ativos, revelar a origem não reduz a resolução necessária na família estudada.** A ordem das continuações, imposta na [ronda 11](../../round11/LIMEN/README.md), decorre da contagem dos limiares. Mesmo permitindo escolher novamente a segunda janela para cada desvio, são necessários e suficientes **6n + 4 passos** na folga do horizonte com nós variáveis e **6n + 10** com nós constantes. A prova vale para X inicial com n ≥ 1 e também para primeira janela livre com n ≥ 2.

O controlo com menos uma afirmação mostra onde o argumento deixa de valer. Em 15 exemplos, conhecer apenas o sinal do desvio reduziu de duas para uma as indecisões. A escolha de continuação mudou uma posição em todas as respostas interiores relevantes. Estes exemplos têm m = n + 1 e não entram no mínimo acima.

## Hipóteses mantidas e hipótese retirada

O [desenho prévio](DESIGN.md) mantém H = n − 1 + 1/d segundos, com n e d inteiros positivos. Medimos o tempo em passos Δ = 1/(dk) s. Uma célula mede Q = dk passos. O horizonte mede (n − 1)Q + k. A origem nominal φ é inteira. O deslocamento comum s pertence a [−1/4, 1/4], incluindo os extremos. As células são fechadas, com ambas as respostas possíveis na fronteira.

Mantemos a caixa contínua de residências independentes da ronda 11. A janela X mede a + x, com 0 ≤ x ≤ W. As demais janelas medem b + z e prefixos de uma cauda determinista de duração T, com 0 ≤ z ≤ Z. A duração total normalizada é x + z após subtrair a + b + T. Os mínimos a e b são múltiplos de meio passo. Os tempos programados e limiares físicos são inteiros. Os m limiares normalizados são distintos e pertencem a (0,W + Z].

As n fronteiras interiores de X são xᵢ + s, com xᵢ = φ − a + (i − 1)Q. Cada Y tem um só corte interior cⱼ + s, sem mudança de período entre prefixos. Ordenados, os cortes vão de c₀ = φ − b − T até cₙ = φ − b. Estas condições valem em toda a banda. **Não fixamos quais limiares caem em cada resposta, nem a correspondência entre respostas e cortes.** O catálogo é comum aos desvios. Há duas medições distintas e minimizamos o máximo de indecisões.

## Prova por contagem

Fixar s. Se X der a resposta x em [l,u], os limiares ainda indecidíveis são os que pertencem a (l,u + Z]. A segunda consulta divide esta faixa em (l,u + c] e (l + c,u + Z], onde c é o corte efetivo. A união cobre a faixa inicial. Se cada resposta final deixa no máximo uma indecisão, a faixa inicial contém no máximo dois limiares.

**Uma resposta com dois limiares obriga a partilhar um limiar com cada vizinha.** O menor dos dois tem de ser no máximo l + c, para ficar decidido na resposta alta. O maior tem de exceder u + c, para ficar decidido na resposta baixa. Como 0 < c < Z, o menor também pertence à faixa da vizinha à esquerda, se existir, e o maior à da direita.

Sejam N = n + 1 respostas e p as que contêm dois limiares. Contando com repetições há no máximo N + p ocorrências. Cada limiar aparece num bloco consecutivo de respostas, logo descontamos uma repetição por fronteira que partilha. Se p < N, pelo menos p fronteiras são incidentes a respostas duplas. Basta agrupar as respostas duplas em blocos e contar as fronteiras internas de cada bloco e pelo menos uma exterior. Restariam no máximo N limiares distintos. Como m = N + 1, **todas as respostas têm dois limiares**.

Há agora 2N ocorrências e exatamente N − 1 repetições. Cada fronteira partilha exatamente um limiar. Assim, a resposta i contém o par ordenado tᵢ, tᵢ₊₁. Na fronteira comum, o corte anterior deve ficar estritamente abaixo de tᵢ − xᵢ − s e o seguinte deve atingir ou exceder esse valor. Os n + 1 cortes escolhidos são estritamente crescentes. Existem apenas n + 1 disponíveis. A atribuição é única e preserva a ordem para todo s.

### Consequência para o número de passos

Definir rᵢ = tᵢ − xᵢ nas fronteiras interiores. Aplicar a desigualdade anterior em ambos os extremos da banda dá

    cᵢ₋₁ + 1/2 < rᵢ ≤ cᵢ − 1/2.

Como rᵢ e os cortes diferem por inteiros, cᵢ − cᵢ₋₁ ≥ 2. Logo T ≥ 2n. Também c₀ ≥ 1, pois t₀ ≥ 1/2 e c₀ − 1/4 ≥ t₀. A última largura nominal w = W − xₙ e a diferença Z − cₙ são inteiros positivos. Portanto

    k = cₙ + 2b + w + Z + T ≥ 6n + 4.

Com nós constantes, a cauda determinista exige b ≥ 2 e a = b inteiro, logo c₀ ≥ 2 e k ≥ 6n + 10. As [duas construções anteriores](../../round11/LIMEN/README.md) atingem os limites com uma política que desconhece s. A única atribuição separa sempre o mesmo par nos mesmos lados, pelo que reunir origens também preserva a decisão.

### Se o agente puder começar por Y

Para n ≥ 2, W > Q > Z pela decomposição do horizonte. Se ambos os resultados de Y levassem a X, a dupla fixa funcionaria igualmente com X primeiro, contrariando a necessidade de cortes distintos. Se o lado baixo levar a outro Y, z = 0 deixa todo x livre. No máximo um limiar pode estar em (0,W]. Sobram pelo menos n + 1 acima de W. No lado alto, outro Y falha já em z = Z. Prosseguir com X também falha, pois em z = Z esses limiares só podem ocorrer nas duas últimas células de X, e cada uma admite no máximo uma indecisão. A extensão do segmento relevante é Z < Q.

Simetricamente, se o lado alto levar a outro Y, pelo menos n + 1 limiares ficam em (0,Z]. No lado baixo, z = 0 impede resolvê-los com outro Y ou com as duas primeiras células de X. Assim a primeira janela também está determinada. Para n = 1 esta contagem não basta. A conclusão com primeira janela livre nesse caso fica restrita à busca abaixo.

## Controlo que distingue as políticas

Usar n ≥ 2, k = 3n + 4, a = b = 0, T = n, Z = n + 2 e φ = n + 1. Os três primeiros nós têm amplitude 3. As n caudas duram um passo cada e os nós seguintes alternam 3 + 2Δ e 3. A largura de X é W = (n − 1)Q + n + 2. Usar t₀ = 1 e tᵢ = xᵢ + i + 1 para 1 ≤ i ≤ n. A última resposta de X deixa só tₙ em risco.

Nas respostas i de 0 a n − 1, escolher o corte nominal i + 1 quando s ≥ 0 e i + 2 quando s < 0. Em ambos os casos o corte efetivo separa os dois limiares. Na primeira resposta, as duas escolhas são incompatíveis entre sinais. Sem conhecer o sinal, X não garante uma indecisão. Nos 15 controlos, a reotimização de todas as ordens confirmou o mesmo limite de duas para a origem oculta.

| Desenhos | Casos | Origem revelada | Origem oculta |
|---|---:|---:|---:|
| Ronda 10 no mínimo nominal | 18 | 2 | 2 |
| Ronda 11 com um passo retirado | 18 | 2 | 2 |
| Ronda 11, nós variáveis ou constantes | 36 | 1 | 1 |
| Controlo com um limiar a menos | 15 | 1 | 2 |

Os valores são indecisões máximas. No controlo, cada sinal usa n cortes essenciais diferentes por uma posição. A união requer todos os n + 1 cortes além de X. Um catálogo comum inclui assim m + 1 janelas, embora cada execução meça só duas.

## Enumeração e reprodução

Na [busca com limiares livres](search.csv), fixámos d = 1, nós iniciais em 3 e caudas unitárias como no controlo. Para k ≤ 6n + 4, enumerámos n + 1 ≤ φ, φ < Z e φ + Z < k, todos inteiros. Os limiares físicos foram todas as seleções de n + 2 valores entre n + 1 e nk. Nenhuma das 818 instâncias com n = 1 ou das 924 496 com n = 2 atingiu uma indecisão em toda a banda, mesmo revelando a origem antes da primeira medição. O teste independente excluiu cada seleção usando apenas os dois extremos da banda. Isto não exclui outros nós, janelas ou mudanças de período.

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py` nesta pasta. Fora do repositório, acrescentar `--root` com a raiz de TraceCheck aos dois comandos. Apenas biblioteca padrão, sem rede. A revisão 92864a7 fornece as [instâncias](../../round11/LIMEN/instances.csv) e os dois métodos físicos da ronda anterior. A primeira enumeração representa conjuntos de limiares por máscaras de bits. A segunda recalcula as folhas por caminhos mínimos e percorre as seleções individualmente.

Em [policies.csv](policies.csv), X_known permite adaptar a continuação após medir X, free_known permite também escolher a primeira janela e hidden reúne os vereditos compatíveis. Nas quatro últimas colunas, cada bloco corresponde a uma resposta de X. Os dígitos identificam os Y admissíveis por comprimento crescente de prefixo e o traço indica ausência de continuação. A [partição exata da ronda 11](../../round11/LIMEN/README.md) cobre a banda contínua. Duas execuções produziram dados idênticos em 0,21 e 0,18 s de CPU. Os testes consumiram cerca de 7,5 s de CPU. Não foram geradas nem consultadas reservas.

O ganho da revelação depende aqui do número de limiares ativos. O próximo teste é determinar o mínimo de k com m = n + 1, mantendo o catálogo comum e separando a vantagem do sinal da vantagem de conhecer a magnitude do erro.
