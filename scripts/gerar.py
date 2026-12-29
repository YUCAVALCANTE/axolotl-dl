#!/usr/bin/env python3
"""Gera ementa/index.html a partir de conteudo/site.json, com a mesma identidade do jogo: o aquário sob luz negra,
vidro de maçarico, a rede de mundos como esferas penduradas e o Axolotl de vidro (as imagens vêm de img/, geradas por
ferramentas/arte/renderizar.py). Estilo em css/ementa.css; interação (idioma, pausa, mundo aberto) em js/site.js.

Todo texto vai para o HTML nas duas línguas (atributos data-pt e data-en), com o português já escrito: a página se lê
sem JavaScript, e js/site.js só troca o idioma e abre um mundo por vez.

Uso: python3 scripts/gerar.py            (escreve ementa/index.html)
     python3 scripts/gerar.py --conferir (falha se o arquivo estiver desatualizado)
"""
import html, json, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
S = json.loads((RAIZ / "conteudo" / "site.json").read_text(encoding="utf-8"))
ICONES = json.loads((RAIZ / "conteudo" / "icones.json").read_text(encoding="utf-8"))
e = lambda s: html.escape(str(s), quote=False)
a = lambda s: html.escape(str(s), quote=True)
URL = f"https://yucavalcante.com/{S['slug']}/ementa/"
JOGO = f"/{S['slug']}/"


def T(txt, tag="span", cls="", attrs=""):
    """Texto bilíngue: txt = {"pt": ..., "en": ...}."""
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c}{attrs} data-pt="{a(txt["pt"])}" data-en="{a(txt["en"])}">{e(txt["pt"])}</{tag}>'


def L(pt, en):
    return {"pt": pt, "en": en}


def icone(nome):
    return f'<svg class="ico" viewBox="0 0 48 48" aria-hidden="true">{ICONES[nome]}</svg>'


nome, base, suf = S["nome"], S["base"], S["sufixo"]
n_mundos, n_atos = len(S["mundos"]), len(S["atos"])
COR = ["ciano", "uv", "rosa", "ambar"]


def ato_de(m):
    return S["atos"][m["ato"] - 1]["nome"]


# ---------- a rede de mundos: 4 camadas de esferas penduradas na barra de vidro, fios entre as camadas ----------
VW, VH = 1000, 660
colunas = [[m for m in S["mundos"] if m["ato"] == k] for k in range(1, n_atos + 1)]
pos = {}
for c, mundos in enumerate(colunas):
    x = 125 + c * 250
    passo = (VH - 140) / len(mundos)
    for i, m in enumerate(mundos):
        pos[m["n"]] = (x, 120 + passo * (i + .5))
fios = ""
for c in range(len(colunas) - 1):
    for m1 in colunas[c]:
        for m2 in colunas[c + 1]:
            (x1, y1), (x2, y2) = pos[m1["n"]], pos[m2["n"]]
            fios += f'<path class="fio f{c}" d="M{x1 + 30},{y1:.0f} C{x1 + 125},{y1:.0f} {x2 - 125},{y2:.0f} {x2 - 30},{y2:.0f}"/>'
nylon = "".join(f'<path class="nylon" d="M{x},12 V{y - 34:.0f}"/>' for x, y in pos.values())
rede_svg = f'<svg class="rede-fios" viewBox="0 0 {VW} {VH}" preserveAspectRatio="none" aria-hidden="true" focusable="false">{nylon}{fios}</svg>'
placas_ato = "".join(
    f'<li class="placa-ato pa-{k + 1}">{T(L(f"Ato {k + 1}", f"Act {k + 1}"), "b")}{T(at["nome"])}</li>'
    for k, at in enumerate(S["atos"]))
nos_html = "".join(
    f'''
          <li class="no-li cor-{COR[m["ato"] - 1]} no-{m["n"]}">
            <button type="button" class="no" data-mundo="{m["n"]}" aria-controls="placa" aria-pressed="{"true" if k == 0 else "false"}">
              <span class="no-esfera" aria-hidden="true"><img src="../img/esfera-{COR[m["ato"] - 1]}.webp" alt="" width="96" height="96" loading="lazy">{icone(m["icone"])}<span class="no-n">{m["n"]:02d}</span></span>
              <span class="no-nome"><span class="sr">{T(L(f"Mundo {m['n']}: ", f"World {m['n']}: "))}</span><span lang="en">{e(m["nome"])}</span></span>
            </button>
          </li>''' for k, m in enumerate(S["mundos"]))
