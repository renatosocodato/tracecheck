# TESSA — Text-based Estimation for Selective Semantic Abstention

**Machine Learning · via de subscrição proposta · [Artigo 3 do portefólio](../README.md#p3)**

![E5 vence em span e o léxico vence em hold e linear nos pares construídos.](figures/TESSA.svg)

Quando uma instrução descreve como medir o tempo passado numa faixa, pode o texto revelar que o seletor escolheu a regra errada? A contribuição em estudo é uma estimativa do risco de executar essa escolha em instruções de novos autores. O sistema decide se deve avançar antes de receber a série temporal ou o valor alegado.

## O que a média esconde

Na versão `4503740`, com cálculo exato, E5 + ridge completou 63/96 pares e o seletor lexical 64/96. A diferença foi de −1,04 pontos percentuais (pp), com intervalo de 95% de −16,67 a +15,63 ao reamostrar 16 famílias construídas. E5 completou mais pares em *span* (26 contra 18) e menos em *hold* (14 contra 20). Estes dados descrevem sensibilidade à composição do painel. [Resultados](../../pairs/scores.json) · [Contagens por método](../../pairs/Resultados.md)

Como a [mesma escolha textual vale para ambos os valores](../../pairs/score.py), as 26 e 62 abstenções em 192 itens correspondem a 13 e 31 pares. Por subtração, **E5 errou 20 dos 83 pares respondidos e o seletor lexical errou 1 dos 65**. Entre as 96 alegações falsas, aceitaram indevidamente 11 e zero, respetivamente. Uma regra errada pode devolver a duração certa por coincidência. O [protocolo](../../pairs/protocol.md) exige a regra certa e ambos os veredictos certos. Todas as instruções tinham solução definida.

A diferença pode refletir a capacidade do léxico para evitar casos difíceis ou a preferência por certas regras. Uma leitura mais radical põe em causa a própria confiança semântica. Talvez o seletor reconheça apenas convenções de escrita dos autores. Nesse caso, um índice de familiaridade lexical deverá reproduzir a ordenação dos erros e uma paráfrase fiel poderá invertê-la.

## Primeiro contraste e hipótese

No desenvolvimento, manter a regra proposta pelo mesmo ridge e variar apenas a decisão de responder. Comparar a margem entre as duas melhores classes com a distância textual ao exemplo de treino mais próximo, a 60% de cobertura, sobre previsões fora do bloco de treino de cada autor. Se a distância reduzir o risco em pelo menos 3 pp face à margem, usá-la como referência principal. Se a margem ganhar por esse valor, inverter a referência. Dentro dessa faixa, usar a margem, mais simples. Conservar ambas na comparação final. Sem cobertura comum, interromper e descrever onde cada política responde.

A dissociação entre pares completos e erros emitidos motiva a hipótese de que **a relação entre margem e familiaridade permite antecipar erros dentro de cada regra**. TESSA estima a probabilidade de erro por regressão logística regularizada com margem, distância, interação e classe proposta. Obter erros de treino por validação cruzada em cinco blocos de autores. Retirar a interação e depois a distância para localizar o ganho. Se apenas a classe proposta reproduzir o resultado, a seleção por composição basta para explicar o ganho observado.

## Desenho prospetivo e orçamento

Após consentimento e apreciação ética aplicável, recrutar até 160 autores bilingues independentes, cada um com quatro famílias próprias de instruções. Cada família cobre as três regras (*span*, *hold*, *linear*), duas formulações inglesas com vocabulário habitual ou novo e as respetivas versões portuguesas. Contrabalançar a língua de redação original. São 640 famílias, 7 680 instruções e 15 360 verificações com dois valores por instrução. Dois leitores identificam a regra sem ver a resposta do modelo. Registar divergências, resolver por consenso e separar ambiguidades persistentes antes da pontuação. Limitar a recolha e revisão a 800 horas-pessoa.

Reservar 50 autores para treino, 30 para calibração e 80 para teste selado. Agrupar traduções, paráfrases, séries derivadas e famílias que partilhem moldes ou autoria. A unidade independente é o conjunto ligado por essas relações. Excluir da confirmação os 80 exemplos históricos e as 16 famílias já examinadas. Sem unidades independentes inéditas, terminar como exploração. Fixar partições, critérios de exclusão, gerador, pesos, código, sementes e margens antes da abertura única do teste.

Treinar e calibrar em inglês habitual. Comparar primeiro autores inéditos nesse regime, depois vocabulário novo em inglês e finalmente português sobre os mesmos conceitos. Estimar separadamente a interação entre língua e vocabulário. A transferência refere-se à supervisão do seletor, dado o pré-treino multilingue de E5.

## Comparação e decisão

Incluir confiança calibrada por temperatura, léxico com desempate por ordem fixa, rejeição aleatória, classe isolada e aprendizagem conjunta com rejeição inspirada em [SelectiveNet](https://proceedings.mlr.press/v97/geifman19a.html). Igualar instruções, rótulos disponíveis e executor. Comparar separadamente sistemas completos e políticas sobre ridge fixo. Limitar cada método a quatro configurações e três sementes, com teto global de 120 horas de CPU e 12 de GPU, incluindo preparação, ajustes, falhas e avaliação. Ao esgotar o orçamento, identificar comparações incompletas.

Ordenar por confiança em cada regime, desempatar por sorteio fixo e avaliar os 60% mais confiantes. Não forçar respostas indisponíveis. Mostrar também a cobertura obtida com o limiar congelado na calibração. Estimar erros por par respondido e falsas aceitações por 100 alegações falsas, incluindo as adiadas no denominador. Padronizar o risco atribuindo um terço a cada regra verdadeira após seleção. Sem respostas numa regra, omitir o contraste padronizado.

Calcular o ganho como risco do controlo menos risco de TESSA. Usar 10 000 reamostragens emparelhadas de grupos independentes, refazendo a ordenação, com intervalos simultâneos de 95% para controlos e regimes por máximo desvio absoluto em cada reamostragem, separadamente por desfecho. Mostrar dispersão entre sementes e omissão sucessiva de autores. Com 80 grupos e desvio emparelhado hipotético de 0,13, a semilargura normal marginal seria 2,85 pp. Rever a precisão com a calibração antes de abrir o teste.

Na calibração, trocar deliberadamente regras corretas por incorretas em 5% dos pares respondidos e confirmar a subida correspondente do risco. Permutar apenas a ordem dos valores deve preservar o resultado. Se qualquer controlo falhar, corrigir a pontuação antes do teste.

Exigir limite inferior acima de 3 pp no ganho padronizado contra os controlos calibrados em inglês novo e português correspondente, com limite superior para o aumento de falsas aceitações abaixo de 1 por 100. Se o ganho desaparecer ao equilibrar regras, integrar a decomposição no artigo 1. Se o limite superior do ganho padronizado ficar abaixo de 3 pp num desses regimes, rejeitar a hipótese de transferência útil conjunta. Intervalos que atravessem a margem deixam a decisão aberta. Reservar novos autores para qualquer reformulação.

## Figuras e fronteira editorial

1. **Seleção.** A, cobertura por método. B, pares corretos, errados e adiados por regra.
2. **Transferência.** A, risco versus cobertura por língua. B, ganho emparelhado em pp por regime, antes e depois da padronização.
3. **Utilidade.** A, falsas aceitações por 100 versus cobertura. B, risco versus horas de anotação. C, erro observado versus probabilidade estimada.

Sem vantagem independente, integrar a decomposição no artigo 1, que compara resposta direta e execução. Os artigos 2, 4 e 5 tratam da resolução temporal, da descoberta de séries discriminantes e do efeito de pedir esclarecimentos. A abstenção automática, por si só, não demonstra benefício dessa interação.
