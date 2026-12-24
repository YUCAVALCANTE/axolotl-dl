#!/usr/bin/env python3
"""Gera as páginas estáticas das aulas do Axolotl.dl (SEO e leitura sem JavaScript).

aulas/index.html lista os 17 mundos; aulas/NN/index.html traz, para cada mundo, as duas missões com o caso,
a ideia central, as palavras novas e a regra que vai para o diário, mais o convite para praticar no jogo.
O conteúdo vem de conteudo/jogo.json (gerado por ferramentas/gerar_conteudo.py).

    python3 ferramentas/gerar_aulas.py             # grava aulas/ e imprime as URLs para o sitemap
    python3 ferramentas/gerar_aulas.py --conferir  # falha se alguma página estiver desatualizada (CI)
"""
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
URL = "https://yucavalcante.com/axolotl-dl/"
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' https://*.goatcounter.com; font-src 'self'; "
       "connect-src 'self' https://*.goatcounter.com; object-src 'none'; base-uri 'self'; form-action 'none'")


def e(s):
    return html.escape(str(s), quote=True)


def rico(s):
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", e(s))


def plano(s):
    return re.sub(r"\*\*([^*]+)\*\*", r"\1", str(s))


def cabeca(titulo, descricao, url, nivel, ld):
    r = "../" * nivel
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0f241c">
<link rel="icon" href="{r}img/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descricao)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{URL}img/og.jpg">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{r}css/jogo.css?v=3">
<link rel="stylesheet" href="{r}css/aula.css?v=1">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/")}
</script>
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
<body class="aula">
<a class="pular" href="#aula">Pular para o conteúdo</a>
<header class="topo">
  <div class="topo-in">
    <a class="voltar-cf" href="/code-fauna/" aria-label="Voltar para a Code Fauna"><span aria-hidden="true">‹</span><span class="vt" aria-hidden="true">Code Fauna</span></a>
    <a class="marca" href="{r}">Axolotl<b>.dl</b></a>
    <nav class="topo-acoes" aria-label="Atalhos"><a class="btn mini" href="{r}">Jogar</a></nav>
  </div>
</header>
'''


RODAPE = '''<footer class="rodape">
  <p>Axolotl.dl faz parte da <a href="/code-fauna/">Code Fauna</a>: jogos educacionais gratuitos e open source. Conteúdo sob CC BY-NC-SA 4.0. O laboratório Synapse e seus casos são fictícios, feitos para ensinar.</p>
  <p class="links"><a href="/code-fauna/privacidade/">Privacidade</a> <a href="/code-fauna/termos/">Termos de uso</a></p>
</footer>
</body>
</html>
'''


def curso():
    return {"@type": "Course", "name": "Axolotl.dl · Curso de deep learning grátis", "url": URL,
            "provider": {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"}}


def pagina_mundo(C, m):
    n = m["numero"]
    url = f"{URL}aulas/{n:02d}/"
    titulo = f'{m["tema"]["pt"]}: aula grátis de deep learning · Axolotl.dl'
    desc = f'Mundo {n} do Axolotl.dl: {m["sabe"]["pt"]} Dois casos do laboratório Synapse, com a ideia, as palavras novas e a regra de cada um.'
    termos = [plano(t["t"]["pt"]) for mid in m["missoes"] for t in C["missoes"][mid].get("termos", [])]
    ld = [{"@context": "https://schema.org", "@type": "LearningResource", "name": plano(m["tema"]["pt"]), "description": desc, "url": url,
           "inLanguage": "pt-BR", "isAccessibleForFree": True, "learningResourceType": ["Lesson", "Game"], "educationalLevel": "Iniciante",
           "teaches": termos, "image": URL + "img/og.jpg", "isPartOf": curso(), "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Code Fauna", "item": "https://yucavalcante.com/code-fauna/"},
              {"@type": "ListItem", "position": 2, "name": "Axolotl.dl", "item": URL},
              {"@type": "ListItem", "position": 3, "name": "Aulas", "item": URL + "aulas/"},
              {"@type": "ListItem", "position": 4, "name": plano(m["tema"]["pt"]), "item": url}]}]
    blocos = []
    for k, mid in enumerate(m["missoes"]):
        mi = C["missoes"][mid]
        ts = "\n".join(f'          <div><dt>{e(t["t"]["pt"])}</dt><dd>{rico(t["d"]["pt"])}</dd></div>' for t in mi.get("termos", []))
        blocos.append(f'''    <section class="pagina capitulo" aria-labelledby="c{k}">
      <p class="kicker">Missão {n}.{k + 1}</p>
      <h2 id="c{k}">{e(mi["titulo"]["pt"])}</h2>
      <p class="caso">{rico(mi["abertura"]["pt"])}</p>
      <h3>A ideia</h3>
      <p>{rico(mi["ideia"]["pt"])}</p>
      {f'<h3>Palavras novas</h3>{chr(10)}        <dl class="termos">{chr(10)}{ts}{chr(10)}        </dl>' if ts else ""}
      <p class="regra-aula"><span>Para o diário:</span> {rico(mi["regra"]["pt"])}</p>
      <p lang="en" class="em-ingles"><span>In English:</span> {e(mi["titulo"]["en"])}. {rico(mi["regra"]["en"])}</p>
    </section>''')
    for o in C["oficinas"]:   # as peças do nível avançado que nascem deste mundo
        if o["mundo"] != n:
            continue
        blocos.append(f'''    <section class="pagina capitulo" aria-labelledby="o-{o["id"]}">
      <p class="kicker">Nível avançado · oficina de código</p>
      <h2 id="o-{o["id"]}">{e(o["titulo"]["pt"])}</h2>
      <p>{rico(o["resumo"]["pt"])} São {o["etapas"]} etapas em Python, no navegador, com cerca de {o["minutos"]} minutos. A oficina abre quando você conclui este mundo no jogo.</p>
      <p><a class="btn couro" href="../../#/oficina">Ver a bancada do maçarico</a></p>
      <p lang="en" class="em-ingles"><span>In English:</span> {e(o["titulo"]["en"])}. {rico(o["resumo"]["en"])}</p>
    </section>''')
    ant = f'<a href="../{n - 1:02d}/">‹ Mundo {n - 1}</a>' if n > 1 else '<span></span>'
    prox = f'<a href="../{n + 1:02d}/">Mundo {n + 1} ›</a>' if n < len(C["mundos"]) else '<a href="../../#/projeto">Projeto final ›</a>'
    return cabeca(titulo, desc, url, 2, ld) + f'''<main id="aula" class="aula-in">
  <nav class="trilha" aria-label="Você está em"><a href="../../">Axolotl.dl</a> › <a href="../">Aulas</a> › Mundo {n}</nav>
  <header class="aula-topo">
    <p class="kicker-claro">Aula grátis · Mundo {n} · <span lang="en">{e(m["nome"])}</span></p>
    <h1>{e(m["tema"]["pt"])}</h1>
    <p class="sub">{e(m["missao"]["pt"])} Ao final, você vai saber: {e(m["sabe"]["pt"])[0].lower()}{e(m["sabe"]["pt"])[1:]}</p>
    <p><a class="btn" href="../../#/mundo/{n}">Praticar este mundo jogando</a></p>
  </header>
{chr(10).join(blocos)}
  <nav class="vizinhos" aria-label="Outros mundos">{ant} {prox}</nav>
