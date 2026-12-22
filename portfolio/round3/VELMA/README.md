# VELMA · Destacar a entrada e a saída na série completa

**O Qwen2.5 7B alterou 21 das 32 respostas quando assinalámos os instantes corretos, mas continuou sem acertar qualquer duração.** Na [segunda ronda](../../round2/VELMA/README.md), ao receber apenas os dois instantes identificados como entrada e saída, acertara 32/32. A terceira ronda mostra que destacar os números, conservando a série e sem explicar o papel das marcas, foi insuficiente.

## O que mudou em cada série

Reutilizámos D01–D08, com duas irmãs por família, antes e depois de atrasar a saída 5 s. Sob retenção, a visita começa na segunda amostra e termina na quinta, a primeira exterior após a visita. Cada tempo recebeu a etiqueta inglesa `normal`. Nas versões com destaque, substituímos duas etiquetas por `marked`. Os dados, a regra fornecida, a pergunta e a instrução de devolver um inteiro mantiveram-se. O [desenho](design.md) precedeu a inferência.

| Posições em seis amostras | Acertos /32 | Erro absoluto médio (s) | Recuperou +5 s /16 | Centro das marcas em tokens | Separação em tokens |
|---|---:|---:|---:|---:|---:|
| Sem destaque | 0 | 13,91 | 1 | — | — |
| Entrada e saída (2, 5) | 0 | 15,13 | 2 | 35,00 | 14,00 |
| Anteriores (1, 4) | 1 | 13,69 | 0 | 30,50 | 13,00 |
| Posteriores (3, 6) | 1 | 12,88 | 0 | 39,56 | 14,88 |
| Interiores (3, 4) | 0 | 15,56 | 2 | 34,56 | 4,88 |

O tokenizador do modelo confirmou antes da geração que em cada quinteto os enunciados tinham comprimento idêntico e apenas dois tokens mudavam face ao neutro. Entre séries, os comprimentos variaram de 117 a 121 tokens. Centro e separação são médias, com índices a partir de 1. Os placebos anterior e posterior conservam a separação ordinal. O interior conserva o centro ordinal. A posição exata dos limites continua confundida com a relevância das marcas.

## Efeitos emparelhados

Face ao neutro, o ganho de exatidão foi zero em todas as famílias. O erro absoluto aumentou em média 1,22 s (0,07 a 2,21 s ao omitir uma família de cada vez). Uma decomposição posterior mostra que o erro diminuiu em 12 séries, aumentou em nove e ficou igual em 11. Os aumentos tiveram maior magnitude total. Face à média dos placebos anterior e posterior, a diferença foi de −3,13 pontos percentuais (−3,57 a −1,79 por omissão) e +1,84 s de erro absoluto (0 a 3,11 s). Os únicos acertos foram D03, irmã 1, com marcas anteriores, e D02, irmã 0, com marcas posteriores, ambos sem deslocamento.

| Erro absoluto médio por família (s) | D01 | D02 | D03 | D04 | D05 | D06 | D07 | D08 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Neutro | 28,50 | 7,00 | 13,50 | 12,00 | 10,00 | 28,25 | 4,50 | 7,50 |
| Limites | 27,25 | 11,00 | 22,75 | 14,00 | 13,75 | 22,50 | 7,50 | 2,25 |

A variação mediana da resposta ao atraso de 5 s foi zero nas cinco condições. Os dois aumentos exatos com os limites destacados ocorreram em D01 e D08. Nenhum corrigiu a duração absoluta. O intervalo anterior coincidiu acidentalmente com a verdade em 5/32 casos, mantidos na análise. Nas 91 apresentações em que o intervalo placebo era incorreto, nenhuma resposta reproduziu esse intervalo. Uma subtração sistemática dos números destacados é incompatível com estas respostas.

## O que falta distinguir

As etiquetas podem ter mudado a leitura da lista sem indicar a operação relevante. Outra possibilidade é que a presença dos restantes números dificulte a seleção dos operandos, mesmo quando estes sobressaem. O controlo curto anterior também alterou o comprimento e explicitou os papéis dos tempos. A comparação atual não separa essas duas alterações. Os oito grupos partilham um gerador e já tinham sido observados. A amplitude por omissão mede sensibilidade à composição, sem estimar transferência.

**Próximo teste de desenvolvimento.** Manter a lista integral e substituir as duas marcas genéricas por etiquetas explícitas de entrada e saída, com controlo de comprimento e posições. Pedir separadamente os dois tempos e a duração. Se os tempos forem recuperados e a duração continuar errada, testar a subtração no mesmo contexto. Variar a posição da visita em séries adicionais de desenvolvimento para separar posição e função.

## Reprodução

Na pasta integrada, executar os testes e repetir a pontuação sem carregar o modelo. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` a `run.py` para apontar à versão `b3f3224`.

```sh
python3.12 -B test_run.py
python3.12 -B run.py
```

[Respostas, enunciados e tokens](raw.jsonl) · [Dados por caso](cases.json) · [Resultados por família e contrastes](summary.json) · [Hashes do desenho e código](freeze.sha256). O desenho e o gerador foram registados antes das chamadas. A pontuação foi implementada durante a geração, antes da leitura das respostas. A reprodução sem inferência devolveu ficheiros idênticos. Os testes cobrem a leitura de inteiros, a deteção de tokens incompatíveis e o cálculo emparelhado com resposta inválida.

Para reprodução opcional com os [pesos verificados](../../../P6/Lab/studies/commit.json), usar um ficheiro novo.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct Q4_K_M, Python 3.12.12, llama-cpp-python 0.3.16, Metal em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, semente 15122026, reinício por pergunta e máximo logit a cada passo. Nas 160 chamadas, 19 080 tokens de entrada, 477 de saída incluindo terminadores e 76,33 s de avaliação e geração, excluindo preparação e tokenização. Todas terminaram antes do limite de 32 tokens e produziram inteiros válidos. Sem repetições, afinação ou acesso a famílias reservadas.
