# Reprodução local

Executar com Python 3.12 na pasta integrada. A pontuação utiliza apenas a biblioteca padrão e os [casos da sexta ronda](../../round6/VELMA/cases.json) em `c6c8e6d`. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao comando de pontuação.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
```

O [desenho](design.md) e o [gerador](run.py) foram fixados antes da inferência. A [análise](analysis.py) e os [testes](test_run.py) foram escritos durante a geração, antes da leitura das respostas. Os [hashes](freeze.sha256) identificam os ficheiros usados.

- [Respostas brutas](raw.jsonl) reúne enunciados, tokens de entrada e saída, texto, motivo de paragem e segundos de avaliação e geração. O programa reconstrói os enunciados e verifica os 192 pares de formatos.
- [Casos](cases.json) regista tempos, amplitudes, faixa, resposta e posição correspondente. `index` pede o índice de entrada e `direct` o seu tempo sem pista. Em `entry_index` e `entry_amplitude`, a pergunta fornece o índice ou a amplitude da entrada. O prefixo `last` indica a última leitura ainda na faixa. O tempo de saída é o da leitura seguinte.
- [Comparações](joint.json) liga cada resposta em pares à resposta nas listas para a mesma série e pergunta. `delta` vale +1 num ganho de acerto, −1 numa perda e 0 se a correção não mudou.
- [Resultados](summary.json) inclui acertos, erros absolutos nas respostas válidas e resultados por família, posição de entrada e número de leituras na faixa. O erro do índice é medido em posições. Nas restantes tarefas mede-se em segundos. `both_last` conta respostas que apontam para a última leitura na faixa nas duas condições comparadas. `interactions` subtrai o ganho de formato com índice fornecido ao ganho com amplitude fornecida. A amplitude por omissão remove conjuntamente todas as variantes de uma família.

Para nova inferência opcional, usar um registo inédito, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). O equipamento pode afetar as respostas.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026. Reinício por pedido e escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Truncamentos ou formatos diferentes de um inteiro não negativo isolado contam como erros. A verificação pelo tokenizador antecedeu a primeira geração. Cada pergunta teve comprimento constante em todas as versões.

Para reproduzir a comparação exploratória entre rondas, executar `python3.12 -B prior.py` após a pontuação, com a mesma opção `--root` se necessário.
