# Reprodução local

Executar com Python 3.12 na pasta integrada. A pontuação utiliza apenas a biblioteca padrão e os [casos da sétima ronda](../../round7/VELMA/cases.json) em `96e3545`. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao comando de pontuação.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
```

O [desenho](design.md) e o [gerador](run.py) foram fixados antes da inferência. A [análise](analysis.py) e os [testes](test_run.py) foram escritos durante a geração, antes da leitura das respostas. Os [hashes](freeze.sha256) identificam os ficheiros usados.

- [Respostas brutas](raw.jsonl) reúne enunciados, tokens, texto, motivo de paragem e segundos de avaliação e geração. `starts` contém as posições dos primeiros algarismos dos dois valores de cada leitura em ordem textual, contando a partir de 1. A distância é a diferença entre as duas posições.
- [Casos](cases.json) regista tempos, amplitudes, faixa, pergunta e resposta. `a` é o tempo de entrada e `b` o da última leitura ainda na faixa. Em A e B a amplitude procurada só ocorre, respetivamente, em a e em b. Em AB ocorre em ambos.
- [Comparações](joint.json) liga seis pedidos independentes. `repeat` exige ambas as respostas corretas em AB. `matched` exige acerto em A com first e em B com last. `A` e `B` exigem ambas as respostas corretas no respetivo controlo. `A_same` e `B_same` registam invariância da resposta, mesmo errada. `other` reúne os pares com uma ou duas respostas fora dos dois tempos possíveis.
- [Resultados](summary.json) inclui contagens por família, posição de entrada e formato, ganhos e perdas dos mesmos casos e amplitude ao omitir conjuntamente todas as variantes de cada família. `repetition` compara AB com o controlo de alvos correspondentes. Os efeitos de ordem e distância são calculados para AB e para esse controlo. As versões da mesma família não constituem réplicas independentes.

Para inferência nova opcional, usar um registo inédito, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). O equipamento pode afetar as respostas.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026. Reinício por pedido e escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Truncamentos ou formatos diferentes de um inteiro não negativo isolado contam como erros. Antes da geração, a descodificação dos tokens reproduziu os enunciados. Os 384 pedidos tinham 190 tokens cada. As perguntas first e last diferiam num token em cada par.

Para reproduzir a localização exploratória dos erros, executar `python3.12 -B errors.py` após a pontuação.
