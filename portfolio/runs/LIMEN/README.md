# LIMEN — Limits of Inference from Measurements at Exact Nodes

![As contagens de inversões e de desempates mudam entre duas origens da grelha.](result.svg)

## Duas consultas em três intervalos

**Reduzir a largura pode deixar mais limiares por decidir.** Em 296 das 1 024 configurações enumeradas existe um par de políticas com essa inversão estrita. Contudo, em todas as 1 024 existe uma dupla fixa de janelas que atinge simultaneamente os dois mínimos globais, mesmo admitindo políticas adaptativas. Em seis configurações, o desempate entre políticas de largura mínima altera quantas decisões se garantem. A escolha gulosa com o melhor desempate também alcança o mínimo de indecisões em todas as configurações.

Este [primeiro teste do plano](../../plans/LIMEN.md) é uma enumeração de desenvolvimento. As contagens são exatas para o domínio escolhido. Configurações relacionadas por simetria e políticas com respostas comuns não constituem réplicas independentes. Nenhuma família reservada foi gerada ou consultada.

## Menor inversão no domínio

Ordenámos por tempo total, depois por durações e amplitudes em ordem lexicográfica. O primeiro caso tem durações A, B e C de 1, 2 e 4 s e amplitudes 3, 3, 4 e 3. A residência total D varia de 1 a 7 s. Os limiares são 1,6, 2,8, 4,0, 5,2 e 6,4 s. Cada política tem dois custos a minimizar, a maior largura residual W e o maior número M de limiares indecidíveis. Os máximos podem ocorrer em folhas diferentes.

| Primeira janela | Segunda janela conforme o índice recebido | W (s) | M |
|---|---|---:|---:|
| A | C para −1 ou 1, BC para 0 | 2,5 | 3 |
| C | AB para 0 ou 1, B para 2 ou 3, A para 4 | 3 | 2 |
| A | Sempre BC | 2 | 2 |

Na primeira linha, A devolve −1 e C devolve 1 num ramo possível. As residências por intervalo (0, 0,5, 1) e (0, 2, 2) s dão as mesmas leituras e totais de 1,5 e 4 s. Três afirmações mudam de resposta, incluindo D ≥ 4 s. A terceira linha mostra por que a inversão entre as duas primeiras não obriga a sacrificar um objetivo no ótimo.

O primeiro desempate relevante ocorre com durações de 2, 4 e 4 s e nós 3, 4, 3 e 3. Com W mínimo de 2 s, 74 políticas deixam no máximo um limiar indecidível e oito deixam dois. A posição do intervalo residual face aos limiares importa mesmo quando a largura coincide.

## Domínio e cálculo exato

- Três durações inteiras de 1 a 4 s e quatro amplitudes em {3, 4}, em produto cartesiano. Inclui um controlo de largura inicial nula. Faixa fechada [3,6], velocidade máxima 2 unidades/s, amplitude exterior livre e sem limite de aceleração. Estes pressupostos seguem a [derivação da residência](../../../P6/Lab/math/Residence.md).
- Duas leituras integradas de custo unitário, sem repetir janela, entre A, B, C, AB e BC. O índice inteiro i significa soma em [i,i+1] s. Ambas as células são admitidas nas fronteiras, incluindo [−1,0] para zero. Trata-se de um sensor ideal quantizado com ε = 0,5 s.
- Limiares a 10, 30, 50, 70 e 90% da largura inicial acima do mínimo. Com extremos condicionais L e U, a afirmação D ≥ τ fica indecidível exatamente quando L < τ ≤ U.
- Em unidades de meio segundo, cada intervalo de duração T segundos com extremos x e y admite de x+y−6 a 2T unidades. Para realizar qualquer valor, descer até 3 à velocidade máxima, permanecer na fronteira pelo tempo excedente de residência e gastar o tempo exterior numa excursão triangular antes de subir até y. A concatenação preserva os nós.
- As somas consecutivas são diferenças de somas prefixas. As desigualdades têm limites inteiros em meios segundos. Num vértice, restrições ativas ligam cada prefixo ao prefixo inicial zero, pois uma componente desligada poderia transladar-se. Logo os vértices têm coordenadas inteiras e a enumeração recupera extremos contínuos exatos. Uma segunda implementação por caminhos mínimos verifica todas as combinações de células, incluindo as incompatíveis.
- Para cada primeira janela, combinar as quatro segundas escolhas possíveis por resposta, agrupando apenas pares idênticos de máximos acumulados e somando multiplicidades. As 66 563 840 políticas contadas ao longo dos casos distinguem escolhas em respostas possíveis. Comparar com as dez duplas fixas e com a primeira janela que minimiza M imediato, resolvendo empates pelo melhor M final.

