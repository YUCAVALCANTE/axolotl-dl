import math, random
from vidro import *

def _ramo(x0, y0, x1, y1, cx, cy, n, lado, comp, cor, w, seed):
    rnd = random.Random(seed)
    s = f'<path d="M{x0},{y0} Q{cx},{cy} {x1},{y1}" stroke="{cor}" stroke-width="{w*1.9}" fill="none" stroke-linecap="round"/>'
    for i in range(1, n + 1):
        t = i / (n + .5)
        px = (1-t)**2*x0 + 2*(1-t)*t*cx + t*t*x1; py = (1-t)**2*y0 + 2*(1-t)*t*cy + t*t*y1
        dx = 2*(1-t)*(cx-x0) + 2*t*(x1-cx); dy = 2*(1-t)*(cy-y0) + 2*t*(y1-cy)
        L = math.hypot(dx, dy) or 1
        for ld in ((lado,) if lado else (1, -1)):
            nx, ny = -dy/L*ld, dx/L*ld
            c = comp * (.55 + .45*math.sin(math.pi*min(1, t*1.1))) * rnd.uniform(.85, 1.1)
            bx, by = px + nx*c + dx/L*c*.45, py + ny*c + dy/L*c*.45
            s += f'<path d="M{px:.1f},{py:.1f} Q{px+nx*c*.55:.1f},{py+ny*c*.55:.1f} {bx:.1f},{by:.1f}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
    return s

# cabeça larga e achatada (maior que o corpo), tronco curto, cauda comprida com nadadeira que nasce no meio do dorso
# cabeça larga e achatada, bem mais alta que o pescoço; tronco; cauda comprida com nadadeira que nasce no meio das costas
# cabeça larga e achatada, bem mais alta que o pescoço; tronco; cauda comprida com nadadeira que nasce no meio das costas
AX_SIL = ("M260,-62 C260,-122 226,-152 180,-152 C144,-152 120,-136 110,-114 C102,-96 94,-84 80,-80 "
          "C56,-88 20,-93 -30,-93 C-60,-97 -90,-112 -130,-116 C-190,-120 -258,-100 -300,-58 C-310,-42 -302,-24 -280,-16 "
          "C-244,-2 -194,20 -152,21 C-130,21 -120,13 -114,5 C-70,11 -20,12 30,10 C56,9 76,4 88,-4 "
          "C100,4 112,16 134,17 C178,21 216,13 240,-4 C256,-18 260,-40 260,-62Z")
AX_NUCLEO = ("M256,-62 C256,-118 224,-148 180,-148 C146,-148 122,-133 112,-112 C104,-95 96,-82 80,-77 "
             "C40,-86 -20,-88 -70,-84 C-112,-76 -160,-66 -220,-56 C-250,-51 -270,-47 -276,-44 C-282,-41 -280,-37 -270,-35 "
             "C-220,-26 -160,-16 -112,-4 C-70,8 -20,10 30,8 C56,7 76,2 88,-6 C100,2 112,13 134,14 C178,18 214,10 236,-6 C252,-20 256,-40 256,-62Z")

def _membro(p, w, cor, dedos):
    """perna macia: ombro grosso afinando até o punho; dedos separados com ponta redonda"""
    (ax, ay), (bx, by), (cx, cy) = p
    s = f'<path d="M{ax},{ay} Q{bx},{by} {cx},{cy}" stroke="{cor}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M{ax},{ay} Q{(ax+bx)/2},{(ay+by)/2} {bx},{by}" stroke="{cor}" stroke-width="{w*1.35}" fill="none" stroke-linecap="round"/>'
    for dx, dy in dedos:
        s += f'<path d="M{cx},{cy} l{dx},{dy}" stroke="{cor}" stroke-width="5" stroke-linecap="round"/><circle cx="{cx+dx}" cy="{cy+dy}" r="3.4" fill="{cor}"/>'
    return s

