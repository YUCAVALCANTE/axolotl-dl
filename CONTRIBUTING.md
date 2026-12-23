# Como contribuir

1. Abra uma issue contando o que quer mudar (erro de conteúdo, tradução, acessibilidade, ideia de missão).
2. Faça um fork, crie uma branch com nome descritivo e mande um pull request para a `main`.
3. Missões ficam em `ferramentas/ato*.py`; depois de editar, rode `python3 ferramentas/gerar_conteudo.py`, `python3 ferramentas/conferir_respostas.py`, `node testes/laboratorio.mjs`, `python3 ferramentas/gerar_pagina.py` e `python3 ferramentas/gerar_aulas.py`. Nunca edite `conteudo/jogo.json`, `index.html` ou `aulas/` à mão.
4. As oficinas de código ficam em `ferramentas/oficinas/`; depois de editar, rode `python3 ferramentas/gerar_oficinas.py`, `python3 ferramentas/gerar_caderno.py` e `python3 testes/oficinas.py` (com NumPy). Toda etapa de código precisa de pelo menos dois enganos comuns que as provas recusem, e a última etapa de cada oficina é uma função em branco. Nunca edite `conteudo/oficinas/` à mão.
5. Rode os testes do README com a página servida localmente. O check `conteudo` do CI precisa passar.

Regras de conteúdo: todo texto em português e inglês; casos realistas e fictícios (nenhuma empresa ou pessoa real); cada exercício com duas dicas e explicação de cada alternativa; cor nunca como único sinal; linguagem simples, para quem nunca treinou uma rede neural. O currículo segue o GDD do Axolotl.dl no hub da Code Fauna: mudanças de currículo começam lá.

Ao contribuir, você concorda em licenciar o código sob AGPL-3.0 e o conteúdo sob CC BY-NC-SA 4.0.
