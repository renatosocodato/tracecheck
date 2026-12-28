# TraceCheck · Quarta ronda experimental

[Quinta ronda experimental de LIMEN, VELMA e SIEVE](../round5/README.md)

[Planos](../plans/README.md) · [Terceira ronda](../round3/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/4b2280dccbbe5a49a118cf5d2cc9a7ca07c6ba58)

## VELMA · Qual dos dois instantes é difícil recuperar?

Com a série completa e as etiquetas de entrada e saída, o Qwen2.5 7B acertou a saída em 27/32 casos e a entrada em 2/32. A pergunta direta pela duração teve zero acertos nas três condições. Com a operação e os dois operandos escritos na pergunta, o modelo acertou 32/32 subtrações mesmo com a lista completa. A formulação e a informação disponível também mudaram nesse controlo.

![Acertos por pergunta e tipo de marcação](VELMA/result.svg)

Na análise exploratória das posições, a quarta leitura apareceu em 29/32 respostas neutras de entrada e em 29/32 de saída. Como a visita termina sempre na mesma posição, falta distinguir preferência pela quarta leitura de seleção do último ponto dentro da faixa. O teste seguinte deve variar a posição da visita e pedir o índice e o tempo em separado. [Experiência e respostas de VELMA](VELMA/README.md)

## LIMEN · Quando a adaptação resolve mais uma decisão?

Com cinco limiares físicos fixos e a mesma origem de quantização conhecida pelas duas políticas, a região de ganho ocupa 0,25 s de cada período de 1 s no exemplo de três intervalos e 0,075 s no de quatro. Neste último, se a origem puder ser escolhida livremente, a política fixa iguala o melhor resultado adaptativo global.

![Regiões de ganho adaptativo](LIMEN/result.svg)

A [análise contínua](LIMEN/README.md) também determina a margem a perturbações dos limiares. O próximo teste deve ocultar a origem, mantendo o mesmo desvio nas duas consultas.

### Um contraexemplo à suficiência dos trios

Nos 748 casos com vantagem da ronda anterior, três janelas disponíveis bastavam. Ao estender a malha a cinco intervalos e a janelas que abrangem até três, encontrámos 20 configurações com um catálogo de quatro opções em que retirar qualquer opção elimina a vantagem. Cada percurso usa apenas duas consultas. No exemplo abaixo, a primeira leitura determina qual das outras três opções garante o resultado.

![Decisões por resposta inicial](trios/result.svg)

Nos vinte catálogos selecionados, o ganho exige uma origem de pelo menos 0,5 s e inferior a 0,6 s, módulo 1 s. O resultado refuta a suficiência universal de três opções e deixa em aberto se quatro bastam em geral. [Demonstração, procura e certificados](trios/README.md)

## SIEVE · O que se poupa ao retirar séries já resolvidas?

Nos 1 200 sinais completos, o índice híbrido reduziu de 5 650 para 795 as chamadas ao cálculo exato aos 30 pedidos. As mesmas 3 846 transições foram integradas pelos três métodos diferidos. O híbrido evita consultar repetidamente valores já calculados. Nas duas medições, as medianas das diferenças emparelhadas mostram uma poupança de 2,73 e 2,67 ms face ao diferido ordenado e um custo adicional de 0,36 e 0,96 ms face ao imediato ordenado.

![Comparação de tempos em duas medições](SIEVE/result.svg)

As 11 712 consultas cronometradas coincidiram com a referência. A próxima comparação deve variar a repetição de candidatos e o número de pedidos entre atualizações, incluindo o custo de manter o índice. [Implementação e medições de SIEVE](SIEVE/README.md)

## Reprodução

Na raiz do repositório, com Python 3.12 em Unix e um compilador C++17, executar o comando abaixo.

```sh
python3.12 -B portfolio/round4/verify.py
```

A [verificação](verify.py) trabalha numa cópia temporária, repete a procura de contraexemplos, os testes de LIMEN e a pontuação de VELMA e confere as duas medições de SIEVE contra as respostas recalculadas. Compara doze ficheiros regenerados, incluindo as quatro [figuras](plots.py). Preserva as respostas originais do modelo e os tempos medidos. VELMA e SIEVE reutilizam famílias de desenvolvimento e sinais sintéticos. As comparações técnicas e a enumeração de LIMEN não estimam generalização para sinais independentes.
