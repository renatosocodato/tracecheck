# CIRCE — Clarification in Rule-Constrained Evaluation

*Knowledge-Based Systems* · [Artigo 5 do portefólio](../README.md#p5) · Plano científico

![A política com resposta ideal acerta 289 pedidos. A escolha aleatória tem esperança de 289,125.](figures/CIRCE.svg)

## Quanto vale escolher a pergunta?

Na [experiência de revisão do TraceCheck 0.3.0](../../P6/Final/Resultados.md#o-que-acrescenta-a-revisão-multiagente), o utilizador simulado respondeu perfeitamente a 282 perguntas. A política acertou 289 de 320 pedidos. Dos 38 que resolveu sem consulta, acertou sete e decidiu indevidamente em 19 pedidos ambíguos ou fora do âmbito. Partindo dos mesmos 60 acertos iniciais, escolher 282 pedidos ao acaso daria em média 282 + 38 × 60/320 = 289,125 acertos. Esta comparação exploratória com uma esperança matemática deixa por demonstrar o valor da seleção.

Com o cálculo fixo, a crítica dirigida acertou 60/320 e a revisão neutra 58/320. A diferença foi de +0,63 pontos percentuais, com intervalo de 95% de −2,19 a +3,44. As regras lexicais, construídas com conhecimento do vocabulário, acertaram 225/320. Os [controlos](../../P6/Final/results/controls.json) e as [decisões individuais](../../P6/Final/results/decisions.json) motivam uma comparação com esse ponto de partida mais forte. Nenhuma destas observações mede o comportamento humano.

## Três explicações concorrentes

**Consequência da regra.** Nas [sete observações do exemplo](../../P6/Final/Resultados.md#a-interpretação-muda-antes-da-conta), manter a leitura dá 6 s, usar os extremos observados dá 2 s e interpolar dá 4,5 s. Para uma afirmação de 6 s, a convenção decide o veredicto. Para 5 s, todas a rejeitam. H1 propõe que, a confiança semelhante, concentrar perguntas no primeiro tipo evita mais falsas aceitações. Uma redução restrita aos casos de unanimidade contrariaria H1. A vantagem deverá diminuir quando todas as regras concordam.

**Incerteza linguística.** Mesmo perante unanimidade numérica, escolher a regra errada invalida a resposta conjunta. H2 propõe que consultar os pedidos de menor confiança recupera mais decisões completas. A divergência entre os dois desfechos distinguiria proteção contra falsas aceitações de recuperação da intenção.

**A pergunta cria a preferência.** Uma instrução incompleta pode não conter intenção recuperável. H3 propõe que a ordem das opções induz uma convenção. Aleatorizar a ordem dentro de cada política e comparar escolhas com uma intenção registada antes da consulta. Estabilidade entre ordens dentro de ±2 pontos enfraqueceria esta versão de H3. Medir separadamente a adoção da primeira opção quando a pessoa declarou não ter preferência. Uma mudança sistemática neste estrato obrigaria a estudar formação de preferências.

## Primeira experiência proposta

Usar 60 famílias novas para desenvolvimento. Reservar outras 100 para medir a margem ideal e 100 adicionais para o ensaio humano. Cada família combina uma trajetória independente com instruções próprias. Manter juntos todos os idiomas, reformulações e valores derivados. Excluir ascendência comum com os restantes artigos. Para a reserva ideal, usar um pedido por família. Equilibrar as três convenções, ambiguidade e pedidos fora do âmbito. Cruzar afirmações verdadeiras e falsas onde aplicável. Incluir pares como 6 e 5 s no desenvolvimento.

Fixar um executor exato e um seletor lexical comum. Calibrar no desenvolvimento as probabilidades das cinco categorias a partir das pistas lexicais. Comparar cinco políticas com quatro consultas por bloco de 20 pedidos.

1. Priorizar a probabilidade de duas regras sorteadas independentemente discordarem no veredicto, somando os produtos das probabilidades dos pares ordenados discordantes entre regras definidas. Manter as probabilidades originais, sem renormalizar após excluir ambiguidade e incompatibilidade.
2. Priorizar a menor probabilidade máxima entre as cinco categorias.
3. Sortear quatro pedidos sem reposição.
4. Priorizar empates ou ausência de pistas lexicais.
5. Estimar diretamente a probabilidade de erro conjunto por regressão logística regularizada com confiança, empates, âmbito e divergência.

Resolver empates por sorteio fixado. Aplicar as cinco políticas aos mesmos cinco blocos inéditos, com resposta perfeita. Usar a diferença de acertos conjuntos por 100 pedidos entre divergência e seleção lexical para a decisão de avanço. Calcular também o máximo possível corrigindo até quatro erros conhecidos por bloco. Se nenhuma política superar a seleção lexical nem em estimativa pontual, encerrar esta comparação. Se houver vantagem mas o intervalo incluir zero, conservar o resultado exploratório e suspender o ensaio. Avançar apenas se a política de divergência superar a lexical com limite inferior positivo. Uma vantagem exclusiva de outra política exige uma nova proposta independente.

## Ensaio humano proposto

Após aprovação ética aplicável e consentimento, realizar um piloto com 20 pessoas nas famílias de desenvolvimento. Usar a variabilidade entre pessoas e entre famílias para simular a precisão com 40, 60, 80 ou 100 novos participantes. Escolher previamente o menor número com semilargura prevista de até dois pontos percentuais no contraste principal. Se nenhum servir, reportar a precisão alcançável e suspender a confirmação.

Cada participante recebe cinco blocos distintos de 20 pedidos, um por política. Aleatorizar as sequências por participante e contrabalançar ordem e atribuição dos blocos por quadrado latino, equilibrando idioma e dificuldade. Registar primeiro a convenção pretendida em ficha privada, incluindo ausência de regra e pedido incompatível. Usar a ficha como referência e ocultá-la ao sistema. Mostrar a mesma pergunta estruturada, com opção de recusa e limite de 30 segundos. No máximo, serão 10 000 pedidos e 2 000 consultas na confirmação, mais 2 000 pedidos e 400 consultas no piloto.

Aplicar a categoria indicada na resposta válida e recalcular o veredicto quando aplicável. Manter a decisão inicial perante silêncio ou resposta inválida. Reproduzir em paralelo a ausência de resposta e uma segunda leitura neutra sem informação adicional. Registar tempo desde a apresentação até à resposta ou expiração, erros introduzidos e pedidos que perderam a consulta face a cada alternativa.

## Estimação e decisão

Fixar código, exclusões, margens e análise antes de abrir cada reserva. Estimar por 100 pedidos atribuídos a diferença entre divergência e baixa confiança em decisões conjuntas corretas, incluindo identificação correta do motivo para não decidir. Conservar todas as não respostas. Contar aceitações de afirmações falsas, ambíguas ou fora do âmbito como falsas aceitações. Usar 10 000 reamostragens cruzadas de participantes e famílias, mantendo cada bloco de 20 famílias intacto na reamostragem de tarefas e preservando os contrastes entre políticas, com intervalos de 95%. Na simulação ideal reamostrar famílias e recompor blocos. No ensaio humano, mostrar também a sensibilidade a retirar cada um dos cinco blocos. A precisão entre tarefas pode ser limitada mesmo aumentando o número de participantes. Para H1, comparar a divergência com a baixa confiança dentro de estratos de confiança definidos no piloto. Para H3, estimar a mudança na escolha da mesma regra ao passar da última para a primeira posição. Verificar influência individual e inversões por idioma.

Propor como benefício útil um limite inferior acima de dois acertos adicionais por 100, sem aumento estimado de tempo humano nem de falsas aceitações. Esta última condição é descritiva. Se os intervalos incluírem aumentos, declarar a incerteza e evitar alegar equivalência de custos ou de risco. Mostrar a incerteza destes custos. Um limite superior abaixo de dois exclui o ganho pretendido. Se o intervalo atravessar a margem, manter a questão aberta. Se apenas o oráculo ganhar, publicar o limite no estudo de origem. Reservar o artigo autónomo para vantagem humana a custo comparável, confrontada também com o melhor rival simples.

## Figuras e âmbito

1. **Margem ideal.** A, duração por convenção. B, acertos por 100 em função das consultas por 20, de zero a quatro, incluindo acaso e máximo possível.
2. **Interação.** A, diferenças de acertos por política com intervalos. B, falsas aceitações por 100 contra segundos humanos por 100. C, erros corrigidos e introduzidos entre pedidos deslocados.
3. **Intenção.** A, frequência de escolha por posição e preferência prévia. B, não respostas por política. C, ganho por estrato de concordância numérica.

CIRCE estuda a interação humana. O cálculo direto, os limites de observação, a transferência linguística e a descoberta de séries discordantes pertencem aos artigos 1 a 4, respetivamente. A prioridade bibliográfica permanece por verificar.
