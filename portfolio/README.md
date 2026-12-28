# TraceCheck | Cinco destinos editoriais para IA científica

[Décima segunda ronda experimental de LIMEN, VELMA e SIEVE](round12/README.md)

[Décima primeira ronda experimental de LIMEN, VELMA e SIEVE](round11/README.md)

[Décima ronda experimental de LIMEN, VELMA e SIEVE](round10/README.md)

[Nona ronda experimental de LIMEN, VELMA e SIEVE](round9/README.md)

[Oitava ronda experimental de LIMEN, VELMA e SIEVE](round8/README.md)

[Sétima ronda experimental de LIMEN, VELMA e SIEVE](round7/README.md)

[Sexta ronda experimental de LIMEN, VELMA e SIEVE](round6/README.md)

[Quinta ronda experimental de LIMEN, VELMA e SIEVE](round5/README.md)

[Quarta ronda experimental de VELMA, LIMEN e SIEVE](round4/README.md)

[Terceira ronda experimental de VELMA, LIMEN e SIEVE](round3/README.md)

[Segunda ronda experimental de LIMEN, VELMA e SIEVE](round2/README.md)

[Primeiros resultados de VELMA, LIMEN e SIEVE](runs/README.md)

**[Abrir os cinco planos científicos e a sequência de experiências](plans/README.md)**

**Decisão editorial · 22 dezembro 2026 · v0.4.0 · f856de7**

Começar pelo artigo 1. Com a regra escolhida pelo Qwen2.5 7B mantida fixa, recalcular o veredicto elevou os pares corretos de 1 para 71 em 96. Há uma ressalva decisiva. Um atalho que conhece a regra também passa no teste original. Acrescentar um terceiro valor falso revela onde esse atalho deixa de funcionar.

**Uma contribuição empírica em preparação e quatro projetos condicionais.** Os títulos abaixo são propostas de trabalho. Nenhum resultado atual exige cinco publicações. Cada projeto só se separa quando produz uma resposta própria que sobreviva à comparação indicada. A numeração segue a ordem sugerida de desenvolvimento.