det_html = "".join(
    f'''
          <article class="m-det" id="mundo-{m["n"]:02d}" data-mundo="{m["n"]}" aria-labelledby="mt-{m["n"]}">
            <p class="m-ato">{T(L(f"Ato {m['ato']} · {ato_de(m)['pt']}", f"Act {m['ato']} · {ato_de(m)['en']}"))}</p>
            <h3 id="mt-{m["n"]}"><span class="m-num">{T(L(f"Mundo {m['n']:02d}", f"World {m['n']:02d}"))}</span> <span lang="en">{e(m["nome"])}</span></h3>
            {T(m["comp"], "p", "m-comp")}
            <p class="m-bloco"><b>{T(L("Missão prática", "Hands-on mission"))}</b>{T(m["missao"])}</p>
            <p class="m-bloco"><b>{T(L("Você sai sabendo", "You leave able to"))}</b>{T(m["sabe"])}</p>
          </article>''' for m in S["mundos"])
mapa_html = f'''
      <div class="rede-rolagem" role="region" tabindex="0" aria-label="Rede de mundos (no celular, role para o lado)" data-aria-pt="Rede de mundos (no celular, role para o lado)" data-aria-en="Network of worlds (on a phone, scroll sideways)">
        <div class="rede-palco">
          <span class="rede-barra" aria-hidden="true"></span>
          {rede_svg}
          <ul class="placas-ato" aria-hidden="true">{placas_ato}</ul>
          <ol class="nos" aria-label="Mundos" data-aria-pt="Mundos" data-aria-en="Worlds">{nos_html}
          </ol>
        </div>
      </div>
      <div class="placa-chao">
      <img class="placa-ax" src="../img/axolotl.webp" alt="" width="585" height="297" loading="lazy">
      <div class="placa vidro pendurada" id="placa" aria-live="polite">
        {det_html}
        <div class="placa-nav">
          <button type="button" class="btn claro" data-passo="-1">{T(L("← Anterior", "← Previous"))}</button>
          <button type="button" class="btn" data-passo="1">{T(L("Próximo →", "Next →"))}</button>
        </div>
      </div>
      </div>'''

# ---------- ciclo de uma missão: contas de vidro num fio ----------
contas = ["ciano", "uv", "rosa", "uv", "ciano"]
ciclo_html = "".join(
    f'<li class="revela"><span class="conta" aria-hidden="true"><img src="../img/conta-{contas[(k - 1) % 5]}.webp" alt="" width="80" height="72" loading="lazy"><b>{k}</b></span>{T(c["nome"], "b", "c-nome")}{T(c["desc"])}</li>'
    for k, c in enumerate(S["ciclo"], 1))
md = S["missao_demo"]
missao_html = f'''
      <div class="demo revela">
        {T(L("Missão de exemplo", "Sample mission"), "p", "rotulo")}
        {T(md["titulo"], "h3")}
        <ol class="etiquetas">
          <li>{T(L("A situação", "The situation"), "h4")}{T(md["cena"], "p")}</li>
          <li>{T(L("O que você faz", "What you do"), "h4")}{T(md["acao"], "p")}</li>
          <li class="ok">{T(L("Como sabe que acertou", "How you know you got it"), "h4")}{T(md["criterio"], "p")}</li>
          <li>{T(L("E se mudar?", "What if it changes?"), "h4")}{T(md["transferencia"], "p")}</li>
        </ol>
      </div>'''

