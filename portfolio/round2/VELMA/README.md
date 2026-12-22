# VELMA · Produzir uma duração e julgar uma igualdade

![O erro das 32 durações passa a zero quando são dados os instantes de entrada e saída.](result.svg)

O Qwen2.5 7B Instruct reproduziu **4/4 durações explícitas** e acertou **0/32 durações a partir das séries**. Todas as respostas foram inteiros válidos. Nos mesmos quatro controlos, o [piloto](../../runs/pilot/README.md) rejeitou até as alegações verdadeiras em ambas as ordens. Conseguir devolver um número fornecido não assegurou um veredicto correto sobre a igualdade. Nas séries, retirar os candidatos e o menu não recuperou a duração.

## Comparação emparelhada

Usámos D01–D08, com duas irmãs por família, antes e depois de atrasar a saída 5 s. Cada série contém uma visita à faixa fechada. O texto inglês da série e a regra de retenção foram copiados do [gerador do piloto](../../runs/pilot/pilot.py). Nos controlos D01–D02 originais, o texto dava diretamente a duração. Pedimos apenas um inteiro em segundos, sem candidatos. A regra era fixa e não se pediu a sua identificação.

Uma resposta livre decide os dois valores por igualdade exata. Um par completo exige aceitar o verdadeiro e rejeitar o falso. Reconstituímos as escolhas diretas pelos [logits originais](../../runs/pilot/scores.jsonl), verificando cada identificador e hash do enunciado. A ordem 0 apresenta True primeiro e a ordem 1 apresenta False primeiro. Cada número livre é reutilizado nas duas comparações.

| Condição | Pares por ordem | Direto 0 | Direto 1 | Livre | Ganhos / perdas por ordem | Diferença em pontos percentuais |
|---|---:|---:|---:|---:|---:|---:|
| Série original | 16 | 0 | 0 | 0 | 0 / 0 | 0 |
| Saída +5 s | 16 | 0 | 0 | 0 | 0 / 0 | 0 |
| Duração explícita | 4 | 0 | 0 | 4 | 4 / 0 | +100 |

As diferenças mantêm-se ao omitir qualquer família. Há oito famílias de desenvolvimento e apenas duas nos controlos. A estabilidade resulta dos extremos observados e não mede a precisão em novas famílias.

## O que a pontuação binária oculta

Na [análise exploratória posterior](diagnostic.py), nenhum dos 32 números produzidos a partir das séries coincidiu sequer com o candidato falso. Converter os números em decisões reproduziu as 64 rejeições por ordem. Assim, nas séries, uma estimativa errada seguida de comparação exata e a simples rejeição de tudo são indistinguíveis pelos veredictos. Nos controlos, a mesma conversão concordou com apenas 4/8 decisões por ordem. O modelo pode copiar o número e ainda falhar a comparação ou a escolha da letra. Os formatos também diferem na instrução e na descodificação.

O erro absoluto médio foi 17,75 s (16,18–18,93 s ao omitir uma família). Atrasar a saída em 5 s aumentou a resposta exatamente 5 s em 3/16 contrastes, incluindo as duas irmãs D06, apesar dos erros absolutos de 26 e 28 s nessa família. A variação mediana foi 0 s, com sete diminuições, três empates e seis aumentos. Uma resposta sensível ao deslocamento pode manter um erro de base.

**Próximo discriminador.** Nas mesmas séries de desenvolvimento, fornecer apenas os instantes de entrada e saída e pedir a diferença no mesmo formato numérico. Uma recuperação isolaria a contribuição de localizar os limites na série. Se persistirem erros, comparar com a subtração escrita sem contexto temporal. Em paralelo, usar como alegação o próprio número produzido, emparelhado com outro valor igualmente falso. Aceitação seletiva do primeiro distinguiria consistência com a produção de rejeição uniforme. Nenhum destes testes identifica por si só o algoritmo interno.

## Reprodução

Na pasta integrada, executar sem pesos para regenerar [casos](cases.json) e [resumo](summary.json) a partir das [respostas brutas](raw.jsonl). Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao primeiro comando. A versão de referência é `d9d403c`.

```sh
python3.12 -B run.py
python3.12 -B diagnostic.py
```

O programa verifica os 36 enunciados, as 144 apresentações anteriores, o emparelhamento e o leitor de inteiros. Só aceita dígitos ASCII após remover espaços exteriores. Texto adicional, sinal, decimal, resposta vazia ou limite de 32 tokens contam como erro. Não houve falhas, truncamentos, repetições ou afinação. A repetição da pontuação produziu ficheiros idênticos.

Para uma nova inferência opcional com os [dois pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json), usar um registo inédito e uma pasta de resultados separada.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Python 3.12.12, llama-cpp-python 0.3.16, Metal em Apple M4 Pro, 29/29 camadas na GPU, contexto 512, lote 256, quatro threads, semente 15122026. Reinício por pergunta, máximo logit sobre o vocabulário completo a cada passo, paragem no fim da geração ou aos 32 tokens. Foram 36 chamadas, 3 776 tokens de entrada e 108 de saída incluindo 36 terminadores. A avaliação e geração demoraram 16,28 s, excluindo verificação dos pesos, carregamento, tokenização e escrita. Não se geraram nem consultaram famílias reservadas.

## Controlo adicional com os dois instantes fornecidos

Os 32 erros nas séries motivaram um teste posterior. Mantivemos a instrução de sistema, a pergunta final, o modelo, a descodificação e o leitor de inteiros. Substituímos cada série pelos instantes corretos de entrada e saída e pela indicação de visita única. O instante de saída é o primeiro tempo exterior após a visita sob retenção, não o último tempo interior. Não apresentámos a duração nem candidatos.

**O modelo acertou 32/32 durações, quatro por família**, com zero respostas inválidas e erro absoluto médio de 0 s. O ganho foi de 100 pontos percentuais, preservado ao retirar cada família. A subtração é acessível neste formato. Fornecer os limites também encurta o texto e dispensa a associação entre amplitudes e tempos. Assim, o contraste não identifica isoladamente qual operação falhou. Para o distinguir, manter a série integral e assinalar os dois instantes, comparando com duas marcas sem informação sobre a visita e com uma versão de extensão idêntica sem marcas.

[Respostas do controlo](endpoints.jsonl) · [Código](endpoints.py). Executar `python3.12 -B endpoints.py` para verificar ou acrescentar `--models PESOS --log nova_extremos.jsonl` para inferência nova. Foram 32 chamadas adicionais, 1 828 tokens de entrada, 96 de saída incluindo terminadores e 9,18 s de avaliação e geração. Este controlo reutiliza as oito famílias. O projeto ainda não mediu transferência.
