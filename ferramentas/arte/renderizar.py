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
    (TMP / nome).parent.mkdir(exist_ok=True)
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
foto("cena-fundo-cel", cena("cq", w=860, com_axolote=False, dx=540), 860, 860, 1, False, 80)

# ---------- Axolotl em camadas: mesmo quadro, então elas se encaixam ----------
VB_A, W_A, H_A = "-312 -228 585 297", 585, 297
for nome, parte, pose in (("longe", "longe", "normal"), ("longe-murcha", "longe", "murcha"), ("corpo", "corpo", "normal"), ("branquias", "branquias", "normal"), ("rosto", "rosto", "normal"),
                          ("rosto-alegre", "rosto", "alegre"), ("rosto-pensa", "rosto", "pensa"), ("branquias-murcha", "branquias", "murcha"), ("rosto-murcha", "rosto", "murcha"), ("piscar", "piscar", "normal")):
    k = "a" + nome.replace("-", "")[:9]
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


def vidro_limpo(d, bol, arco):
    """vidro apagado: miolo vazio (o fundo aparece através), borda clara e grossa, reflexo duro em arco e bolhas"""
    return (f'<path d="{d}" fill="none" stroke="#e3ebff" stroke-opacity=".22" stroke-width="7"/>'
            f'<path d="{d}" fill="none" stroke="#eef3ff" stroke-opacity=".9" stroke-width="2.6"/>'
            f'<path d="{d}" transform="translate(1.6,2)" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="1.2"/>'
            + brilho(arco, 3.2, .95) + bolhas(bol))

# ---------- esferas do mapa (cada mundo é um neurônio de vidro) ----------
for nome, cor, morto in (("ciano", CIANO, False), ("uv", "#a58bff", False), ("rosa", ROSA, False), ("ambar", AMBAR, False), ("morta", CIANO, True)):
    k = "e" + nome[:3]
    foto(f"esfera-{nome}", svg("-48 -48 96 96", 96, 96, defs(k) + esfera(k, 0, 0, 40, cor, morto)), 96, 96, 2.5)
# esfera apagada (mundo travado): vidro limpo, sem miolo aceso
k = "eap"
d = "M-40,0 a40,40 0 1,0 80,0 a40,40 0 1,0 -80,0Z"
apagada = vidro_limpo(d, [(14, 18, 2.4), (-18, 10, 1.5)], "M-26,-16 A30,30 0 0 1 -2,-30") + '<ellipse cx="17" cy="23" rx="7" ry="2.6" fill="#fff" fill-opacity=".55" transform="rotate(-30 17 23)"/>'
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

# ---------- peças para as telas de dentro ----------
import random as _r
# cascalho de contas de vidro (faixa que se repete na base de todas as telas)
def cascalho(w=1440, h=96, seed=4):
    rnd = _r.Random(seed); s = ""
    for i in range(int(w / 4.2)):
        x = rnd.uniform(0, w); y = rnd.uniform(h * .35, h + 4) ** 1 ; r = rnd.uniform(5, 12) * (0.55 + .45 * y / h)
        c = rnd.choice((UV, CIANO, ROSA, "#4a3f7a", "#2c2550", "#2c2550", "#3a3166"))
        escuro = c.startswith("#2") or c.startswith("#3") or c.startswith("#4")
        for dx in ((0, -w, w) if x < 14 or x > w - 14 else (0,)):
            X = x + dx
            s += (f'<circle cx="{X:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{c}" fill-opacity="{.75 if escuro else .45}"/>'
                  f'<circle cx="{X:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="1"/>'
                  f'<circle cx="{X-r*.35:.0f}" cy="{y-r*.4:.0f}" r="{r*.22:.1f}" fill="#fff" fill-opacity=".8"/>')
    return s