FIG = {"p-axolotl": ("axolotl.webp", 585, 297), "p-aprendiz": ("teo-corpo.webp", 250, 80), "p-mentora": ("hana-corpo.webp", 164, 240)}
pers_html = "".join(
    f'''<li class="revela {p["arte"]}">
          <div class="p-figura"><img src="../img/{FIG[p["arte"]][0]}" alt="" width="{FIG[p["arte"]][1]}" height="{FIG[p["arte"]][2]}" loading="lazy"></div>
          <div class="p-etiqueta"><h3>{e(p["nome"])}</h3>{T(p["papel"], "p", "p-papel")}{T(p["desc"], "p", "p-desc")}</div>
        </li>''' for p in S["personagens"])

rub_html = "".join(
    f'<li class="revela rb-{k}">{T(r["nome"], "b")}<span class="r-barra" aria-hidden="true"><i></i></span><span class="r-peso">{k}/{len(S["rubrica"])}</span>{T(r["ev"], "span", "r-ev")}</li>'
    for k, r in enumerate(S["rubrica"], 1))
princ_html = "".join(f'<li class="revela"><span class="conta" aria-hidden="true"><img src="../img/conta-{["ciano", "uv", "rosa"][(k - 1) % 3]}.webp" alt="" width="80" height="72" loading="lazy"><b>{k}</b></span><span class="pr-tx">{T(p["t"], "b")}{T(p["d"])}</span></li>' for k, p in enumerate(S["principios"], 1))

# posições da rede e larguras da rubrica num CSS gerado (a página não usa estilo inline, por causa da CSP)
css_rede = "/* Gerado por scripts/gerar.py: posições das esferas da rede de mundos e barras da rubrica. Não edite à mão. */\n"
css_rede += "".join(f".placa-ato.pa-{k + 1} {{ left: {(125 + k * 250) / VW * 100:.2f}%; }}\n" for k in range(n_atos))
css_rede += "".join(f".no-li.no-{n} {{ left: {x / VW * 100:.2f}%; top: {y / VH * 100:.2f}%; }}\n" for n, (x, y) in pos.items())
# celular: a mesma rede em andares do jogo. Cada ato é um andar (nome, barra de vidro, duas colunas de esferas em
# zigue-zague; um número ímpar deixa a última no meio). As posições viram linhas e colunas de grade.
_cel, _lin, _antes = [], 1, 0
for k in range(n_atos):
    _cel.append(f"  .placa-ato.pa-{k + 1} {{ grid-row: {_lin}; left: auto; }}")
    _lin += 1
    nums = [m["n"] for m in colunas[k]]
    lado0 = (_antes - k) % 2   # o ato seguinte começa do lado em que o anterior terminou
    for i, n in enumerate(nums):
        _cel.append(f"  .no-li.no-{n} {{ left: auto; top: auto; grid-row: {_lin + i}; grid-column: {(lado0 + i) % 2 + 1};{' margin-top: -46px;' if i else ' margin-top: 8px;'} }}")
    _cel.append(f"  .no-li.no-{nums[0]}::before {{ content: \"\"; }}")
    _lin += len(nums); _antes += len(nums)
css_rede += "@media (max-width: 560px) {\n" + "\n".join(_cel) + "\n}\n"
css_rede += "".join(f".rubrica .rb-{k} .r-barra i {{ width: {k * 100 // len(S['rubrica'])}%; }}\n" for k in range(1, len(S["rubrica"]) + 1))

course = {
    "@context": "https://schema.org", "@type": "Course", "name": S["seo"]["titulo"]["pt"],
    "description": S["seo"]["desc"]["pt"], "url": URL, "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True,
    "educationalLevel": "Iniciante", "teaches": S["seo"]["ensina"], "image": "https://yucavalcante.com/axolotl-dl/img/og.jpg",
    "provider": {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"},
    "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"},
    "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
    "syllabusSections": [{"@type": "Syllabus", "name": f"Mundo {m['n']}: {m['nome']}", "description": m["comp"]["pt"]} for m in S["mundos"]],
}
nav = [("jornada", L("Jornada", "Journey")), ("missao", L("Missão", "Mission")), ("personagens", L("Personagens", "Characters")), ("projeto", L("Projeto", "Project"))]
nav_html = "".join(f'<a href="#{i}">{T(t)}</a>' for i, t in nav)
alt_aquario = L("O laboratório Synapse: um aquário sob luz negra com uma rede neural de esferas de vidro penduradas por fios; o Axolotl, de vidro com brânquias cor-de-rosa, sorri no cascalho; o Téo, peixe-zebra, e a Profa. Hana, água-viva, nadam ao lado.",
                "The Synapse lab: a tank under black light with a neural network of glass spheres hanging from threads; Axolotl, made of glass with pink gills, smiles on the gravel; Téo the zebrafish and Prof. Hana the jellyfish swim nearby.")

