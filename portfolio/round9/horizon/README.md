# LIMEN · Quantas janelas exige um horizonte fixo?

**O máximo é ⌈H⌉ + 2 janelas disponíveis para duas consultas**, com H > 0 igual à duração de observação dividida pela largura da célula. O máximo é sobre instâncias com número livre de limiares. Por exemplo, com células de 1 s e duração de 5 s podem ser necessárias sete janelas. A 5,01 s podem ser necessárias oito. Em ambos os casos medem-se apenas duas.

![Máximo de opções para horizontes inteiros e fracionários](result.svg)

A [construção da oitava ronda](../../round8/limit/README.md) exigia uma duração exponencial para alcançar m+1 opções com m limiares. Aqui fixamos a duração e deixamos variar m. O mecanismo vem das [duas células periféricas da quinta ronda](../../round5/options/README.md). Colocar um limiar dentro de cada extremo truncado obriga a reservar uma continuação para cada uma dessas respostas.

## Limite superior

Usamos a caixa de residências independentes, janelas contíguas de soma, grelha comum conhecida de células fechadas de largura 1 e catálogo finito com pelo menos duas opções. A política determinista escolhe duas janelas distintas de igual custo e minimiza o máximo de afirmações «total ≥ limiar» indecidíveis. Conservamos uma primeira janela ótima X e uma continuação ótima por resposta possível.

Ponha n = ⌈H⌉. A extensão W de X é no máximo H. Se W < n, o intervalo de X contém no máximo n fronteiras, logo toca no máximo n+1 células. Se W = n, então H = n e a residência fora de X é zero. Só se ambos os extremos coincidirem com fronteiras há n+2 células. Nesse caso as duas células exteriores fixam X exatamente e já determinam o total. Podem reutilizar qualquer continuação interior. Em todos os casos bastam n+2 opções contando X.

## Construção para qualquer H positivo

Em segundos, fixe a célula em 1 s e defina

    h = (H−n+1)/(4n+8,5)         ε = (n+2)h
    W = n−1+2ε                   Z = (n+3)h

Use a faixa [3,6], velocidade máxima 2, nó inicial 3 e restantes nós 3+h. O primeiro intervalo A dura W+h/2, o segundo B dura Z+h e seguem-se n intervalos de duração h. A soma é H. Pela [construção por excursões](../../runs/LIMEN/README.md), as residências em A e B são h/2+x e h+z com x em [0,W] e z em [0,Z]. Os intervalos seguintes ficam inteiramente na faixa. O total menos o mínimo h/2+(n+1)h é x+z.

A origem comum é h/2+ε. X mede A. As outras opções Yⱼ, para j de 1 a n+1, medem B e os j−1 intervalos seguintes, logo devolvem a célula de z+jh. Como Z < 1, cada uma tem uma só fronteira interior em z, situada em ε+(1/2−j)h.

As fronteiras de X em x, incluindo os extremos, são

    x₀ = 0,   xᵢ = ε+i−1 para 1 ≤ i ≤ n,   xₙ₊₁ = W.

Escolha n+2 limiares normalizados tᵢ = xᵢ+(i+1)h, de i = 0 a n+1. Para obter os limiares físicos, some o mínimo total.

## Necessidade de cada opção

Na resposta x em [xᵢ,xᵢ₊₁] apenas tᵢ e tᵢ₊₁ podem ficar indecidíveis. De facto, cada intervalo tem largura pelo menos ε, o limiar anterior fica abaixo de xᵢ e o seguinte a tᵢ₊₁ excede xᵢ₊₁+Z quando existe. Ambos os limiares do par estão em risco porque os seus acréscimos estão estritamente entre 0 e Z.

Uma célula de z com extremos l,u deixa os dois em risco exatamente quando l < (i+1)h e u ≥ (i+2)h. Assim o corte deve pertencer a [(i+1)h,(i+2)h). Só Y de índice n+1−i satisfaz essa condição. O corte deixa ainda um limiar em risco em cada lado. Logo X seguido das escolhas indicadas tem custo um e retirar uma delas impede essa garantia com X inicial.

Começar por Y também não resolve o problema. Cada dupla fixa X,Y falha em alguma resposta de X, pois n+1 ≥ 2. Tome a resposta de Y nessa folha. Nela prosseguir com X falha. Prosseguir com outro Y deixa x inteiramente livre. A célula inicial de z contém 0 ou Z. Para z = 0, o intervalo [0,W] atravessa t₀ e t₁. Para z = Z, [Z,W+Z] atravessa tₙ e tₙ₊₁. As desigualdades valem inclusive para n = 1. Portanto qualquer primeira escolha Y tem custo pelo menos dois. Isto também exclui todas as políticas que dispensam X.

## Verificação e alcance

O [desenho](DESIGN.md) antecedeu a [enumeração](run.py). Executar `python3.12 -B run.py` nesta pasta. Os [96 casos](cases.csv) combinam n de 1 a 32 com H−n+1 de 0,01, 0,5 e 1 s. O programa enumera células fechadas em unidades de h/2, otimiza cada ordem inicial e repete após cada remoção. As colunas roots e removed seguem a ordem X, Y₁, …, Yₙ₊₁. Nos 18 casos com n ≤ 6 o [método de somas acumuladas](../../round4/LIMEN/run.py) recuperou os mesmos custos após remoção.

A descontinuidade no máximo é possível porque h pode ser arbitrariamente pequeno e a origem conhecida pode variar entre instâncias. Com m fixo, a combinação dos limites dá no máximo min(m+1, ⌈H⌉+2) para m ≥ 2. A construção atinge o limite de horizonte com m = n+2. Fica por determinar se m = n+1 basta e como uma resolução temporal mínima restringe os exemplos.
