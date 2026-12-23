# Auditoria de UI/UX e arte do Axolotl.dl

Cada versão do jogo passou por um crítico de arte e UI/UX antes de ir ao ar, com capturas de todas as telas no computador (1440×900) e no celular (iPhone 13): primeira visita, início, rede inteira, mundo aberto, abertura da missão, pergunta, retorno, laboratório, diário, conquistas e ementa.

## Rodadas

| Rodada | Veredito | O que pediu |
|---|---|---|
| 1 | Reprovado (15 correções) | Identidade de vidro em todas as telas, não só na cena do topo; menos painéis genéricos. |
| 2 | Reprovado (11 obrigatórios) | Anatomia do axolote (cabeça larga, pescoço, 3 brânquias por lado), missão dentro do tanque, axolote e balão juntos no celular, tabela da matriz cabendo em 390 px, esferas apagadas como vidro, diário e ementa sem grade de cartões. |
| 3 | Reprovado (6 obrigatórios) | Rosto do axolote sumindo no início, tanque cortado no celular, rede do celular sem fios, mascote fixo cobrindo o texto, esferas apagadas opacas, diário ainda em grade. |
| 4 | Reprovado (5 obrigatórios) | Atos de 5 esferas com esfera sobrando, rede da ementa sem fios, tanque e Princípios da ementa no celular, diário estreito no celular. |
| 5 | Reprovado (1 obrigatório) | Etiqueta "Palavras do caso" cortada na missão do PC. |
| 6 | **Aprovado com retoques** | Os retoques abaixo foram todos feitos nas rodadas 7 a 10. |
| 7 | Reprovado | Axolote sem corpo no fim das páginas, legendas dos personagens presas ao bicho errado no celular, balão cobrindo conteúdo, topo da ementa diferente do jogo, cascalho com corte reto, fios começando no ar. |
| 8 | Aprovado com retoques | Cauda fora do vidro na ementa, larguras, engrenagem reconhecível, bolhinha opaca, fio dos Princípios, frascos, rodapé, botão Continuar curto. |
| 9 | Aprovado com retoques | Frascos de "Sobre o curso" estreitos, rodapé da tela inicial, espaço entre links do rodapé. |
| 10 | **Aprovado** | Último retoque (fios presos ao gargalo dos frascos) conferido. |

## Decisões que saíram das rodadas

- A troca de rosto do axolote espera a nova camada ser decodificada (`js/jogo/mascote.js`), para ele nunca aparecer sem rosto.
- No celular, o tanque do topo é uma cena própria, quadrada (`img/cena-fundo-cel.webp`), em vez de um recorte da cena larga.
- No celular, a rede desce em zigue-zague, uma esfera por degrau, com fios em S entre esferas seguidas; cada ato começa do lado em que o anterior terminou. Igual no jogo e na ementa.
- Esferas e contas apagadas são vidro limpo: miolo vazio, borda clara e grossa, reflexo em arco e bolhas.
- Diário: um fio central com as placas alternando de lado em ordem de leitura.
- Na missão do PC, a coluna de etiquetas rola (região focável por teclado) em vez de cortar cartões.

## Decisões das rodadas 7 a 10

- No celular, cada fala do Axolotl fica aberta o tempo de leitura (4,5 a 14 s) e recolhe sozinha; ao rolar ela também recolhe, e tocar no Axolotl traz a fala de volta. Recolhido, aparece uma bolhinha "…".
- O Axolotl só aparece quando todas as camadas carregaram, e no fim do diário e das conquistas ele só reage quando entra na tela.
- O Axolotl descansa no cascalho no fim do diário, das conquistas e da página do mundo; nessas páginas há um só leito de cascalho (o rodapé não repete a faixa).
- Faixas de cascalho no meio da página sobem e somem em degradê, sem corte reto.
- Topo da ementa igual ao do jogo: ‹ Code Fauna, marca, EN, engrenagem de ajustes (na ementa abre "Pausar animações") e a pílula ("Entrar" no jogo, "Jogar" na ementa, que não tem conta).
- Nenhum fio começa ou termina no ar: frascos com uma barra por linha, cartão do ato apoiado no cascalho, fio do diário e dos Princípios terminando na última esfera, barra do ato do celular terminando antes dos fios laterais.

## Retoques que ficaram para depois

Nenhum: o crítico aprovou sem pendências na rodada 10.
