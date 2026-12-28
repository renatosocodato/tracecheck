# Reprodução offline

Executar com Python 3.12 na pasta integrada. A pontuação utiliza apenas a biblioteca padrão e os [casos](../../round11/VELMA/cases.json) e [registos](../../round11/VELMA/raw.jsonl) da ronda 11 em `92864a7`. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` aos comandos de pontuação e alinhamento.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
python3.12 -B alignment.py
```

O [desenho](design.md) e o [gerador](run.py) foram fixados antes da inferência. A [análise](analysis.py), o [alinhamento](alignment.py) e os [testes](test_run.py) foram escritos durante a geração, antes da leitura das respostas. Os [hashes](freeze.sha256) identificam os ficheiros usados.

- [Respostas brutas](raw.jsonl) contém só os novos enunciados, tokens, textos, motivos de paragem e segundos de avaliação e geração. O alinhamento compara cada texto com a mesma permutação física da ronda 11 e verifica a troca dos quatro valores centrais e da amplitude pedida.
- [Casos](cases.json) regista tempos e amplitudes na ordem apresentada. `source` identifica o pedido da ronda 11 com o mesmo alvo temporal. `arm` indica a troca aplicada e `query` a amplitude pedida. As posições contam a partir de 1. `slot` identifica a posição inicial do par consultado e `swapped` a do par trocado quando só há uma troca.
- [Pares](joint.json) liga dois pedidos independentes e inclui ambas as rondas. `early_twice` e `late_twice` indicam escolha constante de uma ocorrência. `outside` indica pelo menos uma resposta fora dos dois alvos. `other_hits` conta respostas individuais que escolheram a ocorrência contrária.
- [Resultados](summary.json) inclui os quatro cruzamentos dentro de cada família. A3 indica troca de A nas posições 3 e 5. B4 indica troca de B nas posições 4 e 6. `rc` e `ri` contam pares corretos para a amplitude trocada no controlo e após inversão. `ic` e `ii` fazem o mesmo para a outra amplitude perante os mesmos textos. D = (ri − rc) − (ii − ic) por família. Os efeitos em `families` estão em unidades de acerto. Em `contrasts` as médias são multiplicadas por 100. A amplitude por omissão remove conjuntamente as duas rondas da mesma família.

Para inferência nova opcional, usar um registo inédito, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). O equipamento pode afetar as respostas.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026. Reinício por pedido e escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Truncamentos ou formatos diferentes de um inteiro não negativo isolado contam como erros. A descodificação dos tokens reproduziu os enunciados antes da primeira geração. Cada pedido tinha 190 tokens.
