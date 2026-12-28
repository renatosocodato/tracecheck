# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Quanto custa tolerar um erro bilateral de calibração?

**Na construção por pares adjacentes, o mínimo é 6n + 4 passos na folga do horizonte quando os nós podem variar. Com nós constantes, sobe para 6n + 10.** Os dois mínimos valem tanto para a origem conhecida como para a origem oculta. Uma única política suporta todos os desvios de −Δ/4 a +Δ/4, inclusive, e continua a precisar de todas as m = n + 2 janelas disponíveis para medir duas.

A [ronda 10](../../round10/LIMEN/README.md) atingia o objetivo com 3n + 6 passos na calibração nominal, mas perdia-o com qualquer desvio negativo pequeno. Para H = 5,01 s, n = 6 e m = 8, o novo desenho usa 40 passos nos últimos 0,01 s, contra 46 com nós constantes. A resolução correspondente é Δ = 1/4000 s com nós variáveis. A tolerância de ±62,5 µs é uma condição do modelo.

## Domínio da minimização

O [desenho prévio](DESIGN.md) mantém H = n − 1 + 1/d segundos, n ≥ 1 e d inteiro positivo. Em unidades de Δ = 1/(dk) s, uma célula mede Q = dk passos e o horizonte mede (n − 1)Q + k. A grelha restringe os tempos programados. A residência continua contínua. Um sensor com origem nominal inteira φ devolve a célula fechada de índice j entre φ + s + jQ e φ + s + (j+1)Q, com o mesmo s nas duas consultas.

A primeira janela X mede A. As outras n + 1 janelas Y medem B e prefixos de n intervalos finais inteiramente ocupados. As residências de A e B são a + x e b + z, com 0 ≤ x ≤ W e 0 ≤ z ≤ Z. A duração da cauda é T. Os mínimos a e b são múltiplos de meio passo, pela [geometria da faixa](../../../P6/Lab/math/Residence.md) com velocidade máxima 2 e nós na grelha de amplitudes 3 + pΔ, p inteiro não negativo. As durações de A e B são a + W e b + Z.

O limite inferior refere-se à família com estas propriedades da construção anterior.

- X tem n fronteiras interiores em todo o intervalo de erro. Na origem nominal são xᵢ = φ − a + (i − 1)Q para i de 1 a n. Definimos x₀ = 0 e xₙ₊₁ = W.
- Cada Y tem um único corte interior em z, sem mudança de período entre prefixos. Na ordem crescente são c₀ a cₙ, com cₙ = φ − b e c₀ = φ − b − T. Os cortes e as fronteiras interiores deslocam-se por s.
- Os limiares físicos são inteiros em passos. Subtraindo a + b + T, escrevemos tᵢ = xᵢ + rᵢ com r₀ > 0. Cada célula i de X tem de separar os limiares adjacentes tᵢ e tᵢ₊₁ por um corte distinto cᵢ, na mesma ordem para todo s. O lado inferior deve excluir o limiar superior e o lado superior deve garantir o inferior.

Não se exige que toda instância possível de LIMEN tenha esta estrutura. Em particular, o limite não exclui outros catálogos, mudanças de período ou mecanismos que atribuam vários pares à mesma janela.

## Porque são precisos dois passos entre cortes

Na célula i de X, o lado superior do corte deve começar em total normalizado pelo menos tᵢ. Para i interior o pior deslocamento reduz o início da célula e o corte em 1/4 cada. Portanto cᵢ − rᵢ ≥ 1/2 para i ≥ 1. Para i = 0 basta c₀ − r₀ ≥ 1/4. Simetricamente o lado inferior do corte anterior tem de terminar estritamente abaixo de tᵢ, logo rᵢ − cᵢ₋₁ > 1/2 para 1 ≤ i ≤ n. A desigualdade é estrita porque a afirmação é «total ≥ limiar».

Para i interior, rᵢ e todos os cortes diferem por inteiros. De facto, rᵢ é um limiar físico inteiro menos b, T, φ e um múltiplo de Q. Cada diferença positiva acima vale pelo menos um passo. Assim **cᵢ − cᵢ₋₁ ≥ 2**. A diferença é a duração de um intervalo terminal. Caudas de um passo não suportam a tolerância nesta construção, mesmo revelando a origem. Seguem T ≥ 2n e cₙ ≥ c₀ + 2n.

Como r₀ ≥ 1/2 e c₀ é múltiplo de meio passo, c₀ ≥ 1. A última largura nominal w = W − xₙ é inteira e tem de ser positiva. Também Z − cₙ é inteiro positivo. Somando as durações,

    k = cₙ + 2b + w + Z + T ≥ 6n + 4.

Com nós constantes, os intervalos terminais de pelo menos dois passos só podem ficar inteiramente na faixa se a distância à fronteira mais próxima for pelo menos dois passos em unidades de velocidade normalizadas. Assim b ≥ 2 e a = b é inteiro. Agora r₀ ≥ 1 e c₀ ≥ 2, dando k ≥ 6n + 10.

## Duas construções que atingem os limites

