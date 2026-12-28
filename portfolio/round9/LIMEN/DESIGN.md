# Leitura e desenho antes do cálculo

Base de desenvolvimento dd7da41. A [ronda 8](../../round8/LIMEN/README.md) encontrou duas árvores com garantia de três decisões em cinco sobre E ∪ M ∪ R. Uma pede informação final em dois de 29 ramos e outra em três de 26. Os ramos são definidos pela própria política. A contagem não fornece a frequência das perguntas.

Fixar as duas medições, as origens admissíveis e os cinco limiares. Cobrar a por comparação informativa entre medições e b por comparação no fim, com preços não negativos e aditivos. Uma comparação constante pode ser omitida. Excluir custos comuns das medições e computação local. Preservar a garantia no domínio contínuo, incluindo respostas de fronteira, mesmo se o cenário de frequência lhes der massa zero.

Primeira comparação. Usar os mesmos estados físicos para ambas as árvores e isolar a diferença no índice 2 de BC. Calcular o máximo por execução e o custo médio em função da lei conjunta, sem independência presumida. Verificar todas as opções locais anteriores. Se outra política reduzir o custo, incluí-la na fronteira. Se o máximo empatar, distinguir as árvores pelo custo médio e pelo arrependimento máximo face à melhor árvore, identificando o comparador. Se o preço ou a frequência não forem conhecidos, dar a região de escolha e o empate, sem escolher um cenário vencedor.

Ilustração sintética exata. Dar o mesmo peso às origens 0,30, 0,48 e 0,80 s e aos pontos médios de células de 0,5 s nas residências admissíveis de B, C e D, independentemente. A não entra nas consultas e pode ser fixada em zero. Usar também reponderações por fator quatro dentro e fora do evento de pedido final da árvore de 26 ramos com BC = 2, condicionadas a esse índice e preservando a sua massa. Avaliar a/b em 0, 1/4, 1/2, 1 e 2 e nos empates exatos. Sem estimação de frequências reais. Verificar os resultados por contagem independente e reconstrução das decisões da ronda 8. Parar após estas comparações. Não gerar reservas.

### Extensão após leitura das opções e antes da avaliação dos custos

O ficheiro de opções admite também CD sem bit intermédio em BC = 2, com pedido final se CD = 3. Incluir esta alternativa de 26 ramos na comparação. A reponderação declarada acima continua definida pelo evento D = 1. Para a análise sem frequências, verificar se ambos os eventos de pedido podem ocorrer separadamente e juntos. Restringir a comparação a políticas deterministas.

### Diagnóstico posterior à primeira enumeração

Na malha declarada os eventos de D e CD coincidiram nos dez estados com BC = 2. A verificação inicial exigia incorretamente que essa malha realizasse as quatro combinações de eventos. Preservar integralmente os 120 estados e as três ponderações. Para verificar os limites no domínio contínuo, acrescentar separadamente duas testemunhas construídas com δ = 0,30 s, B = 0,85 s e C = 1,60 s. Variar D entre 1,40 e 2,40 s. Não atribuir massa a estas testemunhas nos cenários originais.
