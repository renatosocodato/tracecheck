# Reprodução local

Na pasta integrada, executar com Python 3.12. A pontuação utiliza apenas a biblioteca padrão e a [quarta ronda](../../round4/VELMA/README.md) da versão `32f850f`. Fora do repositório, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao comando de pontuação.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
```

O [desenho](design.md) e o [gerador](run.py) foram fixados antes da inferência. A [análise](analysis.py) e os [testes](test_run.py) foram escritos durante a geração, antes da leitura das respostas. Os hashes em [freeze.sha256](freeze.sha256) identificam os ficheiros usados.

- [Respostas brutas](raw.jsonl) contém os enunciados, identificadores dos tokens de entrada e saída, texto produzido, paragem e tempo de avaliação por pedido. O programa regenera os enunciados e verifica a correspondência com cada linha.
- [Casos](cases.json) regista a série, o índice correto, o valor pedido e a posição que corresponde à resposta. Um inteiro isolado pode ser válido como formato e ainda estar ausente da lista. Nesse caso a posição fica vazia e a resposta conta como erro. Índices começam em 1. `last` é o índice da última leitura dentro da faixa fechada.
- [Pares](joint.json) liga dois pedidos independentes. Há concordância quando o tempo devolvido coincide com o tempo no índice devolvido, mesmo que ambos estejam errados.
- [Resumo](summary.json) dá resultados por pergunta e família. `discriminating` restringe a comparação às últimas posições 5 e 6. `all_three` conta trajetórias que seguem a mesma regra nas três posições. A amplitude por omissão remove conjuntamente as duas irmãs e todas as variantes de uma família.

Para nova inferência opcional, usar um registo inédito, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). O equipamento pode afetar as respostas.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct em Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026. Reinício por pedido e escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Truncamentos ou texto além de um inteiro não negativo isolado contam como erros. A verificação pelo tokenizador antecedeu a primeira geração. Cada tipo de pergunta teve comprimento constante e os 192 pares de amplitudes diferiram num só token.
