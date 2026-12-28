# SIEVE — Series Identification by Evaluating Visit Estimates

[Plano](../../plans/SIEVE.md) · [Métodos da quarta ronda](../../round4/SIEVE/README.md) · Desenvolvimento sintético sobre `32f850f`

## Quando compensa adiar o cálculo?

**Nas mesmas 1 200 séries completas, o método mais rápido mudou com os pedidos.** Ao repetir 30 vezes a tolerância τ = 4, o híbrido (HY) venceu o cálculo imediato ordenado (IS) nos 16 pares das duas medições. Poupou 6,88 e 5,72 ms nas medianas emparelhadas. Ao consultar 30 tolerâncias distintas, HY venceu apenas 2 dos 16 pares e custou mais 3,94 e 1,75 ms. A construção mais barata de HY compensou enquanto os pedidos voltaram a selecionar as mesmas séries.

Com cinco atualizações, as medianas de parede favoreceram HY nas nove combinações de volume e ciclo nas duas medições. A vantagem variou muito. Em 30 pedidos fixos, HY poupou 10,31 e 10,52 ms. Com 30 tolerâncias distintas, a poupança caiu para 1,01 e 0,55 ms, com diferenças individuais de −7,66 a +0,90 ms e de −6,33 a +15,04 ms. **Este último regime não permite escolher um vencedor estável.**

## Mapa dos tempos de parede

Cada célula mostra a mediana de HY menos IS em ms na primeira e na segunda medição, por esta ordem. Valores negativos favorecem HY. Cada mediana usa oito pares de execuções adjacentes, com a ordem dos métodos alternada. Os tempos incluem construção, manutenção e materialização de todos os conjuntos de identificadores.

| Atualizações | Pedidos totais | τ = 4 repetido | Ciclo de 4 | Ciclo de 30 |
|---:|---:|---:|---:|---:|
| 0 | 6 | −3,94 / −3,65 | −0,42 / −1,08 | −1,01 / −1,22 |
| 0 | 30 | −6,88 / −5,72 | +1,62 / +0,75 | +3,94 / +1,75 |
| 0 | 90 | −2,07 / −2,49 | −0,05 / +0,87 | +2,03 / +3,29 |
| 1 | 6 | −5,12 / −7,34 | +0,44 / −2,23 | −1,48 / +0,46 |
| 1 | 30 | −3,93 / −1,94 | +0,78 / +4,49 | +2,41 / +2,21 |
| 1 | 90 | −4,01 / −3,13 | +0,47 / −0,06 | +2,33 / +1,32 |
| 5 | 6 | −9,08 / −11,16 | −2,33 / −3,52 | −3,11 / −4,98 |
| 5 | 30 | −10,31 / −10,52 | −2,25 / −4,62 | −1,01 / −0,55 |
| 5 | 90 | −1,30 / −8,56 | −0,47 / −0,84 | −0,12 / −4,55 |

O controlo de um único pedido a τ = 4 sem atualização deu −0,84 e −3,10 ms, com HY mais rápido em 4/8 e 5/8 pares. Para 90 pedidos em ciclos de 30 com cinco atualizações, a diferença mediana de CPU foi +1,40 e −3,92 ms. A direção dependeu da repetição técnica.

## De onde vem a diferença?

IS ordena todos os desacordos D. HY conserva limites para as séries pendentes e transfere para a lista exata as séries cujo D calcula. Ambos devolvem os identificadores com D > τ. Com cinco atualizações e 30 tolerâncias distintas, HY poupou 4,49 e 4,56 ms na construção e 2,75 e 3,14 ms na manutenção acumulada. As consultas custaram mais 6,54 e 6,79 ms. As medianas por fase não são aditivas. Os tempos totais foram calculados dentro de cada execução antes de emparelhar.

Os dois métodos reutilizam os seus índices. Nenhum memoriza o conjunto final de respostas por tolerância. Um concorrente que guardasse esse conjunto até à atualização seguinte poderia alterar o resultado. O próximo teste deve cruzar essa reutilização com várias tolerâncias fixas, cobrando cópia da resposta e invalidação. Isso separaria o efeito de repetir pedidos da composição específica das séries selecionadas por τ = 4.

## Desenho e verificação

Usámos os [sinais da primeira ronda](../../runs/SIEVE/README.md) em memória e as implementações HY e IS sem alteração. O ciclo curto percorre 4, 0, 2 e 8. O longo continua pelos restantes múltiplos de 0,5 de 0 a 14,5 em ordem crescente. Com seis pedidos, o ciclo longo visita seis tolerâncias. Cada ciclo continua entre versões. Distribuímos o total de pedidos igualmente pelas versões. Com 30 pedidos, há 30, 15 ou 5 consultas por versão, respetivamente. A frequência mede atualizações por pedido, sem simular intervalos de chegada.

Sem atualização, todas as consultas usam os sinais completos. Nos restantes ensaios, as últimas 6 de 64 ou 51 de 512 leituras chegam num lote ou em cinco lotes quase iguais. Cada atualização inclui o intervalo de ligação. A alteração da frequência muda também a versão observada em cada pedido. Assim, a comparação mede o custo de cada sequência completa. A preparação comum das versões, a referência e a verificação ficam fora dos relógios por método.

As **36 320 consultas cronometradas** coincidiram com os identificadores da referência racional independente. Os testes cobrem os controlos da ronda anterior, todas as versões intermédias, empates, repetição de pedidos e a separação entre séries exatas e pendentes. Não houve utilização de coleções externas nem de dados de confirmação. A variação entre pares mede a execução local, sujeita a carga concorrente.

## Reprodução offline

Em Python 3.12.12 sobre macOS, os processos de medição consumiram 21,02 e 24,24 s de CPU, 21,81 e 25,13 s de parede e no máximo 64 MiB de memória residente. Executar nesta pasta com biblioteca padrão em Unix. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO` aos comandos de verificação e medição.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat.csv --check
python3.12 -B run.py --measure nova.csv --summary novo_resumo.csv
```

[Primeira execução](timing.csv) · [Resumo](summary.csv) · [Repetição independente do processo](repeat.csv) · [Segundo resumo](repeat_summary.csv)

Os ficheiros brutos apresentam nanossegundos por fase. Os resumos apresentam ms, extremos, razão HY/IS e número de pares favoráveis a HY. A verificação repete cada combinação uma vez, reconstrói os controlos e confere as somas arquivadas. A medição recusa sobrescrita.
