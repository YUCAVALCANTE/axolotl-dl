"""A bancada do maçarico (nível avançado): a cena e as 21 peças de vidro, cada uma em três estados:
fria (vidro incolor, ainda sem trabalho), brasa (recém-saída do fogo, pela metade) e acesa (pronta, reagindo à luz negra)."""
import math, random
from vidro import *

BRASA, QUENTE = "#ff9a3c", "#ffe2a0"
UVC = "#a58bff"
PECAS = {"prisma": CIANO, "gota": CIANO, "corrente": UVC, "pesos": UVC, "camadas": UVC, "ponte": UVC, "rachada": UVC, "lente": ROSA,
         "espiral": ROSA, "olhar": ROSA, "letras": AMBAR, "nevoa": AMBAR, "molde": AMBAR, "cofre": AMBAR,
         # a segunda fornada: arquiteturas e transfer learning (ato 3), autoencoders e os três casos reais (ato 4)
         "coluna": ROSA, "enxerto": ROSA, "ampulheta": AMBAR, "filtro": AMBAR, "celula": AMBAR, "porta": AMBAR, "sentinela": AMBAR}


def pecas(k, nome, estado):
    cor = {"acesa": PECAS[nome], "brasa": BRASA}.get(estado)

    def luz(inner_fn):
        """o que acende por dentro; na peça fria fica só um traço claro"""
        if cor:
            return fluor(k, inner_fn(cor))
        return f'<g opacity=".34">{inner_fn("#cfd6ff")}</g>'

    def vd(d, dentro="", esp=4):
        return vidro(k, d, "#e3ebff" if estado != "brasa" else "#ffd9b0", dentro, esp=esp, fundo_op=.07 if cor else .045, borda_op=.62 if cor else .42)

    def tubo(d, w=11, miolo=True):
        """bastão de vidro que segue um caminho"""
        s = f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{d}" stroke="#000" stroke-opacity=".6" stroke-width="{w + 3}"/>'
        s += f'<path d="{d}" stroke="#d6def8" stroke-opacity="{.85 if cor else .55}" stroke-width="{w}"/><path d="{d}" stroke="#171130" stroke-width="{w - 3.4}"/>'
        s += f'<path d="{d}" stroke="#e3ebff" stroke-opacity=".12" stroke-width="{w - 3.4}"/></g>'
        if miolo:
            s += luz(lambda c: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w * .34:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
        return s + f'<path d="{d}" transform="translate(-1.6,-2)" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="1.3" stroke-linecap="round" stroke-dasharray="16 9 34 12"/>'
    base = vd("M-34,58 H34 C38,58 40,61 40,64 C40,68 36,70 32,70 H-32 C-36,70 -40,68 -40,64 C-40,61 -38,58 -34,58Z", esp=2.4)
    linha = lambda d, w=3: (lambda c: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    bola = lambda x, y, r: (lambda c: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity=".92"/>')
    s = ""
    if nome == "prisma":
        s = vd("M14,-44 L62,46 L44,58 L-4,-34Z", esp=2.6)
        raios = lambda c: linha("M-62,20 L-16,8 M-16,8 L14,2", 3.4)(c) + linha("M14,2 L58,-8")(CIANO if estado == "acesa" else c) + linha("M14,2 L60,10")(ROSA if estado == "acesa" else c) + linha("M14,2 L58,28")(AMBAR if estado == "acesa" else c)
        s += vd("M-4,-42 L48,58 H-56Z") + luz(raios) + bolhas([(-22, 44, 2.2), (20, 46, 1.6), (-2, 34, 1.3)]) + brilho("M-10,-22 L-42,40", 3)
    elif nome == "gota":
        d = "M4,-70 C2,-46 10,-30 24,-8 C40,18 34,52 0,56 C-34,52 -40,18 -24,-8 C-12,-28 0,-46 4,-70Z"
        s = base + vd(d, luz(lambda c: bola(0, 22, 17)(c) + linha("M3,-44 C4,-24 0,-10 0,4", 3)(c))) + bolhas([(-14, 6, 2.4), (13, 40, 1.8), (18, 14, 1.3)]) + brilho("M-24,30 C-30,12 -20,-4 -12,-16", 3.2)
    elif nome == "corrente":
        s = tubo("M-34,-52 a20,24 0 1,0 .1,0Z") + tubo("M0,-18 a20,24 0 1,0 .1,0Z") + tubo("M34,14 a20,24 0 1,0 .1,0Z")
    elif nome == "pesos":
        peso = lambda x, y, e: f"M{x-6*e:.1f},{y-50*e:.1f} C{x-15*e:.1f},{y-56*e:.1f} {x-13*e:.1f},{y-70*e:.1f} {x},{y-70*e:.1f} C{x+13*e:.1f},{y-70*e:.1f} {x+15*e:.1f},{y-56*e:.1f} {x+6*e:.1f},{y-50*e:.1f} L{x+7*e:.1f},{y-45*e:.1f} H{x+19*e:.1f} C{x+24*e:.1f},{y-45*e:.1f} {x+26*e:.1f},{y-42*e:.1f} {x+26*e:.1f},{y-38*e:.1f} V{y} H{x-26*e:.1f} V{y-38*e:.1f} C{x-26*e:.1f},{y-42*e:.1f} {x-24*e:.1f},{y-45*e:.1f} {x-19*e:.1f},{y-45*e:.1f} H{x-7*e:.1f}Z"
        cheio = lambda x, y, e: (lambda c: f'<rect x="{x-19*e:.1f}" y="{y-31*e:.1f}" width="{38*e:.1f}" height="{25*e:.1f}" rx="{5*e:.1f}" fill="{c}" fill-opacity=".92"/>')
        s = vd("M-70,58 H70 V68 H-70Z", esp=2) + vd(peso(-32, 58, 1.42), luz(cheio(-32, 58, 1.42)), 4) + vd(peso(28, 58, .92), luz(cheio(28, 58, .92)), 3) + vd(peso(60, 58, .5), luz(cheio(60, 58, .5)), 2) + brilho("M-62,40 V4 C-62,0 -60,-1 -56,-1", 3) + brilho("M9,46 V26", 2.2)
    elif nome == "camadas":
        disco = lambda y, r, c: vd(f"M{-r},{y} C{-r},{y-15} {r},{y-15} {r},{y} V{y+10} C{r},{y+25} {-r},{y+25} {-r},{y+10}Z", luz(lambda q: f'<ellipse cx="0" cy="{y+3}" rx="{r*.62}" ry="6.5" fill="{q}" fill-opacity=".9"/>'), 3)
        s = disco(44, 56, 0) + tubo("M-26,34 V8 M0,38 V10 M26,34 V8", 6, False) + disco(4, 46, 0) + tubo("M-18,-6 V-32 M18,-6 V-32", 6, False) + disco(-38, 34, 0) + brilho("M-48,42 C-40,34 -24,32 -12,32", 2.6) + brilho("M-28,-42 C-22,-47 -12,-49 -4,-49", 2.4)
    elif nome == "ponte":
        s = vd("M-70,40 H-46 V68 H-74Z", esp=2.6) + vd("M46,40 H70 L74,68 H46Z", esp=2.6) + tubo("M-58,40 C-52,-32 52,-32 58,40", 12) + tubo("M-58,38 H58", 9, False)
        s += tubo("M-34,34 V2 M-12,34 V-10 M12,34 V-10 M34,34 V2", 5, False) + luz(lambda c: bola(-58, 38, 7)(c) + bola(58, 38, 7)(ROSA if estado == "acesa" else c))
    elif nome == "rachada":
        s = base + vd("M-50,8 a50,50 0 1,0 100,0 a50,50 0 1,0 -100,0Z", luz(lambda c: bola(4, 14, 18)(c)) + bolhas([(24, 34, 2.4), (-30, 26, 1.8), (-14, -20, 1.6)]))
        s += linha("M12,-40 L2,-22 L16,-10 L-2,6 L10,18 L-8,34 M2,-22 L-16,-14 M16,-10 L32,-4 M-2,6 L-22,12", 1.8)("#fff") + brilho("M-38,-6 A44,44 0 0 1 -12,-30", 3.4)
        s += luz(linha("M-30,48 L-10,40 M10,42 L30,48", 3)) if cor else ""
    elif nome == "lente":
        s = tubo("M22,24 L56,62", 13) + vd("M-54,-12 a42,42 0 1,0 84,0 a42,42 0 1,0 -84,0Z", luz(lambda c: "".join(f'<rect x="{-33+i*15}" y="{-33+j*15}" width="12" height="12" rx="2.5" fill="{c}" fill-opacity="{(.95, .25, .6, .25, .95, .25, .6, .25, .95)[i*3+j]}"/>' for i in range(3) for j in range(3))), 5) + brilho("M-44,-24 A36,36 0 0 1 -20,-46", 3.4)
    elif nome == "espiral":
        d = "M-52,60 V44 " + " ".join(f"C-52,{y-12} 44,{y-4} 44,{y-14} C44,{y-24} -44,{y-20} -44,{y-26+0}" if y != 44 else "C-52,30 44,40 44,29 C44,18 -44,24 -44,16" for y in (44, 16, -12)) + " C-44,-54 6,-46 14,-68"
        s = base + tubo(d, 10)
    elif nome == "olhar":
        s = base + vd("M-66,4 C-40,-38 40,-38 66,4 C40,46 -40,46 -66,4Z", luz(lambda c: f'<circle cx="0" cy="4" r="21" fill="none" stroke="{c}" stroke-width="6"/>' + bola(0, 4, 8)(c) + linha("M-50,4 H-30 M30,4 H50 M-34,-14 L-22,-7 M34,-14 L22,-7", 2.6)(c)), 4) + tubo("M0,38 V56", 7, False) + brilho("M-50,-6 C-34,-22 -16,-27 0,-27", 3) + bolhas([(-34, 20, 2), (36, 20, 1.6)])
        s += linha("M-40,-34 L-48,-48 M0,-42 V-60 M40,-34 L48,-48", 3)("#e3ebff" if not cor else cor).replace("<path", f'<path opacity="{.8 if cor else .35}"')
    elif nome == "letras":
        cubo = lambda x, y, l: vd(f"M{x},{y} H{x+44} V{y+44} H{x}Z", luz(linha(l, 5)), 3) + brilho(f"M{x+5},{y+16} V{y+6} H{x+14}", 2.2)
        s = vd("M-60,66 H60 V71 H-60Z", esp=1.6) + cubo(-48, 20, "M-36,56 L-26,30 L-16,56 M-32,47 H-20") + cubo(4, 20, "M16,30 V54 M16,30 H26 C35,30 35,41 26,41 H16 M26,41 C37,41 37,54 26,54 H16") + cubo(-22, -28, "M12,-14 C4,-22 -10,-18 -10,-6 C-10,8 4,10 12,2")
    elif nome == "nevoa":
        r = random.Random(4); pts = ""
        for i in range(70):
            t = i / 69; a = math.pi * r.random(); mx, my = 26 * math.cos(a) - 4, 26 - 30 * math.sin(a); f = max(0, 1 - 1.5 * t)
            pts += f'<circle cx="{mx*(1-f) + r.uniform(-30, 30)*f:.1f}" cy="{(my+14)*(1-f) + r.uniform(-52, -6)*f:.1f}" r="{1.5 + 1.5*(1-f):.1f}" fill="@" fill-opacity="{.45 + .5*(1-f):.2f}"/>'
        s = base + vd("M-44,58 V-20 C-44,-78 44,-78 44,-20 V58Z", luz(lambda c: pts.replace("@", c)), 4) + tubo("M0,-66 V-70", 8, False) + brilho("M-34,20 V-20 C-34,-40 -24,-50 -14,-54", 3.2)
    elif nome == "molde":
        fr = lambda e, y: f"M{-10*e},{y-88*e} H{10*e} V{y-62*e} C{10*e},{y-50*e} {38*e},{y-26*e} {42*e},{y-10*e} C{43*e},{y-3*e} {38*e},{y} {30*e},{y} H{-30*e} C{-38*e},{y} {-43*e},{y-3*e} {-42*e},{y-10*e} C{-38*e},{y-26*e} {-10*e},{y-50*e} {-10*e},{y-62*e}Z"
        s = vd(fr(1.45, 68), esp=3) + vd(fr(.62, 60), luz(lambda c: f'<path d="M-24,54 C-14,44 14,52 24,46 L20,58 H-20Z" fill="{c}" fill-opacity=".95"/>' + bola(0, 40, 5)(c)), 3) + brilho("M-8,-46 V-18 C-10,-4 -36,18 -46,40", 3) + "".join(linha(f"M{x},-52 h7", 1.6)("#e3ebff") for x in (8,)) + "".join(linha(f"M{34+i*4},{14+i*12} h9", 1.6)("#e3ebff") for i in range(4))
    elif nome == "cofre":
        s = vd("M-54,-46 C-54,-52 -50,-56 -44,-56 H44 C50,-56 54,-52 54,-46 V50 C54,56 50,60 44,60 H-44 C-50,60 -54,56 -54,50Z", esp=5) + vd("M-38,-40 H38 V44 H-38Z", luz(lambda c: f'<circle cx="0" cy="2" r="20" fill="none" stroke="{c}" stroke-width="5"/>' + bola(0, 2, 6)(c) + linha("M0,-6 V-26 M0,10 V30 M-8,2 H-28 M8,2 H28", 3.4)(c)), 3)
        s += tubo("M-40,60 V68 M40,60 V68", 9, False) + brilho("M-46,10 V-42 C-46,-46 -44,-48 -40,-48 H-18", 3) + bolhas([(46, 40, 1.8), (46, -30, 1.4)])
    elif nome == "coluna":
        # ResNet: três blocos 3 x 3 empilhados e o atalho de vidro que pula por fora e soma no topo
        bloco = lambda y: vd(f"M-44,{y} H20 V{y+30} H-44Z", luz(lambda c: "".join(f'<rect x="{-38+i*20}" y="{y+5+j*7}" width="13" height="5" rx="1.5" fill="{c}" fill-opacity="{(.95, .45, .75)[(i+j) % 3]}"/>' for i in range(3) for j in range(3))), 3)
        s = vd("M-54,60 H30 V70 H-54Z", esp=2) + bloco(26) + bloco(-10) + bloco(-46) + tubo("M20,44 C58,40 58,-46 20,-52", 8)
        s += luz(lambda c: f'<circle cx="-12" cy="-62" r="9" fill="none" stroke="{c}" stroke-width="3"/>' + linha("M-12,-67 V-57 M-17,-62 H-7", 2.6)(c)) + tubo("M-12,-46 V-53", 5, False) + brilho("M-40,52 V32", 2.4) + brilho("M-40,-16 V-4", 2.2) + bolhas([(44, 0, 1.8), (38, 30, 1.4)])
    elif nome == "enxerto":
        # transfer learning: o tronco congelado (sem luz) e o galho novo enxertado, que acende
        s = base + tubo("M-6,58 C-8,30 -2,8 -10,-18 C-14,-34 -24,-44 -36,-52", 12, False) + tubo("M-10,-18 C-24,-26 -46,-22 -58,-30", 7, False)
        s += vd("M-14,-10 C-14,-16 2,-16 2,-10 V-2 C2,4 -14,4 -14,-2Z", luz(bola(-6, -6, 4)), 2.4)
        s += tubo("M-4,-6 C14,-14 28,-30 34,-52", 8) + vd("M34,-52 C24,-62 30,-76 44,-72 C54,-68 54,-54 34,-52Z", luz(lambda c: f'<path d="M36,-55 C38,-62 42,-66 46,-68" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>' + bola(42, -62, 4)(c)), 2.6)
        s += vd("M18,-30 C10,-40 18,-50 28,-44 C34,-40 30,-30 18,-30Z", luz(bola(24, -38, 3)), 2) + brilho("M-14,40 C-16,20 -12,4 -16,-12", 2.6) + bolhas([(-30, 30, 1.8), (20, 10, 1.4)])
    elif nome == "ampulheta":
        # autoencoder: muitos pontos em cima, um fio no gargalo, a imagem refeita embaixo
        r = random.Random(7)
        cima = "".join(f'<circle cx="{r.uniform(-30, 30):.1f}" cy="{r.uniform(-54, -30):.1f}" r="2.3" fill="@" fill-opacity="{r.uniform(.5, .95):.2f}"/>' for _ in range(26))
        baixo = "".join(f'<rect x="{-28+i*12}" y="{30+j*9}" width="9" height="6" rx="1.6" fill="@" fill-opacity="{(.95, .55, .8, .4, .9)[(i*2+j) % 5]}"/>' for i in range(5) for j in range(3))
        s = vd("M-50,-70 H50 V-64 H-50Z", esp=2) + vd("M-50,64 H50 V70 H-50Z", esp=2)
        s += vd("M-40,-64 C-40,-30 -6,-14 -6,0 C-6,14 -40,30 -40,64 H40 C40,30 6,14 6,0 C6,-14 40,-30 40,-64Z", luz(lambda c: cima.replace("@", c) + linha("M0,-24 V22", 2.4)(c) + baixo.replace("@", c)), 4)
        s += brilho("M-32,-56 C-30,-36 -16,-24 -10,-14", 3) + brilho("M-32,56 C-30,42 -22,30 -14,22", 2.6)
    elif nome == "filtro":
        # denoising: ruído espalhado entra pelo funil, sai uma onda limpa
        r = random.Random(11)
        ruido = "".join(f'<circle cx="{r.uniform(-40, 40):.1f}" cy="{r.uniform(-62, -36):.1f}" r="{r.uniform(1.4, 3):.1f}" fill="@" fill-opacity="{r.uniform(.35, .9):.2f}"/>' for _ in range(30))
        s = vd("M-56,-68 H56 L10,-12 V18 H-10 V-12Z", luz(lambda c: ruido.replace("@", c)), 4) + vd("M-56,-68 H56 V-62 H-56Z", esp=2)
        s += vd("M-54,30 H54 V62 H-54Z", luz(lambda c: f'<path d="M-46,48 C-34,30 -22,30 -12,46 S10,62 20,46 S40,32 46,42" fill="none" stroke="{c}" stroke-width="3.6" stroke-linecap="round"/>'), 3)
        s += tubo("M0,18 V30", 6) + brilho("M-44,-60 L-6,-16", 3) + bolhas([(-40, 56, 1.6), (44, 36, 1.4)])
    elif nome == "celula":
        # câncer de mama: a lâmina com uma célula; o núcleo irregular é o que se mede
        s = vd("M-66,44 H66 V58 H-66Z", esp=2) + vd("M-50,4 a50,40 0 1,0 100,0 a50,40 0 1,0 -100,0Z", luz(lambda c: f'<path d="M-14,-8 C-6,-22 16,-18 20,-6 C26,6 14,22 0,18 C-12,16 -24,4 -14,-8Z" fill="{c}" fill-opacity=".9"/>' + linha("M-38,-6 C-30,-24 -10,-30 6,-28", 2)(c).replace("<path", '<path opacity=".55"') + bola(28, -18, 2.6)(c) + bola(-30, 18, 2)(c)), 4)
        s += vd("M-10,-62 a8,8 0 1,0 16,0 a8,8 0 1,0 -16,0Z", esp=2) + tubo("M-2,-54 V-42", 5, False) + brilho("M-42,-8 C-36,-22 -22,-32 -6,-34", 3) + bolhas([(34, 20, 1.8), (-22, 28, 1.4)])
    elif nome == "porta":
        # churn: a porta entreaberta de vidro, com a luz de quem está saindo
        s = vd("M-48,62 V-58 C-48,-64 -44,-68 -38,-68 H38 C44,-68 48,-64 48,-58 V62 H38 V-56 H-38 V62Z", esp=3.4)
        s += vd("M-38,-56 H38 V62 H-38Z", luz(lambda c: f'<path d="M-38,-56 H8 L-4,62 H-38Z" fill="{c}" fill-opacity=".28"/>' + linha("M-24,40 L-10,40 M-12,34 L-4,40 L-12,46", 3)(c)), 2)
        s += vd("M8,-56 L34,-62 V68 L-4,62Z", luz(bola(20, 6, 3.4)), 3) + vd("M-62,62 H62 V70 H-62Z", esp=2) + brilho("M14,-40 L10,40", 2.6)
    elif nome == "sentinela":
        # detecção de intrusão: a torre de vigia que só conhece o normal e acende quando algo foge dele
        s = vd("M-26,58 L-14,-30 H14 L26,58Z", luz(lambda c: linha("M-16,30 H16 M-12,4 H12", 2.4)(c).replace("<path", '<path opacity=".6"')), 3.4) + vd("M-62,58 H62 V68 H-62Z", esp=2)
        s += vd("M-20,-56 H20 V-30 H-20Z", luz(lambda c: bola(0, -43, 7)(c)), 3) + vd("M-24,-62 H24 L18,-74 H-18Z", esp=2.4)
        s += luz(lambda c: f'<path d="M7,-46 L70,-64 V-24Z" fill="{c}" fill-opacity=".22"/>' + linha("M7,-43 L70,-44", 1.6)(c).replace("<path", '<path opacity=".7"'))
        s += luz(lambda c: bola(-54, 40, 3)(c) + bola(-44, 22, 2.2)(c) + bola(52, 30, 4.6)(BRASA if estado == "acesa" else c)) + brilho("M-18,46 L-8,-22", 2.8)
    return s


def cena_macarico(k="mq", w=1240, h=520):
    """O tampo de ardósia, a chama violeta, o bastão com a ponta em brasa, tubos num copo, pinça e a peça que acabou de sair."""
    rnd = random.Random(21); cel = w < h * 1.3
    s = defs(k) + f'<rect width="{w}" height="{h}" fill="{PRETO}"/>'
    s += f'<radialGradient id="{k}-uv" cx=".5" cy="0" r="1.1"><stop offset="0" stop-color="{UV}" stop-opacity=".5"/><stop offset=".6" stop-color="{UV}" stop-opacity=".12"/><stop offset="1" stop-color="{UV}" stop-opacity=".02"/></radialGradient><rect width="{w}" height="{h}" fill="url(#{k}-uv)"/>'
    s += particulas(w, h - 120, 5, 460)
    my, fx = h - 96, w * (.6 if not cel else .5)   # altura do tampo e posição da chama
    for x in range(60, w, 210):
        s += f'<path d="M{x},0 L{x+70},0 L{x+120},{my} L{x+10},{my}Z" fill="{UV}" fill-opacity=".05"/>'
    # barra de vidro com peças penduradas a esfriar
    s += vidro(k, f"M0,26 H{w} V36 H0Z", "#e3ebff", esp=1.5, fundo_op=.14, borda_op=.6)
    for i, x in enumerate([x for x in range(int(w * (.5 if not cel else .1)), w - 40, 96)]):
        y = 92 + (i * 37) % 46
        c = (CIANO, UVC, ROSA, AMBAR)[i % 4]; r = 13 + (i * 5) % 7
        s += f'<path d="M{x},36 V{y - r}" stroke="#cfd6ff" stroke-opacity=".35" stroke-width="1.2"/>' + vidro(k, f"M{x-r},{y} a{r},{r*1.15} 0 1,0 {2*r},0 a{r},{r*1.15} 0 1,0 {-2*r},0Z", "#e3ebff", fluor(k, f'<circle cx="{x}" cy="{y}" r="{r*.38}" fill="{c}" fill-opacity=".85"/>'), esp=3, fundo_op=.06) + brilho(f"M{x-r*.6},{y-r*.3} A{r*.7},{r*.7} 0 0 1 {x-r*.05},{y-r*.75}", 2)
    # halo da chama no fundo e no tampo
    s += f'<radialGradient id="{k}-h"><stop offset="0" stop-color="#8f7bff" stop-opacity=".75"/><stop offset=".45" stop-color="#6b4dff" stop-opacity=".22"/><stop offset="1" stop-color="#6b4dff" stop-opacity="0"/></radialGradient><ellipse cx="{fx+120}" cy="{my-124}" rx="330" ry="210" fill="url(#{k}-h)"/>'
    # tampo de ardósia molhada com brilho
    s += f'<path d="M0,{my} H{w} V{h} H0Z" fill="#17122b"/><path d="M0,{my} H{w}" stroke="#cfd6ff" stroke-opacity=".5" stroke-width="2"/><path d="M0,{my+7} H{w}" stroke="#000" stroke-opacity=".6" stroke-width="9"/><rect y="{my+12}" width="{w}" height="{h-my}" fill="url(#{k}-uv)" opacity=".5"/>'
    for _ in range(90):
        x, y, r = rnd.uniform(0, w), rnd.uniform(my + 22, h), rnd.uniform(1.2, 4.6)
        c = rnd.choice((UV, CIANO, ROSA, "#4a3f7a", "#3a3166", "#2c2550"))
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{c}" fill-opacity=".5"/><circle cx="{x-r*.3:.1f}" cy="{y-r*.3:.1f}" r="{r*.25:.1f}" fill="#fff" fill-opacity=".7"/>'
    # o maçarico: base de latão escuro, corpo inclinado, bico
    bx = fx - 60
    s += f'<ellipse cx="{bx}" cy="{my+8}" rx="74" ry="13" fill="#000" fill-opacity=".55"/><path d="M{bx-52},{my+4} C{bx-52},{my-18} {bx+52},{my-18} {bx+52},{my+4}Z" fill="#3a3050"/><path d="M{bx-50},{my-2} C{bx-46},{my-15} {bx-10},{my-16} {bx+4},{my-16}" stroke="#fff" stroke-opacity=".4" stroke-width="2" fill="none"/>'
    s += f'<path d="M{bx-8},{my-12} V{my-62}" stroke="#4b4068" stroke-width="18"/><path d="M{bx-13},{my-14} V{my-60}" stroke="#fff" stroke-opacity=".28" stroke-width="2.4"/>'
    s += f'<g transform="translate({bx},{my-78}) rotate(-24)"><rect x="-46" y="-17" width="104" height="34" rx="9" fill="#3d3357"/><rect x="-46" y="-17" width="104" height="9" rx="5" fill="#fff" fill-opacity=".16"/><rect x="58" y="-12" width="34" height="24" rx="4" fill="#6a5a35"/><rect x="58" y="-12" width="34" height="6" rx="3" fill="{AMBAR}" fill-opacity=".6"/><circle cx="-30" cy="0" r="10" fill="#241c38" stroke="{ROSA}" stroke-width="3"/><circle cx="2" cy="22" r="8" fill="#241c38" stroke="{CIANO}" stroke-width="3"/>'
    chama = lambda e, c, o: f'<path d="M92,{-10*e} C{92+60*e},{-22*e} {92+130*e},{-9*e} {92+178*e},0 C{92+130*e},{9*e} {92+60*e},{22*e} 92,{10*e}Z" fill="{c}" fill-opacity="{o}"/>'
    s += fluor(k, chama(1, "#7b5cff", .75) + chama(.72, "#8fb4ff", .85)) + chama(.42, "#eafcff", .95) + '</g>'
    # mangueiras
    s += f'<path d="M{bx-40},{my-58} C{bx-120},{my-40} {bx-110},{my+30} {bx-230},{my+26} S{bx-420},{my+50} {bx-520},{h}" fill="none" stroke="{ROSA}" stroke-opacity=".55" stroke-width="7"/><path d="M{bx-40},{my-52} C{bx-104},{my-26} {bx-100},{my+44} {bx-226},{my+40} S{bx-380},{my+60} {bx-470},{h}" fill="none" stroke="{CIANO}" stroke-opacity=".45" stroke-width="7"/>'
    # bastão de vidro na chama, com a ponta mole
    ex, ey = fx + 150, my - 176
    s += f'<g fill="none" stroke-linecap="round"><path d="M{ex},{ey} L{ex+250},{ey+58}" stroke="#000" stroke-opacity=".5" stroke-width="17"/><path d="M{ex},{ey} L{ex+250},{ey+58}" stroke="#d6def8" stroke-opacity=".8" stroke-width="14"/><path d="M{ex},{ey} L{ex+250},{ey+58}" stroke="#1a1433" stroke-width="10"/><path d="M{ex+30},{ey+2} L{ex+240},{ey+51}" stroke="#fff" stroke-opacity=".7" stroke-width="2"/></g>'
    ax, ay = ex + 150, ey + 44   # forquilha de latão que segura o bastão
    s += f'<path d="M{ax},{my} V{ay+22} M{ax-15},{ay} C{ax-15},{ay+20} {ax+15},{ay+20} {ax+15},{ay+4}" fill="none" stroke="#7a6a45" stroke-width="6" stroke-linecap="round"/><path d="M{ax-28},{my} C{ax-28},{my-11} {ax+28},{my-11} {ax+28},{my}Z" fill="#7a6a45"/>'
    s += fluor(k, f'<path d="M{ex-16},{ey-2} C{ex-14},{ey-20} {ex+14},{ey-22} {ex+44},{ey+4} C{ex+30},{ey+24} {ex-4},{ey+26} {ex-16},{ey-2}Z" fill="{BRASA}"/>') + f'<ellipse cx="{ex}" cy="{ey-1}" rx="13" ry="12" fill="{QUENTE}"/>'
    # copo com tubos coloridos
    cx = w - 120 if not cel else 96
    for i, (dx, alt, c) in enumerate(((-26, 178, ROSA), (-12, 206, CIANO), (4, 188, AMBAR), (18, 214, UVC), (30, 170, CLARO))):
        d = f"M{cx+dx*.6:.0f},{my-6} L{cx+dx*1.5:.0f},{my-alt}"
        s += f'<g fill="none" stroke-linecap="round"><path d="{d}" stroke="#000" stroke-opacity=".5" stroke-width="11"/><path d="{d}" stroke="#d6def8" stroke-opacity=".7" stroke-width="9"/><path d="{d}" stroke="#1a1433" stroke-width="6"/></g>' + fluor(k, f'<path d="{d}" stroke="{c}" stroke-width="2.6" stroke-opacity=".9"/>')
    s += vidro(k, f"M{cx-44},{my-86} H{cx+44} L{cx+37},{my+2} H{cx-37}Z", "#e3ebff", esp=3.4, fundo_op=.12, borda_op=.65) + brilho(f"M{cx-36},{my-72} L{cx-31},{my-16}", 3)
    # peça recém-saída, em brasa, sobre o apoio de grafite; pinça ao lado
    if not cel:
        px = fx + 222
        s += f'<rect x="{px-50}" y="{my-10}" width="100" height="14" rx="4" fill="#0b0814"/><path d="M{px-46},{my-9} H{px+46}" stroke="#fff" stroke-opacity=".25" stroke-width="1.6"/><g transform="translate({px},{my-62}) scale(.8)">{pecas(k, "gota", "brasa")}</g>'
    s += f'<g fill="none" stroke-linecap="round" stroke-linejoin="round" transform="translate({w*.42 if not cel else w*.76},{my+46}) rotate(-3)"><path d="M-120,4 C-60,2 30,18 104,17 M-120,-2 C-60,-6 30,-20 104,-17" stroke="#000" stroke-opacity=".5" stroke-width="11"/><path d="M-120,4 C-60,2 30,18 104,17" stroke="#6f6791" stroke-width="7"/><path d="M-120,-2 C-60,-6 30,-20 104,-17" stroke="#9a92bb" stroke-width="7"/><path d="M-124,1 h16" stroke="#9a92bb" stroke-width="13"/><path d="M-100,-5 C-50,-9 30,-22 98,-20" stroke="#fff" stroke-opacity=".55" stroke-width="1.6"/></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{s}</svg>'
