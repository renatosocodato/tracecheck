# LIMEN — Limits of Inference from Measurements at Exact Nodes

## Quanto vale adiar a pergunta de calibração?

**As árvores de 26 e 29 ramos têm o mesmo custo máximo por execução.** Todas garantem três decisões em cinco e podem exigir uma pergunta intermédia e outra final na mesma execução. A escolha pelo custo médio depende da frequência com que o agente precisaria da pergunta final depois de receber o índice 2 na janela BC. A contagem de ramos não determina essa frequência.

O [desenho](DESIGN.md) parte das [políticas da oitava ronda](../../round8/LIMEN/README.md). Mantivemos o sinal de quatro intervalos com duração de 1, 1, 2 e 3 s, nós 3, 3, 3, 3 e 4, faixa fechada [3,6] e velocidade máxima 2. Os cinco limiares são 1,15, 2,45, 3,75, 5,05 e 6,35 s. A origem δ é comum às duas consultas e pertence a E (0,225 ≤ δ < 0,35), M (0,45 ≤ δ < 0,525) ou R (0,75 ≤ δ < 0,875), em segundos. A leitura i representa a célula fechada [i + δ, i + δ + 1] s. Cada bit responde se δ está abaixo de um corte. Não há revelação exata.

## Três políticas bastam para descrever a fronteira

Sejam a e b os custos não negativos de perguntar entre as consultas e no fim, respetivamente. As duas medições têm o mesmo custo em todas as políticas e ficam fora da soma. Uma comparação constante pode ser omitida. Não cobramos armazenamento, seleção da janela ou troca de instrumento.

Todas começam por BC. Se i = −1, medir D sem perguntar. Nos índices 0 e 1, perguntar se δ está abaixo de 0,40 e 0,60 s, respetivamente. Medir D se sim e CD se não. Perguntar no fim apenas nos dois ramos obrigatórios da ronda 8, com o outro corte. A escolha económica só ocorre em **i = 2**.

| Política | Ação quando BC = 2 | Custo nesse caso |
|---|---|---|
| 29 | Perguntar se δ < 0,40 s e medir D | a |
| 26D | Medir D e perguntar se δ < 0,40 s apenas se D devolver 1 | b se ativada, zero caso contrário |
| 26CD | Medir CD e perguntar se δ < 0,40 s apenas se CD devolver 3 | b se ativada, zero caso contrário |

A segunda árvore de 26 ramos surgiu ao recuperar as opções locais. As [676 opções](options.csv) incluem 324 para i = 2. Destas, 204 fazem uma comparação intermédia não constante e custam pelo menos a, valor atingido por 29. As restantes 120 dividem-se em 60 por janela, incluindo empates e escolhas inacessíveis. Sem pergunta intermédia informativa, cada janela obriga exatamente ao pedido indicado na tabela. Para i = −1 existe uma continuação gratuita. Para i = 0 e 1 as escolhas relevantes são forçadas pela garantia. Isto exclui uma política determinista mais barata no mesmo protocolo. Uma continuação com custo idêntico pode diferir nos vereditos individuais.

## Custo médio para qualquer lei comum de frequências

Seja e a probabilidade de i = 0 ou 1 e l a probabilidade total dos dois pedidos finais obrigatórios nesses índices. Seja p a probabilidade de i = 2. Condicionadas a i = 2, sejam qD a probabilidade de D devolver 1 e qCD a de CD devolver 3. As frequências referem-se à mesma população de trajetórias e calibrações. Em fronteiras comuns é preciso especificar também a regra de resposta do sensor. Não se pressupõe independência.

    C29   = ae + bl + pa
    C26D  = ae + bl + pb qD
    C26CD = ae + bl + pb qCD
    Cótimo = ae + bl + p min(a, b qD, b qCD)

Se p = 0, as políticas empatam. Para p e b positivos, **29 minimiza o custo quando a/b ≤ min(qD, qCD)**. Acima desse ponto, escolher a janela com menor frequência condicional de pedido. Na igualdade há empate. Se b = 0, adiar nunca aumenta o custo. Sem informação sobre qD e qCD, a ≥ b favorece fracamente o adiamento. Entre zero e um, o preço relativo por si só não resolve a escolha.

