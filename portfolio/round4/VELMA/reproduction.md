# Reprodução da quarta ronda

Python 3.12. A pontuação utiliza apenas a biblioteca padrão e os ficheiros da [ronda 3](../../round3/VELMA/README.md) em `4b2280d`. Executar a partir da pasta integrada. Para uma cópia independente, acrescentar `--root CAMINHO_DO_REPOSITORIO` ao comando de pontuação.

```sh
shasum -a 256 -c freeze.sha256
python3.12 -B test_run.py
python3.12 -B run.py
```

[Desenho](design.md) e [gerador](run.py) fixados antes da inferência. [Pontuação](analysis.py) e [testes](test_run.py) escritos durante a geração, antes da leitura das respostas. Os hashes identificam os ficheiros usados. O programa reconstrói os enunciados, confirma identificadores e alinhamento dos tokens arquivados e gera três tabelas.

- [Casos](cases.json) contém as respostas por condição e a diferença derivada. As linhas `difference` são cálculos externos. `delta` pertence à série com saída deslocada e mede a mudança face à mesma irmã original.
- [Comparação conjunta](joint.json) liga os três pedidos independentes à subtração fornecida. O mesmo controlo de subtração aparece nas três condições.
- [Resumo](summary.json) contém os contrastes, a sensibilidade à omissão de famílias e os acertos por família em quatro séries. `explicit` identifica as etiquetas funcionais e `marked` o destaque genérico.

Os [registos brutos](raw.jsonl) incluem texto, tokens de entrada e saída, critério de paragem e tempo por pedido. O leitor aceita apenas dígitos ASCII com espaços opcionais nas extremidades. Truncamentos ou formatos inválidos contam como erros. A inferência opcional exige ficheiro novo, llama-cpp-python 0.3.16 com Metal, NumPy e os [pesos Q4_K_M verificados](../../../P6/Lab/studies/commit.json). Uma nova inferência pode variar com o equipamento.

```sh
python3.12 -B run.py --models PESOS --log nova.jsonl --out nova
```

Qwen2.5 7B Instruct, Apple M4 Pro, 29/29 camadas na GPU. Contexto 512, lote 256, quatro threads, ordem baralhada com semente 15122026, reinício por pedido. Escolha do maior logit sobre o vocabulário inteiro até ao terminador ou ao limite de 32 tokens. Antes de gerar, o tokenizador dos pesos verificou os 96 trios de enunciados. A subtração usa a série neutra completa, uma pergunta diferente e os dois operandos repetidos. Não entra na comparação de comprimento entre etiquetas.
Para a contagem exploratória por posição, executar `python3.12 -B positions.py` após a pontuação.
