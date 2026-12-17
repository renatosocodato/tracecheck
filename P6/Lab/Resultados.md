# TraceCheck Lab • Três revisores concordaram e os três mediram outra grandeza

**P6 ampliado · 15–16 de dezembro de 2026 · Renato Socodato**

[Abrir a aplicação](TraceCheck-Lab.html) · [Apresentação em inglês](TraceCheck-Brief.pdf) · [Figura para o portfólio](TraceCheck-Case.pdf) · [Inspecionar o parecer](reports/Review.html) · [Métodos e reprodução](README.md)

## A demonstração em 30 segundos

Na aba **AI benchmark**, escolha **Inspect the 7 s claim**. A frase pede o tempo desde a primeira à última indicação válida de cada visita. As leituras nos instantes 1 e 5 s pertencem à mesma visita. As de 12 e 17 s são acertos isolados. A soma é **4 s**. Escolha **Hold**. Os intervalos de saída de 5 a 6 s e de 12 a 14 s acrescentam 3 s. A mesma afirmação de 7 s passa a ser aceite.

O dicionário, o classificador portátil e o E5 escolheram retenção neste caso. Coincidência lexical, informação insuficiente sobre relações entre palavras e erros partilhados de aprendizagem continuam compatíveis com o resultado. O caso foi selecionado após a análise. A concordância merece ser examinada juntamente com a cobertura.

## O que se transferiu

O P6 inicial mostrou 0 escolhas de extensão observada em 32 perguntas que a exigiam. A extensão separa a identificação da grandeza do cálculo. Acrescenta interpolação, perguntas fora de âmbito e português. Os resultados dos dois desenhos não são diretamente comparáveis.

O novo conjunto tem 40 famílias sintéticas. Oito forneceram 80 exemplos de calibração e 32 forneceram 320 instruções reservadas. Cada família combina cinco significados em duas línguas. Todas as traduções e variantes permanecem no mesmo grupo. Um único processo de autoria produziu perguntas e respostas, sem revisão humana independente. As regras foram escritas com conhecimento do vocabulário. Os dois classificadores supervisionados usaram os mesmos 80 exemplos. Os modelos Qwen receberam definições sem exemplos.

| Método | Convenção correta | Interpretação |
|---|---:|---|
| Dicionário | 225/320 | Melhor contagem global nesta amostra, com acesso prévio do autor ao vocabulário |
| E5 multilingue com regressão regularizada | 217/320 | 109/160 em inglês e 108/160 em português |
| Classificador portátil | 195/320 | Executa no navegador e expõe o efeito de retirar palavras |
| Exemplo mais próximo no E5 | 177/320 | Referência simples para recuperação sem ajuste do classificador |
| Qwen 0.5B, média de cinco ordens | 98/320 | Mudou de interpretação em pelo menos uma rotação nas 320 perguntas |
| Qwen 7B, média de cinco ordens | 54/91 completas | Apenas descrição das leituras disponíveis |

A diferença E5 menos portátil foi de **6,88 pontos percentuais**. O intervalo percentil de 95% vai de 0 a 13,75 pontos, com 10 mil reamostragens emparelhadas de famílias. Ao retirar uma família de cada vez, a diferença variou de 5,48 a 8,39 pontos. O intervalo não captura a variabilidade entre autores, modelos ou tarefas. O E5 acertou a categoria de extensão em 44/64. O Qwen menor acertou 58/64 nessa categoria, mas escolheu a mesma categoria em 178 das restantes 256 perguntas. Um bom resultado isolado pode refletir preferência por uma resposta.

## Veredito, prova e abstenção

O gerador combina cada instrução com dois valores. Há 384 afirmações com convenção explícita e 256 distratores sem uma regra suportada. A prova exige a convenção correta e os intervalos e o veredito verificados. O E5 obteve 254/384 provas completas e as regras 226/384. As regras geraram dois falsos alarmes em 192 afirmações corretas. O E5 gerou 52. Um método pode decidir mais vezes e, simultaneamente, cometer mais erros. A política seletiva E5 aceitou apenas 6/320 instruções, todas corretas. A cobertura de 1,88% impede uma recomendação de automação ampla.

**O teste de erros tinha um ponto cego.** Acrescentar 1/7 de segundo preservava uma distância aritmética que nenhum método alternativo podia produzir com os declives escolhidos. A ausência de falsas aceitações era previsível pelo desenho. Na análise exploratória, substituímos a duração por cada uma das duas outras durações plausíveis da mesma série. Em 384 substituições, o E5 aceitou 52 falsas afirmações, rejeitou 306 e deixou 26 sem decisão. O dicionário aceitou duas, rejeitou 228 e deixou 154 sem decisão. Estes números reutilizam as mesmas instruções.

