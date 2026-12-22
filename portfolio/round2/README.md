# TraceCheck · Segunda ronda experimental

[Terceira ronda experimental de VELMA, LIMEN e SIEVE](../round3/README.md)

[Planos](../plans/README.md) · [Primeira ronda](../runs/README.md) · [Código e dados anteriores](https://github.com/renatosocodato/tracecheck/tree/d9d403c6495cfd9100d7ab21070f2d16a8d11cb1)

## 1 · LIMEN — O valor de adaptar a segunda consulta

Nos três intervalos e cinco limiares originais, a melhor dupla fixa igualou a política adaptativa nas 53 248 comparações. A igualdade exige que exista uma primeira janela para a qual uma única segunda janela garanta o ótimo em todas as respostas possíveis. A geometria da cobertura, por si só, não decide essa questão.

Dois exemplos delimitam o resultado. Mudando apenas os limiares num caso de três intervalos, a política adaptativa garante quatro decisões em cinco e a fixa garante três. Com quatro intervalos e os limiares relativos originais, há um caso com três decisões garantidas contra duas. Ambos são contraexemplos à equivalência geral. O ganho não se mantém em todas as perturbações dos limiares.

[Critério e prova](LIMEN/README.md) · [Quatro intervalos e sensibilidade](coverage/README.md)

## 2 · VELMA — Onde a informação disponível muda a resposta

O Qwen2.5 7B produziu inteiros válidos mas errou as 32 durações pedidas a partir das séries. Quando fornecemos os instantes de entrada e saída, acertou as mesmas 32 durações. Esta comparação exploratória mostra que o modelo consegue obter a diferença no enunciado reduzido. O passo seguinte é assinalar esses tempos dentro da série completa e comparar com marcações sem informação sobre a visita.

[Respostas emparelhadas e controlo de extremos](VELMA/README.md)

## 3 · SIEVE — Custo de 30 consultas

Nas 1 200 séries sintéticas, calcular e ordenar o desacordo exato por versão foi mais rápido que consultar repetidamente os limites com refinamento diferido. As duas execuções concordam após 30 consultas. A vantagem com poucos pedidos depende do cenário e da execução. Para separar o efeito da pesquisa do efeito do adiamento, é preciso comparar ambos com a mesma estrutura de pesquisa.

[Tempos, atualização e verificações de identidade](SIEVE/README.md)

## Reprodução

Na raiz do repositório, com Python 3.12 em Unix, executar sem pesos e sem acesso à rede.

```sh
python3.12 -B portfolio/round2/verify.py
python3.12 -B portfolio/round2/plots.py
```

O primeiro comando recalcula as tabelas e os certificados de LIMEN numa cópia temporária, reconstrói as respostas de SIEVE e verifica as pontuações de VELMA a partir das saídas gravadas. O segundo regenera as três figuras. Tempos de execução e saídas do modelo são medições preservadas. Cada estudo inclui instruções para repetir as medições aplicáveis. Nenhum ensaio abriu ou constituiu uma amostra de confirmação. As variantes partilham as origens da primeira ronda.
