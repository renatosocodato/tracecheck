# LIMEN · Quantas opções exigem duas consultas?

Nos [exemplos da ronda 4](../../round4/trios/README.md), quatro janelas disponíveis eram indispensáveis. Alargar a malha inteira até seis intervalos não produziu um caso que exigisse cinco. A regularidade podia vir da geometria das consultas ou da resolução temporal da malha. Uma construção com tempos fracionários separa as explicações.

**Para cada m ≥ 4 existe um catálogo de m janelas contíguas em que garantir m − 1 decisões sobre m limiares exige disponibilizar todas as janelas.** A política executa apenas duas consultas distintas de custo unitário. O número de limiares cresce com m. A construção não determina o máximo de opções necessárias quando o número de limiares está fixo em cinco.

## Cinco limiares e cinco opções

![Continuações para o exemplo de cinco limiares](result.svg)

O sinal tem velocidade máxima 2 unidades/s, faixa fechada [3,6], nó inicial 3 e cinco nós seguintes iguais a 3,25. Os intervalos A a E duram 5,275, 1,35, 0,25, 0,25 e 0,25 s. Pela [construção de excursões](../../runs/LIMEN/README.md), a residência em A varia de 0,125 a 5,275 s e em B de 0,25 a 1,35 s. C, D e E permanecem integralmente na faixa. O total varia de 1,125 a 7,375 s. Os limiares a 10, 30, 50, 70 e 90% da extensão são 1,75, 3, 4,25, 5,5 e 6,75 s.

A origem conhecida é 0,7 s. A leitura i significa que a residência pertence à célula fechada [i + 0,7, i + 1,7] s. Ao começar por A, as respostas 0, 1, 2 e 3 exigem respetivamente BC, B, BCDE e BCD para manter no máximo uma indecisão. As respostas −1 e 4 admitem qualquer continuação. O [cálculo direto](example.py) enumerou os 26 subconjuntos de tamanho pelo menos dois com duas resoluções, 1/40 e 1/80 s. São exatas porque as únicas duas variáveis livres têm restrições separadas com extremos na primeira malha. Os [custos](example.json) são idênticos. Retirar A deixa cinco indecisões no pior caso. Retirar qualquer outra opção deixa duas.

## Porque a construção se estende

Escrevemos os tempos em segundos. Tome h = 1/(m−1), o nó inicial 3 e os restantes 3+h. Seja A o primeiro intervalo, B o segundo e os restantes m−2 intervalos de duração h. As durações de A e B são m + 11h/10 e 1 + 7h/5. A residência em A é x ∈ [h/2, m + 11h/10]. A residência em B é h + z, com z ∈ [0, 1 + 2h/5]. Cada intervalo posterior contribui h. A residência total é x + 1 + z.

O catálogo contém A e as m−1 janelas Yⱼ que começam em B e incluem j intervalos seguintes, j de 0 a m−2. Medir Yⱼ quantiza z + (j+1)h. Assim, acrescentar uma duração conhecida muda a posição dos cortes sobre a mesma variável. Todas as medições usam a origem δ = 1/2 + 4h/5 e células fechadas de largura 1. Os m limiares são os centros de m partes iguais da extensão admissível, ou seja, τᵢ = 3/2 + h + i(1+h), i de 0 a m−1. Cada afirmação é «total ≥ τᵢ».

