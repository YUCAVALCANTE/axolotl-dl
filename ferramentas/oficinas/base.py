"""Axolotl.dl: peças para escrever as oficinas de código (nível avançado), com PT e EN lado a lado.

O código das oficinas é escrito uma vez só. Dentro dele:
  «português|inglês»   texto que muda com o idioma (comentários e textos impressos)
  linha terminada em #!   só existe na solução (some do código inicial)
  linha que começa com #+ (depois do recuo)   só existe no código inicial (por exemplo, `#+ ___`)
  «=expr=»   vira ___ no código inicial e expr na solução
Os nomes de função e variável ficam em inglês nos dois idiomas, como no PyTorch e nos artigos."""
import re
import textwrap

from conteudo import L, _base, classificar, multipla, nota, numero, ordenar, tabela, termo  # noqa: F401

_giro = [0]


def _idioma(txt, k):
    return re.sub(r"«([^«»|]*)\|([^«»]*)»", lambda m: m.group(1 if k == "pt" else 2), txt)


def fonte(txt, k, inicial):
    """Tira do texto único a versão de um idioma: o código inicial (inicial=True) ou a solução."""
    linhas = []
    for li in textwrap.dedent(txt).strip("\n").split("\n"):
        nu = li.lstrip()
        if nu.startswith("#+"):
            if inicial:
                linhas.append(li[:len(li) - len(nu)] + nu[2:].removeprefix(" "))
        elif li.rstrip().endswith("#!"):
            if not inicial:
                linhas.append(li.rstrip()[:-2].rstrip())
        else:
            linhas.append(li)
    r = "\n".join(linhas)
    r = re.sub(r"«=(.*?)=»", "___" if inicial else r"\1", r, flags=re.S)
    for m in re.finditer(r"«([^«»]*)»", r):  # um texto bilíngue tem uma barra só: «pt|en» (uma barra a mais no texto corta as duas versões)
        assert m.group(1).count("|") == 1, m.group(0)
    r = _idioma(r, k)
    assert "«" not in r and "»" not in r, r
    return r.rstrip() + "\n"


def duas(txt, inicial=False):
    return {k: fonte(txt, k, inicial) for k in ("pt", "en")}


# ---------- peças de leitura (guia e lição) ----------
def p(pt, en):
    return {"tipo": "texto", "texto": L(pt, en)}


def ler(txt, pt=None, en=None):
    """Trecho de código só para ler, com legenda opcional."""
    return {"tipo": "trecho", "codigo": duas(txt), **({"legenda": L(pt, en)} if pt else {})}


def aviso(pt, en):
    return nota(L(pt, en), L("Cuidado", "Careful"))


# ---------- exercícios ----------
def _base3(tipo, enunciado, explica, pistas, licao, **extra):
    d = {"tipo": tipo, "enunciado": enunciado, "explica": explica, "pistas": pistas}
    if licao:
        d["licao"] = licao
    d.update({k: v for k, v in extra.items() if v})
    return d


def codigo(enunciado, texto, provas, explica, pistas, licao=None, antes="", prova="", erradas=(), dados=(), visor=None, pronto=None, inicial=None, sozinho=False):
    """texto: o código único (ver o alto deste arquivo); inicial: um código inicial próprio, quando ele é um programa com defeito.
    provas = [(expressão, retorno)]: rodam em ordem depois do código da pessoa; prova: funções escondidas usadas por elas.
    antes: código pronto que roda antes; pronto: o texto que conta o que ele traz.
    erradas = [(trecho da solução, troca)]: enganos comuns; testes/oficinas.py confere que cada um é reprovado.
    sozinho: a etapa é quase sem ajuda (a última de cada oficina)."""
    assert 2 <= len(pistas) <= 4, enunciado
    return _base3("codigo", enunciado, explica, pistas, licao, base=duas(inicial if inicial else texto, True), solucao=duas(texto),
                  verifica=[{"teste": t, "fb": f} for t, f in provas], antes=duas(antes) if antes else None, pronto=pronto,
                  prova=duas(prova) if prova else None, dados=list(dados), visor=visor, sozinho=sozinho, _erradas=list(erradas))


def escolha(enunciado, opcoes, explica, pistas, licao=None):
    """Igual à das missões, com um giro próprio: não mexe na posição de nenhuma pergunta antiga."""
    assert sum(1 for o in opcoes if o[1]) == 1, enunciado
    certa = next(o for o in opcoes if o[1])
    erradas = [o for o in opcoes if not o[1]]
    alvo = _giro[0] % 3
    _giro[0] += 1
    return _base3("escolha", enunciado, explica, pistas, licao,
                  opcoes=[{"texto": t, "certa": c, "porque": q} for t, c, q in erradas[:alvo] + [certa] + erradas[alvo:]])


def com(ex, *licao):
    """Põe uma lição antes de um exercício das missões (numero, ordenar, classificar...)."""
    ex["licao"] = list(licao)
    return ex


def oficina(id, mundo, peca, titulo, resumo, quem, minutos, abertura, guia, termos, etapas, regra, trabalho, fontes=()):
    assert quem in ("axolotl", "teo", "hana") and 3 <= len(etapas) <= 6, id
    assert etapas[-1]["tipo"] == "codigo" and etapas[-1].get("sozinho"), id
    return {"id": id, "mundo": mundo, "peca": peca, "titulo": titulo, "resumo": resumo, "quem": quem, "minutos": minutos, "abertura": abertura,
            "guia": guia, "termos": termos, "etapas": etapas, "regra": regra, "trabalho": trabalho, "fontes": list(fontes)}
