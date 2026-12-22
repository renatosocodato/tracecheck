# LIMEN — Limits of Inference from Measurements at Exact Nodes

![Escolher BC após as respostas 0 e 3 de AB garante quatro decisões em cinco.](result.svg)

## Quando vale a pena adaptar a segunda medição?

Com os cinco limiares do [plano](../../plans/LIMEN.md), uma dupla fixa igualou a melhor política adaptativa em **53 248 de 53 248 comparações**. Retirar a possibilidade de medir duas janelas disjuntas que cobrem todo o sinal preservou a igualdade. Numa análise exploratória, mudar apenas os limiares revelou uma vantagem adaptativa mesmo com cobertura complementar. No exemplo certificado, a adaptação garante quatro decisões em cinco e a melhor dupla fixa garante três.

A cobertura complementar, por si só, **não é necessária nem suficiente** para a igualdade. O que importa é se a mesma segunda janela mantém a garantia em todas as respostas possíveis da primeira.

## Comparação exata nos casos anteriores

Retomámos as [1 024 configurações de desenvolvimento](../../runs/LIMEN/README.md) com três intervalos A, B, C de 1 a 4 s e quatro amplitudes nodais em {3, 4}. A faixa fechada é [3,6] e a velocidade máxima é 2 unidades/s. Cada consulta mede residência numa janela de A, B, C, AB ou BC. A resposta i representa a célula fechada [i + δ, i + δ + 1] s, admitindo ambos os índices nas fronteiras. Usámos duas consultas distintas de custo unitário, políticas deterministas e origens δ de 0 e 0,5 s. Os limiares ficam a 10, 30, 50, 70 e 90% da extensão admissível acima do mínimo inicial.

Para cada caso e origem enumerámos os 26 subconjuntos de pelo menos duas janelas. As coberturas possíveis são A com BC e AB com C. A tabela conta comparações caso × catálogo em cada origem. Um ganho condicionado exige uma primeira janela para a qual adaptar a segunda supera qualquer continuação constante. Um ganho global permite a ambos escolher a primeira janela.

| Coberturas | Catálogos | Casos por origem, incluindo catálogos | Ganho condicionado δ = 0 | Ganho condicionado δ = 0,5 | Ganho global nas duas origens |
|---|---:|---:|---:|---:|---:|
| Nenhuma | 12 | 12 288 | 0 | 0 | 0 |
| Uma | 12 | 12 288 | 0 | 24 | 0 |
| Duas | 2 | 2 048 | 0 | 0 | 0 |

Os dez catálogos de duas janelas impõem a segunda escolha. Excluindo-os, restam 32 768 comparações sem ganho global. As 24 diferenças condicionadas mostram o risco de restringir o comparador. Por exemplo, com durações (1,4,2) s, nós (3,3,3,3), δ = 0,5 s e catálogo {B,C,AB}, começar por B deixa três limiares indecidíveis no pior caso com continuação fixa e dois com adaptação. Medir sempre C e AB também deixa dois.

## Critério de equivalência para duas consultas

Sejam L e U os extremos de residência total após duas respostas. Uma afirmação D ≥ τ permanece indecidível quando L < τ ≤ U. Para primeira janela x, resposta i e segunda janela y, definir c(x,i,y) como o maior número de indecisões entre as respostas compatíveis de y. Para tolerar até k indecisões, formar

    S(x,i,k) = {y diferente de x com c(x,i,y) ≤ k}.

O ótimo adaptativo k* é o menor k para o qual existe x com todos os conjuntos S(x,i,k) não vazios. **Há igualdade global se e só se, para alguma primeira janela x, a interseção desses conjuntos sobre i em k* for não vazia.**

Prova. Uma política adaptativa escolhe um elemento de cada conjunto depois de receber i. Uma dupla fixa requer um único elemento comum. Se existir, atinge k* e nenhuma dupla pode melhorar esse valor porque toda política fixa também é adaptativa. Reciprocamente, a segunda janela de uma dupla que iguala k* pertence a todos os conjuntos da sua primeira janela. Assim, basta testar as raízes adaptativas ótimas. A interseção vazia numa só raiz não exclui outra raiz com solução fixa.

## Contraexemplo exploratório com cobertura

Mantivemos as durações, nós e origem do primeiro exemplo condicionado. Para cada catálogo, variámos os cinco limiares entre os 2 002 subconjuntos de cinco valores de 0,5 a 7 s em passos de 0,5 s. Em 52 052 comparações, houve **40 ganhos de um limiar**, os mesmos 20 conjuntos em {C,AB,BC} e {B,C,AB,BC}. Onze desses conjuntos excluem 7 s. O catálogo completo continuou sem ganho nesta análise.

Em {C,AB,BC}, os limiares originais dão dois indecidíveis para ambos os ótimos. Com limiares de 0,5 s, 1,5 s, 3 s, 4,5 s e 6 s, medir AB primeiro produz a seguinte matriz de custos.

| Índice de AB | −1 | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| Consultar C | 1 | 2 | 1 | 1 | 2 | 1 |
| Consultar BC | 1 | 1 | 2 | 2 | 1 | 1 |

Escolher BC nos índices 0 e 3 e C nos restantes garante no máximo uma indecisão. Começar por C ou BC deixa pelo menos duas mesmo com adaptação. Os três pares fixos admitem os seguintes ramos adversariais.

| Janelas | Índices respetivos | Duração admissível (s) | Limiares indecidíveis (s) |
|---|---|---|---|
| C, AB | 0, 0 | [1, 3] | 1,5 e 3 |
| C, BC | −1, −1 | [0, 1,5] | 0,5 e 1,5 |
| AB, BC | 1, 2 | [2,5, 4,5] | 3 e 4,5 |

Os [certificados](certificates.json) incluem os traçados extremos por ramo. No contraexemplo, qualquer residência d num intervalo de duração T realiza-se permanecendo d segundos em 3 e fazendo uma excursão triangular exterior de duração T−d com declives ±2. A construção admite amplitudes exteriores livres e mudanças instantâneas de declive.

## Reprodução e alcance

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py` nesta pasta. Fora do repositório, fornecer `--root` com a raiz do TraceCheck ao primeiro comando. O programa reutiliza [o cálculo anterior](../../runs/LIMEN/run.py) da revisão d9d403c. A enumeração exata de vértices em meios segundos é verificada por caminhos mínimos entre somas prefixas. O código compara minimax e interseções, recupera os 2 048 ótimos prévios do catálogo completo e enumera diretamente as árvores dos exemplos. O teste independente reconstrói o contraexemplo em quartos de segundo, incluindo todos os extremos, e avalia cada afirmação pelos valores de verdade possíveis.

[Casos](cases.csv) contém os ótimos, o ganho fixo menos adaptativo em indecisões, o número de raízes com ganho condicionado e os custos por raiz na ordem adaptativo, fixo. [Sensibilidade](sensitivity.csv) mantém os cinco limiares por linha. Duas execuções finais em CPython 3.12.12 consumiram 9,04 e 8,63 s de CPU, com ficheiros idênticos byte a byte. A primeira enumeração consumiu 7,75 s e os testes separados cerca de 0,21 s. Paragem ao esgotar o domínio, falhar uma verificação ou atingir 115 s de CPU entre casos. Nenhuma falha observada.

A seleção exploratória demonstra existência. As frequências dependem da malha e da configuração escolhida, sem interpretação populacional. Nenhum conjunto reservado foi gerado ou aberto. O próximo teste deve deslocar cada limiar em ±0,1 s mantendo o sensor fixo, para distinguir uma vantagem estável de uma coincidência com os extremos fechados das células.
