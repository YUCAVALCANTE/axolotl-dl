"""Axolotl.dl: esculturas de vidro borosilicato (lampwork) num aquário sob luz negra.
Vidro incolor quase invisível: só aparecem a borda grossa, o reflexo duro, as bolhas e o fundo distorcido.
O que brilha é o vidro reagente à luz UV (brânquias, listras, gônadas, o sinal da rede)."""
PRETO = "#07060b"
UV = "#7b5cff"       # luz negra
CIANO = "#38f0dc"    # vidro reagente ciano
ROSA = "#ff5fb0"     # vidro reagente rosa (brânquias)
AMBAR = "#ffc861"    # vidro reagente âmbar
CLARO = "#eaf2ff"

def defs(k):
    return f'''<defs>
<filter id="{k}-fl" x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB">
 <feGaussianBlur in="SourceGraphic" stdDeviation="4" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="11" result="b"/>
 <feMerge><feMergeNode in="b"/><feMergeNode in="a"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="{k}-sp" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
 <feGaussianBlur in="SourceAlpha" stdDeviation="3.2" result="b"/>
 <feSpecularLighting in="b" surfaceScale="6" specularConstant="1.3" specularExponent="55" lighting-color="#fff" result="s"><fePointLight x="-300" y="-900" z="380"/></feSpecularLighting>
 <feComposite in="s" in2="SourceAlpha" operator="in" result="s2"/>
 <feComponentTransfer in="s2"><feFuncA type="linear" slope="1.6" intercept="-.25"/></feComponentTransfer></filter>
<filter id="{k}-ref" x="-10%" y="-10%" width="120%" height="120%">
 <feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="2" seed="5" result="n"/>
 <feDisplacementMap in="SourceGraphic" in2="n" scale="18" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="{k}-mole" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2"/></filter>
<filter id="{k}-grao" x="0" y="0" width="100%" height="100%">
 <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>
 <feColorMatrix type="matrix" values="0 0 0 0 .6  0 0 0 0 .55  0 0 0 0 .8  0 0 0 .06 0"/></filter>
<filter id="{k}-caus" x="0" y="0" width="100%" height="100%">
 <feTurbulence type="fractalNoise" baseFrequency=".02 .028" numOctaves="2" seed="12"/>
 <feColorMatrix type="matrix" values="1 0 0 0 0  1 0 0 0 0  1 0 0 0 0  1 0 0 0 0"/>
 <feComponentTransfer><feFuncR type="linear" slope="0" intercept=".55"/><feFuncG type="linear" slope="0" intercept=".42"/><feFuncB type="linear" slope="0" intercept="1"/>
  <feFuncA type="table" tableValues="0 0 0 0 0 .02 .16 .02 0 0 0 .01 .12 .01 0 0 0"/></feComponentTransfer></filter>
<linearGradient id="{k}-opal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe6f2"/><stop offset=".6" stop-color="#f5b3d3"/><stop offset="1" stop-color="#c77aa3"/></linearGradient>
</defs>'''

_n = [0]
def vidro(k, d, tint="#dfe8ff", dentro="", refr="", centro=(0, 0), esp=6, fundo_op=.07, borda_op=.5, tf=""):
    """Peça de vidro. refr = SVG do que está atrás (repetido, ampliado e torcido = refração)."""
    _n[0] += 1
    i = f"{k}-c{_n[0]}"
    cx, cy = centro
    s = f'<clipPath id="{i}"><path d="{d}"{tf}/></clipPath><g clip-path="url(#{i})">'
    if refr:
        s += f'<g filter="url(#{k}-ref)"><g transform="translate({cx},{cy}) scale(1.16) translate({-cx},{-cy})">{refr}</g></g>'
    s += f'<path d="{d}"{tf} fill="{tint}" fill-opacity="{fundo_op}"/>{dentro}'
    # espessura: a borda do vidro é mais densa (mais cor) e tem um filete de luz por dentro
    s += f'<path d="{d}"{tf} fill="none" stroke="{tint}" stroke-opacity="{borda_op*.55}" stroke-width="{esp*2}"/>'
    s += f'<path d="{d}"{tf} fill="none" stroke="{tint}" stroke-opacity="{borda_op}" stroke-width="{esp*.7}"/>'
    s += f'<path d="{d}" transform="translate(1.8,2.2)" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1.6"/></g>'
    s += f'<path d="{d}"{tf} fill="none" stroke="#000" stroke-opacity=".55" stroke-width="1.4"/>'
    s += f'<path d="{d}"{tf} fill="#fff" filter="url(#{k}-sp)"/>'
    return s

def fluor(k, inner):
    """vidro reagente: acende sob a luz negra"""
    return f'<g filter="url(#{k}-fl)">{inner}</g>'

def bolhas(pts):
    s = ""
    for x, y, r in pts:
        s += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width=".9"/>'
              f'<circle cx="{x-r*.35:.1f}" cy="{y-r*.4:.1f}" r="{max(.6, r*.25):.1f}" fill="#fff" fill-opacity=".8"/>')
    return s

def brilho(d, w=3.2, op=.9):
    """reflexo duro, desenhado à mão (o que faz o vidro parecer vidro)"""
    return f'<path d="{d}" stroke="#fff" stroke-opacity="{op}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'

def particulas(w, h, seed=1, n=900, y0=0):
    """plâncton suspenso que acende na luz negra. Generativo: cada fio de pontos segue um campo de fluxo
    (ângulo dado por senos sobrepostos), então os pontos formam correntes suaves. Só pontos, nunca traços."""
    import math, random
    r = random.Random(seed); s = ""
    ang = lambda x, y: .9*math.sin(x*.004 + seed) + .7*math.sin(y*.007 - x*.002) + .35*math.sin((x+y)*.013)
    for _ in range(n // 10):
        x, y = r.uniform(-40, w), r.uniform(y0, h)
        c = r.choice(("#a58bff", "#a58bff", "#a58bff", CIANO, "#ff8cc6", "#ffffff"))
        for j in range(r.randint(6, 14)):
            a = ang(x, y)
            x += 11*math.cos(a); y += 11*math.sin(a)*.6
            if y0 <= y <= h and 0 <= x <= w:
                op = .55 * math.sin(math.pi * (j + .5) / 14) + .08
                s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice((.9, 1.1, 1.4, 1.8))}" fill="{c}" fill-opacity="{op:.2f}"/>'
    return s
