"""Axolotl.dl: o que existe em volta do código da pessoa nas oficinas do maçarico.

- plotar()/plot(): desenha pontos, linha ou barras no visor de vidro da bancada.
- fronteira()/boundary(): pinta a região que um modelo dá a cada classe.
- imagem()/image(): mostra matrizes como imagem (filtros, mapas de atenção, dígitos).
- digitos()/digits(): 1.797 dígitos escritos à mão, 8 x 8 (UCI, CC BY 4.0).
- fashion_mnist(), breast_cancer(), telco_churn(), kddcup(): as bases das oficinas novas (fontes em ferramentas/preparar_dados.py).
- _rodar(): executa o código, guarda a saída e roda as verificações da etapa, na ordem.
"""
import ast
import contextlib
import io
import json
import math
import sys
import traceback
import warnings

import numpy as np

TINTAS = {"ciano": "ciano", "cyan": "ciano", "rosa": "rosa", "pink": "rosa", "ambar": "ambar", "amber": "ambar", "uv": "uv", "claro": "claro", "white": "claro"}
_LIMITE = 600  # pontos por camada, para o visor continuar leve
_CAMADAS = []
_ARQUIVOS = {}


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None if v is None else str(v)
    if math.isnan(f) or math.isinf(f):
        return None
    return round(f, 5)


def _lista(v):
    if v is None:
        return None
    if hasattr(v, "data") and isinstance(getattr(v, "data"), np.ndarray):
        v = v.data
    return np.asarray(v).reshape(-1).tolist() if hasattr(v, "shape") else list(v)


def _tinta(t):
    if str(t) not in TINTAS:
        raise ValueError(f"tinta/ink {t!r}: " + ", ".join(sorted(TINTAS)))
    return TINTAS[str(t)]


def plotar(x, y=None, classes=None, tipo="linha", tinta="ciano", nome=None):
    """Desenha uma camada no visor. Só um argumento: vira uma linha com os valores em ordem."""
    if y is None:
        x = _lista(x)
        x, y = list(range(len(x))), x
    xs, ys, cs = _lista(x), _lista(y), _lista(classes)
    tipo = {"points": "pontos", "line": "linha", "bars": "barras"}.get(tipo, tipo)
    if tipo not in ("pontos", "linha", "barras"):
        raise ValueError("tipo/kind: pontos/points, linha/line, barras/bars")
    if len(xs) != len(ys):
        raise ValueError(f"x tem/has {len(xs)}, y tem/has {len(ys)}")
    passo = max(1, math.ceil(len(xs) / _LIMITE))
    cam = {"tipo": tipo, "tinta": _tinta(tinta), "nome": None if nome is None else str(nome),
           "x": [str(v) if tipo == "barras" else _num(v) for v in xs[::passo]], "y": [_num(v) for v in ys[::passo]]}
    if cs is not None:
        cam["c"] = [str(int(v)) if isinstance(v, (int, float)) else str(v) for v in cs[::passo]]
    if len(_CAMADAS) < 12:
        _CAMADAS.append(cam)


def plot(x, y=None, classes=None, kind="line", ink="cyan", name=None):
    """Draws a layer on the glass viewer. A single argument becomes a line of values in order."""
    plotar(x, y, classes, kind, ink, name)


def fronteira(predict, X, passos=40):
    """Pinta a região de cada classe; predict recebe (n, 2) e devolve n classes."""
    f = predict.predict if hasattr(predict, "predict") else predict
    X = np.asarray(X, dtype=float)
    a, b = X.min(axis=0), X.max(axis=0)
    m = (b - a) * .08
    gx, gy = np.linspace(a[0] - m[0], b[0] + m[0], passos), np.linspace(a[1] - m[1], b[1] + m[1], passos)
    xx, yy = np.meshgrid(gx, gy)
    p = np.asarray(f(np.c_[xx.ravel(), yy.ravel()])).reshape(xx.shape)
    _CAMADAS.insert(0, {"tipo": "regiao", "caixa": [_num(gx[0]), _num(gx[-1]), _num(gy[0]), _num(gy[-1])], "grade": [[str(int(v)) for v in lin] for lin in p.tolist()]})