def _branquias(ang, murcha=False):
    """3 ramos de cada lado, em leque, saindo de trás da mandíbula. Murcha = caídos para trás e para baixo."""
    if murcha:
        perto = (_ramo(128,-100, 60,-150, 110,-140, 10, 0, 9, ROSA, 3.0, 1)
                 + _ramo(126,-90, 20,-112, 80,-112, 10, 0, 9, ROSA, 3.0, 2)
                 + _ramo(124,-80, 10,-80, 70,-86, 9, 0, 8, ROSA, 2.8, 3))
        longe = (_ramo(146,-114, 80,-170, 120,-160, 9, 0, 7, ROSA, 2.2, 4)
                 + _ramo(144,-110, 40,-140, 96,-136, 9, 0, 7, ROSA, 2.2, 5))
        return perto, longe
    perto = (_ramo(134,-112, 120,-212+ang, 138,-168, 11, 0, 11, ROSA, 3.2, 1)
             + _ramo(128,-98, 34,-176+ang, 90,-146, 11, 0, 11, ROSA, 3.2, 2)
             + _ramo(124,-80, 4,-96+ang/3, 64,-96, 10, 0, 10, ROSA, 3.0, 3))
    longe = (_ramo(152,-126, 180,-214+ang, 170,-176, 9, 0, 8, ROSA, 2.4, 4)
             + _ramo(148,-122, 96,-210+ang, 132,-178, 9, 0, 8, ROSA, 2.4, 5)
             + _ramo(144,-118, 58,-176+ang, 104,-152, 9, 0, 8, ROSA, 2.4, 6))
    return perto, longe

def axolote(k, pose="normal", refr="", parte=None):
    """Axolote leucístico (Ambystoma mexicanum), de perfil para a direita: cabeça larga e achatada, maior que o corpo;
    3 pares de brânquias em leque dos dois lados; patas dianteiras logo atrás da cabeça, traseiras na base da cauda;
    nadadeira dorsal que nasce no meio das costas e contorna a cauda. Vidro incolor de borda grossa, com bolhas
    presas e núcleo opalino rosa."""
    ang = {"normal": 0, "alegre": -12, "pensa": 10, "murcha": 0}[pose]
    br_perto, br_longe = _branquias(ang, pose == "murcha")
    s = ""
    # lado de lá: pernas e brânquias, apagadas
    far = (_membro(((96,-2),(84,26),(66,38)), 12, "#c98aac", ((-16,-1),(-15,8),(-9,15),(-1,17)))
           + _membro(((-104,0),(-126,24),(-118,42)), 13, "#c98aac", ((-19,1),(-17,10),(-10,17),(-1,20),(7,18))))
    s += f'<g opacity=".5">{far}</g>'
    longe_s = f'<g opacity=".42">' + fluor(k, br_longe) + '</g>'
    if parte == "longe":
        return longe_s
    # vidro incolor por fora (a nadadeira é só vidro), refrata o que está atrás; borda grossa e clara
    s += vidro(k, AX_SIL, "#ffe8f4", bolhas([(-160,-100,2.6),(-240,-70,1.8),(-60,-104,1.6),(-210,4,2.2),(-120,-108,1.4),(-280,-40,1.6)]), refr, (0, -50), esp=9, fundo_op=.05, borda_op=.9)
    # núcleo opalino rosa preso dentro do vidro, com a cana torcida (rosa e branca) pelo meio
    cana = ""
    for i, (c, o) in enumerate(((ROSA, .75), ("#fff", .5))):
        pts = " ".join(f"{x},{-44 + 5*math.sin(x*.06 + i*3.14):.1f}" for x in range(100, -250, -6))
        cana += f'<polyline points="{pts}" stroke="{c}" stroke-opacity="{o}" stroke-width="{3.2 if i == 0 else 2}" fill="none" stroke-linecap="round"/>'
    sulcos = "".join(f'<path d="M{x},{-78+abs(x)*.02:.0f} C{x-6},-52 {x-6},-26 {x},-2" stroke="#fff" stroke-opacity=".4" stroke-width="1.8" fill="none"/>' for x in range(96, -110, -17))
    nucleo = f'<path d="{AX_NUCLEO}" fill="url(#{k}-opal)" fill-opacity=".3"/>' + sulcos + fluor(k, cana)
    s += vidro(k, AX_NUCLEO, "#ffd2e8", nucleo + bolhas([(30,-30,3.4),(-60,-22,2.4),(150,-50,1.8),(-30,-62,1.6),(186,-110,2.6),(-200,-40,2),(-150,-58,1.5),(70,-70,2.2),(120,-20,1.4),(-100,-40,2.8),(0,-12,1.6)]),
               refr, (0, -50), esp=10, fundo_op=0, borda_op=.62)
    s += (brilho("M236,-118 C218,-134 192,-138 164,-134", 3.6) + brilho("M60,-82 L-60,-82", 3, .8) + brilho("M244,-40 C240,-22 228,-10 212,-4", 2.2, .6)
          + brilho("M232,-112 C214,-126 192,-130 166,-126", 1.4, .5) + brilho("M70,-86 C20,-86 -40,-82 -100,-74", 2.4, .5)
          + brilho("M-190,-110 C-232,-104 -266,-86 -286,-62", 2.2, .5) + brilho("M246,-48 C248,-62 246,-78 240,-90", 2, .45))
    # pernas do lado de cá: mão com 4 dedos logo atrás da cabeça, pé com 5 na base da cauda
    perto = (_membro(((100,-2),(96,26),(118,42)), 13, "#f6b9d6", ((19,-3),(20,6),(15,14),(6,18)))
             + _membro(((-96,-2),(-116,26),(-100,44)), 14, "#f6b9d6", ((21,-5),(22,4),(18,13),(10,19),(0,21))))
    s += perto + f'<g filter="url(#{k}-sp)" opacity=".8">{perto}</g>'
    if parte == "corpo":
        return s
    br_s = (f'<g opacity=".55">' + br_perto + '</g>' if pose == "murcha" else fluor(k, br_perto))
    if parte == "branquias":
        return br_s
    rosto = rosto_axolote(pose)
    if parte == "rosto":
        return rosto
    if parte == "piscar":
        return piscar_axolote()
    return longe_s + s + br_s + rosto

