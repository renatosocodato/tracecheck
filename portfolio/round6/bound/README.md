# LIMEN · Quantas janelas bastam?

**Para m ≥ 5 limiares nos centros de m partes iguais da extensão admissível, m opções bastam para preservar o ótimo adaptativo de duas consultas. Há casos em que todas são necessárias.** O exemplo de cinco limiares da [quinta ronda](../../round5/options/README.md) atinge assim o máximo de cinco. O agente escolhe duas janelas distintas por percurso. O limite diz quantas opções diferentes precisa de conservar no catálogo.

![Limite e construção para cinco a doze limiares](result.svg)

A demonstração é para uma caixa de residências independentes, um catálogo finito com pelo menos duas janelas de soma, uma origem conhecida e células fechadas de largura comum. As decisões são da forma total ≥ limiar. A política determinista minimiza o máximo de indecisões. **Não aplicamos este limite à calibração oculta** estudada [em paralelo](../LIMEN/README.md).

## 1 · O que uma segunda medição separa

Subtraia os mínimos individuais e use a largura da célula como unidade. O total varia de 0 a T. Escolha uma primeira janela X de uma política ótima. O seu valor varia de 0 a W e o complemento de 0 a Z, com W + Z = T. Uma leitura restringe X a [p,p+1], com p numa grelha de passo um e −1 ≤ p ≤ W. Após a translação, diferentes janelas podem ter origens distintas, sempre conhecidas.

Se o pior custo ótimo é r, basta impedir que r+1 limiares consecutivos fiquem simultaneamente indecidíveis. Há m−r blocos candidatos. Um bloco com primeiro limiar s e último t está ativo na leitura p exatamente quando

```
max(0,p) < s   e   min(W,p+1) + Z ≥ t.
```

Para uma continuação Y, chame a, b, c e d às larguras das quatro partes independentes, respetivamente só X, só Y, interseção e exterior. Então W = a+c e Z = b+d. Para um valor exato y de Y compatível com p, os extremos do total são

```
L(y) = max(y, p, p+y−c)
U(y) = min(y+d+a, y+d+p+1, p+1+b+d).
```

De facto, o termo partilhado varia entre max(0,p−a,y−b) e min(c,p+1,y). Para minimizar o total use a maior sobreposição e o menor complemento permitido. Para o maximizar use a menor sobreposição e o maior complemento. A caixa realiza ambos os extremos.

Num bloco ativo, L(y) < s equivale a y < l e U(y) ≥ t equivale a y ≥ u, com

```
l = min(s, s−p+c)       u = max(t−d−a, t−d−p−1).
```

Os y compatíveis formam um intervalo e ambos os conjuntos são não vazios pela atividade. A continuação separa o bloco se e só se houver uma fronteira q da grelha de Y em **[l,u)**. Com tal corte, a célula à esquerda não alcança u e a da direita não desce abaixo de l. Sem corte, existe uma célula compatível com as duas possibilidades. Isto inclui l ≥ u, caso em que há sobreposição. A desigualdade estrita no extremo direito é essencial nas células fechadas.

## 2 · Regra de reutilização

O corte pode satisfazer qualquer uma das quatro combinações de limite inferior e superior. Duas são independentes da leitura, pois p varia por inteiros.

- s ≤ q < t−d−a.
- s−p+c ≤ q < t−d−p−1. Somar p a q preserva a mesma grelha transladada para todas as leituras.

Se nenhuma destas duas condições funcionar, ficam duas possibilidades.

- **À esquerda**, s ≤ q < t−d−p−1. Exige p < a−1 e p < c, pois de outro modo uma das condições independentes bastaria. Exige ainda p < t−s−1. Continua a funcionar ao diminuir p.
- **À direita**, s−p+c ≤ q < t−d−a. Exige p > c e p > a−1 pelo mesmo argumento, e p > W−(t−s). Continua a funcionar ao aumentar p.

O ponto médio de a−1 e c é (W−1)/2, comum a todas as continuações. Do lado esquerdo desse ponto, uma continuação que serve na leitura mais à direita de um grupo serve para todas as anteriores cujos blocos ativos estejam contidos nos dela. Do lado direito vale o inverso.

## 3 · Contagem das opções

