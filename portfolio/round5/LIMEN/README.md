# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Quanto vale conhecer a origem do sensor?

**Nos dois exemplos, se as origens possíveis formarem um intervalo em [0, 1) s, uma única política sem acesso à origem iguala a garantia de quem a conhece antes da primeira medição.** A igualdade compara os piores casos no mesmo intervalo. A política pode perder decisões numa origem específica.

Com quatro intervalos de sinal, a conclusão muda quando a calibração admite duas regiões separadas. Se a origem puder ser 0,25 ou 0,8 s, conhecê-la antes de medir garante três das cinco decisões. Ocultá-la deixa apenas duas garantidas. Revelá-la após as duas consultas também deixa duas. Neste caso, a informação adicional permite escolher as janelas certas.

## O que o agente observa

Mantivemos os [dois exemplos anteriores](../../round4/LIMEN/README.md), incluindo nós, limiares físicos, catálogo e duas consultas distintas de custo unitário. A origem δ é constante nas duas consultas. O agente conhece o conjunto admissível H e recebe o índice inteiro i quando a residência na janela pertence a [i + δ, i + δ + 1] s. Ambas as respostas são permitidas nas fronteiras. Fixámos a convenção δ em [0, 1) s, com os próprios índices observáveis. Um intervalo que atravesse a mudança de numeração exige tratar a união dos dois segmentos.

Para cada par de índices e janelas, reunimos os valores de verdade possíveis de cada afirmação D ≥ τ. Uma origem contribui apenas quando ambas as respostas são compatíveis com a mesma trajetória nessa origem. Para extremos atingíveis L e U, a rejeição é possível se L < τ e a aceitação se U ≥ τ. A união das duas possibilidades obriga a adiar. Assim se preservam também fronteiras abertas e conjuntos desconexos, sem presumir que um supremo é atingido. O agente pode adaptar a segunda janela ao primeiro índice.

Comparamos o número máximo de indecisões após otimização de uma dupla fixa F ou de uma árvore adaptativa A, em três condições.

- **Conhecida.** Otimizar em cada δ e tomar o pior resultado em H.
- **Revelada no fim.** Escolher uma política comum e, por folha, tomar o máximo de indecisões entre origens compatíveis. O agente já conhece δ ao emitir os vereditos.
- **Oculta.** Escolher uma política comum e contar indecisões após a união por folha. Esta operação pode dar um custo maior que o máximo anterior.

No exemplo de três intervalos, AB = 1 e BC = −1 implicam residência total 1 + δ. De facto, A ≤ 1 e B + C ≤ δ, enquanto A + B ≥ 1 + δ. A afirmação D ≥ 1,5 s fica decidida se o agente souber δ, mas depende de qual lado de 0,5 s contém a origem real. Com o período inteiro oculto, **9 de 90 folhas** no primeiro exemplo e **7 de 73 folhas** no segundo têm mais indecisões do que com revelação final, considerando todas as duplas. A igualdade global resulta da escolha de política e do pior ramo.

## Políticas robustas e regiões de calibração

Cada intervalo da tabela inclui o extremo esquerdo e exclui o direito. Os custos F e A valem para a região completa com origem oculta. As instruções são suficientes em toda a região. As letras identificam os intervalos consecutivos, e duas letras indicam a soma das residências.

| Exemplo | Região H em segundos | F | A | Política que atinge A |
|---|---|---:|---:|---|
| 3 | Todo o período | 2 | 2 | AB e BC |
| 3 | 0,5 ≤ δ < 0,75 | 2 | 1 | AB primeiro. Consultar C nos índices 1 e 2, BC nos restantes |
| 4 | Todo o período | 3 | 3 | BC e CD |
| 4 | E, 0,225 ≤ δ < 0,35 | 2 | 2 | D e BC |
| 4 | M, 0,45 ≤ δ < 0,525 | 3 | 2 | D primeiro. Consultar CD no índice 0, BC nos restantes |
| 4 | R, 0,75 ≤ δ < 0,875 | 2 | 2 | BC e CD |

