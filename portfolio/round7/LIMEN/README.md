# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Quando basta um bit de calibração?

**Nas três regiões reunidas, um bit recupera a terceira decisão em cinco se o agente escolher o corte depois de receber o primeiro índice e conhecer a origem exata no veredito.** Um corte global garante apenas duas decisões. Sem a revelação final, ambos os cortes garantem duas. Em qualquer união de duas regiões, um corte global basta mesmo sem revelação posterior.

A [sexta ronda](../../round6/LIMEN/README.md) mostrou que revelar a calibração entre as medições permite começar por D ou BC. Com uma comparação ordenada, **só BC** mantém a garantia de três decisões em E ∪ M ∪ R. O momento da pergunta altera qual janela convém medir primeiro.

## Protocolo e resultados

Mantivemos os [dois exemplos físicos](../../round4/LIMEN/README.md), os cinco limiares e duas consultas distintas de custo unitário. A origem δ permanece constante. A resposta i significa residência em [i + δ, i + δ + 1] s. Entre consultas o sensor devolve 1 se δ < c e 0 se δ ≥ c. O agente escolhe a primeira janela antes de receber o bit. O corte global é comum a todos os primeiros índices. O corte condicionado pode depender desse índice. Ambas as políticas usam o índice e o bit para escolher a segunda janela. A revelação final, quando disponível, ocorre depois das duas medições.

No exemplo de quatro intervalos, as regiões em segundos são E para 0,225 ≤ δ < 0,35, M para 0,45 ≤ δ < 0,525 e R para 0,75 ≤ δ < 0,875. A tabela mostra **decisões garantidas em cinco**. Os [dados](results.csv) usam a quantidade complementar, indecisões máximas após otimização. As colunas sem bit e com revelação intermédia exata recuperam os controlos da sexta ronda.

| Origens possíveis | Sem bit | Global, sem final | Condicionado, sem final | Global, com final | Condicionado, com final | Exata entre consultas |
|---|---:|---:|---:|---:|---:|---:|
| E, M ou R isoladamente | 3 | 3 | 3 | 3 | 3 | 3 |
| E ∪ M | 2 | 3 | 3 | 3 | 3 | 3 |
| E ∪ R | 2 | 3 | 3 | 3 | 3 | 3 |
| M ∪ R | 2 | 3 | 3 | 3 | 3 | 3 |
| E ∪ M ∪ R | 2 | 2 | 2 | 2 | 3 | 3 |
| Apenas 0,25 e 0,80 s | 2 | 3 | 3 | 3 | 3 | 3 |
| Período inteiro [0, 1) | 2 | 2 | 2 | 2 | 2 | 2 |

Sem bit, revelar δ no fim não altera estes ótimos. No exemplo de três intervalos, todos os protocolos garantem quatro decisões na região 0,5 ≤ δ < 0,75 e três no período inteiro.

## Política e fronteiras exatas

Medir BC primeiro. Com δ disponível no veredito, a política seguinte atinge o ótimo em E ∪ M ∪ R.

| Índice de BC | Cortes admissíveis em segundos | Bit 1 | Bit 0 |
|---|---|---|---|
| 0 | 0,35 ≤ c ≤ 0,45 | D | CD |
| 1 | 0,525 ≤ c ≤ 0,75 | D | CD |
| −1 ou 2 | Qualquer | CD | CD |

No índice 0, a continuação tem de distinguir E das restantes regiões. No índice 1, tem de distinguir R das restantes. Os dois intervalos de cortes são disjuntos. Os extremos estão incluídos porque o limite superior da região à esquerda é excluído e a igualdade pertence ao bit 0. Por exemplo, usar 0,4 e 0,6 s, respetivamente. Nos outros índices o bit é dispensável.

Começar por D também falha com o corte condicionado. No índice 0, E e R exigem BC e M exige CD. Um único corte não isola a região central. CD como primeira janela já falhava com a origem exata entre medições. Sem revelação final, a [obstrução de três símbolos](../../round6/LIMEN/README.md) aplica-se mesmo a códigos binários sem restrição de ordem. A escolha correta da segunda janela pode deixar vereditos incompatíveis entre origens que receberam o mesmo bit.

Para as uniões EM, ER e MR, os cortes globais ótimos são respetivamente 0,35 ≤ c ≤ 0,45, 0,35 ≤ c ≤ 0,75 e 0,525 ≤ c ≤ 0,75 s. Para as duas origens pontuais, a condição é 0,25 < c ≤ 0,80 s.

## Critério de existência

Fixar a primeira janela x, o índice i e um limite k de indecisões. Para cada lado do corte, procurar uma segunda janela que respeite k para todas as respostas possíveis nesse lado. Com revelação final, tomar o máximo dos custos por origem compatível. Sem ela, reunir primeiro os valores de verdade possíveis por afirmação e resposta conjunta, mantendo a mesma origem nas duas medições. Um lado impossível não restringe a escolha.

Ao aumentar c, o lado δ < c só ganha origens e o custo ótimo desse lado não pode diminuir. No lado oposto não pode aumentar. Portanto, os cortes viáveis para i formam um intervalo, possivelmente vazio. Para o protocolo condicionado basta que cada índice viável tenha intervalo não vazio. Para o global é necessária e suficiente uma interseção comum. A necessidade decorre das respostas adversariais de cada ramo. A suficiência segue escolhendo uma continuação admissível por lado e índice. Finalmente, minimizar k sobre as primeiras janelas.

## Verificação e alcance

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py`. Fora do repositório, acrescentar `--root` com a raiz de TraceCheck aos dois comandos. A revisão c6c8e6d fornece os [extremos físicos](../../round4/LIMEN/run.py), a [união de vereditos](../../round5/LIMEN/run.py) e os [controlos](../../round6/LIMEN/regions.csv).

A [partição exata](../../round5/LIMEN/README.md) preserva as possibilidades de resposta e veredito entre pontos k/40 s. Um corte interior divide essa parte entre os dois bits e ambos herdam as mesmas possibilidades. Assim, 41 pontos de corte e 40 intervalos abertos cobrem o contínuo de 0 a 1 s. Em [cuts.csv](cuts.csv) e [policies.json](policies.json), o código 2k indica k/40 s e 2k+1 representa todo o intervalo aberto seguinte. O símbolo `-` indica um ramo impossível.

O segundo método recalculou as folhas por Floyd–Warshall e enumerou os quatro pares de continuações por índice e corte. Confirmou os 5 346 custos globais por primeira janela, as fronteiras condicionadas e as políticas. Duas execuções em CPython 3.12.12 consumiram 0,30 e 0,45 s de CPU com dados idênticos. Os testes consumiram cerca de 2,7 s. Não foram geradas nem consultadas reservas.

O ganho exige uma pergunta adaptada à leitura e, neste protocolo, informação posterior para decidir. O resultado limita-se aos sinais e conjuntos de origens estudados. O próximo teste é substituir a revelação final exata por um segundo bit ordenado, solicitado apenas quando restam vereditos incompatíveis, e medir quantos ramos o exigem.
