# LIMEN · Um caso em que três janelas não bastam

Nos [748 ganhos da terceira ronda](../../round3/catalogues/README.md), havia sempre um trio que reproduzia os dois ótimos. Isso poderia decorrer da estrutura de duas consultas ou do repertório de janelas disponível. Um sinal com cinco intervalos de 2 s separa essas leituras. Com quatro opções de janela, a melhor política adaptativa garante três decisões em cinco. **Remover qualquer opção reduz a garantia a duas decisões**, mesmo permitindo escolher de novo a primeira janela.

![Custos por leitura de ABC](result.svg)

## Exemplo 15563 da malha

Os nós são 4, 3, 4, 3, 3 e 4. A faixa fechada é [3,6] e a velocidade máxima é 2 unidades/s. Cada intervalo A a E admite uma duração entre a soma das duas amplitudes menos 6, dividida por dois, e 2 s. Assim, a residência total varia de 2 a 10 s. Os limiares são 2,8, 4,4, 6, 7,6 e 9,2 s. Uma resposta i pertence à célula fechada [i + 0,5, i + 1,5] s. Usamos duas consultas distintas de custo unitário.

Com ABC primeiro, as leituras 1, 3 e 4 exigem respetivamente CD, BCD e E para manter no máximo duas indecisões. Nas restantes leituras qualquer continuação serve. As outras três escolhas iniciais deixam pelo menos três indecisões, mesmo escolhendo a continuação após observar a resposta. Eliminar opções nunca melhora esse custo. Como todas as duplas fixas deste exemplo têm pior caso de três indecisões, segue-se o empate de cada trio. A restrição é sobre as opções disponíveis antes da leitura. Só duas medições são executadas em cada percurso.

## Critério e extensão

Para uma primeira janela x e um custo máximo desejado k−1, seja B(y) o conjunto de leituras iniciais para as quais continuar com y pode deixar pelo menos k indecisões. Uma política com primeira janela x atinge o objetivo se e só se a interseção dos B(y) for vazia. No exemplo, para k = 3, B(E) = {1,3}, B(CD) = {3,4} e B(BCD) = {1,4}. Todas as interseções aos pares são não vazias. O conjunto das três não tem elemento comum. A suficiência universal dos trios exigiria que outra primeira janela ou duas continuações bastassem também neste caso.

Procurámos catálogos de quatro janelas cujo ótimo adaptativo fosse estritamente melhor que o de todos os seus trios. O programa examina cada primeira janela e cada custo, exigindo também que nenhuma escolha inicial resolva o mesmo objetivo com apenas duas continuações. Guarda o primeiro exemplo por configuração. Os custos fixos e adaptativos foram recalculados para todos os subconjuntos de cada exemplo guardado. Nos 20 exemplos da malha o custo passa de 3 para 2 e os 80 trios ficam em 3 para ambas as políticas.

| Intervalos | Configurações por coluna | Janelas de até dois intervalos | Janelas de até três intervalos |
|---|---:|---:|---:|
| 4 | 5 184 | 0 | 0 |
| 5 | 31 104 | 0 | 20 |

A malha cruza durações de 1 a 3 s, amplitudes em {3,4} e origens 0 e 0,5 s. Os cinco limiares ficam a 10, 30, 50, 70 e 90% da extensão admissível. Extensão nula exclui ganho por construção. Todos os exemplos surgiram à origem 0,5 s. Estas contagens referem-se a configurações com pelo menos um catálogo que satisfaz o critério e não estimam uma prevalência. A próxima questão é se quatro continuações indispensáveis podem coexistir com apenas cinco limiares.

## Reprodução

Na procura exploratória de 30 000 propostas de cinco intervalos com janelas até quatro intervalos, alternámos limiares relativos e sorteados. Ignorámos extensões inferiores a 2,5 s e limiares duplicados. Obtivemos [quatro casos](hits.txt). Um ensaio de 60 000 propostas com quatro intervalos e janelas até três não encontrou nenhum. A [malha completa](grid.txt) foi construída depois e reutiliza exemplos. As linhas da malha começam pelo número de intervalos e comprimento máximo, seguidos pelos mesmos campos da procura inicial. Estes são índice de proposta, k, durações, nós, origem em meios segundos, cinco limiares em vigésimos de segundo e quatro janelas.

[search.cpp](search.cpp) divide cada par de janelas em interseção, duas partes exclusivas e exterior. Para cada valor da interseção, soma os extremos admissíveis das outras partes. [run.py](run.py) calcula os mesmos custos diretamente a partir da caixa de durações em meios segundos e em quartos de segundo. A primeira resolução é exata porque, em coordenadas de somas acumuladas, cada restrição limita uma diferença com extremos inteiros em meios segundos. Num vértice, as igualdades ativas ligam cada coordenada à origem, fixando valores inteiros. A malha mais fina dá os mesmos extremos. Os [certificados](certificates.json) incluem cada custo por resposta e por primeira janela.

```sh
c++ -O3 -std=c++17 search.cpp -o ./tracecheck-search
./tracecheck-search | diff hits.txt -
./tracecheck-search pilot
./tracecheck-search grid | diff grid.txt -
python3.12 -B run.py
```

## Efeito da calibração nos vinte exemplos

Depois de encontrar os exemplos, aplicámos o [cálculo paramétrico de LIMEN](../LIMEN/README.md) às quatro janelas de cada certificado e aos seus quatro trios. Em todos os vinte, a quarta opção é indispensável exatamente para **0,5 ≤ δ < 0,6 s**, módulo 1 s. Em particular, baixar ligeiramente a origem a partir de 0,5 s apaga a diferença porque a política fixa melhora. Subir até 0,6 s também apaga a diferença, desta vez porque a adaptativa piora.

As duas políticas deixam duas indecisões nos intervalos [0,15, 0,20), [0,25, 0,30), [0,40, 0,50), [0,75, 0,80) e [0,95, 1) s. Nas restantes origens fora da região de ganho deixam três. Assim, a necessidade das quatro opções depende de comparar políticas à mesma origem imposta. Se se puder escolher a calibração, a dupla fixa também atinge o melhor resultado global nestes exemplos.

Executar [phase.py](phase.py) após run.py para regenerar [phase.csv](phase.csv). Com limiares fixos, basta testar viabilidade de ciclos e comparar cada caminho com cada limiar. Cada expressão tem declive inteiro de módulo até dois e termo constante múltiplo de 1/20 s. Por isso basta verificar cada múltiplo de 1/40 s e o interior entre dois pontos sucessivos. Dividir tick_80 por 80 para obter a origem em segundos. As linhas ímpares representam intervalos abertos. Este cálculo reutiliza os vinte exemplos selecionados e não mede transferência.
