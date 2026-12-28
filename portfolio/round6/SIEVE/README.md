# SIEVE — Series Identification by Evaluating Visit Estimates

[Plano](../../plans/SIEVE.md) · [Quinta ronda](../../round5/SIEVE/README.md) · Desenvolvimento sintético sobre `8300680`

## O que se ganha ao guardar respostas completas?

**Com tolerância fixa, memorizar reduziu o tempo das consultas em 24 das 24 condições para o índice imediato (IS) e em 23 das 24 para o híbrido (HY), em cada execução.** A redução do tempo total foi menos regular. A construção e a manutenção dos índices pesam mais do que muitas das consultas que a memória evita.

Quando ambos guardaram as respostas, o híbrido (HYc) terminou mais cedo na mediana em 24/24 condições na primeira execução e 23/24 na segunda, face ao imediato (ISc). Contudo, a fase de consulta de HYc demorou mais em 24/24 e 23/24 condições. **A vantagem de HYc veio sobretudo da construção mais barata.** A diferença mediana nessa fase foi −6,48 e −9,68 ms. Na fase de consulta foi +1,89 e +2,45 ms. A única inversão do tempo total ocorreu na segunda execução com 90 pedidos a τ = 2 e sem atualização (+0,47 ms, quatro vitórias em oito pares).

### Comparações com tolerância fixa

Diferenças de parede em ms, primeiro método menos segundo. Cada célula apresenta a primeira e a segunda execução. Calculámos a diferença dentro de cada par, a mediana dos oito pares de cada condição e depois a mediana das 24 condições com pesos iguais. Os tempos por fase não se somam após calcular as medianas.

| Comparação | Consultas | Total | Pares com menor tempo total, de 192 |
|---|---:|---:|---:|
| ISc − IS | −0,25 / −0,36 | −0,53 / −0,55 | 102 / 105 |
| HYc − HY | −1,09 / −2,05 | −1,05 / −4,46 | 108 / 115 |
| HYc − ISc | +1,89 / +2,45 | −6,74 / −11,49 | 155 / 164 |
| HY − IS | +2,87 / +4,74 | −6,79 / −8,46 | 151 / 152 |

A diferença total de CPU entre HYc e ISc foi −6,11 e −7,39 ms. Mesmo sem memorizar, HY já tinha vantagem sobre IS em grande parte destas cargas. A comparação entre os dois índices com memória não mede isoladamente o benefício de memorizar.

### O que muda quando a tolerância varia?

Nas séries completas, τ = 0, 2, 4 e 8 devolveram respetivamente 800, 512, 338 e 160 identificadores por pedido. Com 30 pedidos fixos sem atualização houve 29 reutilizações em cada caso. HYc venceu ISc na mediana para as quatro tolerâncias nas duas execuções. A dimensão da resposta e o número de séries que exigem cálculo exato variam em conjunto.

Com ciclos de quatro tolerâncias, o contraste total HYc − ISc mudou de +2,50 para −5,49 ms entre execuções, considerando as seis combinações de volume e atualização. Com ciclos de 30, favoreceu ISc nas duas (+2,24 e +3,01 ms). Os pedidos repetidos só permitem reutilização dentro da mesma versão. Em 90 pedidos com ciclo de 30, passar de zero para uma e depois cinco atualizações reduziu as reutilizações de 60 para 30 e zero. Neste último cenário, cada versão recebeu apenas 15 pedidos distintos.

## Desenho e testes

Os [1 200 sinais de desenvolvimento](../../runs/SIEVE/README.md) e as implementações [IS e HY](../../round4/SIEVE/run.py) são os mesmos da ronda anterior. Cruzámos 30 ou 90 pedidos com zero, uma ou cinco atualizações e seis sequências. Quatro repetem uma tolerância fixa. O ciclo curto percorre 4, 0, 2 e 8. O longo acrescenta os restantes múltiplos de 0,5 de 0 a 14,5 por ordem crescente. Distribuímos os pedidos igualmente pelas versões, mantendo a posição no ciclo. Sem atualização, usámos os sinais completos. Nos restantes casos, as últimas 6 de 64 ou 51 de 512 leituras chegaram num ou cinco lotes.

Cada versão com memória guarda um conjunto por tolerância. O primeiro pedido calcula e guarda o conjunto. Todos os pedidos, incluindo o primeiro, devolvem uma cópia independente. Cada atualização apaga todas as respostas antes de incorporar as novas leituras. Os relógios incluem pesquisa, armazenamento, cópia, invalidação e manutenção. A referência, a preparação comum dos sinais e os testes ficam fora dos tempos por método. O máximo observado foi de 7 974 entradas de identificadores guardadas simultaneamente, contando repetições entre conjuntos.

Cada condição teve oito blocos com os quatro métodos em posições equilibradas. A ordem das condições foi baralhada por repetição com sementes fixas. Todas as **138 240 consultas cronometradas** devolveram os identificadores da referência racional independente. Os testes alteram deliberadamente uma resposta devolvida, voltam a pedi-la e verificam a limpeza da memória em cada atualização. Conferem também empates, integridade dos índices e contagens de reutilização.

As execuções em processos separados consumiram 44,59 e 53,27 s de CPU, 52,69 e 75,80 s de parede e até 61,6 MiB de memória residente em macOS com Python 3.12.12. A carga concorrente não foi isolada. A dispersão entre pares está nos resumos. As duas execuções reutilizam os mesmos sinais. Não houve teste externo.

**Próximo discriminador.** Repetir os pedidos sobre índices já construídos, reiniciando a memória de respostas e mantendo idêntica a sequência de atualizações. Se ISc conservar a vantagem de consulta, medir quantos pedidos por versão compensam a construção mais cara. A posição dessa transição permanece incerta.

## Reprodução offline

Executar nesta pasta em Unix com Python 3.12 e biblioteca padrão. Fora da árvore integrada, acrescentar `--root CAMINHO_DO_REPOSITORIO`. Os comandos de medição recusam sobrescrita.

```sh
python3.12 -B run.py --check
python3.12 -B run.py --archive repeat.csv --check
python3.12 -B run.py --measure nova.csv --summary novo_resumo.csv
```

[Tempos iniciais](timing.csv) · [Contrastes iniciais](summary.csv) · [Segunda medição](repeat.csv) · [Segundos contrastes](repeat_summary.csv)

Os tempos brutos estão em nanossegundos por fase. Os resumos apresentam A − B em ms, extremos, razão A/B e número de pares ganhos por A. A coluna `hits` do resumo conta reutilizações possíveis com memória. A verificação repete cada configuração uma vez e confere os dados arquivados.