## Pior caso e custo de escolher a política errada

O máximo é **a + b** para as três políticas. O limite é atingido, por exemplo, com δ = 0,30 s e residências B = 0,25 s, C = 1,25 s e D = 2,75 s. BC devolve 1, o agente pergunta entre consultas e D devolve 2, exigindo o bit final. Este ramo é obrigatório.

Outro critério compara cada política com a mais barata das três para o mesmo estado físico, conhecido apenas depois da escolha. O arrependimento máximo é **a para 29 e b para cada árvore de 26 ramos**. Em i = 2, basta existir um estado sem pedido tardio para atingir a no primeiro caso. Para atingir b no segundo, uma janela tem de exigir a pergunta e a outra dispensá-la. Os [dois exemplos construídos](witnesses.csv) satisfazem essa condição. Com δ = 0,30 s, B = 0,85 s e C = 1,60 s, D = 1,40 s ativa apenas 26D e D = 2,40 s ativa apenas 26CD. Assim, minimizar o arrependimento máximo entre políticas deterministas favorece 29 se a < b e o adiamento se a > b. Esta comparação usa respostas potenciais de ambas as janelas e não atribui ao agente acesso antecipado a elas.

## Frequências sintéticas e limite da malha

Os [120 estados](states.csv) combinam equiprovavelmente três origens (0,30, 0,48 e 0,80 s) e pontos médios de células de 0,5 s para B, C e D nos intervalos admissíveis [0,1], [0,2] e [0,5 s, 3 s]. A pode ser zero. Cada residência é realizável pela [construção de excursões](../../../P6/Lab/math/Residence.md). Não há empates instrumentais nesta malha.

Apenas dez estados têm i = 2. Quatro ativam ambas as árvores tardias e seis dispensam as duas perguntas. O empate entre 26D e 26CD nestes exemplos decorre do suporte escolhido. A verificação inicial exigia incorretamente as quatro combinações de pedidos na malha. Os dois exemplos posteriores demonstram por que não se pode generalizar o empate e não entram nas médias.

Em todos os cenários e = 7/8, l = 7/60 e p = 1/12. Reponderámos apenas os dez estados com i = 2, preservando a sua massa total. Os custos abaixo usam a = 1/2 e b = 1.

| Peso relativo dos pedidos D | qD = qCD e preço de empate | Média 29 | Média 26D ou 26CD | Menor custo |
|---|---:|---:|---:|---|
| Igual | 2/5 | 143/240 | 47/80 | Adiar |
| Quádruplo | 8/11 | 143/240 | 541/880 | Perguntar entre consultas |
| Um quarto | 1/7 | 143/240 | 317/560 | Adiar |

São cenários de cálculo. A frequência de utilização real permanece desconhecida. Mantivemos a garantia no domínio contínuo, incluindo estados que recebem peso zero nestes cenários.

## Reprodução e próximo teste

Executar `python3.12 -B run.py` e `python3.12 -B test_limen.py` nesta pasta. Fora do repositório, acrescentar `--root` com a raiz de TraceCheck aos dois comandos. Apenas biblioteca padrão, sem rede. A revisão dd7da41 fornece as [opções anteriores](../../round8/LIMEN/branches.csv) e os testes das rondas 5 e 8.

[Frontier.csv](frontier.csv) contém as frequências exatas, com u = p qD e v = p qCD. [Prices.csv](prices.csv) contém os preços relativos, as médias com b = 1 e os limites de pior caso. Os tempos dos estados e testemunhas estão em centésimos de segundo. Duas execuções finais consumiram cerca de 0,05 s de CPU cada e produziram dados idênticos. Os testes independentes recalcularam as leituras por inclusão nas células, os preços por frações e a necessidade dos pedidos por caminhos mínimos em cerca de 0,88 s de CPU.

O próximo discriminador é medir D e CD em registos emparelhados com BC = 2 e calibração comum. Estimar as frequências discordantes por registo independente e comparar o menor q com o preço relativo observado. Sem essa medição, nenhuma das duas janelas tardias tem vantagem média estabelecida.
