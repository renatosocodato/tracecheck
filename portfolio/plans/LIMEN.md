# LIMEN — Limits of Inference from Measurements at Exact Nodes

*Artificial Intelligence* · [Artigo 2 do TraceCheck](../README.md#p2) · Plano científico para publicação por subscrição

![Trajetórias de 6 e 16 segundos na faixa atravessam as mesmas sete observações.](figures/LIMEN.svg)

## Que observação permite decidir?

No [exemplo sintético](../../P6/Final/Resultados.md#o-que-se-pode-reconstruir-entre-amostras), sete observações exatas ao longo de 19 s, uma faixa fechada [3,6] e velocidade máxima de duas unidades por segundo admitem qualquer duração de residência entre 3 e 16 s. Duas trajetórias construídas passam ambas 5 s no interior estrito. A permanência nas fronteiras explica a diferença entre os seus totais de 6 e 16 s. Os [limites atingíveis](../../P6/Lab/math/Residence.md) descrevem compatibilidade matemática. A trajetória física continua desconhecida.

A [prova existente](../../P6/Final/Theorem.md) permite substituir um patamar na fronteira por excursões triangulares exteriores entre consultas, preservando todas as respostas. Para sinais escalares contínuos com limite de velocidade, sem restrição de aceleração ou amplitude mínima das excursões, qualquer política pontual determinista finita pode conservar toda a ambiguidade no pior caso. Entre seis pontos médios, consultar aos 7,5 s reduz a largura em média 2,4 s sob amplitudes viáveis equiprováveis. Estas distribuições marginais hipotéticas não especificam um processo temporal conjunto.

Um integrador ideal com erro máximo de 0,5 s entre 5 e 10 s reduz a largura local de 4 para, no máximo, 1 s. Globalmente restam até 10 dos 13 s iniciais. Para intervalos independentes, custos iguais e uma leitura por intervalo, já se conhece a solução ótima para a largura. Basta ordenar os ganhos positivos de cada intervalo, descontando o dobro do erro.

## Hipóteses e primeira comparação

Uma leitura atribui a indeterminação à resolução temporal. Outra identifica a informação perdida quando o sensor regista apenas amplitude. A hipótese mais radical questiona o próprio objetivo do planeamento. Um agente pode reconstruir melhor a duração e decidir menos afirmações se concentrar a precisão longe dos limiares relevantes.

Fixar a afirmação “duração total D ≥ τ”. Para extremos atingíveis L e U, aceitar quando L ≥ τ, rejeitar quando U < τ e, nos restantes casos, devolver duas trajetórias compatíveis com vereditos opostos. Separar leituras incompatíveis de indeterminação. Verificar cada certificado por integração independente, declives e reprodução das leituras.

**Primeiro teste proposto.** Em três intervalos, a custo integrado unitário e ε de 0,5 s, comparar todas as políticas com duas consultas entre janelas individuais e pares adjacentes. Procurar uma inversão estrita entre largura máxima residual e número máximo de limiares indecidíveis, usando os mesmos cinco limiares por instância. Se existir, publicar o menor exemplo e otimizar diretamente a decisão. Se houver apenas empates, testar se a decisão serve de desempate. Se a ordenação coincidir, procurar uma condição de equivalência antes de ampliar a experiência. Uma busca finita sem inversões deixa a equivalência geral em aberto.

## Resultado formal a procurar

Representar as durações por intervalo como coordenadas de uma caixa delimitada pelos extremos já demonstrados. Uma consulta integrada sobre intervalos consecutivos inteiros restringe a soma correspondente. Propor um sensor que devolva o índice de uma célula fechada de largura 2ε numa grelha fixa, admitindo ambos os índices nas fronteiras comuns. Ancorar a grelha em zero e enumerar apenas células compatíveis. Para ε zero, tratar a leitura exata separadamente. A quantização altera o modelo de observação e permite enumerar respostas.

**H1.** A sobreposição pode tornar subótima a escolha pelo maior ganho imediato. **H2.** A adaptação às respostas pode reduzir o pior número de limiares indecidíveis face ao melhor conjunto fixo de igual custo. Para cada hipótese, exigir uma instância com diferença de pelo menos um limiar contra o melhor desempate rival. Uma construção geral que iguale o ótimo refutaria a respetiva hipótese e permitiria simplificar o agente.

Calcular extremos da soma por programação linear racional. Procurar um limite inferior mediante respostas adversariais compatíveis e construir uma política que o atinja por recursão sobre orçamento e restrições acumuladas. Confrontar a construção com recuperação ótima de funções Lipschitz e planeamento minimax. A recorrência genérica, por si só, não justifica prioridade. Se a solução se reduzir ao caso conhecido sem resultado estrutural adicional, integrar a prova no artigo 1.

## Experiência sintética proposta

- **Unidade independente.** Gerar 300 famílias independentes de nós e trajetórias lineares por troços admissíveis, com três a seis intervalos. Sortear o número de intervalos uniformemente, durações inteiras de 1 a 5 s e amplitudes inteiras de 2 a 7 em cada nó e ponto médio, uniformes entre as opções compatíveis com o limite de velocidade desde a leitura anterior. Usar a faixa e velocidade do exemplo. Conservar casos de largura nula como controlos separados. Reservar 60 para desenvolvimento e 240 inéditas para teste. Manter juntas todas as variantes de uma família. Fixar gerador, sementes separadas, exclusões, desempates, código e análise antes de abrir o teste. Sem famílias independentes intactas, limitar a análise à exploração.
- **Orçamento.** Cruzar limites de 2 e 4 créditos, custo pontual de 1, custo integrado de 1, 2 ou 4 e ε de 0,1 ou 0,5 s. Permitir uma leitura por janela. Fixar τ em 10, 30, 50, 70 e 90% da largura inicial acima de L. Usar apenas janelas simples e pares adjacentes. Limitar preparação, seleção e avaliação a 100 horas de CPU e 16 GiB de memória. Registar tempos, falhas e instâncias sem solução certificada.
- **Comparadores.** Confrontar política adaptativa minimax, melhor conjunto fixo exaustivo, escolha gulosa pelo maior número garantido de decisões adicionais e minimização minimax da largura com o mesmo catálogo integrado. Comparar separadamente grelha pontual uniforme e subdivisão adaptativa do intervalo mais incerto. Controlar velocidade nula, τ igual aos extremos, patamar com excursões ocultas e integração exata de todos os intervalos com orçamento suficiente.
- **Estimativa.** Medir a diferença emparelhada na fração garantida de limiares resolvidos entre adaptação e melhor conjunto fixo. Dar peso igual às famílias e apresentar cada combinação de custo e erro, largura residual em segundos e margem D−τ nas trajetórias geradas. Usar 10 000 reamostragens de famílias para intervalos de 95% e retirar uma família de cada vez. Delimitar o efeito das falhas pelas diferenças extremas possíveis. Por regime, se todo o intervalo superar cinco pontos percentuais, considerar útil a adaptação. Se ficar abaixo dessa margem, abandonar essa magnitude de ganho. Se atravessar a margem, deixar a utilidade prática em aberto. Distinguir esta média de uma prova de existência, que exige apenas uma instância certificada. Um certificado falso invalida a política nesse domínio.

## Figuras e âmbito

1. **Indistinguibilidade.** A, amplitude versus tempo com nós comuns. B, residência acumulada versus tempo nas duas trajetórias.
2. **Planeamento.** A, janelas sobre os intervalos. B, árvore de respostas com custo e limites em cada ramo. C, largura residual versus limiares resolvidos.
3. **Valor da informação.** A, custo relativo versus ε, com ganho garantido em cor. B, diferença emparelhada e intervalo por regime. C, resolução versus margem ao limiar.

LIMEN fixa a regra de residência. O artigo 1 compara cálculo e veredito, o 3 estuda seleção linguística, o 4 procura divergências em séries externas e o 5 avalia esclarecimento humano. O resultado procurado é uma garantia de decisão sob observações declaradas. A adequação física do sensor exigirá validação própria.