OFICINAS = json.loads((RAIZ / "conteudo/oficinas/indice.json").read_text(encoding="utf-8"))
oficinas_html = "".join(f'<li><img src="../img/pecas/{o["peca"]}-acesa.webp" alt="" width="160" height="160" loading="lazy"><h3>{T(o["titulo"])}</h3>{T(o["resumo"], "p")}</li>' for o in OFICINAS)

pagina = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data: https://*.goatcounter.com; connect-src 'self' https://*.goatcounter.com; object-src 'none'; base-uri 'self'; form-action 'none'">
<!-- Gerado por scripts/gerar.py a partir de conteudo/site.json. Não edite à mão. -->
<title>{e(S["seo"]["titulo"]["pt"])}</title>
<meta name="description" content="{a(S["seo"]["desc"]["pt"])}">
<meta name="theme-color" content="#07060b">
<meta name="color-scheme" content="dark">
<link rel="canonical" href="{URL}">
<link rel="alternate" hreflang="pt-BR" href="{URL}">
<link rel="alternate" hreflang="en" href="{URL}?lang=en">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="{a(S["seo"]["titulo"]["pt"])}">
<meta property="og:description" content="{a(S["seo"]["desc"]["pt"])}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://yucavalcante.com/axolotl-dl/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="../manifest.webmanifest">
<link rel="preload" href="../fontes/unbounded-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../fontes/manrope-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../css/ementa.css?v={S["versao_css"]}">
<link rel="stylesheet" href="../css/ementa-rede.css?v={S["versao_css"]}">
<script type="application/ld+json">
{json.dumps(course, ensure_ascii=False, indent=1)}
</script>
</head>
<body data-titulo-pt="{a(S["seo"]["titulo"]["pt"])}" data-titulo-en="{a(S["seo"]["titulo"]["en"])}">
<a class="skip" href="#principal">{T(L("Pular para o conteúdo", "Skip to content"))}</a>

<header class="topo">
  <div class="topo-in">
    <a class="voltar-cf" href="/code-fauna/" aria-label="Voltar para a Code Fauna" data-aria-pt="Voltar para a Code Fauna" data-aria-en="Back to Code Fauna"><span aria-hidden="true">‹</span><span class="voltar-tx" aria-hidden="true"> Code Fauna</span></a>
    <a class="marca" href="#inicio">{e(base)}<b>{e(suf)}</b></a>
    <nav aria-label="Seções" data-aria-pt="Seções" data-aria-en="Sections">{nav_html}</nav>
    <div class="ajustes">
      <button type="button" class="ajuste idioma" data-alternar-lang aria-label="EN · mudar para inglês">EN</button>
      <button type="button" class="ajuste" data-abrir-ajustes aria-haspopup="dialog" aria-label="Ajustes" data-aria-pt="Ajustes" data-aria-en="Settings"><svg viewBox="0 0 24 24" aria-hidden="true" class="traco"><path d="M19.19 10.24 L21.89 10.51 L21.89 13.49 L19.19 13.76 L18.33 15.84 L20.05 17.93 L17.93 20.05 L15.84 18.33 L13.76 19.19 L13.49 21.89 L10.51 21.89 L10.24 19.19 L8.16 18.33 L6.07 20.05 L3.95 17.93 L5.67 15.84 L4.81 13.76 L2.11 13.49 L2.11 10.51 L4.81 10.24 L5.67 8.16 L3.95 6.07 L6.07 3.95 L8.16 5.67 L10.24 4.81 L10.51 2.11 L13.49 2.11 L13.76 4.81 L15.84 5.67 L17.93 3.95 L20.05 6.07 L18.33 8.16 Z M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0"/></svg></button>
      <a class="ajuste jogar-topo" href="../" data-pt="Jogar" data-en="Play">Jogar</a>
    </div>
  </div>
