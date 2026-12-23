"""Gera as imagens do jogo a partir dos desenhos em SVG (vidro de maçarico num aquário sob luz negra).
Uso: python3 ferramentas/arte/renderizar.py [nomes...]   (precisa de Node com Playwright e do Pillow)
Saída em img/: cena-fundo.webp, camadas do Axolotl (corpo, brânquias, rostos, piscar), retratos, esferas do mapa,
og.jpg e ícones. Sem argumentos, gera tudo."""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from vidro import defs, vidro, fluor, bolhas, brilho, particulas, PRETO, UV, CIANO, ROSA, AMBAR, CLARO
from bichos import axolote, peixe_zebra, agua_viva
from cena import cena, esfera

AQUI = Path(__file__).parent
IMG = AQUI.parent.parent / "img"
TMP = Path(tempfile.mkdtemp())
F = (AQUI.parent.parent / "fontes").as_uri()
CSS = (f"<style>@font-face{{font-family:Unbounded;font-weight:700;src:url({F}/unbounded-latin-700-normal.woff2)}}"
       f"@font-face{{font-family:Manrope;font-weight:600;src:url({F}/manrope-latin-600-normal.woff2)}}"
       "html,body{margin:0;background:transparent}svg{display:block}</style>")
QUAIS = set(sys.argv[1:])

def foto(nome, svg, w, h, escala=1, transparente=True, qualidade=82, formato="webp"):
    if QUAIS and not any(nome.startswith(q) for q in QUAIS):
        return
    html = TMP / f"{nome}.html"
    html.write_text(f"<!doctype html><html><head><meta charset='utf-8'>{CSS}</head><body>{svg}</body></html>", encoding="utf-8")
    png = TMP / f"{nome}.png"
    subprocess.run(["node", str(AQUI / "render.cjs"), str(html), str(png), str(w), str(h), str(escala), "1" if transparente else "0"], check=True)
    im = Image.open(png)
    if formato == "png":
        im.save(IMG / f"{nome}.png")
    elif formato == "jpg":
        im.convert("RGB").save(IMG / f"{nome}.jpg", quality=qualidade)
    else:
        im.save(IMG / f"{nome}.webp", quality=qualidade, method=6)
    print(nome, im.size)

def svg(vb, w, h, corpo):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{corpo}</svg>'

# ---------- cena da tela inicial (o Axolotl vivo entra por cima, em camadas) ----------
foto("cena-fundo", cena("cv", com_axolote=False), 1440, 860, 1, False, 80)

# ---------- Axolotl em camadas: mesmo quadro, então elas se encaixam ----------
VB_A, W_A, H_A = "-305 -205 585 275", 585, 275
for nome, parte, pose in (("corpo", "corpo", "normal"), ("branquias", "branquias", "normal"), ("rosto", "rosto", "normal"),
                          ("rosto-alegre", "rosto", "alegre"), ("rosto-pensa", "rosto", "pensa"), ("piscar", "piscar", "normal")):
    k = "a" + nome.replace("-", "")[:6]
    foto(f"ax-{nome}", svg(VB_A, W_A, H_A, defs(k) + axolote(k, pose=pose, parte=parte)), W_A, H_A, 1.6)

# ---------- retratos das falas: medalhão de vidro escuro com o bicho sob a luz negra ----------
def retrato(nome, vb, desenho, k):
    corpo = (defs(k) + f'<clipPath id="{k}-m"><circle cx="100" cy="100" r="92"/></clipPath>'
             f'<radialGradient id="{k}-rg" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#2a1f55"/><stop offset="1" stop-color="{PRETO}"/></radialGradient>'
             f'<g clip-path="url(#{k}-m)"><rect width="200" height="200" fill="url(#{k}-rg)"/>{particulas(200, 200, 5, 160)}'
             f'<svg x="0" y="0" width="200" height="200" viewBox="{vb}">{desenho}</svg></g>'
             f'<circle cx="100" cy="100" r="93" fill="none" stroke="{CLARO}" stroke-opacity=".55" stroke-width="5"/>'
             f'<path d="M30,66 A78,78 0 0 1 84,24" stroke="#fff" stroke-opacity=".9" stroke-width="4" fill="none" stroke-linecap="round"/>')
    foto(f"retrato-{nome}", svg("0 0 200 200", 200, 200, corpo), 200, 200, 2)
retrato("axolotl", "30 -200 235 235", axolote("rq", pose="normal"), "rq")
retrato("teo", "0 -70 130 130", peixe_zebra("rt"), "rt")
retrato("hana", "-110 -110 220 220", agua_viva("rh"), "rh")

# ---------- esferas do mapa (cada mundo é um neurônio de vidro) ----------
for nome, cor, morto in (("ciano", CIANO, False), ("uv", "#a58bff", False), ("rosa", ROSA, False), ("ambar", AMBAR, False), ("morta", CIANO, True)):
    k = "e" + nome[:3]
    foto(f"esfera-{nome}", svg("-48 -48 96 96", 96, 96, defs(k) + esfera(k, 0, 0, 40, cor, morto)), 96, 96, 2.5)
# esfera apagada (mundo travado): vidro limpo, sem miolo aceso
k = "eap"
d = "M-40,0 a40,40 0 1,0 80,0 a40,40 0 1,0 -80,0Z"
apagada = vidro(k, d, "#e3ebff", '<circle cx="0" cy="0" r="16" fill="#3a3346" fill-opacity=".55"/>' + bolhas([(12, 18, 2), (-20, 8, 1.3)]), esp=5, fundo_op=.05, borda_op=.4) + brilho("M-25,-15 A29,29 0 0 1 -2,-29", 3, .7)
foto("esfera-apagada", svg("-48 -48 96 96", 96, 96, defs(k) + apagada), 96, 96, 2.5)

# ---------- imagem de compartilhamento e ícones ----------
og = cena("og").replace('width="1440" height="860"', 'width="1200" height="717"', 1)
foto("og", f'<div style="width:1200px;height:630px;overflow:hidden;position:relative;background:{PRETO}">{og}'
     f'<div style="position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(transparent,{PRETO} 72%)"></div>'
     f'<p style="position:absolute;left:56px;bottom:34px;margin:0;font:700 50px Unbounded;color:{CLARO}">Axolotl<span style="color:{ROSA}">.dl</span>'
     f'<span style="font:600 26px Manrope;color:#c9c3ff;margin-left:18px">deep learning, jogando</span></p></div>', 1200, 630, 1, False, 84, formato="jpg")
icone = svg("0 0 200 200", 200, 200, defs("ic") + f'<rect width="200" height="200" rx="44" fill="{PRETO}"/><circle cx="100" cy="100" r="86" fill="#1a1238"/>'
            f'<svg x="0" y="0" width="200" height="200" viewBox="60 -200 230 230">{axolote("ic", pose="alegre")}</svg>')
foto("icone-512", icone, 200, 200, 2.56, False, formato="png")
foto("apple-touch-icon", icone, 180, 180, 1, False, formato="png") if False else None
# o Axolotl inteiro (certificado e ementa)
foto("axolotl", svg(VB_A, W_A, H_A, defs("af") + axolote("af", pose="alegre")), W_A, H_A, 1)
# plâncton do fundo da página (azulejo transparente que se repete; só pontos em correntes)
foto("plancton", svg("0 0 720 720", 720, 720, particulas(720, 720, 21, 520)), 720, 720, 1)