# rosto: olho grande e boca bem marcada (o crítico pediu um rosto que reage)
OLHO = (208, -92)
def _olho_aberto(dx=0, dy=0):
    x, y = OLHO
    return (f'<circle cx="{x}" cy="{y}" r="12.5" fill="#140a1c"/>'
            f'<circle cx="{x}" cy="{y}" r="12.5" fill="none" stroke="#4a2346" stroke-width="2.2"/>'
            f'<circle cx="{x}" cy="{y}" r="13.6" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.3"/>'
            f'<circle cx="{x+4+dx}" cy="{y-5+dy}" r="4.2" fill="#fff"/><circle cx="{x-4+dx*.5}" cy="{y+4.5+dy*.5}" r="1.7" fill="#fff" fill-opacity=".75"/>')

def rosto_axolote(pose="normal"):
    x, y = OLHO
    narina = '<circle cx="234" cy="-74" r="2" fill="#8a4c70" opacity=".85"/>'
    bochecha = lambda op: f'<ellipse cx="214" cy="-50" rx="15" ry="8" fill="#ff7ab8" fill-opacity="{op}"/>'
    if pose == "alegre":
        olho = f'<path d="M{x-12},{y+3} Q{x},{y-13} {x+12},{y+3}" stroke="#140a1c" stroke-width="5" fill="none" stroke-linecap="round"/>'
        boca = ('<path d="M237,-40 C224,-26 198,-23 170,-34 C186,-12 222,-12 237,-40Z" fill="#5a1838"/>'
                '<path d="M188,-22 C198,-15 214,-16 222,-24 C212,-27 198,-27 188,-22Z" fill="#ff8cc0"/>'
                '<path d="M237,-40 C224,-26 198,-23 170,-34" stroke="#a8406f" stroke-width="3" fill="none" stroke-linecap="round"/>'
                '<path d="M170,-34 q-6,-1 -9,-7" stroke="#a8406f" stroke-width="3" fill="none" stroke-linecap="round"/>')
        return bochecha(.45) + olho + narina + boca
    if pose == "pensa":
        olho = _olho_aberto(dx=2, dy=-3) + f'<path d="M{x-13},{y+9} Q{x},{y+15} {x+13},{y+9}" stroke="#c98aac" stroke-width="2" fill="none" stroke-linecap="round"/>'
        boca = ('<ellipse cx="224" cy="-33" rx="6" ry="5" fill="#5a1838"/><ellipse cx="224" cy="-33" rx="6" ry="5" fill="none" stroke="#a8406f" stroke-width="2"/>'
                '<path d="M236,-37 C233,-35 231,-34 230,-33" stroke="#a8406f" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
        bol = bolhas([(246, -52, 3.2), (256, -70, 4.4), (262, -94, 5.6)])
        return bochecha(.18) + olho + narina + boca + bol
    if pose == "murcha":
        olho = _olho_aberto(dy=2) + f'<path d="M{x-14},{y-12} Q{x-2},{y-18} {x+12},{y-16}" stroke="#977591" stroke-width="5" fill="none" stroke-linecap="round"/>'
        boca = '<path d="M236,-34 C222,-38 200,-38 176,-32" stroke="#a8406f" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
        return bochecha(.12) + olho + narina + boca
    boca = ('<path d="M237,-38 C224,-28 198,-26 170,-33" stroke="#a8406f" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
            '<path d="M170,-33 q-6,-1 -9,-7" stroke="#a8406f" stroke-width="3.2" fill="none" stroke-linecap="round"/>')
    return bochecha(.28) + _olho_aberto() + narina + boca

def piscar_axolote():
    x, y = OLHO
    return (f'<circle cx="{x}" cy="{y}" r="15.5" fill="#977591"/>'
            f'<path d="M{x-12},{y-1} Q{x},{y+9} {x+12},{y-1}" stroke="#140a1c" stroke-width="4" fill="none" stroke-linecap="round"/>')

ZB_CORPO = "M96,-2 C92,-12 76,-21 40,-24 C-10,-27 -60,-16 -90,-6 L-90,6 C-60,15 -10,22 40,20 C76,17 92,9 96,-2Z"
def peixe_zebra(k, refr=""):
    """Peixe-zebra (Danio rerio): corpo baixo e fusiforme, listras horizontais azuis, 2 pares de barbilhões curtos."""
    cauda = "M-90,-4 C-106,-12 -122,-24 -138,-30 C-131,-14 -129,-4 -127,0 C-129,4 -131,14 -138,28 C-122,22 -106,12 -90,4Z"
    dors = "M-12,-18 C-20,-30 -38,-33 -52,-29 C-47,-23 -42,-18 -38,-16Z"
    anal = "M-4,16 C-18,28 -44,31 -60,24 C-52,18 -42,14 -32,13Z"
    s = ""
    def listras_em(d, linhas, ang=0):
        cid = f"{k}-l{abs(hash(d))%9999}"
        return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">' +
                "".join(f'<path d="{p}" stroke="{c}" stroke-width="{w}" fill="none"/>' for p, c, w in linhas) + '</g>')
    lc = listras_em(cauda, [(f"M-90,{y*.15} L-145,{y}", c, 3) for y, c in ((-22, CIANO), (-11, AMBAR), (0, CIANO), (11, AMBAR), (22, CIANO))])
    la = listras_em(anal, [(f"M-66,{y} L2,{y-11}", c, 2.6) for y, c in ((20, CIANO), (26, AMBAR), (32, CIANO))])
    ld = listras_em(dors, [("M-56,-26 L-10,-22", CIANO, 2.4), ("M-56,-21 L-10,-17", AMBAR, 2)])
    s += vidro(k, cauda, "#e5ecff", fluor(k, lc), esp=2.5, fundo_op=.06, borda_op=.5)
    s += vidro(k, anal, "#e5ecff", fluor(k, la), esp=2.5, fundo_op=.06, borda_op=.5)
    s += vidro(k, dors, "#e5ecff", fluor(k, ld), esp=2.5, fundo_op=.06, borda_op=.5)
    fai = lambda y, c, w: (f"M86,{y*.35:.1f} C40,{y} -40,{y} -100,{y*.45:.1f}", c, w)
    lb = listras_em(ZB_CORPO, [fai(-9, AMBAR, 3), fai(-3.5, CIANO, 4), fai(2.5, "#f6ead0", 2.6), fai(8, CIANO, 4), fai(13.5, AMBAR, 2.6)])
    s += vidro(k, ZB_CORPO, "#e5ecff", fluor(k, lb) + bolhas([(30,-8,1.6),(-40,3,1.2)]), refr, (0,0), esp=5, fundo_op=.02, borda_op=.7)
    s += brilho("M80,-12 C66,-21 40,-23 10,-23", 2.2, .8)
    s += vidro(k, "M56,6 C46,10 34,18 28,26 C38,26 50,20 58,12 C60,9 59,7 56,6Z", "#e5ecff", "".join(f'<path d="M57,8 L{x},{y}" stroke="#fff" stroke-opacity=".4" stroke-width=".8"/>' for x, y in ((30,25),(38,23),(46,19),(53,14))), esp=1.5, fundo_op=.08, borda_op=.7)
    s += ('<path d="M96,-1 C92,1 88,1 84,0" stroke="#cfd6ff" stroke-width="1.2" fill="none"/>'
          '<path d="M92,1 q3,3 3,6" stroke="#eaf2ff" stroke-width="1.2" fill="none" opacity=".8"/>'
          '<path d="M86,3 q1,3 1,5" stroke="#eaf2ff" stroke-width="1.2" fill="none" opacity=".8"/>'
          '<circle cx="74" cy="-7" r="6" fill="#e9d7ad" fill-opacity=".85"/><circle cx="75" cy="-7" r="4" fill="#0c0812"/><circle cx="76.4" cy="-8.6" r="1.4" fill="#fff"/>'
          '<path d="M60,-18 C55,-6 55,6 60,15" stroke="#fff" stroke-opacity=".35" stroke-width="1.4" fill="none"/>')
    return s