</header>

<dialog class="ajustes-dlg" aria-labelledby="aj-t">
  <div class="aj-cab"><h2 id="aj-t" data-pt="Ajustes" data-en="Settings">Ajustes</h2><button type="button" class="ajuste" data-fechar-ajustes aria-label="Fechar" data-aria-pt="Fechar" data-aria-en="Close">✕</button></div>
  <div class="aj-linha"><span data-pt="Pausar animações" data-en="Pause animations">Pausar animações</span>
    <button type="button" class="ajuste" data-ajuste="movimento" aria-pressed="false" aria-label="Pausar animações" data-aria-pt="Pausar animações" data-aria-en="Pause animations"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg></button>
  </div>
</dialog>

<main id="principal">
  <section class="abertura" id="inicio" aria-labelledby="titulo">
    <div class="wrap">
      <figure class="aquario">
        <picture class="cena-quadro"><source media="(max-width: 560px)" srcset="../img/cena-fundo-cel.webp" width="860" height="860"><img class="aq-fundo" src="../img/cena-fundo.webp" width="1440" height="860" alt="{a(alt_aquario["pt"])}" data-aria-pt="{a(alt_aquario["pt"])}" data-aria-en="{a(alt_aquario["en"])}" fetchpriority="high"></picture>
        <img class="aq-ax" src="../img/axolotl.webp" width="585" height="297" alt="">
      </figure>
      <div class="entrada vidro">
        {T(L("Deep learning, do neurônio ao transformer", "Deep learning, from neuron to transformer"), "p", "kicker")}
        <h1 id="titulo">{e(base)}<span>{e(suf)}</span></h1>
        {T(L("Monte redes. Entenda o aprendizado.", S["slogan"]), "p", "slogan")}
        {T(S["hero"]["lead"], "p", "lead")}
        <div class="acoes">
          <a class="btn" href="{JOGO}">{T(L("Jogar agora", "Play now"))}</a>
          <a class="btn claro" href="#jornada">{T(L("Ver a ementa", "See the syllabus"))}</a>
        </div>
      </div>
    </div>
  </section>

  <section id="sobre" class="faixa">
    <div class="wrap sobre">
      <div class="revela">{T(L("Sobre o curso", "About the course"), "p", "rotulo")}{T(S["sobre"]["texto"], "p", "sobre-txt")}</div>
      <dl class="frascos revela">
        <div><span class="frasco" aria-hidden="true"><img src="../img/frasco-ciano.webp" alt="" width="104" height="124" loading="lazy"></span>{T(L("Para quem é", "Who it is for"), "dt")}{T(S["sobre"]["publico"], "dd")}</div>
        <div><span class="frasco" aria-hidden="true"><img src="../img/frasco-uv.webp" alt="" width="104" height="124" loading="lazy"></span>{T(L("Lugar na coleção", "Place in the collection"), "dt")}{T(S["sobre"]["lugar"], "dd")}</div>
        <div><span class="frasco" aria-hidden="true"><img src="../img/frasco-rosa.webp" alt="" width="104" height="124" loading="lazy"></span>{T(L("No jogo", "In the game"), "dt")}{T(L(f"{n_mundos} mundos, 34 missões, um laboratório em que a rede treina de verdade, {len(OFICINAS)} oficinas de código e certificado. Nº {S['num']:02d} da coleção.", f"{n_mundos} worlds, 34 missions, a lab where the network really trains, {len(OFICINAS)} code workshops and a certificate. No. {S['num']:02d} in the collection."), "dd")}</div>
      </dl>
    </div>
  </section>

  <section id="jornada" class="faixa">
    <div class="wrap">
      <h2><small>{T(L("A jornada · ementa", "The journey · syllabus"))}</small>{T(S["jornada"]["titulo"])}</h2>
      {T(S["jornada"]["texto"], "p", "intro")}
      {T(L(f"Cada mundo é uma esfera de vidro da rede: {n_mundos} mundos em {n_atos} camadas. Toque numa esfera para ver a missão e o que você sai sabendo.", f"Each world is a glass sphere in the network: {n_mundos} worlds in {n_atos} layers. Tap a sphere to see its mission and what you leave able to do."), "p", "intro dica")}
{mapa_html}
    </div>
  </section>

  <section id="missao" class="faixa">
    <div class="wrap">
      <h2><small>{T(L("Ciclo de jogo", "Game loop"))}</small>{T(L("Como funciona uma missão", "How a mission works"))}</h2>
      <ol class="ciclo">{ciclo_html}</ol>
{missao_html}
    </div>
  </section>

  <section id="personagens" class="faixa">
    <div class="wrap">
      <h2><small>{T(L("Personagens", "Characters"))}</small>{T(S["personagens_titulo"])}</h2>
      <ul class="pers">{pers_html}</ul>
    </div>
  </section>

  <section id="projeto" class="faixa">
    <div class="wrap final">
      <div class="revela">
        <h2><small>{T(L("Projeto final", "Final project"))}</small>{T(S["projeto"]["titulo"])}</h2>
        {T(S["projeto"]["texto"], "p")}
      </div>
      <div class="vidro revela">
        {T(L("Como o domínio é medido", "How mastery is measured"), "p", "rotulo")}
        <ul class="rubrica">{rub_html}</ul>
        {T(S["rubrica_nota"], "p", "nota")}
      </div>
    </div>
  </section>

  <section id="avancado" class="faixa">
    <div class="wrap">
      <h2><small>{T(L("Nível avançado", "Advanced level"))}</small>{T(S["avancado"]["titulo"])}</h2>
      {T(S["avancado"]["texto"], "p", "intro")}
      <ol class="pecas-em">{oficinas_html}</ol>
    </div>
  </section>

  <section id="principios" class="faixa">
    <div class="wrap">
      <h2><small>{T(L("Princípios", "Principles"))}</small>{T(S["principios_titulo"])}</h2>
      <ul class="princ">{princ_html}</ul>
    </div>
  </section>
