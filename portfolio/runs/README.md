# TraceCheck · Primeiras experiências de desenvolvimento

[Segunda ronda experimental de LIMEN, VELMA e SIEVE](../round2/README.md)

[Planos científicos](../plans/README.md) · [Portefólio](../README.md) · Base experimental [b172318](https://github.com/renatosocodato/tracecheck/tree/b1723184189e5517a9b3028d45a8b475bb016294)

| Estudo | Resultado que orienta a próxima experiência | Limite da conclusão |
|---|---|---|
| [VELMA](VELMA/README.md) | Um rival que distingue apenas duas classes de saída resolve 64/64 pares. Deslocar a saída e os candidatos por 5 s separa esse rival do cálculo exato nas oito famílias retomadas. | Uma visita continua a admitir uma subtração direta. |
| [VELMA · Qwen 7B](pilot/README.md) | O modelo rejeitou todas as afirmações em 144 apresentações e 96 controlos adicionais de formato. | Falhou também com a duração fornecida. Testar a produção numérica antes de atribuir o erro à aritmética. |
| [LIMEN](LIMEN/README.md) | Em 296 de 1 024 configurações, duas políticas ordenam-se em sentidos opostos por largura e por indecisões. Uma dupla fixa atinge ambos os ótimos em cada configuração. | Testar catálogos sem cobertura complementar antes de generalizar o papel da adaptação. |
| [SIEVE](SIEVE/README.md) | Os limites resolvem 88,4% das séries a τ = 4. A razão mediana de tempos face à passagem direta foi 1,001. | O custo da primeira passagem pode consumir a poupança de interpolação. Medir a reutilização antes da validação externa. |

O resultado comum é a dependência da escolha do comparador. Em VELMA, um segundo atalho sobrevive à primeira inversão. Em LIMEN, o melhor par fixo elimina a vantagem aparente de adaptar consultas. Em SIEVE, evitar interpolações não basta para reduzir o tempo. Cada comparação é específica da sua tarefa. Os números não constituem réplicas independentes entre artigos.

## Reproduzir

Na raiz do repositório, com CPython 3.12 e a biblioteca padrão, executar os comandos abaixo. A verificação reconstrói as oito tabelas determinísticas numa cópia temporária, compara os bytes e volta a pontuar as respostas guardadas. O segundo comando regenera as quatro figuras SVG. Os tempos históricos e os logits são medições preservadas. Cada estudo explica como repetir as medições aplicáveis.

```sh
python3.12 -B portfolio/runs/verify_runs.py
python3.12 -B portfolio/runs/plots.py
```

As comparações de desenvolvimento usam dados sintéticos e o modelo local indicado. A segunda grelha de LIMEN, os tempos de SIEVE e o diagnóstico adicional de VELMA foram escolhidos à luz dos primeiros resultados. Não gerámos nem examinámos os conjuntos de confirmação dos planos. Nenhum destes ensaios estabelece transferência para novos modelos, sensores físicos ou coleções externas.
