import math, random
from vidro import *
from bichos import axolote, peixe_zebra, agua_viva

def g(x, y, s, inner, fx=False):
    return f'<g transform="translate({x},{y}) scale({-s if fx else s},{s})">{inner}</g>'
def desl(x, y, inner):
    return f'<g transform="translate({-x},{-y})">{inner}</g>'

def esfera(k, x, y, r, cor, morto=False, refr=""):
    """neurônio: esfera maciça de vidro (peso de papel) com miolo reagente"""
    d = f"M{x-r},{y} a{r},{r} 0 1,0 {2*r},0 a{r},{r} 0 1,0 {-2*r},0Z"
    if morto:
        miolo = (f'<circle cx="{x}" cy="{y}" r="{r*.42}" fill="#3a3346" fill-opacity=".8"/>'
                 f'<path d="M{x-r*.5},{y-r*.7} l{r*.25},{r*.4} l-{r*.15},{r*.25} l{r*.35},{r*.3} l-{r*.1},{r*.4}" stroke="#fff" stroke-opacity=".75" stroke-width="1.6" fill="none"/>')
    else:
        miolo = fluor(k, f'<circle cx="{x}" cy="{y}" r="{r*.42}" fill="{cor}" fill-opacity=".9"/>'
                         f'<path d="M{x-r*.3},{y+r*.1} C{x-r*.1},{y-r*.5} {x+r*.2},{y-r*.4} {x+r*.35},{y+r*.05}" stroke="#fff" stroke-opacity=".6" stroke-width="2" fill="none"/>')
    s = vidro(k, d, "#e3ebff", miolo + bolhas([(x+r*.3, y+r*.45, 2), (x-r*.5, y+r*.2, 1.3)]), refr, (x, y), esp=5, fundo_op=.06, borda_op=.55)
    s += brilho(f"M{x-r*.62},{y-r*.38} A{r*.72},{r*.72} 0 0 1 {x-r*.05},{y-r*.72}", 3, .9)
    s += f'<ellipse cx="{x+r*.4}" cy="{y+r*.55}" rx="{r*.18}" ry="{r*.08}" fill="#fff" fill-opacity=".45" transform="rotate(-30 {x+r*.4} {y+r*.55})"/>'
    return s

def rede(k, refr, x0=650, dx=225, ys=((230,350,470),(190,300,410,520),(290,440)), morto=(1,2), r=34):
    rnd = random.Random(3)
    cam = [[(x0 + i*dx, y) for y in col] for i, col in enumerate(ys)]
    s = ""
    # fios de nylon que seguram as esferas na barra de vidro da linha d'água
    for col in cam:
        for x, y in col:
            s += f'<path d="M{x},96 L{x},{y-r}" stroke="#cfd6ff" stroke-opacity=".22" stroke-width="1"/>'
    
    canas, luz = "", ""
    for i in range(len(cam)-1):
        for a, (xa, ya) in enumerate(cam[i]):
            for b, (xb, yb) in enumerate(cam[i+1]):
                dd = f"M{xa+r-4},{ya} C{xa+dx*.5},{ya} {xb-dx*.5},{yb} {xb-r+4},{yb}"
                canas += f'<path d="{dd}" stroke="#e3ebff" stroke-opacity=".16" stroke-width="10" fill="none"/><path d="{dd}" stroke="#e3ebff" stroke-opacity=".5" stroke-width="10" fill="none" stroke-dasharray="0" style="mix-blend-mode:normal" opacity=".0"/>'
                canas += f'<path d="{dd}" stroke="#000" stroke-opacity=".5" stroke-width="12" fill="none" opacity=".25"/><path d="{dd}" stroke="#fff" stroke-opacity=".35" stroke-width="1.4" fill="none" transform="translate(0,-3)"/>'
                if (i, a) != morto and (i+1, b) != morto:
                    w = rnd.choice((1.6, 2.4, 3.4))   # peso = espessura do fio aceso
                    luz += f'<path d="{dd}" stroke="{CIANO if i == 0 else UV}" stroke-width="{w}" fill="none"/>'
    s += canas + fluor(k, luz)
    for i, col in enumerate(cam):
        for j, (x, y) in enumerate(col):
            s += esfera(k, x, y, r, (CIANO, "#a58bff", ROSA)[i], (i, j) == morto, refr)
    return s

