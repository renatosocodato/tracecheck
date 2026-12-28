# LIMEN · Quatro limiares e cinco janelas

**Com quatro limiares, cinco janelas podem ser indispensáveis se e só se H > 4.** A duração H está em larguras de célula. Quatro é o ínfimo, sem mínimo atingido. Em H = 4, quatro opções bastam e podem ser necessárias.

Consideramos uma caixa de residências independentes, um catálogo finito de janelas contíguas de soma e uma grelha comum conhecida de células fechadas. A política determinista consulta duas janelas distintas de igual custo e minimiza o máximo de afirmações «total ≥ limiar» indecidíveis. A resolução temporal é livre. O resultado é sobre o pior catálogo admissível. A [calibração variável](../LIMEN/README.md) constitui outro problema.

![Custo de cada continuação nas quatro leituras](result.svg)

## Por que a desigualdade é estrita

A [ronda 10](../../round10/joint/README.md) mostrou que exigir cinco opções implica quatro grupos de respostas da primeira janela X, com extensão W ≥ 2 e um par central de limiares comum a dois grupos. A [ronda 11](../../round11/duration/README.md) mostrou que o espaçamento desse par tem de exceder duas células. Caso contrário um corte central, deslocado uma célula, serve também num grupo vizinho. A extensão exterior Z é estritamente maior que esse espaçamento. Portanto H ≥ W+Z > 4. O limite de [cinco opções](../../round8/limit/README.md) vale para qualquer H. Em H = 4 a construção de [horizonte fixo](../../round9/horizon/README.md) com n = 2 e m = 4, prolongada com tempo determinista, exige quatro opções.

## Construção para H arbitrariamente próximo de quatro

Fixe N inteiro ≥ 32 e um passo de 1/N s. A célula mede N passos, com origem comum 16. Use a faixa [3,6], velocidade máxima 2 e todos os nós em 3+1/N. São 27 intervalos, com as seguintes durações em passos.

| Prefixo | A | C | B | Cauda | D |
|---|---:|---:|---:|---|---:|
| 10 de um passo | N+7 | N+3 | N+16 | 13 de um passo | N+2 |

A duração é 4+51/N segundos. A [residência mínima](../../../P6/Lab/math/Residence.md) em cada intervalo é um passo. Subtraindo esses mínimos, só A, C, B e D variam, de zero a N+6, N+2, N+15 e N+1, respetivamente. Os limiares físicos são 27 mais cada um dos valores normalizados

    u = 1,   s = N+8,   t = 3N+14,   v = 4N+23.

X cobre o prefixo, A e C. A soma normalizada A+C tem fronteiras 4, N+4 e 2N+4. As quatro janelas Y cobrem C, B e os primeiros 14−f intervalos da cauda, para f em {1,8,6,12}. O mínimo de cada janela é 16−f, logo a soma normalizada y = C+B tem cortes em f módulo N. A região exterior D é a mesma para as quatro opções.

## Uma escolha obrigatória por resposta

Cada leitura de X deixa apenas um par adjacente em risco. Pelo [critério de corte](../../round6/bound/README.md), na leitura [p,p+N] o par α,β é separado se a grelha de y tem uma fronteira no intervalo

    [min(α, α−p+N+2), β−(N+1)−min(N+6,p+N)).

A extremidade direita é excluída porque a igualdade permite atingir o limiar superior. A tabela mostra as leituras já truncadas ao domínio de X. Na primeira linha usa-se p = 4−N.

| Leitura normalizada de X | Par | Intervalo de corte | Única fase |
|---|---|---|---:|
| [0,4] | u,s | [1,3) | 1 |
| [4,N+4] | s,t | [N+8,N+9) | 8 |
| [N+4,2N+4] | s,t | [N+6,N+7) | 6 |
| [2N+4,2N+8] | t,v | [2N+12,2N+16) | 12 |

Portanto X permite custo um e nenhuma continuação é dispensável se X for a primeira escolha.

## Inverter a ordem não reduz o catálogo

Para cada primeira janela Y, tome a resposta que contém y = N+7,5. Prosseguir com outro Y deixa livres A e D. Mesmo com y fixo, o total normalizado pode então variar de N+7,5 a 3N+14,5, atravessando s e t.

Prosseguir com X também deixa duas indecisões nessa mesma resposta de Y. Para as fases 1, 6 e 12, a célula escolhida contém valores abaixo de N+8 e alcança N+9. Na segunda linha da tabela isso permite tanto um total abaixo de s como um total pelo menos t. Para a fase 8 a célula é [8,N+8], que contém valores abaixo de N+6 e alcança N+7. Aplica-se a terceira linha. Logo nenhuma escolha inicial Y garante custo um, mesmo podendo escolher a segunda janela com base na resposta.

Para qualquer H > 4, escolha N ≥ 32 com 51/N ≤ H−4. Complete a duração restante com intervalos de no máximo um passo mantendo os mesmos nós, fora das janelas, e acrescente esse tempo determinista aos quatro limiares. Todas as decisões permanecem iguais.

## Verificação

O [desenho](DESIGN.md) antecedeu a enumeração. O [programa](run.py) calcula os extremos diretamente por interseção das somas e reconstrói o sinal por caminhos entre somas acumuladas. Exige coincidência dos índices e extremos de todas as folhas em cada escala. Os [oito casos](physical.csv) têm 98 folhas por escala, incluindo respostas de fronteira. Em todos, a melhor dupla fixa custa dois, a política adaptativa custa um e o ótimo volta a dois após cada remoção. A menor duração ensaiada foi 4,000051 s. A passagem a qualquer H > 4 decorre da construção.

Executar `python3.12 -B run.py` nesta pasta. O próximo problema é determinar se cinco limiares permitem seis opções indispensáveis com H arbitrariamente próximo de cinco. A reutilização em dois grupos sucessivos do mesmo lado ainda precisa de ser examinada.
