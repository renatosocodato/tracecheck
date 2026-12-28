# Reprodução local

Executar com Python 3.12 na pasta integrada. A pontuação utiliza apenas a biblioteca padrão e os [casos](../../round8/VELMA/cases.json) e [registos](../../round8/VELMA/raw.jsonl) da oitava ronda em `dd7da41`. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao comando de pontuação.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
```

O [desenho](design.md) e o [gerador](run.py) foram fixados antes da inferência. A [análise](analysis.py) e os [testes](test_run.py) foram escritos durante a geração, antes da leitura das respostas. Os [hashes](freeze.sha256) identificam os ficheiros usados.

- [Respostas brutas](raw.jsonl) reúne enunciados, tokens, texto, motivo de paragem e segundos de avaliação e geração. A reprodução reconstrói os enunciados e compara os tokens nos pedidos repetidos.
- [Casos](cases.json) regista tempos e amplitudes na ordem apresentada. `truth` é o alvo cronológico, `other` a outra ocorrência, `chronological` o extremo global dos tempos, `textual` a primeira ou última linha e `old` o extremo antigo. `category` conserva coincidências entre categorias. `outside` indica resposta fora dessas cinco categorias.
- [Pares](joint.json) liga dois pedidos independentes. Em [resultados](summary.json), o primeiro algarismo das células indica alteração dos tempos exteriores e o segundo permutação. Em cada célula, 0 é a resposta inicial e 1 a final. Os vetores por família seguem 00, 01, 10, 11. Os contrastes comparam tempos alterados menos originais, permutação menos ordem cronológica e earliest/latest menos first/last nos mesmos pares. A amplitude por omissão remove conjuntamente todas as variantes de uma família.

Inferência nova opcional com registo inédito, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). O equipamento pode afetar as respostas.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026. Reinício por pedido e escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Truncamentos ou formatos diferentes de um inteiro não negativo isolado contam como erros. A descodificação dos tokens reproduziu os enunciados antes da primeira geração. Cada pedido tinha 190 tokens.