Ordene os blocos pelos limiares. Em cada leitura, os ativos formam uma sequência consecutiva. Os índices inicial e final não diminuem com p quando a sequência é não vazia. Leituras sem blocos ativos aceitam qualquer continuação disponível.

À esquerda do ponto médio, agrupe pelo primeiro bloco ativo e use a continuação da última leitura do grupo. À direita, agrupe pelo último bloco ativo e use a continuação da primeira leitura do grupo. A regra anterior prova que cada escolha serve para todo o grupo. Os índices usados como chaves na esquerda nunca excedem os da direita. Assim há no máximo m−r+1 grupos, permitindo uma chave comum. Somando X são **m−r+2 opções**, suficientes para o resultado quando r ≥ 2. Se r = m qualquer dupla serve. Um custo zero com limiar interior é impossível. Considere trajetórias na caixa com totais que tendem ao limiar por baixo. Alguma das finitas folhas recebe uma subsequência infinita. Essa folha é compacta por ser definida por células fechadas numa caixa compacta e contém um ponto no limiar, logo a afirmação é indecidível. Com todas as afirmações constantes qualquer dupla basta.

### Caso decisivo, r = 1

Os limiares são Δ/2, 3Δ/2, …, T−Δ/2, com Δ = T/m. Cada bloco contém dois limiares e tem amplitude Δ.

**Se W ≥ 2Δ**, escolha a leitura p* mais próxima de (W−1)/2. Então W/2−1 ≤ p* ≤ W/2. Logo p* ≥ Δ−1 e p* ≤ W−Δ. Nenhuma das duas condições dependentes de p pode ser necessária em p*. Portanto, uma continuação ótima aí serve em qualquer leitura cujos blocos ativos estejam contidos nos de p*. Reúna todas essas leituras num único grupo, caso existam blocos ativos no centro. Nos restantes grupos à esquerda, o primeiro bloco está estritamente antes dos centrais. À direita, o último está estritamente depois. A contagem não ultrapassa m−1. Se o centro estiver vazio, nenhum bloco pode estar ativo dos dois lados sem estar ativo no centro, pois a atividade de cada bloco é um intervalo. Também aqui bastam m−1 grupos.

**Se W < 2Δ**, à esquerda do ponto médio temos p < Δ. Apenas o primeiro limiar, Δ/2, pode ter deixado de satisfazer p < s. Há no máximo dois índices iniciais possíveis. À direita temos p+1+Z ≥ T−W/2+1/2 > T−Δ. Só o último limiar pode faltar no extremo superior. Há no máximo dois índices finais. Portanto bastam quatro grupos, no máximo m−1 quando m ≥ 5.

Em ambos os casos, incluindo X, bastam m opções. A [construção anterior](../../round5/options/README.md) exige m para garantir m−1 decisões. Isto fecha o pior caso neste regime. Para limiares irregulares a contagem geral dá até m+1 opções quando r = 1. A necessidade dessa opção adicional permanece em aberto.

## 4 · Verificações e limite da evidência numérica

[O teste do corte](test_cut.cpp) enumera as quatro partes da caixa em unidades inteiras, com larguras de 0 a 6, células de 2, 3 e 4 unidades, todas as posições de célula inicial, origens da segunda leitura e todos os pares ativos de limiares inteiros, incluindo s = t. Para cada par de células os extremos contínuos têm vértices inteiros, pois fixar a parte partilhada produz funções lineares por troços com quebras inteiras. As [8 826 370 comparações](cut.csv) coincidem com o critério. As duas últimas colunas identificam cortes exatamente nas fronteiras.

[O agrupamento](run.py) reconstrói os [oito casos extremos](tight.csv) de 5 a 12 limiares. Nos [4 000 testes adicionais](stress.csv), sorteámos a primeira largura, a fase e oito continuações, com limiares uniformes ou irregulares. Cada opção especifica c, d e a origem já transladada. São testes das relações locais por ramo, sem exigir que todas as opções sorteadas sejam intervalos de um mesmo sinal. Uma primeira implementação contou duas vezes uma chave central no caso de cinco limiares, W = 75 e Z = 45 em unidades de um décimo de célula. A versão final reúne os subconjuntos centrais antes de contar. A prova acima estabelece o resultado contínuo.

```sh
c++ -O3 -std=c++17 test_cut.cpp -o test_cut
./test_cut | diff cut.csv -
python3.12 -B run.py
```
