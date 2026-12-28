# Reprodução offline

Executar com Python 3.12 na pasta integrada. A pontuação utiliza apenas a biblioteca padrão e os [casos](../../round10/VELMA/cases.json) e [registos](../../round10/VELMA/raw.jsonl) da décima ronda em `e9c8b88`. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao comando de pontuação.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
```

O [desenho](design.md) e o [gerador](run.py) foram fixados antes da inferência. A [análise](analysis.py) e os [testes](test_run.py) foram escritos durante a geração, antes da leitura das respostas. Os [hashes](freeze.sha256) identificam os ficheiros usados.

- [Respostas brutas](raw.jsonl) reúne enunciados, tokens, texto, motivo de paragem e segundos de avaliação e geração. A reprodução reconstrói os enunciados e verifica os tokens de cada bloco.
- [Casos](cases.json) regista tempos e amplitudes na ordem apresentada. `truth` é o alvo cronológico e `other` a outra ocorrência. `arm` indica a troca aplicada e `query` a amplitude pedida. As posições contam a partir de 1. `slot` identifica a posição inicial do par consultado e `swapped` a do par trocado quando só há uma troca.
- [Pares](joint.json) liga dois pedidos independentes. `early_twice` e `late_twice` indicam escolha constante de uma ocorrência. `outside` indica pelo menos uma resposta fora dos dois alvos. `other_hits` conta respostas individuais que escolheram a ocorrência contrária.
- [Resultados](summary.json) inclui acertos por condição, família, amplitude e posição. `contrasts` compara as mesmas consultas em diferentes apresentações. `swap_effects` compara, para a mesma permutação, os efeitos relativos ao controlo cronológico em cada consulta. As chaves 3 e 4 indicam trocas nas posições 3–5 e 4–6. As chaves A e B seguem a identidade da amplitude. A amplitude por omissão remove conjuntamente todas as variantes de uma família.

Inferência nova opcional com registo inédito, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). O equipamento pode afetar as respostas.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026. Reinício por pedido e escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Truncamentos ou formatos diferentes de um inteiro não negativo isolado contam como erros. A descodificação dos tokens reproduziu os enunciados antes da primeira geração. Cada pedido tinha 190 tokens.
