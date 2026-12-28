# LIMEN · Duração e número de limiares fixos

**Com m ≥ 3 limiares e m−2 < H ≤ m−2+⌈(m−2)/2⌉, o máximo é exatamente m janelas.** H é a duração em unidades da largura da célula. Por exemplo, com cinco limiares, mais de três e até cinco segundos de observação e células de um segundo, cinco janelas bastam sempre e podem ser necessárias. A combinação direta dos dois limites anteriores permitia seis.

Usamos o mesmo problema da [nona ronda](../../round9/horizon/README.md). O catálogo finito contém janelas contíguas de soma, a caixa de residências tem coordenadas independentes, a origem comum é conhecida e as células são fechadas. Uma política determinista escolhe duas janelas distintas de igual custo e minimiza o número máximo de afirmações «total ≥ limiar» indecidíveis. Contamos as opções necessárias para preservar esse ótimo. A duração é fixa mas o número de intervalos e a precisão são livres.

![Continuações exclusivas nas duas células centrais](result.svg)

## Porque a opção adicional exige tempo

Subtraia os mínimos conhecidos. Fixe uma primeira janela ótima X de extensão W e denote por Z a extensão exterior, com W+Z ≤ H. Escreva [p,p+1] para uma leitura de X antes de a truncar a [0,W]. O total varia entre max(0,p) e min(W,p+1)+Z.

1. Pelo [limite de agrupamento](../../round6/bound/README.md), exigir m+1 opções implica custo ótimo um. Para custos de 2 a m−1 bastam m opções. Nos casos constantes ou de custo m qualquer dupla serve. Uma afirmação variável impede custo zero com células fechadas pelo [argumento de compacidade](../../round8/limit/README.md).
2. Um par de limiares consecutivos s,t está ativo se o total mínimo é menor que s e o máximo alcança t. Sem par ativo qualquer continuação serve. Nas leituras p ≤ (W−1)/2 agrupe pela posição do primeiro par ativo. Nas restantes agrupe pelo último. Uma continuação por grupo basta pela regra de reutilização da sexta ronda. As chaves são crescentes em sentido lato e há apenas m−1 índices de par. Para precisar de m continuações, todos os índices têm de aparecer e um tem de ocorrer dos dois lados.
3. Na última leitura do grupo esquerdo repetido e na primeira do grupo direito repetido, **só esse par está ativo**. Com efeito, o último índice ativo à esquerda não excede o último à direita, que coincide com o primeiro à esquerda. O mesmo raciocínio vale para o primeiro à direita. Como a atividade do par é um intervalo de leituras, as duas células são adjacentes. Denote-as por [b−1,b] e [b,b+1]. A atividade dos dois lados exige b < s < t ≤ b+Z.
4. Se uma continuação servisse nas duas leituras, serviria nos dois grupos inteiros. Pelo [critério de corte](../../round6/bound/README.md), um corte independente da leitura serviria em ambas. Logo a continuação esquerda requer um corte dependente da esquerda, o que exige b−1 < t−s−1. A direita requer b > W−(t−s). Assim **Z > t−s > max(b,W−b)**.
5. Se há L grupos à esquerda e R à direita, L+R=m. A grelha tem passo um, pelo que b ≥ L−1 e W−b ≥ R−1 mesmo contando leituras de largura zero nos extremos. Portanto W ≥ m−2 e max(b,W−b) ≥ ⌈(m−2)/2⌉. Segue a condição necessária estrita H > m−2+⌈(m−2)/2⌉.

Para atingir m opções quando H > m−2, tome a construção da nona ronda com n=m−2 e duração min(H,m−2+1/2). Se sobrar tempo, divida-o em intervalos de duração no máximo h, com os mesmos nós finais 3+h. A residência adicional é determinista. Desloque todos os limiares por essa duração e mantenha as janelas originais. Cada leitura e cada indecisão ficam preservadas. Isto prova o máximo declarado, inclusive com todos os limiares interiores.

## Dois limiares permitem três opções para qualquer H positivo

Em unidades de 1/U s escolha U inteiro ≥ 48 tal que 42/U ≤ H. Use seis intervalos A a F de comprimentos 2,14,6,16,2,2 nessas unidades, todos os nós em 3+2/U, faixa [3,6] e velocidade máxima 2. Cada mínimo é 2. Após subtração restam as larguras 12,4,14 em B,C,D. Use limiares físicos 21 e 31 e origem 14, na mesma escala. Acrescente tempo determinista como acima se necessário.

A janela ABC divide a soma variável de B e C em 8. As janelas CD e CDEF cortam a soma variável de C e D em 10 e 6. Para os limiares normalizados 9 e 19, o intervalo de cortes úteis é [9,11) à esquerda e [5,7) à direita. Cada continuação é única. Se começar por CD, a resposta abaixo do corte 10 impede prosseguir com ABC na célula direita. Se começar por CDEF, a resposta acima do corte 6 impede prosseguir com ABC na esquerda. Ambas as respostas permitem fixar a soma variável de C e D em 8. Mesmo consultando a outra janela sobre essa soma, B ainda permite totais de 8 a 20. Logo as três opções são indispensáveis.

## Verificações e limites

O [teste](run.py) enumerou 7 896 pares ativos em 658 configurações de células centrais, variando sobreposição, exterior e fase da segunda grelha. A matriz de restrições de duas somas tem menores de ordem dois em {−1,0,1}. Com os limites individuais inteiros, os extremos contínuos ocorrem em vértices inteiros. A enumeração calcula os extremos diretamente, sem invocar a fórmula de corte.

Nos [919 pares](central.csv) com Z ≤ max(b,W−b) nunca houve simultaneamente uma opção exclusiva de cada lado. Nos restantes 6 977, isso ocorreu 917 vezes. Estas opções locais não garantem que um catálogo físico inteiro exija m+1 janelas. O [teste físico](two.csv) de dois limiares usa somas acumuladas e reotimiza cada remoção em quatro escalas. Executar `python3.12 -B run.py` nesta pasta. Ver [desenho anterior](DESIGN.md).

Com n = ⌈H⌉, o caso m=n+1 fica resolvido para n ≥ 2. Acima da fronteira demonstrada, a condição necessária não garante suficiência. A [oitava ronda](../../round8/limit/README.md) fornece exemplos para durações grandes. Resta determinar a menor duração que permite m+1 opções entre essas regiões e o efeito de impor uma grelha temporal [na construção física](../LIMEN/README.md).
