# TraceCheck · Terceira ronda experimental

[Quarta ronda experimental de VELMA, LIMEN e SIEVE](../round4/README.md)

[Planos](../plans/README.md) · [Segunda ronda](../round2/README.md) · [Versão de partida](https://github.com/renatosocodato/tracecheck/tree/b3f3224cafbbfcb8f8ab750cbb21b2afb31f3857)

## VELMA · As marcas alteram a resposta sem recuperar a duração

Na série completa, destacar a entrada e a saída alterou 21 das 32 respostas do Qwen2.5 7B. Nenhuma ficou correta. Com o mesmo comprimento e marcas neutras também houve zero acertos. O erro absoluto médio aumentou 1,22 s, com variação de +0,07 a +2,21 s ao omitir uma família de cada vez. Os 32 acertos anteriores com os dois instantes isolados deixam duas explicações em aberto. O modelo pode precisar de conhecer a função dos tempos ou de os ver sem os outros números.

![Erro por posição das marcas](VELMA/result.svg)

[Desenho, respostas e análise de VELMA](VELMA/README.md) · O próximo teste deve nomear entrada e saída na lista completa e avaliar separadamente a leitura de cada instante e a subtração.

## LIMEN · A mesma vantagem pode ter margens diferentes

Nos dois exemplos anteriores, adaptar a segunda consulta resolve mais um dos cinco limiares no pior caso. A enumeração exata de 14 756 regiões separa uma vantagem na fronteira de outra com margem de 0,05 s. O ganho surge quando cada resposta inicial admite uma boa continuação, mas nenhuma dupla fixa atinge o mesmo desempenho.

![Efeito de deslocar o quarto limiar](LIMEN/result.svg)

[Prova e regiões de LIMEN](LIMEN/README.md) · [Extensão aos 120 conjuntos de janelas](catalogues/README.md)

Nas 622 080 comparações de quatro intervalos, todos os 748 ganhos tinham um trio de janelas suficiente para reproduzir ambos os ótimos. Acrescentar uma janela eliminou a diferença em 1 120 de 2 166 adições. A política fixa beneficiou mais dessa opção. Resta testar se variar continuamente a origem da quantização altera a margem com os limiares físicos fixos.

## SIEVE · Quanto se ganha ao ordenar?

Aos 30 pedidos, com o cálculo exato diferido, ordenar acelerou a pesquisa em todos os pares das duas medições. Os quatro métodos devolveram os mesmos conjuntos de identificadores da referência racional. Na ordem original com séries completas, adiar o cálculo com pesquisa ordenada custou mais 3,66 e 9,62 ms aos 30 pedidos. No primeiro pedido, a diferença mudou de sinal entre medições.

![Comparações de tempo emparelhadas](SIEVE/result.svg)

[Tempos e desenho fatorial de SIEVE](SIEVE/README.md) · Para distinguir o custo de voltar a selecionar séries já resolvidas do custo de manter o índice, transferir essas séries para uma lista de valores exatos e medir também o tempo de manutenção.

## Reprodução local

Em Unix com Python 3.12, executar na raiz do repositório.

```sh
python3.12 -B portfolio/round3/verify.py
```

A [verificação](verify.py) trabalha numa cópia temporária. Repete a pontuação das respostas guardadas, os cálculos de LIMEN, o controlo dos identificadores e os contrastes dos dois registos de tempos. Regenera as [figuras](plots.py) e compara doze ficheiros byte a byte. A inferência e a cronometragem original ficam preservadas. Cada via inclui os comandos para novas execuções. As famílias de desenvolvimento de VELMA e os sinais de SIEVE foram reutilizados. As contagens de LIMEN descrevem o espaço enumerado. Esta ronda não mede generalização externa.
