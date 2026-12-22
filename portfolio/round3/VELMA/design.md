# Desenho anterior à inferência · desenvolvimento

Na [segunda ronda](../../round2/VELMA/README.md), as 32 séries deram zero acertos e os 32 enunciados com os limites isolados deram 32. Se destacar os dois instantes bastar para recuperar a diferença, a versão com marcas nos limites deverá superar a neutra e os placebos. Se todos os pares marcados induzirem a respetiva diferença, a resposta poderá seguir a pista mesmo quando incorreta. Se o contraste desaparecer, permanece aberta a necessidade de identificar explicitamente os papéis dos tempos ou de retirar outros números.

Reutilizar exclusivamente D01–D08, duas irmãs e dois deslocamentos (0 e +5 s). Antes de avaliar qualquer pergunta, verificar com o tokenizador dos pesos admitidos que só mudam os dois tokens de marcação face ao neutro. Conservar integralmente a pergunta, os dados, a regra e a instrução de saída. Antepor a cada tempo a etiqueta uniforme `normal` ou o destaque `marked`, sem anunciar a função dos dois instantes. Contar posições a partir de 1.

| Versão | Posições marcadas | Função |
|---|---|---|
| neutral | nenhuma | controlo de comprimento e formato |
| target | 2, 5 | entrada e primeira leitura exterior após a visita |
| early | 1, 4 | mesma separação, uma posição antes |
| late | 3, 6 | mesma separação, uma posição depois |
| inner | 3, 4 | mesmo centro ordinal, menor separação |

Os três placebos omitem ambos os limites. Registar índices em tokens, distância temporal entre marcas, coincidência com a verdade e frequência de respostas iguais à diferença marcada. A localização correta é fixa e confunde-se com a posição. Não atribuir o contraste exclusivamente à relevância da pista.

Uma chamada por combinação em ordem baralhada fixa, 160 ao todo, sem repetição ou afinação. Usar o modelo, leitor e descodificação da segunda ronda, até 32 tokens incluindo terminador. O formato principal exige inteiro não negativo isolado. Respostas inválidas contam como erros. Calcular erro absoluto médio nas válidas com denominador explícito.

Medida principal por série, acerto exato com marcas corretas menos acerto neutro e menos média de early e late. Mostrar também cada placebo, ganhos e perdas, variação ao retirar cada família e diferença de erro absoluto nas respostas válidas comuns. Medir a variação da estimativa após +5 s, a sua mediana e a recuperação exata de +5 s por irmã. Sem ganho sobre ambos os controlos principais, não alegar recuperação específica. Se surgir ganho, verificar se depende de uma família e se acompanha o deslocamento antes de propor novos formatos. Não extrapolar para além deste gerador. Sem teste reservado.
