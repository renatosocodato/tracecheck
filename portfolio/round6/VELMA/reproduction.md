# Reprodução local

Executar na pasta integrada com Python 3.12. A pontuação só exige a biblioteca padrão e os registos da [quinta ronda](../../round5/VELMA/README.md) em `8300680`. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao comando de pontuação.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
```

O [desenho](design.md) e o gerador foram fixados antes da inferência. A [análise](analysis.py) e os [testes](test_run.py) foram escritos durante a geração, antes da leitura das respostas. Em [run.py](run.py), a única alteração posterior ao arranque foi passar `args.root` à função de pontuação para consultar as respostas anteriores. O hash SHA-256 do programa sem esse argumento final era `42150ca9c2b39223452a11fc3e5280afccbe4c273ed1963f8eedb68feb5d414f`. Os [hashes finais](freeze.sha256) abrangem os ficheiros usados na reprodução.

- [Respostas brutas](raw.jsonl) reúne textos, identificadores dos tokens, resposta, paragem e segundos de avaliação e geração. O programa reconstrói os enunciados e verifica os 96 grupos fatoriais e os pedidos repetidos da quinta ronda.
- [Casos](cases.json) regista os sinais, os tempos, a pergunta e a posição correspondente à resposta. `index` pede o índice de entrada. `direct` pede o tempo de entrada. Os sufixos `_index` e `_amplitude` indicam a pista fornecida para obter o tempo da entrada (`entry`) ou da última leitura ainda na faixa (`last`).
- [Respostas conjuntas](joint.json) liga as seis chamadas independentes de cada série. Em [resultados](summary.json), os três algarismos de `index_lookup_direct` correspondem ao acerto do índice de entrada, do tempo com índice correto fornecido e do tempo de entrada direto, respetivamente. A concordância exige correspondência entre o índice devolvido e o tempo direto, mesmo que ambos estejam errados.
- `advance=1` adianta a última leitura na faixa em 1 s e `inside=1` desloca a amplitude dessa leitura uma unidade para dentro. `last_hit` compara a posição devolvida com a última na faixa. O erro absoluto do índice é medido em posições. Nas restantes tarefas mede-se em segundos. A amplitude por omissão remove conjuntamente todas as variantes de uma família.

Para inferência nova opcional, usar um registo inédito, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). O equipamento pode afetar as respostas.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026. Reinício por pedido e escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Truncamentos ou formatos diferentes de um inteiro não negativo isolado contam como erros. A verificação pelo tokenizador antecedeu a primeira geração. Cada pergunta teve comprimento constante entre versões. Adiantar o instante alterou um token. A amplitude alterou um ou dois algarismos por ocorrência, incluindo a pista quando esta repetia o valor.