def agua_viva(k, seed=4, refr=""):
    """Água-viva-de-água-doce (Craspedacusta sowerbii): sino transparente, 4 canais radiais, 4 gônadas,
    manúbrio no centro, véu na borda e um anel de tentáculos finos de comprimentos diferentes."""
    rnd = random.Random(seed)
    sino = "M-64,2 C-68,-46 -40,-80 0,-80 C40,-80 68,-46 64,2 C50,-4 40,6 0,7 C-40,6 -50,-4 -64,2Z"
    tent = ""
    for i in range(46):
        a = i / 46 * 2 * math.pi
        x = 60 * math.cos(a); z = math.sin(a)          # anel da margem, visto um pouco de cima
        y0 = 3 + 5 * z
        L = rnd.choice((rnd.uniform(18, 40), rnd.uniform(40, 80), rnd.uniform(80, 140)))
        f = rnd.uniform(.05, .1); amp = rnd.uniform(2, 6); ph = rnd.uniform(0, 6); dr = x * .0035
        pts = " ".join(f"{x + amp*math.sin(ph + t*f) + x*t*dr*.02:.1f},{y0+t:.1f}" for t in range(0, int(L), 5))
        tent += f'<polyline points="{pts}" stroke="{CLARO}" stroke-opacity="{.35 if z < 0 else .7}" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
    s = f'<g>{tent}</g>'
    canais = "".join(f'<path d="M0,-78 C{x*.3},-70 {x*.85},-40 {x},3" stroke="{CIANO}" stroke-opacity="{o}" stroke-width="{w}" fill="none"/>' for x, o, w in ((-30, .9, 2.2), (30, .9, 2.2), (-56, .25, 1.4), (56, .25, 1.4)))
    gon = "".join(f'<path d="M{x*.4},-60 C{x*.4-8},-46 {x*.66-8},-28 {x*.74},-20 C{x*.66+8},-30 {x*.4+9},-46 {x*.4},-60Z" fill="url(#{k}-gon)"/>' for x in (-30, 30))
    gon += "".join(f'<path d="M{x*.4},-60 C{x*.4-6},-46 {x*.66-6},-28 {x*.74},-22 C{x*.66+6},-30 {x*.4+7},-46 {x*.4},-60Z" fill="{AMBAR}" fill-opacity=".3"/>' for x in (-56, 56))
    manu = f'<path d="M-3,-52 C-6,-26 -9,0 -7,18 C-3,22 3,22 7,18 C9,0 6,-26 3,-52Z" fill="url(#{k}-man)"/><path d="M-3,-52 C-6,-26 -9,0 -7,18 M7,18 C9,0 6,-26 3,-52" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1"/><path d="M-9,20 q-6,7 0,11 q4,-5 9,0 q6,-4 0,-11" stroke="#e9fffb" stroke-width="1.8" fill="none"/>'
    s += f'<defs><radialGradient id="{k}-gon" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff3c9"/><stop offset=".5" stop-color="{AMBAR}"/><stop offset="1" stop-color="#b8701e"/></radialGradient><linearGradient id="{k}-man" x1="0" x2="1"><stop offset="0" stop-color="#e9fffb" stop-opacity=".1"/><stop offset=".35" stop-color="#e9fffb" stop-opacity=".55"/><stop offset="1" stop-color="#e9fffb" stop-opacity=".08"/></linearGradient></defs>'
    s += vidro(k, sino, "#c9fff6", fluor(k, canais + gon) + manu + bolhas([(-30,-52,1.8),(26,-64,1.3)]), refr, (0,-40), esp=4, fundo_op=.08, borda_op=.55)
    s += brilho("M-44,-56 C-36,-70 -20,-77 -4,-79", 2.6, .85)
    s += f'<ellipse cx="0" cy="3" rx="58" ry="6" fill="none" stroke="{CLARO}" stroke-opacity=".55" stroke-width="2.2"/>'
    return s