| Artigo e destino primário | Pergunta que pertence ao artigo | Condição para avançar |
|---|---|---|
| [1 · VELMA · Nature Machine Intelligence](#p1) | O que mede um teste de verificação científica? | Demonstrar a distinção fora das famílias e da tarefa de origem |
| [2 · LIMEN · Artificial Intelligence](#p2) | Que observação permite decidir uma afirmação temporal? | Provar uma regra geral de decisão ou aquisição com limites apertados |
| [3 · TESSA · Machine Learning](#p3) | Quando deve um seletor de regras abster-se? | Demonstrar transferência com cobertura comparável |
| [4 · SIEVE · Data Mining and Knowledge Discovery](#p4) | Que séries tornam duas convenções distinguíveis? | Validar a descoberta de casos informativos em coleções externas |
| [5 · CIRCE · Knowledge-Based Systems](#p5) | Quando compensa pedir esclarecimento ao utilizador? | Medir o efeito de respostas humanas com orçamento fixo |

## Evidência que muda a escolha

[Protocolo](../pairs/protocol.md) · [Resultados](../pairs/scores.json) · [Limitação original](../RELEASE.md) · [Reanálise executável](check.py)

Uma família fornece três regras em inglês e português. Cada par exige regra e veredicto corretos para duas afirmações apresentadas separadamente. As traduções, os dois valores e os menus pertencem à mesma família. A reanálise exploratória usa a distribuição exata de reamostragem emparelhada de 16 famílias com reposição, obtida por convolução. Os intervalos percentis descrevem a sensibilidade à composição destas famílias construídas.

| Qwen2.5 7B | Direto → cálculo exato | Ganho em pontos percentuais | Intervalo de 95% | Omitindo uma família de cada vez | Falsas aceites após cálculo |
|---|---:|---:|---:|---:|---:|
| A | 1 → 71 / 96 | +72,92 | 63,54 a 81,25 | 71,11 a 76,67 | 15/96 |
| B | 0 → 66 / 96 | +68,75 | 59,38 a 77,08 | 66,67 a 71,11 | 20/96 |

**Nova prova de esforço.** Para cada série, sejam L e H as duas durações originais, L < H. Em todas, L + 1 s < H. O atalho reconhece se a regra pede L e, caso contrário, aceita qualquer valor diferente de L. Recebe a regra correta. Nas 16 séries × 3 regras, acerta as 96 verificações originais sem tradução duplicada. Aceita indevidamente L + 1 s em 11/16 casos de manutenção da leitura, 11/16 de interpolação e 0/16 de intervalos com ambos os extremos dentro da faixa. O total de 22/48 caracteriza esta construção deliberada. Nenhum modelo foi consultado sobre os novos valores. Um segundo atalho poderia rejeitar sempre L + 1. A próxima avaliação precisa de casos em que esse mesmo desvio seja verdadeiro.

**Interpretações em aberto.** As respostas podem refletir dificuldade de cálculo, preferência pela aceitação ou sensibilidade ao formato. Em 46 dos 57 pares com regra correta nas duas ordens, o 7B aceitou ambos os valores em ambas as ordens. A hipótese mais radical é que o próprio teste recompensa identificar a posição relativa do valor. A demonstração refuta a necessidade de calcular H para passar. A estratégia interna do modelo continua por identificar.

<a id="p1"></a>

[Plano científico de VELMA e figura de partida](plans/VELMA.md)

## 1 · VELMA · When a correct verdict does not require the correct calculation

**Nature Machine Intelligence · avaliação de IA científica**

*Working abstract.* We asked whether a language model could distinguish a correct duration from a rival duration for the same sampled signal. Across 16 constructed families, replacing the verdict while retaining the selected rule improved paired accuracy in both answer orders. Yet a rule-aware shortcut passed every original item and accepted 22 of 48 additional false claims. These observations separate the benefit of external execution from the ability of a benchmark to identify how a verdict was reached.

**Primeira comparação.** Criar famílias com visitas múltiplas e valores interiores verdadeiros e falsos, emparelhados por magnitude, precisão, posição e frequência. Cruzar regra fornecida e regra inferida. Dentro de cada condição, manter a informação igual para resposta direta, atalho, verificador por programa e execução de referência. Comparar menus permutados e resposta numérica livre. Estender a uma segunda grandeza, por exemplo a integral de um sinal, e a uma família de modelos sem parentesco com Qwen.

**Figura decisiva.** A, F01 com 30, 31 e 34 s. B, ganho emparelhado por família nas duas ordens. C, futuro contraste entre falsos aceites e verdadeiros rejeitados por dificuldade, com e sem regra fornecida. Se o ganho sobreviver aos novos contrastes, testar a generalidade entre grandezas. Se desaparecer, delimitar o artigo à vulnerabilidade do teste. Se o formato explicar a inversão, apresentar a dependência do formato. Sem transferência, manter como estudo técnico. [CheckList](https://aclanthology.org/2020.acl-main.442/) e [PAL](https://arxiv.org/abs/2211.10435) antecedem o teste comportamental e a execução externa. A contribuição candidata é caracterizar quais estratégias o desenho consegue separar.

<a id="p2"></a>

[Plano científico de LIMEN e figura de partida](plans/LIMEN.md)

## 2 · LIMEN · Which observations can resolve a temporal claim?

**Artificial Intelligence · raciocínio sob informação incompleta**

[Construção matemática](../P6/Final/Theorem.md) · [Exemplo](../P6/Final/Resultados.md). Com faixa fechada, leituras exatas, limite de velocidade e excursões arbitrariamente pequenas, a duração sintética pode variar de 3 a 16 s. Uma trajetória na fronteira e outra com excursões entre consultas dão respostas idênticas a qualquer sequência finita de consultas pontuais no pior caso. Uma redução média de 2,4 s no cenário uniforme é compatível com essa impossibilidade.

**Hipótese e teste.** A capacidade de decisão depende da classe de observação. Formalizar um agente que devolva prova, contraexemplo ou indeterminação para “duração ≥ τ”. Para intervalo atingível [l,u], aceitar se l ≥ τ e rejeitar se u < τ. Testar se a política que mais reduz largura também resolve mais limiares. Comparar escolha adaptativa, grelha uniforme e observação integrada sob custos declarados. Para um intervalo, o pior residual do integrador é min(u−l,2ε). Um limite global requer considerar os outros intervalos. Variar o custo relativo e a margem ao limiar, sem escolher o cenário depois de ver a resposta.

**Figura decisiva.** Duas trajetórias indistinguíveis, árvore de consultas e região de decisão no plano custo–erro. Comparar com recuperação ótima de funções Lipschitz e planeamento minimax antes de alegar prioridade. Exigir prova de limite inferior e política que o atinja numa classe nova. Se a extensão se reduzir ao resultado existente, integrar a prova no artigo 1. O sensor é idealizado e a trajetória física permanece desconhecida.

<a id="p3"></a>

[Plano científico de TESSA e figura de partida](plans/TESSA.md)

## 3 · TESSA · Learning when to defer rule selection across languages

**Machine Learning · aprendizagem seletiva**

[Resultados por regra](../pairs/scores.json). Com execução exata, E5 + ridge acertou 63/96 pares e o seletor lexical 64/96. Diferença de −1,04 pontos, intervalo familiar de 95% de −16,67 a +15,63. Houve 26 contra 62 abstenções em 192 itens e 11 contra zero falsas aceitações em 96. A vantagem em span (26 contra 18) inverteu-se em hold (14 contra 20). A mistura de regras pode explicar a média.

**Hipótese e teste.** A incerteza sobre a regra pode ser mais útil para decidir quando adiar do que para elevar a exatidão global. Comparar confiança calibrada, margem ridge, seletor lexical com desempate declarado e aprendizagem com rejeição, todos com a mesma instrução, supervisão e executor. Usar [SelectiveNet](https://proceedings.mlr.press/v97/geifman19a.html) como referência conceptual. Separar treino, calibração e teste por autor e família semântica, mantendo traduções juntas. Repetir com vocabulário novo na língua já vista e só depois mudar de língua.

**Figura decisiva.** Risco entre decisões emitidas versus cobertura, com diferenças emparelhadas na cobertura comum, falsas aceitações por 100 afirmações falsas e custo de anotação. Onde a regra lexical não atingir uma cobertura, marcar a comparação indisponível. Se a vantagem desaparecer após padronizar a mistura de regras, publicar a decomposição com o artigo 1. Só separar se um método transferível superar controlos calibrados em autores independentes. Os 80 exemplos anteriores já foram usados.

<a id="p4"></a>

[Plano científico de SIEVE e figura de partida](plans/SIEVE.md)

## 4 · SIEVE · Mining time series for disagreements between measurement rules

**Data Mining and Knowledge Discovery · mineração de séries temporais**

[Exemplos e atribuição](../P6/Lab/examples/ATTRIBUTION.md) · [Contagens](../P6/Final/Resultados.md). Em 20 afirmações avaliáveis, 16 receberam apoio unânime. Catorze das 16 eram de duração zero. A concordância foi 14/15 nos zeros e 2/5 nas restantes. Quatro registos de uma observação não fornecem duração. A composição da coleção pode criar uma impressão de estabilidade mesmo quando visitas informativas distinguem as regras.

**Hipótese e teste.** A estrutura das entradas e saídas pode localizar divergências antes de executar todas as convenções. Desenvolver um índice com limites para o desacordo máximo. Comparar contra enumeração exata vetorizada, amostragem estratificada por duração zero e ordenação pelo maior intervalo de amostragem. Fixar faixas e tolerâncias por unidade física antes da avaliação. Separar por coleção e por origem experimental, mantendo janelas do mesmo sinal juntas. Incluir séries irregulares e visitas múltiplas.

**Figura decisiva.** Fração de divergências recuperadas contra tempo total, incluindo construção, atualização e consulta do índice. Mostrar zeros e não zeros separadamente e repetir com pesos comuns. Se uma regra simples recuperar os mesmos casos ao mesmo custo, conservar a análise de composição como controlo. Avançar apenas com vantagem mensurável ou garantia de recuperação independente. O desacordo descreve convenções de medida e não identifica estados moleculares.

<a id="p5"></a>

[Plano científico de CIRCE e figura de partida](plans/CIRCE.md)

## 5 · CIRCE · When should a scientific assistant ask for clarification?

**Knowledge-Based Systems · sistemas interativos de apoio à decisão**

[Experiência anterior](../P6/Final/Resultados.md). A crítica dirigida com cálculo acertou 60/320 e a revisão neutra com cálculo 58/320. A diferença exploratória foi +0,63 pontos, intervalo de −2,19 a +3,44. A regra lexical com cálculo acertou 225/320. O cenário com esclarecimento ideal atingiu 289/320. Esses números provêm da versão 0.3.0. O último cenário pressupõe uma resposta ideal. A literatura sobre [autocorreção](https://arxiv.org/abs/2310.01798) motiva controlar a informação adicional.

**Hipótese e teste.** Perguntar quando as regras plausíveis alteram o veredicto pode ter maior valor do que perguntar quando a confiança é baixa. Primeiro medir o benefício máximo de cada consulta com resposta perfeita sobre casos inéditos. Se não houver margem sobre uma regra lexical simples, encerrar. Se houver, comparar políticas com utilizadores reais, aprovação ética aplicável e igual número de consultas. Aleatorizar blocos por utilizador, equilibrar dificuldade e impedir repetição do mesmo caso. Controlos adicionais incluem pergunta aleatória, segunda leitura neutra e resposta ausente.

**Figura decisiva.** Decisões conjuntas corretas por 100 pedidos, falsas aceitações, tempo humano e pedidos deslocados, com incerteza por utilizador e tarefa. Reportar não respostas no denominador. Se o ganho só existir com o oráculo, manter o limite teórico. Reservar uma publicação independente para evidência de interação real com vantagem ao mesmo custo.

## Revistas e via de publicação

Seleção para artigos originais com revisão por pares. O critério principal foi a comunidade capaz de avaliar o resultado central. Os indicadores abaixo documentam visibilidade editorial e não estimam a probabilidade de aceitação. As páginas das editoras oferecem a opção tradicional por subscrição, com acesso aberto dourado opcional.

| Revista | Indicador da editora | Fontes para submissão |
|---|---|---|
| Nature Machine Intelligence | [JIF 2025 de 29,8](https://www.nature.com/natmachintell/journal-impact) | [Revisão e subscrição](https://www.nature.com/natmachintell/submission-guidelines/publishing-options) |
| Artificial Intelligence | CiteScore 11,9 | [Revisão e subscrição](https://www.sciencedirect.com/journal/artificial-intelligence/publish/open-access-options) |
| Machine Learning | [JIF de cinco anos de 8,0 em 2025](https://link.springer.com/journal/10994) | [Instruções](https://link.springer.com/journal/10994/submission-guidelines) · [Subscrição](https://link.springer.com/journal/10994/how-to-publish-with-us) |
| Data Mining and Knowledge Discovery | [JIF de cinco anos de 6,7 em 2025](https://link.springer.com/journal/10618) | [Instruções](https://link.springer.com/journal/10618/submission-guidelines) · [Subscrição](https://link.springer.com/journal/10618/how-to-publish-with-us) |
| Knowledge-Based Systems | [CiteScore 13,7 e subscrição](https://www.sciencedirect.com/science/journal/09507051) | [Revisão e instruções](https://www.sciencedirect.com/journal/knowledge-based-systems/publish/guide-for-authors) |

Os indicadores têm janelas distintas. Não os comparar como uma classificação única. Antes de submeter, confirmar instituição, financiamento, retenção de direitos, licença e prazo admissível para depósito do manuscrito aceite. Uma exigência de depósito imediato pode conflituar com o embargo da via tradicional. Não foi possível estabelecer as obrigações específicas deste trabalho. Verificar também eventuais encargos acessórios.

## Independência dos estudos e reprodução

O artigo 1 detém o contraste direto versus executor. O 2 depende de prova formal, o 3 de novos autores e famílias de instruções, o 4 de coleções externas e o 5 de interações humanas. Citar os resultados partilhados como antecedentes. Um conjunto usado para escolher uma política perde a função de confirmação nos outros artigos. Não há famílias intactas demonstradas entre as 16 analisadas.

Antes de observar cada teste futuro, fixar gerador, exclusões, comparadores, desfecho, margem de utilidade, orçamento e unidade de reamostragem. Dimensionar a partir da precisão requerida em famílias independentes. Se o intervalo incluir ganhos e perdas relevantes, manter a questão em aberto. Preservar todas as variantes e custos, incluindo falhas. Os números atuais não demonstram prioridade científica. Atualizar a pesquisa bibliográfica de cada método antes de o apresentar como novo.

Na raiz do repositório, com CPython 3.12, executar o diagnóstico adicional sem dependências externas.

```sh
python3.12 portfolio/check.py
```

Para reproduzir as tabelas originais usar [as instruções da versão](../README.md#replay). Os registos de v0.4.0 somam 118 504 tokens de entrada por checkpoint e cerca de 321,37 s para 7B e 20,33 s para 0,5B. Este subtotal exclui preparação, experiências anteriores e desenvolvimento. [Registos](../pairs/scores.json) · [Testes originais](../pairs/test_pairs.py). A reanálise usa pontuações guardadas, sem novo treino ou inferência. Os ficheiros da distribuição científica permanecem inalterados.
