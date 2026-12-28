# SIEVE — Series Identification by Evaluating Visit Estimates

[Quarta ronda de desenvolvimento](../../plans/SIEVE.md) · [Comparação anterior](../../round3/SIEVE/README.md) · TraceCheck `4b2280d`

## Vale a pena retirar dos limites as séries já resolvidas?

**Sim, face à pesquisa diferida que volta a avaliar os mesmos candidatos.** Ao fim de 30 pedidos nas séries completas, o híbrido (HY) reduziu de 5 650 para 795 as chamadas ao cálculo exato, menos 85,9%. Com uma consulta adicional antes da atualização, as chamadas caíram de 5 826 para 863, menos 85,2%. Em ambos os cenários, os três métodos diferidos integraram as mesmas 3 846 transições. A poupança veio de evitar consultas repetidas ao valor guardado. A integração já era reutilizada na terceira ronda.

**O cálculo imediato ordenado (IS) continuou competitivo.** Na primeira consulta às séries completas, HY poupou uma mediana de 4,61 ms face a IS na primeira medição e 4,18 ms na segunda. Aos 30 pedidos, HY custou mais 0,36 e 0,96 ms, respetivamente. Na ordem original com atualização, a diferença aos 30 pedidos passou de −3,07 para +0,04 ms. A vantagem nesse cenário não se repetiu.

### Diferenças emparelhadas aos 30 pedidos

Valores em ms de parede, HY menos o rival, incluindo construção, atualização e consultas. Cada medição reúne 48 pares técnicos, com igual peso para as seis combinações de ordem e atualização. Os extremos descrevem variação local.

| Rival | Mediana 1 [mín., máx.] | HY mais rápido | Mediana 2 [mín., máx.] | HY mais rápido |
|---|---:|---:|---:|---:|
| IS, D imediato ordenado | +0,36 [−10,77 a 11,11] | 20/48 | +0,96 [−15,35 a 11,39] | 12/48 |
| DS, limites ordenados originais | −2,73 [−13,51 a 8,70] | 37/48 | −2,67 [−10,41 a 18,20] | 41/48 |
| DB, mesmos grupos de limites sem transferência | −2,47 [−15,41 a 7,70] | 40/48 | −2,43 [−9,79 a 7,66] | 40/48 |

As medianas de CPU para IS, DS e DB foram +0,36, −2,72 e −2,47 ms na primeira medição e +0,96, −2,68 e −2,42 ms na segunda. A atualização isolada de HY custou menos que a de IS em todos os 24 pares de cada medição, mas mais que a de DB em 19/24 pares de cada uma. O controlo DB separa o benefício da transferência da simples mudança de estrutura de dados.

## O que muda no índice

Para cada série, D é a amplitude das três estimativas de duração na faixa [0, 4]. A consulta devolve os identificadores com D > τ. IS e DS usam diretamente a [implementação anterior](../../round3/SIEVE/run.py). DB e HY agrupam identificadores por valor de L e U e ordenam as chaves. Só quando L ≤ τ < U é necessário refinar. Uma decisão por limite para uma tolerância isolada não determina D.

Em HY, séries sem transições pendentes entram diretamente na lista exata ordenada. Após cada refinamento, HY remove o identificador dos dois grupos e insere o par (D, identificador) nessa lista por bisseção. Ao acrescentar leituras, inclui o intervalo de ligação e reconstrói as três listas. Uma série com novas transições regressa aos limites e conserva a soma anterior. Na sequência original, a lista exata passou de 582 para 508 séries após a atualização e atingiu 1 195 das 1 200 após 30 pedidos. As restantes cinco continuaram a ser decididas pelos limites.

## Desenho e testes

Os [1 200 sinais sintéticos](../../runs/SIEVE/README.md) estavam em memória. Em cada medição repetimos oito vezes as sequências original, crescente e decrescente das mesmas 30 tolerâncias da ronda 3. Rodámos a posição dos quatro métodos e invertemos a ordem na segunda metade. Cada sequência começou com índices vazios. No cenário atualizado, consultámos primeiro o prefixo a τ = 4 e acrescentámos as últimas 6 de 64 ou 51 de 512 leituras antes dos 30 pedidos. O tempo inclui a materialização dos identificadores. As [contagens de trabalho](work.csv) foram obtidas em execução separada, sem instrumentação nos tempos. São cumulativas por sequência e omitem o trabalho imediato de IS.

Todas as **11 712 consultas cronometradas** devolveram os identificadores da referência racional independente, incluindo a exclusão dos empates. Os testes cobrem 60 controlos determinísticos e uma série adicional cujo D passa de 1 para 5 após a atualização. A verificação reconstrói as respostas, confirma que cada série pertence ou aos dois limites ou à lista exata, verifica a ordenação e confere os totais temporais.

Os eventos da [primeira medição](timing.csv) somaram 4,69 s de CPU e 4,76 s de parede. Uma importação em falta interrompeu a impressão do custo global depois da escrita dos dados. Corrigimos a impressão e verificámos os ficheiros. Os eventos da [segunda medição](repeat.csv) somaram 4,67 e 4,72 s. Incluindo preparação, testes iniciais e escrita, a segunda medição consumiu 8,80 s de CPU e 8,88 s de parede, com máximo residente de 30,4 MiB em macOS e Python 3.12.12.

As duas medições reutilizam os mesmos sinais e a carga concorrente local não foi isolada. Não avaliámos coleções externas. A inserção individual numa lista ordenada pode limitar HY quando muitos candidatos são resolvidos juntos. O próximo teste deve comparar inserção individual com fusão ordenada por lote, cobrando a reorganização e mantendo os mesmos identificadores e pedidos.

## Reprodução offline

Executar nesta pasta com Python 3.12 em Unix, apenas biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO` aos comandos com `--check` ou `--measure`.

```sh
python3.12 -B run.py
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat.csv --check
python3.12 -B run.py --measure nova.csv --work novas_contagens.csv --check
```

A medição recusa sobrescrever tempos e reutiliza as contagens se o ficheiro indicado existir. Cada processo de medição ou verificação tem limite de 150 s de CPU. Os eventos usam nanossegundos e o prefixo `cum_` indica soma desde a construção.
