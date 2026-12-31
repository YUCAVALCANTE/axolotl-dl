"""Gera o index.html do jogo: a casca que o JavaScript preenche, com texto estático para busca (a lista dos 17 mundos
e das 34 missões, mais as oficinas de código), JSON-LD de curso e CSP sem script inline. Uso: python3 ferramentas/gerar_pagina.py [--conferir]"""
import html, json, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
C = json.loads((RAIZ / "conteudo" / "jogo.json").read_text(encoding="utf-8"))
OFICINAS = json.loads((RAIZ / "conteudo" / "oficinas" / "indice.json").read_text(encoding="utf-8"))
e = lambda s: html.escape(str(s), quote=False)
URL = "https://yucavalcante.com/axolotl-dl/"
DESC = ("Jogue o Axolotl.dl: aprenda deep learning do zero, de graça, consertando uma rede neural de vidro no laboratório Synapse: "
        "tensores, neurônio, gradiente, backpropagation, CNN, LSTM, embeddings, atenção e transformers, treinando redes de verdade no navegador. Sem instalar nada e com a primeira missão sem conta.")
ld = {"@context": "https://schema.org", "@type": "Course", "name": "Axolotl.dl · Curso de deep learning grátis",
      "description": "Deep learning do zero, jogando: tensores, perceptron e ativações, propagação e perda, gradiente e backpropagation, otimização, redes densas, regularização, convolução, transferência, RNN e LSTM, embeddings, atenção, transformers, autoencoders e difusão, avaliação e eficiência. Gratuito, em português e inglês.",
      "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "url": URL, "image": URL + "img/og.jpg",
      "provider": {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"},
      "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online", "courseWorkload": "PT12H"},
      "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL", "category": "Free"},
      "syllabusSections": [{"@type": "Syllabus", "name": f"Mundo {m['numero']} · {m['nome']}", "description": m["tema"]["pt"]} for m in C["mundos"]]
      + [{"@type": "Syllabus", "name": "Nível avançado · A bancada do maçarico", "description": f"{len(OFICINAS)} oficinas de código em Python: " + "; ".join(o["titulo"]["pt"] for o in OFICINAS)}]}
lista = "\n".join(
    f'      <li><a href="aulas/{m["numero"]:02d}/">Mundo {m["numero"]} · <span lang="en">{e(m["nome"])}</span> · {e(m["tema"]["pt"])}</a>: '
    + "; ".join(e(C["missoes"][i]["titulo"]["pt"]) for i in m["missoes"]) + "</li>" for m in C["mundos"])
oficinas = "; ".join(e(o["titulo"]["pt"]) for o in OFICINAS)
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; "
       "connect-src 'self' https://mssudkzjvzbbdnlwnxso.supabase.co https://*.goatcounter.com; worker-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'")
pagina = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>Curso de deep learning grátis, jogando · Axolotl.dl</title>
<meta name="description" content="{e(DESC)}">
<meta name="theme-color" content="#07060b">
<link rel="canonical" href="{URL}">
<link rel="alternate" hreflang="pt-BR" href="{URL}">
<link rel="alternate" hreflang="en" href="{URL}?lang=en">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<meta property="og:type" content="website">
<meta property="og:title" content="Axolotl.dl · deep learning, jogando">
<meta property="og:description" content="Deep learning do zero, grátis: conserte uma rede neural de vidro e treine redes de verdade no navegador, com o Axolotl.">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preload" href="fontes/unbounded-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fontes/manrope-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/jogo.css?v=4">
<link rel="modulepreload" href="js/jogo/app.js">
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
<body>
<a class="pular" href="#app">Pular para o conteúdo / Skip to content</a>
<div class="filete" aria-hidden="true"></div>
<header id="topo" class="topo"></header>
<main id="app" tabindex="-1">
  <div class="carregando">
    <h1>Axolotl.dl: curso de deep learning grátis, jogando</h1>
    <p>Aprenda deep learning do zero consertando a rede neural de vidro do laboratório Synapse com o axolote Axolotl, o peixe-zebra Téo e a água-viva Profa. Hana. Dezessete mundos, 34 missões, laboratórios em que uma rede treina de verdade no navegador, um projeto final e, no nível avançado, {len(OFICINAS)} oficinas de código em Python. Acendendo o aquário…</p>
    <ol>
{lista}
    </ol>
    <p>Nível avançado, a bancada do maçarico ({len(OFICINAS)} oficinas de código em Python, no navegador): {oficinas}.</p>
    <noscript><p>O jogo precisa de JavaScript ligado. / The game needs JavaScript enabled. <a href="ementa/">Ver a ementa / See the syllabus</a> · <a href="aulas/">Ler as aulas / Read the lessons</a></p></noscript>
  </div>
</main>
<div id="anuncio" class="visualmente-oculto" aria-live="polite"></div>
<script type="module" src="js/jogo/app.js"></script>
</body>
</html>
'''
arq = RAIZ / "index.html"
if "--conferir" in sys.argv:
    if not arq.exists() or arq.read_text(encoding="utf-8") != pagina:
        sys.exit("index.html desatualizado: rode python3 ferramentas/gerar_pagina.py")
    print("index.html em dia.")
else:
    arq.write_text(pagina, encoding="utf-8")
    print("index.html gerado.")
