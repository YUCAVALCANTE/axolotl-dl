# Axolotl.dl

**Build networks. Understand learning.**

No laboratório Synapse, uma rede de módulos adaptativos parou de aprender. Com o axolote Axolotl, você religa a rede neurônio por neurônio e vê, em cada missão, como pesos, ativações e gradientes transformam sinais em representações. Jogo nº 16 da [Code Fauna](https://yucavalcante.com/code-fauna/), trilha Inteligência artificial.

- Jogo: https://yucavalcante.com/axolotl-dl/
- Ementa: https://yucavalcante.com/axolotl-dl/ementa/
- Aulas para ler sem JavaScript: https://yucavalcante.com/axolotl-dl/aulas/
- GDD: [docs/gdd/axolotl-dl.md](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/axolotl-dl.md) no hub

## O jogo

Deep learning do zero, em português e inglês, sem instalar nada e com a primeira missão sem conta.

- **18 mundos em 4 atos** (Descobrir, Fundamentar, Investigar, Entregar). Cada mundo é um neurônio de vidro na rede do laboratório, que acende quando você o conclui: tensores, neurônio, forward, gradiente, backprop, otimização, camadas densas, generalização, convolução, visão, sequências, embeddings, atenção, transformers, modelos generativos, avaliação, eficiência e o projeto final.
- **34 missões**, cada uma um caso com abertura, etapas, um caso novo para transferir a ideia e a regra que vai para o diário. Os 4 desafios de ato fecham cada camada da rede.
- **6 tipos de exercício**: escolha, várias certas, classificar, ordenar, conta e **laboratório**. No laboratório a pessoa muda camadas, neurônios, ativação, taxa de aprendizado, otimizador, dropout ou parada antecipada, e uma rede neural de verdade treina na tela (`js/jogo/rede.js`, JavaScript puro, sem bibliotecas), com o mapa de decisão e as curvas de perda de treino e de validação.
- **Ajuda em degraus**: duas dicas e depois "Ver o raciocínio" (a etapa conta como demonstração e rende metade do XP).
- **Certeza antes de responder** na primeira etapa de cada missão, revisão espaçada (Leitner), "Já sei um pouco" por ato, sequência de dias, meta semanal, níveis de Larva a Mestre do Synapse e contas de vidro como selos.
- **Nível avançado, a bancada do maçarico**: 21 oficinas de código em Python que rodam no navegador (Pyodide + NumPy), com 111 etapas, 85 delas de código. A pessoa escreve entropia cruzada estável, um autograd, SGD com momento, Adam e AdamW, uma MLP, convolução, RNN e GRU, atenção com máscara e cache, um mini-GPT com tokenizador BPE, um modelo de difusão, quantização, poda e LoRA, conta os parâmetros e as operações da AlexNet, da VGG e da ResNet, faz data augmentation e transfer learning, autoencoders subcompletos, esparsos, denoising, contrativos e empilhados, e três casos reais (câncer de mama, churn e detecção de intrusão), conserta treinos quebrados e executa o projeto final. Cada oficina abre quando o mundo dela é concluído e termina com uma função em branco. É um extra: fica num campo à parte (`avancado`) e não muda missões, projeto nem certificado. As 34 missões + 21 oficinas de código formam o curso inteiro.
- **Caderno de PyTorch** para o Colab (`cadernos/do-numpy-ao-pytorch.ipynb`), ligado à oficina "Do NumPy ao PyTorch".
- **Projeto final**: "Duas redes, uma comparação honesta", relatório com 7 decisões e nota mínima 70.
- **Certificado com código** (sigla AXL), conferido pelo banco no servidor; conta com Google, GitHub ou Microsoft.
- Arte em **vidro de maçarico num aquário sob luz negra**: o vidro comum quase some, o vidro reagente acende. Axolote leucístico (Axolotl), peixe-zebra (Téo, aprendiz) e água-viva-de-água-doce (Profa. Hana, mentora).

## Como mexer

- Conteúdo das missões: `ferramentas/ato1.py` a `ato4.py` e `ferramentas/projeto_final.py` (helpers em `ferramentas/conteudo.py`). Depois: `python3 ferramentas/gerar_conteudo.py` (escreve `conteudo/jogo.json`), `python3 ferramentas/conferir_respostas.py` (a certa não pode ser sempre a mais longa nem ficar sempre no mesmo lugar), `python3 ferramentas/gerar_pagina.py` (o `index.html`) e `python3 ferramentas/gerar_aulas.py` (as páginas de `aulas/`).
- Laboratórios: cada exercício `lab` tem `dados`, `inicial`, `solucao` e `meta`. `node testes/laboratorio.mjs` confere que a configuração inicial falha e a solução cumpre a meta.
- Oficinas de código: um arquivo por oficina em `ferramentas/oficinas/` (a linguagem das etapas está explicada em `base.py`). `python3 ferramentas/gerar_oficinas.py` escreve `conteudo/oficinas/`; `python3 ferramentas/gerar_caderno.py` escreve o caderno do Colab. O Python que roda no navegador está em `js/python/`: `trabalhador.js` (Web Worker que abre o Pyodide), `preludio.py` (roda o código e as provas) e `synapse.py` (um mini-PyTorch em NumPy). O jogo interrompe um código depois de 40 s, e um botão deixa parar antes. O código escrito fica só no aparelho.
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
pip install numpy==2.0.2 && python3 testes/oficinas.py   # as 21 oficinas: soluções passam, enganos e esboços não, cada treino em até 3 s
node testes/jogo.mjs http://localhost:8765/          # joga as 34 missões, projeto, certificado, revisão, inglês e celular
node testes/bancada.mjs http://localhost:8765/       # joga as 21 oficinas com o Python no navegador (baixa o Pyodide do jsDelivr)
node testes/conta.mjs http://localhost:8765/         # conta com o Supabase simulado
node testes/acessibilidade.mjs http://localhost:8765/ # axe WCAG 2.2 AA em todas as telas, 3 larguras
```

O CI (`.github/workflows/testes.yml`, check `conteudo`) roda tudo isso e confere se os arquivos gerados estão em dia. Detalhes em [ACESSIBILIDADE.md](ACESSIBILIDADE.md) e [AUDITORIA-UIUX.md](AUDITORIA-UIUX.md).

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Fontes sob SIL OFL 1.1 (`fontes/OFL.txt`); supabase-js sob MIT (`js/vendor/LICENSE-supabase-js.txt`). Nome e logo seguem a política de marca da Code Fauna.

As oficinas usam o [Pyodide](https://pyodide.org) 0.27.2 (MPL 2.0) e o NumPy (BSD), baixados do jsDelivr só quando a pessoa abre uma oficina de código. As imagens de dígitos (`conteudo/oficinas/digitos.txt`) vêm do conjunto [Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80), de E. Alpaydin e C. Kaynak (UCI Machine Learning Repository), sob CC BY 4.0.

As oficinas do nível avançado mais novas trazem, cada uma, uma amostra pequena de uma base pública, baixada só quando a oficina abre e gerada por `ferramentas/preparar_dados.py`, que confere a soma de verificação de cada arquivo de origem:

- `fashion.txt`: 500 imagens (50 por classe) do conjunto de teste do [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist), da Zalando Research, reduzidas para 14 × 14; licença MIT.
- `mama.txt`: os 569 exames do [Breast Cancer Wisconsin (Diagnostic)](https://archive.ics.uci.edu/dataset/17), de W. Wolberg, W. Street e O. Mangasarian (UCI Machine Learning Repository); CC BY 4.0.
- `churn.txt`: 2.000 dos 7.043 clientes do [Telco Customer Churn](https://github.com/IBM/telco-customer-churn-on-icp4d), base de exemplo da IBM; Apache-2.0.
- `kdd.txt`: 1.140 conexões, sorteadas por tipo, do arquivo de 10% do [KDD Cup 1999](https://archive.ics.uci.edu/dataset/130), de S. Stolfo e colegas (UCI Machine Learning Repository); CC BY 4.0. A cópia foi conferida pela soma SHA-256 que o scikit-learn publica para o mesmo arquivo.
- `pretreino.txt`: pesos de uma rede convolucional pequena treinada pelo próprio script com os dígitos acima (0 a 4), para a oficina de transfer learning.

Os avisos de licença completos (MIT da Zalando e Apache-2.0 da IBM) e o que mudou em cada arquivo ficam em [`conteudo/oficinas/LICENCAS-DADOS.txt`](conteudo/oficinas/LICENCAS-DADOS.txt). Rodar o script de novo com os arquivos de origem dá os mesmos arquivos, byte a byte.