boundary = fronteira


def imagem(ms, nomes=None):
    """Mostra uma matriz, ou uma lista de matrizes, como imagens (claro = valor alto)."""
    ms = getattr(ms, "data", ms) if not isinstance(ms, np.ndarray) else ms
    ms = [np.asarray(ms)] if hasattr(ms, "ndim") and ms.ndim == 2 else [np.asarray(getattr(m, "data", m) if not isinstance(m, np.ndarray) else m) for m in ms]
    for i, m in enumerate(ms[:16]):
        if m.ndim != 2 or m.size > 4096:
            raise ValueError(f"imagem/image: 2D, <= 64 x 64; {m.shape}")
        _CAMADAS.append({"tipo": "imagem", "nome": str(nomes[i]) if nomes is not None else None, "grade": [[_num(v) for v in lin] for lin in m.tolist()]})


image = imagem


def digitos():
    """(X, y): X tem forma (1797, 8, 8), de 0 a 1; y é o dígito."""
    linhas = _ARQUIVOS["digitos.txt"].split()
    bruto = np.frombuffer("".join(linhas).encode(), dtype=np.uint8).reshape(len(linhas), 65) - 97
    return bruto[:, 1:].reshape(-1, 8, 8) / 16.0, bruto[:, 0].astype(int)


digits = digitos


