# VELMA · O que mede a rejeição uniforme?

O Qwen2.5 7B Instruct selecionou a resposta negativa nas **144 apresentações do piloto**, mesmo nas 16 que forneciam a duração exata. Com as opções invertidas, trocou a letra e manteve o veredicto. A escolha restrita a A ou B distingue a polaridade neste formato, mas não permite localizar um erro de cálculo. A leitura de que bastava corrigir a posição no menu é insuficiente.

![Margens negativas nas duas ordens, com valores próximos para alegações verdadeiras e falsas.](result.svg)

## A mesma resposta a dois problemas diferentes

Usámos D01–D08 da [primeira inversão](../VELMA/README.md), com uma visita e a regra de retenção explícita em inglês. Somar 5 s ao instante de saída e às duas durações propostas preserva a veracidade. O rival que agrupa intervalos de saída ≥2 s passa de 16 para zero pares corretos em 16. Assim, a nova inversão distingue esse rival da subtração exata entre saída e entrada. A subtração continua a dispensar a soma de visitas múltiplas.

| Condição | Perguntas por ordem | Verdadeiras aceites | Falsas aceites | Pares completos |
|---|---:|---:|---:|---:|
| Série original | 32 | 0/16 | 0/16 | 0/16 |
| Saída e alegações +5 s | 32 | 0/16 | 0/16 | 0/16 |
| Duração fornecida, D01–D02 | 8 | 0/4 | 0/4 | 0/4 |

As duas ordens produziram a mesma tabela. A diferença emparelhada entre séries originais e deslocadas foi zero pontos percentuais, mantendo-se zero ao retirar qualquer família. Esta constância resulta de rejeitar tudo. A exatidão por alegação foi 50% por construção. A avaliação anterior com oito opções incluía seleção da regra, outro enunciado e outras séries. O contraste com a dupla aceitação histórica não isola o número de opções.

## Diagnóstico posterior

Nas famílias D01 e D02 sem deslocamento, cruzámos a afirmação declarativa com uma pergunta direta e os rótulos True/False com Yes/No, em ambas as ordens. A célula inicial reutiliza 32 respostas. As outras três acrescentam 96. As 96 também foram negativas. Estas duas alterações não recuperaram discriminação nos veredictos.

Uma leitura possível é que a resposta binária oculta diferenças graduais. Para cada apresentação subtraímos o logit da letra negativa ao da positiva. A figura mostra a condição original das séries. Comparámos depois essa margem entre a alegação verdadeira e a falsa na mesma série, sem alterar a regra de decisão.

- Na condição original, a verdadeira recebeu maior margem em 8/16 séries em cada ordem. Com o deslocamento, as contagens foram 8/16 e 9/16.
- Com a duração fornecida, a verdadeira teve maior margem nos quatro pares em cada ordem no formato inicial. A vantagem desceu para 2/4 ao mudar apenas a frase para pergunta. As outras duas variantes deram 4/4 por ordem.

A análise dos logits é exploratória, com apenas duas famílias nos controlos. Não demonstra compreensão latente. O próximo teste deve comparar produção livre de um número com verificação binária nos mesmos exemplos de desenvolvimento, incluindo igualdades explícitas. Se a produção recuperar a duração enquanto a verificação continuar uniforme, investigar a tradução do número em veredicto. Se ambas falharem já nas igualdades, verificar o formato e a leitura da resposta antes de aumentar o número de séries.

## Reprodução

[Desenho inicial](design.md) · [Respostas iniciais](scores.jsonl) · [Diagnóstico adicional](interface.jsonl). O piloto só usou desenvolvimento. Sem treino, sem Llama e sem famílias reservadas. Cada linha contém identificador, hash do enunciado, logits de A e B nessa ordem, tokens e segundos. O código recompõe as perguntas e identifica a letra com maior logit no primeiro token. Não houve geração livre. Usar Python 3.12 nesta pasta.

```sh
python3.12 -B pilot.py
python3.12 -B paired.py
python3.12 -B interface.py
python3.12 -B margins.py
```

Para nova inferência, usar llama-cpp-python 0.3.16 com Metal, os dois ficheiros Q4_K_M [desta revisão](../../../P6/Lab/studies/REFERENCES.md) com os [hashes verificados](../../../P6/Lab/studies/commit.json) e caminhos de saída inéditos. Os ficheiros originais ficam preservados.

```sh
python3.12 -B pilot.py /path/to/7B fresh.jsonl
python3.12 -B interface.py /path/to/7B fresh-interface.jsonl
```

Contexto de 512 tokens, lote de 256, quatro threads, semente 15122026, reinício por pergunta. As duas séries completas em Metal totalizaram 24 928 tokens de entrada e 84,30 s de avaliação, excluindo preparação e carregamento. Duas tentativas de arranque no ambiente restrito terminaram antes de gravar respostas. Uma [tentativa parcial em CPU](cpu_partial.jsonl) foi interrompida por custo após 13 respostas gravadas, 1 516 tokens e 99,15 s medidos nessas respostas. Usou o mesmo código com n_gpu_layers igual a zero. As 13 letras coincidiram com Metal e não entram nos totais. Os ficheiros de hashes preservam as duas configurações. Reproduzir as pontuações guardadas não garante logits idênticos noutro equipamento.