| Parâmetro em passos | Nós variáveis | Nós constantes |
|---|---:|---:|
| k | 6n + 4 | 6n + 10 |
| a, b | ½ e 0 | 2 e 2 |
| c₀ | 1 | 2 |
| φ | 2n + 1 | 2n + 4 |
| Z | 2n + 2 | 2n + 3 |
| r₀ | ½ | 1 |

Usar a faixa [3,6]. Nos nós variáveis, os coeficientes p são 1, 0, 0, seguindo-se n valores alternados 4, 0, 4, 0, … Nos constantes, todos são 2. Cada intervalo terminal dura dois passos. A inclinação das caudas alternadas satura o limite de velocidade. B dura b + Z e A recebe o resto. Em ambas as construções w = 1. Fixar cᵢ = c₀ + 2i, rᵢ = cᵢ − 1 para 1 ≤ i ≤ n e rₙ₊₁ = Z. O último limiar coincide com H.

**Garantia sem revelar s.** Começar por X. Na célula i, cujo índice instrumental é i − 1, medir o corte cᵢ, ou seja, B com os primeiros n − i intervalos terminais. No lado inferior, mesmo com s = 1/4, o total fica abaixo de tᵢ₊₁. No superior, mesmo com s = −1/4, o total é pelo menos tᵢ. Assim, ao reunir todas as origens compatíveis, só um limiar pode continuar indecidível em cada folha.

**Necessidade do catálogo.** Na origem nominal, na célula i de X só um corte em [rᵢ, rᵢ₊₁) separa o par. Apenas cᵢ serve. Cada dupla X,Y falha noutra célula. Se Y for medida primeiro, tome a resposta que participa nessa falha. Prosseguir com X falha. Com outro Y, x continua livre. Duas respostas inferiores permitem totais de 0 a pelo menos W + c₀ ≥ t₁. Duas superiores admitem todo [Z,W + Z], que atravessa tₙ e tₙ₊₁. Assim nenhuma política nominal dispensa uma janela. Como s = 0 pertence à banda, este argumento vale para qualquer catálogo comum escolhido antes da calibração. Uma garantia de zero indecisões é impossível porque o último limiar é atingido e há totais arbitrariamente próximos por baixo nas mesmas folhas fechadas.

## Origem conhecida, oculta e controlos

Os testes combinaram n de 1 a 6 e d em {1, 2, 100}. Em cada caso reotimizámos a ordem, as continuações e o catálogo mínimo. Com origem conhecida, o catálogo é comum, mas a política pode depender de s. Com origem oculta, reunimos os extremos de cada par de respostas compatíveis antes de decidir e usámos uma única política.

| Família | k | Indecisões máximas, conhecida / oculta | Catálogo mínimo, conhecida / oculta |
|---|---:|---:|---:|
| Alinhada anterior | 3n + 6 | 2 / 2 | 2 / 2 |
| Variável com um passo retirado a A | 6n + 3 | 2 / 2 | 2 / 2 |
| Variável | 6n + 4 | 1 / 1 | m / m |
| Constante | 6n + 10 | 1 / 1 | m / m |

O controlo curto tem w = 0. Recupera o custo um para s negativo, mas perde-o em zero e no lado positivo. A construção anterior tem o comportamento inverso em torno de zero, incluindo o ponto nominal no lado favorável. Nos dois desenhos robustos, mesmo permitindo escolher o catálogo após conhecer s, os 18 casos mantiveram m opções em toda a banda. Para n = 1 e s negativo, começar pela janela Y de maior corte também é ótimo. Esta liberdade na ordem não reduz o catálogo.

## Reprodução e alcance

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py`. Fora do repositório, acrescentar `--root` com a raiz de TraceCheck ao primeiro comando. Apenas biblioteca padrão, sem rede. A entrada de controlo é a [tabela de calibração](../../round10/LIMEN/phase.csv) da revisão e9c8b88.

[Instâncias](instances.csv) regista tempos e limiares físicos em passos e coeficientes p dos nós. Nos [504 resultados](results.csv), os inteiros de −2 a 2 representam s em oitavos de passo. A coluna roots segue X, Y₁, …, Yₙ₊₁. Em known, os cinco blocos seguem a ordem crescente de s. A coluna removed reotimiza após cada remoção.

A enumeração é exata no contínuo. As folhas têm extremos afins por partes com ordenadas múltiplas de meio passo e declives inteiros de módulo até dois. As mudanças de célula surgem quando uma fronteira móvel toca um extremo fixo. Dois cortes de Y deslocam-se em paralelo. Os cruzamentos dos totais com limiares inteiros só podem ocorrer em múltiplos de 1/4 de passo. Os cinco pontos incluem ambas as extremidades, zero e um representante de cada intervalo aberto. Os extremos usados na união são atingidos nos seus limites fechados.

Duas execuções de cerca de 0,13 s de CPU produziram tabelas idênticas. O teste independente usou caminhos mínimos entre prefixos em dezasseis avos de passo e procura direta dos subconjuntos, em cerca de 2,39 s de CPU. Nenhuma reserva foi gerada ou consultada.

O resultado caracteriza o custo da separação ordenada de pares. O próximo teste é permitir que a mesma resposta de X mude de continuação com a origem conhecida e procurar catálogos que usem essa mudança para dispensar o espaçamento de dois passos.
