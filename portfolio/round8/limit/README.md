# LIMEN · O limite exato para limiares de posição livre

**Para cada m ≥ 2, há um problema com m limiares em que preservar o ótimo de duas consultas exige m+1 opções. Esse número também basta sempre.** O catálogo é finito, as janelas são somas de intervalos contíguos, as residências admissíveis formam uma caixa e as medições usam uma grelha comum conhecida de células fechadas de largura 1 s. O agente escolhe duas janelas distintas, de custo unitário, e minimiza o número de afirmações indecidíveis no pior caso. A segunda escolha pode depender da primeira leitura.

O [caso de cinco limiares](../../round7/irregular/README.md) exigia uma continuação diferente para cada uma de cinco respostas. Poderia ser uma exceção ligada ao número de intervalos e às suas sobreposições. Outra leitura é que deslocar as fronteiras de quantização da mesma soma permite construir tantas continuações indispensáveis quantos os limiares. A construção seguinte testa essa leitura. O número de intervalos e a duração total podem crescer com m.

![Continuações indispensáveis no exemplo de seis limiares](result.svg)

## Limite superior

Para custo ótimo r entre 1 e m−1, o [agrupamento por blocos ativos](../../round6/bound/README.md) preserva o custo com no máximo m−r+2 opções, incluindo a primeira. Basta, portanto, m+1. Se r=m, qualquer dupla é ótima. Se uma afirmação varia na caixa, um custo zero é impossível. Uma sequência com totais que tendem ao limiar por baixo tem uma subsequência numa mesma folha fechada e compacta, que também contém um ponto de igualdade. Se todas forem constantes, duas janelas bastam.

## Família que atinge o limite

Use segundos e subtraia os mínimos conhecidos. Escreva l = ⌊m/2⌋, r = m−l, ε = 1/(4m), P = 4·2^(r−1) e N = P−2. A partir daqui r indica o tamanho do grupo direito. Defina três larguras independentes

```
A = N + 3/2       C = N + 1/2       B = N + 1 + (m+1)ε
W = A + C         T = W + B
```

As três variáveis a, c, b variam de zero às respetivas larguras. O total é a+c+b. A primeira opção X mede a+c numa grelha de origem zero. As m opções Y medem c+b com diferentes deslocamentos conhecidos. A realização abaixo usa uma só origem física. Para n igual a l ou r e i de 1 a n, defina

```
k(n,i) = P / 2^(n−i) − 1
s(n,i) = k(n,i) + iε
```

Os limiares, em ordem crescente, são s(l,1) até s(l,l), seguidos de T−s(r,r) até T−s(r,1). O intervalo central começa em s = N+1+lε e tem comprimento N+1+ε. Cada intervalo não central, contado a partir da respetiva extremidade, tem comprimento k(n,i)+1+ε. Isto decorre de k(n,i+1)=2k(n,i)+1.

Escolha l grelhas esquerdas com fases (i+1/2)ε para i de 1 a l e r grelhas direitas com fases 1/2+(m−i+1/2)ε para i de 1 a r. Cada fase é o deslocamento das fronteiras módulo 1, após subtrair os mínimos.

### Porque todas as continuações são necessárias

Se X devolver p, o valor de a+c está em [p,p+1]. Para um par adjacente de limiares u,v, ambos ainda em risco, o [critério de separação](../../round6/bound/README.md) exige uma fronteira da segunda grelha em

```
[min(u,u−p+C), v−min(A,p+1)).
```

Um par está em risco se max(0,p) < u e v ≤ min(W,p+1)+B. Separar todos os pares em risco equivale a deixar no máximo uma indecisão.