foto("cascalho", svg("0 0 1440 96", 1440, 96, cascalho()), 1440, 96, 1, True, 80)
# Profa. Hana e Téo de corpo inteiro, para flutuar ao lado das missões
foto("hana-corpo", svg("-82 -92 164 240", 164, 240, defs("hc") + agua_viva("hc")), 164, 240, 2)
foto("teo-corpo", svg("-146 -40 250 80", 250, 80, defs("tc") + peixe_zebra("tc")), 250, 80, 2)
# contas de vidro (as conquistas), enfiadas num fio: furo no meio por onde passa o fio
def conta(k, cor, acesa):
    d = "M-34,0 C-34,-24 -18,-30 0,-30 C18,-30 34,-24 34,0 C34,24 18,30 0,30 C-18,30 -34,24 -34,0Z"
    if not acesa:
        return (vidro_limpo(d, [(14, 16, 2.2), (-18, -14, 1.4)], "M-24,-14 C-18,-24 -6,-27 6,-27")
                + '<path d="M-36,-3.5 H36 M-36,3.5 H36" stroke="#fff" stroke-opacity=".32" stroke-width="1"/>')
    miolo = (fluor(k, f'<ellipse cx="0" cy="0" rx="22" ry="19" fill="{cor}" fill-opacity=".85"/>'
                      f'<path d="M-20,6 C-10,-14 10,-14 20,4" stroke="#fff" stroke-opacity=".55" stroke-width="2.4" fill="none"/>') if acesa
             else '<ellipse cx="0" cy="0" rx="20" ry="17" fill="#e3ebff" fill-opacity=".05"/>')
    furo = '<rect x="-36" y="-4" width="72" height="8" fill="#0b0716" fill-opacity=".55"/><path d="M-36,-4 H36 M-36,4 H36" stroke="#fff" stroke-opacity=".25" stroke-width="1"/>'
    s = vidro(k, d, "#e3ebff", miolo + furo + bolhas([(14, 16, 2.2), (-18, -14, 1.4)]), esp=4, fundo_op=.05, borda_op=.6 if acesa else .45)
    s += brilho("M-24,-14 C-18,-24 -6,-27 6,-27", 2.6, .9)
    return s
for nome, cor, acesa in (("rosa", ROSA, True), ("ciano", CIANO, True), ("uv", "#a58bff", True), ("apagada", CLARO, False)):
    k = "ct" + nome[:3]
    foto(f"conta-{nome}", svg("-40 -36 80 72", 80, 72, defs(k) + conta(k, cor, acesa)), 80, 72, 2)
# frascos de laboratório (os atalhos do início): vidro grosso com líquido reagente aceso
def frasco(k, cor):
    d = "M-10,-58 H10 V-30 C10,-22 40,10 44,34 C46,46 38,52 26,52 H-26 C-38,52 -46,46 -44,34 C-40,10 -10,-22 -10,-30Z"
    liquido = f"M-38,18 C-20,12 20,24 38,16 C42,26 44,32 44,36 C45,46 38,52 26,52 H-26 C-38,52 -45,46 -44,36 C-44,30 -42,24 -38,18Z"
    dentro = fluor(k, f'<path d="{liquido}" fill="{cor}" fill-opacity=".8"/>') + bolhas([(-14, 34, 2.4), (8, 28, 1.6), (20, 40, 2), (-4, 6, 1.4), (2, -20, 1.2)])
    s = vidro(k, d, "#e3ebff", dentro, esp=4, fundo_op=.06, borda_op=.6)
    s += f'<ellipse cx="0" cy="-58" rx="13" ry="4" fill="none" stroke="#e3ebff" stroke-opacity=".8" stroke-width="3"/>'
    s += brilho("M-6,-50 V-30 C-6,-24 -26,0 -34,22", 2.6, .85)
    return s
for nome, cor in (("ciano", CIANO), ("uv", "#a58bff"), ("rosa", ROSA), ("ambar", AMBAR)):
    k = "fr" + nome[:3]
    foto(f"frasco-{nome}", svg("-52 -66 104 124", 104, 124, defs(k) + frasco(k, cor)), 104, 124, 2)
# ---------- a bancada do maçarico (nível avançado): a cena e as 14 peças, em três estados ----------
from oficina import PECAS, pecas, cena_macarico
(IMG / "pecas").mkdir(exist_ok=True)
foto("macarico", cena_macarico("mq"), 1240, 520, 1, False, 82)
foto("macarico-cel", cena_macarico("mc", 780, 1130), 780, 1130, 1, False, 80)
for nome in PECAS:
    for estado in ("fria", "brasa", "acesa"):
        k = f"p{nome[:3]}{estado[0]}"
        foto(f"pecas/{nome}-{estado}", svg("-80 -80 160 160", 160, 160, defs(k) + pecas(k, nome, estado)), 160, 160, 2, True, 80)