FASHION = ["T-shirt/top", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot"]


def fashion_mnist():
    """(X, y): 500 peças de roupa do Fashion-MNIST (Zalando, MIT), 50 por classe, reduzidas a 14 x 14, de 0 a 1. Nomes em FASHION."""
    linhas = _ARQUIVOS["fashion.txt"].split()
    bruto = np.frombuffer("".join(linhas).encode(), dtype=np.uint8).reshape(len(linhas), 197) - 97
    return bruto[:, 1:].reshape(-1, 14, 14) / 16.0, bruto[:, 0].astype(int)


def pretrained_body():
    """Os pesos da CNN pequena pré-treinada nos dígitos 0 a 4: [W1 (8, 1, 3, 3), b1 (8, 1, 1), W2 (16, 8, 3, 3), b2 (16, 1, 1)]."""
    out = []
    for l in _ARQUIVOS["pretreino.txt"].strip().split("\n"):
        forma, *v = l.split()
        out.append(np.array(v, dtype=float).reshape([int(n) for n in forma.split("x")]))
    return out


def breast_cancer():
    """(X, y, names): 569 exames, 30 medidas cada (UCI, CC BY 4.0). y = 1 quando o tumor é maligno."""
    m = np.array([[float(v) for v in l.split(",")] for l in _ARQUIVOS["mama.txt"].split()])
    names = [f"{a} {b}" for a in ("mean", "error", "worst") for b in ("radius", "texture", "perimeter", "area", "smoothness", "compactness", "concavity", "concave points", "symmetry", "fractal dimension")]
    return m[:, 1:], m[:, 0].astype(int), names


def telco_churn():
    """dict coluna -> array: 2.000 clientes da base de exemplo Telco Customer Churn (IBM, Apache-2.0).
    Colunas de texto viram arrays de str; tenure, MonthlyCharges e TotalCharges, de float (TotalCharges vazio vira nan)."""
    cab, *linhas = _ARQUIVOS["churn.txt"].strip().split("\n")
    cab = json.loads(cab)
    cats, num = list(cab["categorias"]), [c for c in cab["colunas"] if c not in cab["categorias"]]
    partes = [l.split(",") for l in linhas]
    d = {c: np.array([cab["categorias"][c][ord(p[0][i]) - 97] for p in partes]) for i, c in enumerate(cats)}
    for j, c in enumerate(num, 1):
        d[c] = np.array([float(p[j]) if p[j] else np.nan for p in partes])
    return {c: d[c] for c in cab["colunas"]}


def kddcup():
    """dict coluna -> array: 1.140 conexões sorteadas do KDD Cup 1999 (UCI, CC BY 4.0), com as 41 colunas e o rótulo.
    protocol_type, service, flag e label são texto; o resto é número (as taxas, de 0 a 1)."""
    nomes, *linhas = _ARQUIVOS["kdd.txt"].strip().split("\n")
    nomes = nomes.split(",")
    partes = [l.split(",") for l in linhas]
    d = {}
    for j, n in enumerate(nomes):
        col = [p[j] for p in partes]
        d[n] = np.array(col) if n in ("protocol_type", "service", "flag", "label") else np.array(col, dtype=float) / (100 if n.endswith("_rate") else 1)
    return d


def _linha(e, arquivo="<codigo>"):
    linha = getattr(e, "lineno", None) if isinstance(e, SyntaxError) else None
    if linha is None:
        for q in traceback.extract_tb(e.__traceback__):
            if q.filename == arquivo:
                linha = q.lineno
    return linha


class MuitaSaida(BaseException):
    """O texto passou do limite: quase sempre um print dentro de um laço sem fim."""


class _Saida(io.StringIO):
    def write(self, s):
        if self.tell() + len(s) > 400_000:
            raise MuitaSaida("print")
        return super().write(s)


def _rodar(pedido):
    p = json.loads(pedido)
    _CAMADAS.clear()
    _ARQUIVOS.update(p.get("arquivos") or {})
    sys.modules.pop("synapse", None)
    saida = _Saida()
    ns = {"__name__": "__main__", "np": np, "plotar": plotar, "plot": plot, "fronteira": fronteira, "boundary": boundary,
          "imagem": imagem, "image": image, "digitos": digitos, "digits": digits,
          "fashion_mnist": fashion_mnist, "FASHION": FASHION, "pretrained_body": pretrained_body, "breast_cancer": breast_cancer, "telco_churn": telco_churn, "kddcup": kddcup}
    r = {"ok": True, "erro": None, "verifica": None}
    with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()), warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore")
        if p.get("antes"):
            exec(compile(p["antes"], "<antes>", "exec"), ns)
        try:
            arv = ast.parse(p["codigo"], "<codigo>")
            # como num notebook: se a última linha é uma expressão, o valor dela aparece
            fim = arv.body.pop() if arv.body and isinstance(arv.body[-1], ast.Expr) else None
            exec(compile(arv, "<codigo>", "exec"), ns)
            if fim is not None:
                v = eval(compile(ast.Expression(fim.value), "<codigo>", "eval"), ns)
                if v is not None:
                    print(v)
        except BaseException as e:  # noqa: BLE001
            r["ok"] = False
            r["erro"] = {"tipo": type(e).__name__, "msg": str(e.msg if isinstance(e, SyntaxError) else e)[:400], "linha": _linha(e)}
    txt = saida.getvalue()
    r["saida"] = txt if len(txt) < 6000 else txt[:6000] + "\n(...)"
    r["camadas"] = list(_CAMADAS)
    if r["ok"] and p.get("verifica"):
        ns["_saida"], ns["_camadas"] = txt, r["camadas"]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore")
            try:
                if p.get("prova"):
                    exec(compile(p["prova"], "<prova>", "exec"), ns)
            except BaseException as e:  # noqa: BLE001
                r["verifica"], r["falha"] = 0, {"tipo": type(e).__name__, "msg": str(e)[:300], "linha": _linha(e)}
            for i, teste in enumerate(p["verifica"] if r["verifica"] is None else []):
                try:
                    bom = bool(eval(teste, ns))
                except BaseException as e:  # noqa: BLE001
                    bom = False
                    r["falha"] = {"tipo": type(e).__name__, "msg": str(e)[:300], "linha": _linha(e)}
                if not bom:
                    r["verifica"] = i
                    break
            else:
                if r["verifica"] is None:
                    r["verifica"] = -1
    return json.dumps(r, allow_nan=False, default=str)