- **Metade esquerda, p ≤ N.** O intervalo de cortes é [u,v−p−1). Os pares da direita já estão acima do máximo possível, pois a distância ao extremo superior do seu último limiar é menor que W−p−1. Para um par esquerdo i < l, a última leitura em que pode estar em risco é p=k(l,i). Nessa leitura está de facto em risco, pois o complemento B cobre o segundo limiar. A largura do intervalo de cortes é ε e as fases admissíveis são [iε,(i+1)ε). No par central, a leitura p=N exige analogamente [lε,(l+1)ε).
- **Metade direita, p ≥ N+1.** Ponha q=W−1−p. O intervalo de cortes é [u−p+C,v−A). Os pares da esquerda estão abaixo do mínimo. Cada par direito i < r está em risco em q=k(r,i) e deixa de o estar para q maior. Na leitura indicada, as fases admissíveis vão de 1/2+(m−i)ε inclusive até 1/2+(m−i+1)ε exclusive. Para o par central vale a mesma fórmula com i=r e q=N.
- **Cobertura.** Em cada metade, os índices críticos são distintos e inteiros. Para cada par ativo fora da leitura crítica, a largura do intervalo de cortes é pelo menos 1+ε, logo qualquer grelha serve. Na leitura crítica, apenas uma das m fases escolhidas cai no intervalo de largura ε. As m leituras críticas são distintas, pelo que a política pode satisfazer todos os ramos, mas não pode prescindir de nenhuma continuação.

### Porque começar por Y não recupera o ganho

Seja y=c+b. Fixar y permite variar a livremente. Para qualquer y em [s−1/2+ε,s), a variação de a atravessa os dois limiares centrais, pois y < s e y+A ≥ s+N+1+ε. Todas as opções Y dependem apenas de y.

Para qualquer grelha Y, pelo menos um dos dois cortes centrais falha. Se não há fronteira em [s,s+ε), existe uma célula que contém valores logo abaixo de s e alcança s+ε. Com X no índice N esta folha deixa os dois limiares indecidíveis. Se falha o corte em [s−1/2,s−1/2+ε), uma célula atravessa essa faixa e, com X no índice N+1, deixa ambos indecidíveis. Em ambos os casos a célula de Y contém um y do intervalo anterior. Portanto, recebida essa célula como primeira resposta, consultar X falha e consultar qualquer outro Y também falha. Só X pode começar uma política de custo um. Remover qualquer opção do catálogo eleva o custo para pelo menos dois.

## Realização com janelas contíguas e uma só calibração

Use nós de amplitude 4, faixa [3,6] e velocidade máxima 2 unidades/s. Os três primeiros intervalos duram A+1, C+1 e B+1 s. A residência mínima em cada um é 1 s pela [construção por excursões](../../runs/LIMEN/README.md). Para cada fase f acima forme o comprimento 1−f e ordene esses comprimentos de forma crescente. Acrescente intervalos cujas durações sejam as diferenças sucessivas, começando em zero. Cada duração é inferior a 1 s, logo o sinal não pode sair da faixa nesses intervalos.

X cobre os dois primeiros intervalos. Cada Y cobre o segundo, o terceiro e o prefixo adicional de comprimento 1−f. Assim a sua residência é y+3−f. Uma grelha física de origem zero induz a fase f em y. Some aos limiares o mínimo total de 3 s mais o comprimento de toda a cauda. O índice físico de X é p+2.

## Verificação e limites

- [run.py](run.py) verifica a cobertura de todas as leituras iniciais para m de 2 a 20 e guarda as [leituras com uma única continuação](private.csv). A matriz usa a ordem esquerda crescente, direita decrescente.
- Para m de 2 a 12, o mesmo programa [enumera diretamente](direct.csv) as respostas de cada dupla, sem usar o critério de corte. Reotimiza a primeira escolha depois de cada remoção. Os valores de A, B, C, limiares e fases estão em unidades de 1/(8m) s. Um teste de completude detetou e permitiu corrigir uma diferença de uma posição na indexação das fases antes da execução final.
- [physical.py](physical.py) reconstrói os [sinais de 2 a 6 limiares](physical.json) e calcula os extremos por Floyd–Warshall em somas acumuladas. O teste usa a duração inteira quando o intervalo não permite excursões. Aplicar automaticamente o mínimo de 1 s aos intervalos curtos produzia uma caixa inviável na primeira tentativa. O teste final recupera cada continuação obrigatória e verifica as remoções.

O resultado caracteriza o pior catálogo admissível. Não descreve a frequência desses casos nem exige m+1 opções em todos os sinais. A duração desta família cresce exponencialmente. Determinar o limite sob horizonte fixo é uma questão diferente. A construção pressupõe calibração conhecida e não altera as conclusões do [teste de comunicação](../LIMEN/README.md).

```sh
python3.12 -B run.py
python3.12 -B physical.py
```