## Reprodução e limites

Executar `python3.12 -B run.py` com a biblioteca padrão. O programa reescreve [cases.csv](cases.csv) e [certificates.json](certificates.json) junto ao código. Em CPython 3.12.12, duas execuções finais consumiram 3,34 e 3,41 s de CPU e produziram ficheiros idênticos byte a byte. A primeira versão sem verificação por caminhos mínimos consumiu 1,00 s. Paragem ao completar o domínio, ao falhar uma asserção ou ao atingir 58 s de CPU entre casos, com margem para o limite de 60 s. Nenhum caso incompleto ou certificado inválido. Os testes incluem fronteiras, largura nula, enumeração direta de uma árvore, declives, integração dos segmentos e reprodução das leituras.

No CSV, `times` e `nodes` codificam um dígito por valor. `scores` lista triplos W:M:contagem. `M_at_W` e `M_worst_at_W` delimitam os desempates na largura ótima. `W_at_M` usa o melhor desempate. `conflict` indica ausência de ótimo comum e `fixed_joint` identifica a existência de uma dupla fixa ótima nos dois critérios. O JSON contém as folhas das políticas testemunha e os traçados extremos como pares de tempo em segundos e amplitude.

A inversão exclui a equivalência das ordenações. A coincidência dos ótimos pode decorrer da cobertura por janelas complementares ou do alinhamento da grelha com os limiares. O próximo teste deve deslocar a origem da quantização mantendo as trajetórias e os limiares fixos. A vantagem geral da adaptação permanece em aberto.

## Sensibilidade exploratória à origem da grelha

A coincidência dos ótimos motivou uma segunda enumeração. Deslocámos todas as células em 0,5 s, passando a [i + 0,5, i + 1,5] s, sem alterar nós, limiares ou janelas. A resolução continua a ser de um segundo. Esta análise reutiliza as mesmas configurações. O novo domínio contém 30 904 640 políticas porque mudou o número de respostas possíveis.

| Configurações em 1 024 | Origem 0 s | Origem 0,5 s |
|---|---:|---:|
| Algum par com inversão estrita | 296 | 228 |
| Desempate relevante na menor largura | 6 | 70 |
| Dupla fixa que atinge ambos os ótimos | 1 024 | 1 024 |
| Adaptação com vantagem estrita em M | 0 | 0 |

O deslocamento eliminou 152 inversões e introduziu 84. O mínimo de M diminuiu em 126 casos, aumentou em 87 e manteve-se em 811. A menor largura diminuiu em 205 e manteve-se em 819. Portanto, uma grelha que nunca piorou a largura ótima neste domínio piorou o número garantido de decisões em 87 configurações. Ver [casos deslocados](shifted_cases.csv) e [certificados](shifted_certificates.json). O programa executa ambas as origens em sequência. Na integração, cada enumeração consumiu cerca de 3–4 s de CPU.

A coincidência dos ótimos fixos e adaptativos resiste a este deslocamento. Uma propriedade a testar é a possibilidade de cobrir todo o sinal com duas janelas disjuntas, A e BC ou AB e C. Comparar a seguir um catálogo com e sem essas coberturas, preservando a grelha. Uma vantagem restrita ao segundo catálogo localizaria o papel das janelas disponíveis. A ausência de ganho aqui não estabelece equivalência geral.
