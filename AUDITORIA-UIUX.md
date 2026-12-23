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
| 6 | **Aprovado com retoques** | |

## Decisões que saíram das rodadas

- A troca de rosto do axolote espera a nova camada ser decodificada (`js/jogo/mascote.js`), para ele nunca aparecer sem rosto.
- No celular, o tanque do topo é uma cena própria, quadrada (`img/cena-fundo-cel.webp`), em vez de um recorte da cena larga.
- No celular, a rede desce em zigue-zague, uma esfera por degrau, com fios em S entre esferas seguidas; cada ato começa do lado em que o anterior terminou. Igual no jogo e na ementa.
- Esferas e contas apagadas são vidro limpo: miolo vazio, borda clara e grossa, reflexo em arco e bolhas.
- Diário: um fio central com as placas alternando de lado em ordem de leitura.
- Na missão do PC, a coluna de etiquetas rola (região focável por teclado) em vez de cortar cartões.

## Retoques que ficaram para depois

- Celular: o conjunto fixo de axolote e balão ainda cobre conteúdo durante a rolagem; recolher o balão ao rolar ou levá-lo para o fluxo da página. A folga no fim pode encolher.
- PC: ao mostrar "Ainda não", rolar até o retorno ficar inteiro acima da barra fixa.
- Fios entre atos na rede do celular: ancorar na borda da esfera e passar por trás da barra do ato.
- Ementa: "Missão de exemplo" com placas alternadas como o diário; personagens no mesmo trecho de aquário em vez de cartões; barra do topo igual à do jogo; fim orgânico das faixas de cascalho.
- Página do mundo no celular: apoiar o axolote no cascalho.
- Mascote também no diário e nas conquistas.