</main>

<footer class="rodape">
  <div class="wrap rodape-in">
    <p><a class="marca" href="{JOGO}">{e(base)}<b>{e(suf)}</b></a></p>
    {T(L(f"{nome} faz parte da Code Fauna, uma coleção gratuita e open source de jogos para aprender tecnologia.", f"{nome} is part of Code Fauna, a free and open source collection of games to learn technology."), "p")}
    <p class="links"><a href="{JOGO}">{T(L("Jogar", "Play"))}</a><a href="../aulas/">{T(L("Aulas para ler", "Lessons to read"))}</a><a href="/code-fauna/">{T(L("Todos os jogos da Code Fauna", "All Code Fauna games"))}</a><a href="https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/{S["slug"]}.md">{T(L("Documento de design (GDD)", "Design document (GDD)"))}</a><a href="/code-fauna/privacidade/">{T(L("Privacidade", "Privacy"))}</a><a href="/code-fauna/termos/">{T(L("Termos de uso", "Terms of use"))}</a></p>
    {T(L("Código sob AGPL-3.0, conteúdo e arte sob CC BY-NC-SA 4.0.", "Code under AGPL-3.0, content and art under CC BY-NC-SA 4.0."), "p", "licenca")}
  </div>
</footer>
<script src="../js/site.js?v={S["versao_css"]}"></script>
</body>
</html>
'''

arq = RAIZ / "ementa" / "index.html"
arq_css = RAIZ / "css" / "ementa-rede.css"
arq.parent.mkdir(exist_ok=True)
if "--conferir" in sys.argv:
    if not arq.exists() or arq.read_text(encoding="utf-8") != pagina or not arq_css.exists() or arq_css.read_text(encoding="utf-8") != css_rede:
        sys.exit("ementa/index.html desatualizado: rode python3 scripts/gerar.py")
    print("ementa/index.html em dia com conteudo/.")
else:
    arq.write_text(pagina, encoding="utf-8")
    arq_css.write_text(css_rede, encoding="utf-8")
    print(f"ementa/index.html gerado: {n_mundos} mundos, {n_atos} atos.")