Exigir acordo entre regras e E5 encaminharia 84 instruções, 83 corretamente. Acrescentar o portátil reduziria a cobertura para 63/320 e preservaria precisamente o erro dos 7 s. São análises posteriores aos resultados. A interface exige confirmação da definição e mantém visíveis os cálculos alternativos.

## Em que condições a trajetória é identificável?

No exemplo de 19 s, retenção dá 6 s, extensão observada 2 s e interpolação linear 4,5 s. Sob a hipótese de observações exatas e velocidade máxima de duas unidades de amplitude por segundo, trajetórias contínuas distintas atingem **3 e 16 s** de permanência. As duas respeitam todas as amostras e o limite de velocidade. A retenção e a extensão são convenções discretas. Não constituem limites universais de uma trajetória contínua. O maior declive medido é apenas o mínimo necessário para um limite físico admissível.

A [derivação](math/Residence.md) inclui a construção explícita dos extremos. O [ficheiro Lean](math/Residence.lean) demonstra as desigualdades algébricas condicionais e a identidade entre retenção, extensão e intervalos de saída. A prova contínua por variação é apresentada em texto. Um segundo integrador verifica os intervalos e os dois percursos.

Nas [séries públicas](studies/empirical_notes.md), 20 das 24 trajetórias têm ao menos duas leituras. Os dois métodos discretos coincidiram com a versão fixada de RhoDyn em todas as 20. Quatro trajetórias com uma leitura ficam sem estimativa. Trata-se de uma aplicação descritiva em intensidades de imagem com tempo em fotogramas. Não demonstra um mecanismo celular nem valida a IA em investigação experimental.

## Execução interrompida e perguntas em aberto

A interrupção de energia ocorreu durante uma chamada e custou cerca de 86 minutos da janela de quatro horas. A execução retomou sem repetir pedidos. Foram reservadas 3.643 das 4.000 leituras principais, 3.642 com resposta, uma inconclusiva e 357 não iniciadas. Os 2.000 pedidos ao modelo menor ficaram completos. O modelo maior devolveu 1.642 leituras incluindo a calibração. São 576.361 tokens de entrada registados. As medianas de inferência foram 0,37 s e 3,48 s, respetivamente. Não houve despesa de API. A energia e o equipamento não foram orçamentados. A comparação principal entre tamanhos permanece inconclusiva.

No ensaio adicional com exemplos, 132 dos 240 pares previstos do modelo maior ficaram completos. A recuperação por semelhança acertou 72 e o sorteio condicionado à língua acertou 57 nesses pares. Há 265 leituras válidas em 266 tentativas, uma sem resultado válido e 694 não iniciadas de 960. O braço menor não chegou a iniciar. Não se recomenda uma estratégia com base nesta comparação parcial.

[Resultados principais](reports/metrics.json) · [Trocas de convenção](reports/counterfactual.csv) · [Acordo entre métodos](reports/consensus.csv) · [Recuperação](reports/retrieval.json) · [Dados e atribuição](examples/ATTRIBUTION.md) · [Referências técnicas](studies/REFERENCES.md)

## Teste adicional completo · O modelo acompanha uma mudança de instrução?

Após identificar o erro partilhado dos 7 s, fixámos [um novo teste](challenge/plan.md). Cada par mantém dois métodos e altera uma única letra ou algarismo que indica qual aplicar ou excluir. Para obter crédito é preciso escolher a grandeza certa nas duas frases. São 48 pares em oito moldes bilingues. Ambos os modelos completaram as 96 instruções, apenas na ordem canónica das opções. Este resultado não substitui o ensaio principal incompleto.

| Intérprete | Mudou de resposta /48 | Acertou as duas /48 | Seleção direta /30 | Exclusão /18 |
|---|---:|---:|---:|---:|
| Regras | 0 | 0 | 0 | 0 |
| Portátil | 0 | 0 | 0 | 0 |
| E5 | 4 | 0 | 0 | 0 |
| Qwen 0.5B | 24 | 5 | 4 | 1 |
| Qwen 7B | 31 | 16 | 13 | 3 |

O classificador de palavras e as regras mantiveram a mesma leitura em todos os pares. O modelo maior conseguiu seguir a mudança em parte dos casos, com dificuldade particular nas exclusões. Mudar de resposta também pode significar passar de um erro a outro. As descrições e os moldes repetem-se. Estes resultados não estabelecem competência geral em raciocínio. [Todas as respostas](reports/selectors.csv).

**Decisão de engenharia.** A definição selecionada por quem mede o sinal deve acompanhar os dados como campo explícito. Usar os modelos para sugerir a regra ou pedir esclarecimento. Antes de delegar a decisão, testar novas instruções de autores independentes com mudanças de ordem e alternativas numericamente plausíveis, medindo os erros entre as decisões aceites e a fração encaminhada para revisão.
