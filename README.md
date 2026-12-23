# Axolotl.dl

**Build networks. Understand learning.**

No laboratório Synapse, uma rede de módulos adaptativos parou de aprender. Com o axolote Axolotl, você religa a rede neurônio por neurônio e vê, em cada missão, como pesos, ativações e gradientes transformam sinais em representações. Jogo nº 16 da [Code Fauna](https://yucavalcante.com/code-fauna/), trilha Inteligência artificial.

- Jogo: https://yucavalcante.com/axolotl-dl/
- Ementa: https://yucavalcante.com/axolotl-dl/ementa/
- Aulas para ler sem JavaScript: https://yucavalcante.com/axolotl-dl/aulas/
- GDD: [docs/gdd/axolotl-dl.md](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/axolotl-dl.md) no hub

## O jogo

Deep learning do zero, em português e inglês, sem instalar nada e sem conta.

- **18 mundos em 4 atos** (Descobrir, Fundamentar, Investigar, Entregar). Cada mundo é um neurônio de vidro na rede do laboratório, que acende quando você o conclui: tensores, neurônio, forward, gradiente, backprop, otimização, camadas densas, generalização, convolução, visão, sequências, embeddings, atenção, transformers, modelos generativos, avaliação, eficiência e o projeto final.
- **34 missões**, cada uma um caso com abertura, etapas, um caso novo para transferir a ideia e a regra que vai para o diário. Os 4 desafios de ato fecham cada camada da rede.
- **6 tipos de exercício**: escolha, várias certas, classificar, ordenar, conta e **laboratório**. No laboratório a pessoa muda camadas, neurônios, ativação, taxa de aprendizado, otimizador, dropout ou parada antecipada, e uma rede neural de verdade treina na tela (`js/jogo/rede.js`, JavaScript puro, sem bibliotecas), com o mapa de decisão e as curvas de perda de treino e de validação.
- **Ajuda em degraus**: duas dicas e depois "Ver o raciocínio" (a etapa conta como demonstração e rende metade do XP).
- **Certeza antes de responder** na primeira etapa de cada missão, revisão espaçada (Leitner), "Já sei um pouco" por ato, sequência de dias, meta semanal, níveis de Larva a Mestre do Synapse e contas de vidro como selos.
- **Projeto final**: "Duas redes, uma comparação honesta", relatório com 7 decisões e nota mínima 70.
- **Certificado com código** (sigla AXL), conferido pelo banco no servidor; conta opcional com Google, GitHub ou Microsoft.
- Arte em **vidro de maçarico num aquário sob luz negra**: o vidro comum quase some, o vidro reagente acende. Axolote leucístico (Axolotl), peixe-zebra (Téo, aprendiz) e água-viva-de-água-doce (Profa. Hana, mentora).

## Como mexer

- Conteúdo das missões: `ferramentas/ato1.py` a `ato4.py` e `ferramentas/projeto_final.py` (helpers em `ferramentas/conteudo.py`). Depois: `python3 ferramentas/gerar_conteudo.py` (escreve `conteudo/jogo.json`), `python3 ferramentas/conferir_respostas.py` (a certa não pode ser sempre a mais longa nem ficar sempre no mesmo lugar), `python3 ferramentas/gerar_pagina.py` (o `index.html`) e `python3 ferramentas/gerar_aulas.py` (as páginas de `aulas/`).
- Laboratórios: cada exercício `lab` tem `dados`, `inicial`, `solucao` e `meta`. `node testes/laboratorio.mjs` confere que a configuração inicial falha e a solução cumpre a meta.
- Ementa: `conteudo/site.json` e `python3 scripts/gerar.py` (escreve `ementa/index.html`).
- Motor do jogo: `js/jogo/` (módulos ES, sem build). Estilo: `css/jogo.css`; aulas e 404: `css/aula.css`.
- Arte: `ferramentas/arte/` (SVG com filtros de vidro, renderizado com Playwright e convertido para WebP: `python3 ferramentas/arte/renderizar.py`).
- Banco: `supabase/esquema.sql` (rodar uma vez no SQL Editor do projeto comum da Code Fauna).

## Testes

```sh
npm install --no-save playwright@1.66.0 axe-core@4
mkdir -p code-fauna/js && printf '// vazio\n' > code-fauna/js/medicao.js
python3 -m http.server 8765 &
node testes/laboratorio.mjs                           # os 6 laboratórios: inicial falha, solução cumpre
node testes/jogo.mjs http://localhost:8765/          # joga as 34 missões, projeto, certificado, revisão, inglês e celular
node testes/conta.mjs http://localhost:8765/         # conta opcional com o Supabase simulado
node testes/acessibilidade.mjs http://localhost:8765/ # axe WCAG 2.2 AA em todas as telas, 3 larguras
```

O CI (`.github/workflows/testes.yml`, check `conteudo`) roda tudo isso e confere se os arquivos gerados estão em dia. Detalhes em [ACESSIBILIDADE.md](ACESSIBILIDADE.md) e [AUDITORIA-UIUX.md](AUDITORIA-UIUX.md).

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Fontes sob SIL OFL 1.1 (`fontes/OFL.txt`); supabase-js sob MIT (`js/vendor/LICENSE-supabase-js.txt`). Nome e logo seguem a política de marca da Code Fauna.