Para uma banda fechada centrada em 0,5 s, a vantagem adaptativa no primeiro exemplo desaparece com qualquer raio positivo. No segundo persiste para raios inferiores a 0,025 s. Centrar a primeira banda em 2/3 s permite raios inferiores a 1/12 s. Estas fronteiras referem-se à incerteza de calibração com limiares fixos.

## Uma caracterização para qualquer conjunto não vazio H

No primeiro exemplo, A = 1 exatamente quando H está contido na região de ganho. Fora dessa condição A = 2, e F = 2 sempre. No segundo, com origem oculta ou revelada no fim, A = 2 exatamente quando H está contido numa única região E, M ou R. Para F = 2 é preciso ficar em E ou em R. Nos restantes casos o custo é 3.

**Prova.** Restringir H nunca piora a garantia. As políticas da tabela dão os limites superiores. As origens individuais da quarta ronda dão os inferiores sempre que H contém uma origem fora das regiões favoráveis. Resta excluir uma política comum que mantenha o custo 2 entre regiões separadas.

Para isso dividimos o período em 40 pontos k/40 e 40 intervalos abertos consecutivos. Esta divisão é exata para os vereditos. Pela [prova paramétrica](../../round4/LIMEN/README.md), a viabilidade depende dos ciclos e os extremos de caminhos afins com declives inteiros de módulo até 2 e ordenadas em meios segundos. Para comparar um extremo com um limiar basta comparar cada caminho com esse limiar. Os limiares são múltiplos de 1/20 s. Assim, todos os cruzamentos relevantes estão na malha de 1/40 s, mesmo quando muda o caminho ótimo no interior.

E, M e R contêm respetivamente 10, 6 e 10 partes. Para cada par de partes em regiões diferentes, a enumeração de todas as árvores dá A = 3 mesmo com revelação final. São 60 + 100 + 60 = 220 pares. Qualquer H que atravesse duas dessas regiões contém um desses pares de origens. O limite inferior segue por inclusão. Para H conexo, atravessar duas regiões já inclui uma origem com custo 3 conhecido. Para H desconexo e contido na união das três, conhecer δ antecipadamente mantém A = 2. A diferença é de uma decisão garantida.

## Reprodução e limites

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py`. Fora do repositório, fornecer `--root` com a raiz de TraceCheck ao primeiro comando. O cálculo reutiliza o [modelo paramétrico](../../round4/LIMEN/run.py) da revisão 32f850f. O teste independente reconstrói os extremos por Floyd–Warshall e enumera as políticas para as origens individuais, regiões máximas e 220 pares discriminantes. A primeira versão do teste duplicou o deslocamento dos índices de malha. Após corrigir a escala para 1/80 s, todas as verificações passaram.

- [Intervalos](intervals.csv) cobre as 6 480 combinações de primeira e última parte nos dois exemplos. [Pares](two_strata.csv) cobre 6 320 uniões de duas partes. Índices pares 2k representam k/40 s, ímpares 2k+1 o intervalo aberto seguinte. As contagens são combinatórias.
- [Bandas](bands.csv) e [políticas](policies.json) usam unidades de 1/480 s. As linhas abertas representam o ponto médio entre raios críticos consecutivos. A banda é intersectada com [0, 1).
- [Certificados](examples.json) inclui as regiões máximas e as uniões exploratórias. Cada folha indica janelas, índices, cinco vereditos por ordem crescente de limiar (Y, N ou ?) e custo com revelação final. As políticas indicam a continuação ótima para cada primeira janela e resposta.

Duas execuções finais em CPython 3.12.12 consumiram 6,41 e 6,36 s de CPU, com dados idênticos byte a byte. O teste independente consumiu cerca de 0,54 s. A análise das uniões desconexas foi motivada pela igualdade nos intervalos. Nenhuma reserva foi gerada ou consultada.

A classificação vale para estes dois exemplos e para uma origem comum. O próximo discriminador é revelar a calibração entre as duas consultas nas uniões E com M, E com R e M com R. Isto separa a necessidade de escolher a primeira janela da possibilidade de corrigir a segunda.