</main>
''' + RODAPE


def pagina_indice(C):
    url = URL + "aulas/"
    titulo = "Aulas grátis de deep learning · Axolotl.dl"
    desc = "As 17 aulas do Axolotl.dl para ler sem instalar nada: tensores, neurônio, propagação, gradiente, backpropagation, otimização, redes densas, generalização, convolução, visão, sequências, embeddings, atenção, transformers, modelos generativos, avaliação e eficiência."
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": titulo, "url": url, "itemListElement": [
        {"@type": "ListItem", "position": m["numero"], "url": f'{URL}aulas/{m["numero"]:02d}/', "name": plano(m["tema"]["pt"])} for m in C["mundos"]]}]
    atos = []
    for a, ato in enumerate(C["atos"], 1):
        itens = "\n".join(f'        <li><a href="{m["numero"]:02d}/"><span class="num">{m["numero"]}</span> <span><strong>{e(m["tema"]["pt"])}</strong><br>{e(m["sabe"]["pt"])}</span></a></li>'
                          for m in C["mundos"] if m["ato"] == a)
        atos.append(f'    <section class="pagina capitulo" aria-labelledby="a{a}">\n      <h2 id="a{a}">Ato {a} · {e(ato["nome"]["pt"])}</h2>\n      <ol class="indice">\n{itens}\n      </ol>\n    </section>')
    itens = "\n".join(f'        <li><a href="../#/oficina"><span class="num">{k}</span> <span><strong>{e(o["titulo"]["pt"])}</strong><br>{rico(o["resumo"]["pt"])}</span></a></li>' for k, o in enumerate(C["oficinas"], 1))
    atos.append(f'    <section class="pagina capitulo" aria-labelledby="av">\n      <h2 id="av">Nível avançado · A bancada do maçarico</h2>\n      <p>{len(C["oficinas"])} oficinas de código em Python, no navegador. Cada uma abre quando você conclui o mundo dela.</p>\n      <ol class="indice">\n{itens}\n      </ol>\n    </section>')
    return cabeca(titulo, desc, url, 1, ld) + f'''<main id="aula" class="aula-in">
  <nav class="trilha" aria-label="Você está em"><a href="../">Axolotl.dl</a> › Aulas</nav>
  <header class="aula-topo">
    <p class="kicker-claro">Curso grátis · 17 mundos · 34 casos · {len(C["oficinas"])} oficinas de código</p>
    <h1>Aulas de deep learning</h1>
    <p class="sub">{e(desc)} Cada aula resume o que o jogo ensina; para praticar com casos, dicas e revisão, jogue.</p>
    <p><a class="btn" href="../">Jogar o Axolotl.dl</a> <a class="btn couro" href="../ementa/">Ver a ementa</a></p>
  </header>
{chr(10).join(atos)}
</main>
''' + RODAPE


def arquivos():
    C = json.loads((RAIZ / "conteudo/jogo.json").read_text(encoding="utf-8"))
    C["oficinas"] = json.loads((RAIZ / "conteudo/oficinas/indice.json").read_text(encoding="utf-8"))
    out = {RAIZ / "aulas/index.html": pagina_indice(C)}
    for m in C["mundos"]:
        out[RAIZ / f'aulas/{m["numero"]:02d}/index.html'] = pagina_mundo(C, m)
    return out, C


def main():
    conferir = "--conferir" in sys.argv
    arqs, C = arquivos()
    ruins = []
    for p, txt in arqs.items():
        if conferir:
            if not p.exists() or p.read_text(encoding="utf-8") != txt:
                ruins.append(str(p.relative_to(RAIZ)))
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(txt, encoding="utf-8")
    if conferir:
        if ruins:
            print("Páginas de aula desatualizadas (rode python3 ferramentas/gerar_aulas.py):", *ruins, sep="\n  ")
            sys.exit(1)
        print("páginas de aula em dia")
    else:
        print("URLs para o sitemap:", URL, URL + "ementa/", URL + "aulas/", *[f'{URL}aulas/{m["numero"]:02d}/' for m in C["mundos"]], sep="\n  ")


if __name__ == "__main__":
    main()
