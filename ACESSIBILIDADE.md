# Acessibilidade do Axolotl.dl

Auditoria feita em 23/12/2026, no mesmo formato da do Silk.web e do Elephant.gov. Meta: WCAG 2.2 nível AA em todas as telas do jogo, da ementa, das aulas e da página 404.

## Como foi feita

O script `testes/acessibilidade.mjs` abre o site no Chromium (Playwright) e passa o [axe-core](https://github.com/dequelabs/axe-core) com as regras WCAG 2.0, 2.1 e 2.2 (A e AA) e as boas práticas. Além do axe, ele confere em cada tela:

- se a página rola para o lado (não pode; WCAG 1.4.10);
- se algum alvo de toque fica menor que 24 × 24 px (WCAG 2.5.8), fora links dentro de texto corrido.

Roda em três tamanhos: computador (1280 × 900), celular (iPhone 13) e 320 px de largura. As telas do jogo rodam em português (com "reduzir movimento" ligado) e em inglês. O CI (`.github/workflows/testes.yml`, check `conteudo`) roda a auditoria em todo PR, e o PR só entra com zero problemas.

## Telas auditadas

- Início com progresso (cena do aquário, placar, bancada de frascos e a rede com os 17 neurônios e o projeto final, os futuros apagados) e a janela de ajustes.
- Mundo aberto, diário de regras, contas de vidro (selos), certificado, revisão espaçada, "Já sei um pouco" e projeto final.
- Missão em tela focada: abertura; uma pergunta de cada tipo (escolha, classificar, ordenar, laboratório e conta), cada uma vazia, com o aviso de resposta em branco e com o acerto depois de uma dica; e uma resposta errada.
- Bancada do maçarico (nível avançado): a entrada no início sem progresso, a bancada com peças guardadas e com peças prontas, a peça dentro da página do mundo, as contas novas, o guia de três oficinas e uma etapa sem código de cada tipo. Nas etapas de código: antes de rodar, sem o Python (internet fora), solução comentada, erro do Python, código certo, gráfico com os números abertos e a peça pronta.
- Ementa (`/ementa/`), índice das aulas, as aulas dos mundos 1 e 10 e a página 404.

Resultado: **0 problemas** nas três larguras, em português e inglês.

## O que mais o jogo faz

- Tudo funciona pelo teclado: escolhas são `radio` e `checkbox` nativos dentro de rótulos; ordenar tem botões "subir" e "descer"; no laboratório cada ajuste é um `select` ou `checkbox` com rótulo, e "Treinar a rede" é um botão.
- O laboratório não depende só da imagem: depois de treinar, uma linha de texto anunciada ao leitor de tela (`aria-live`) diz a época final, as perdas de treino e de validação, a acurácia e se a meta foi cumprida. As duas curvas do gráfico têm cores e legenda escrita.
- No editor das oficinas, Tab sai do campo como em qualquer outro, então o teclado não fica preso; o recuo tem botão próprio e o Enter mantém o recuo da linha. Os botões de símbolos ajudam quem digita no celular. Todo gráfico tem os mesmos números numa tabela em "Ver os números". O tempo correndo durante um treino não é lido a cada segundo pelo leitor de tela.
- O foco vai para o título de cada passo da missão; acerto e erro são anunciados e explicados em texto, nunca só por cor.
- "Reduzir movimento" (do sistema ou dos ajustes) para o Axolotl, as partículas e as transições; a reação ao acerto vira só a troca de rosto.
- Ajustes de texto maior e de alto contraste; sons desligados por padrão.
- Páginas de aula legíveis sem JavaScript.
- Testes com pessoas e tecnologias assistivas ainda são necessários antes de declarar conformidade total.