def cena(k="c", w=1440, h=860, com_axolote=True, dx=0):
    """dx desloca o conteúdo (rede, bichos, pedra) para a esquerda: a versão quadrada do celular usa w=860, dx=540."""
    rnd = random.Random(8)
    s = defs(k)
    s += f'<rect width="{w}" height="{h}" fill="{PRETO}"/>'
    # parede de trás do aquário, banhada pela luz negra, com as cáusticas da água
    s += f'<linearGradient id="{k}-luz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{UV}" stop-opacity=".42"/><stop offset=".55" stop-color="{UV}" stop-opacity=".12"/><stop offset="1" stop-color="{UV}" stop-opacity=".04"/></linearGradient>'
    s += f'<clipPath id="{k}-tq"><rect x="44" y="100" width="{w-88}" height="{h-150}"/></clipPath>'
    fundo_tq = (f'<rect x="44" y="100" width="{w-88}" height="{h-150}" fill="url(#{k}-luz)"/>' +
                particulas(w, h-50, 11, 900, 100))
    for x in [x for x in (260, 560, 900, 1160) if x < w - 200] or (120, 420):
        fundo_tq += f'<path d="M{x},100 L{x+90},100 L{x+170},{h-50} L{x+20},{h-50}Z" fill="{UV}" fill-opacity=".06"/>'
    s += f'<g id="{k}-fd" clip-path="url(#{k}-tq)">{fundo_tq}</g>'
    refr = f'<use href="#{k}-fd"/>'
    # cascalho de contas de vidro, dentro do tanque
    cas = ""
    for i in range(300):
        x = rnd.uniform(50, w-50); y = rnd.uniform(726, h-58); r = rnd.uniform(6, 13)
        c = rnd.choice((UV, CIANO, ROSA, "#4a3f7a", "#2c2550", "#2c2550", "#3a3166"))
        cas += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{c}" fill-opacity="{.55 if c.startswith("#2") or c.startswith("#3") or c.startswith("#4") else .32}"/>'
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="1"/>'
                f'<circle cx="{x-r*.35:.0f}" cy="{y-r*.4:.0f}" r="{r*.2:.1f}" fill="#fff" fill-opacity=".75"/>')
    s += f'<g clip-path="url(#{k}-tq)"><rect x="44" y="720" width="{w-88}" height="{h-770}" fill="#120d22"/>{cas}</g>'
    # pedra porosa e a coluna de bolhas que sai dela
    s += f'<g transform="translate({-dx},0)">'
    s += f'<rect x="1290" y="702" width="34" height="22" rx="6" fill="#4a4258"/><rect x="1290" y="702" width="34" height="22" rx="6" fill="none" stroke="#000" stroke-opacity=".5"/>'
    s += f'<path d="M1307,702 C1307,600 1330,300 1330,104" stroke="#cfd6ff" stroke-opacity=".18" stroke-width="5" fill="none"/>'
    s += bolhas([(1304 + 12*math.sin(i*.8) + rnd.uniform(-4, 4), 692 - i*14.5, rnd.uniform(2.2, 5.5)) for i in range(40)])
    s += rede(k, refr)
    s += g(1212, 196, 1.0, agua_viva(k))
    s += g(1180, 600, 1.15, peixe_zebra(k), fx=True)
    if com_axolote:
        s += g(390, 690, 1.08, axolote(k, refr=f'<g transform="scale({1/1.08:.4f}) translate(-390,-690)">{refr}</g>'))
    s += '</g>'
    # cáusticas de luz que o vidro concentra no cascalho (sinal de vidro maciço)
    # água: linha d'água e menisco
    s += f'<rect x="44" y="96" width="{w-88}" height="6" fill="{CIANO}" fill-opacity=".12"/><path d="M44,99 H{w-44}" stroke="#e3ebff" stroke-opacity=".55" stroke-width="1.5"/>'
    # lâmpada de luz negra presa na tampa
    s += f'<path d="M24,18 H{w-24} V60 H24Z" fill="#17131d"/><path d="M24,18 H{w-24}" stroke="#fff" stroke-opacity=".18" stroke-width="2"/>'
    s += f'<rect x="24" y="60" width="{w-48}" height="34" fill="#0c0a11"/>'
    lx = round(w * 300 / 1440); lw = w - 2 * lx
    s += fluor(k, f'<rect x="{lx}" y="70" width="{lw}" height="13" rx="6.5" fill="#9a7dff"/>')
    s += f'<rect x="{lx}" y="70" width="{lw}" height="13" rx="6.5" fill="none" stroke="#fff" stroke-opacity=".4"/>'
    s += f'<rect x="{lx-16}" y="66" width="16" height="21" rx="3" fill="#2a2433"/><rect x="{lx+lw}" y="66" width="16" height="21" rx="3" fill="#2a2433"/>'
    s += vidro(k, f"M44,88 H{w-44} V96 H44Z", "#e3ebff", esp=1.5, fundo_op=.14, borda_op=.6)
    # o tanque: vidro grosso, quinas de silicone com bolhas presas
    s += f'<rect x="38" y="58" width="{w-76}" height="{h-100}" rx="4" fill="none" stroke="#e3ebff" stroke-opacity=".35" stroke-width="6"/>'
    s += f'<rect x="44" y="64" width="{w-88}" height="{h-112}" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="2"/>'
    for x in (44, w-52):
        s += f'<rect x="{x}" y="64" width="8" height="{h-112}" fill="#e3ebff" fill-opacity=".08"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{s}</svg>'