1. **Duas decisões em risco.** Para i de 0 a m−2, a leitura i de A deixa x em [δ+i, δ+i+1] sem truncamento. Subtraindo δ+i+1 ao total, só os limiares aᵢ = h/5 + ih e aᵢ+1+h podem ficar indecidíveis. O anterior fica abaixo do mínimo e o seguinte acima do máximo. As duas leituras periféricas −1 e m−1 deixam no máximo um limiar em risco.
2. **Um único corte útil.** Uma segunda célula que restringe z a [l,u] deixa os dois limiares indecidíveis exatamente quando l < aᵢ e u ≥ aᵢ+h. O domínio de z começa abaixo de aᵢ e termina acima de aᵢ+h. Portanto, evitar tal célula exige e basta um corte em [aᵢ, aᵢ+h). A inclusão à esquerda e a exclusão à direita decorrem da comparação ≥ e das duas respostas possíveis em cada fronteira.
3. **Todas as continuações são necessárias.** Os cortes de Yⱼ são δ−(j+1)h módulo 1. Na reta, a união dessas grelhas é uma progressão de passo h. Cada intervalo de comprimento h fechado à esquerda e aberto à direita contém exatamente um corte. Os m−1 intervalos consecutivos cobrem uma unidade, logo cada Yⱼ é exigida uma vez. Um custo zero é impossível, pois uma célula de z que contém aᵢ deixa o primeiro limiar indecidível para algum z ligeiramente inferior a aᵢ na mesma célula ou na célula adjacente que termina aí.
4. **Inverter a ordem não elimina a necessidade.** Sem medir A, mesmo fixando z, a variação de x abrange estritamente os limiares de índices 1 e 2 para todo m ≥ 4. Começando por Yⱼ, existe uma resposta para a qual prosseguir com A deixa duas indecisões, pois a dupla fixa falha num dos outros cortes. Prosseguir com outra Y mantém pelo menos duas indecisões. Logo só começar por A permite o custo um. Remover qualquer Y destrói essa garantia. Uma dupla fixa com A tem custo dois.

A construção usa a liberdade de escolher o catálogo. Não pressupõe que o agente possa medir diretamente a janela total ou alterar a origem. A extensão a um número variável de limiares é uma dedução posterior ao exemplo de cinco.

## Sensibilidade e controlo independente

[family.py](family.py) usa diferenças de somas acumuladas e aritmética racional com o [solucionador anterior](../../round4/LIMEN/run.py). Para aceitar tempos fracionários, o limite superior do índice de leitura passou a usar a parte inteira da duração máxima. O cálculo anterior com tempos inteiros mantém-se. O [teste de sensibilidade](family.csv) confirma a construção de 4 a 12 limiares e repete-a acrescentando 1, 10 ou 50 ms a cada intervalo posterior a B e recalculando os limiares relativos. Com 1 ms, todas as opções continuam necessárias nos nove tamanhos. Com 50 ms, o caso de cinco conserva essa propriedade, o de quatro permite retirar uma opção e os restantes perdem a vantagem. As perturbações são exploratórias.

## O que a malha inteira permite afirmar

[search.cpp](search.cpp) considera todas as janelas contíguas. Para cada primeira janela e orçamento de 0 a 4 indecisões, calcula as leituras em que cada continuação excede o orçamento. Uma coleção de continuações serve se a interseção desses conjuntos for vazia. A busca retém apenas coleções em que cada opção ainda é indispensável. Se uma opção já for redundante, acrescentar alternativas não a torna indispensável. Conjuntos iguais são intercambiáveis para essa primeira janela. A pesquisa abrange assim todos os subcatálogos sem listar todas as suas permutações.

Os [resultados](counts.csv) descrevem a maior coleção mínima de continuações por configuração, com a primeira janela fixa em cada comparação. Nas 222 912 configurações de quatro a seis intervalos com durações inteiras de 1 a 3 s, nós em {3,4}, origens 0 e 0,5 s e cinco limiares relativos, seis casos têm extensão nula. Nos restantes nunca foram necessárias quatro continuações. O ensaio adicional de sete intervalos usa 30 000 propostas de durações até 4 s, alternando limiares relativos e sorteados. Omitiu 555 propostas degeneradas ou com limiares repetidos. A coluna none indica que nem um limiar está garantido. Estes resultados motivaram a mudança de resolução.

Executar nesta pasta com Python 3.12 e C++17. A busca escreve as contagens na saída de erro e só escreve na saída padrão se detetar uma coleção de pelo menos quatro continuações.

```sh
c++ -O3 -std=c++17 search.cpp -o search
./search 2>nova.csv
diff counts.csv nova.csv
python3.12 -B example.py
python3.12 -B family.py
```
