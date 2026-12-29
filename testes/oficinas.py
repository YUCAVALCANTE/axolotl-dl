#!/usr/bin/env python3
"""Confere as oficinas de código sem navegador, em português e em inglês, com as mesmas verificações do jogo:
1) a solução oficial passa em todas as provas; 2) o código inicial não passa, nem com as
lacunas trocadas por None; a última etapa é uma função em branco; 3) cada engano comum (erradas) é reprovado;
4) nenhuma solução passa do tempo combinado em NumPy de uma thread (o Pyodide é mais lento e o jogo corta em 40 s).

  OPENBLAS_NUM_THREADS=1 python3 testes/oficinas.py [ids...] [-v]     (precisa de numpy 2.0.2, a versão do Pyodide 0.27.2)
"""
import json
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "ferramentas"), str(RAIZ / "js" / "python")]
sys.setrecursionlimit(1000)
import preludio  # noqa: E402
from oficinas import todas  # noqa: E402

LIMITE = 3.0
quais = [a for a in sys.argv[1:] if not a.startswith("-")]
falhas, n, enganos, lento = [], 0, 0, (0, "")
_dados = {}


def dados(nomes):
    """os arquivos que a etapa pede (digitos, fashion, mama, churn, kdd), lidos uma vez só"""
    for d in nomes:
        _dados.setdefault(d, (RAIZ / f"conteudo/oficinas/{d}.txt").read_text(encoding="utf-8"))
    return {f"{d}.txt": _dados[d] for d in nomes}


def rodar(ex, k, cod):
    pedido = {"codigo": cod, "antes": (ex.get("antes") or {}).get(k, ""), "prova": (ex.get("prova") or {}).get(k, ""),
              "verifica": [v["teste"] for v in ex["verifica"]], "arquivos": dados(ex.get("dados", []))}
    t = time.perf_counter()
    return json.loads(preludio._rodar(json.dumps(pedido))), time.perf_counter() - t


for o in todas():
    if quais and o["id"] not in quais:
        continue
    for i, ex in enumerate(o["etapas"], 1):
        if ex["tipo"] != "codigo":
            continue
        nome = f"{o['id']}.{i}"
        for k in ("pt", "en"):
            r, seg = rodar(ex, k, ex["solucao"][k])
            n += 1
            lento = max(lento, (seg, f"{nome} {k}"))
            if not r["ok"] or r["verifica"] != -1:
                falhas.append(f"{nome} {k}: a solução não passa: {r['erro'] or ex['verifica'][r['verifica']]['fb'][k]} {r.get('falha', '')}\n{r['saida']}")
            if seg > LIMITE:
                falhas.append(f"{nome} {k}: {seg:.1f} s (limite {LIMITE} s)")
            if "-v" in sys.argv and k == "pt":
                print(f"--- {nome} ({seg:.2f} s)\n{r['saida']}")
            for rotulo, cod in (("o código inicial", ex["base"][k]), ("um esboço vazio", ex["base"][k].replace("___", "None"))):
                b, _ = rodar(ex, k, cod)
                if b["ok"] and b["verifica"] == -1:
                    falhas.append(f"{nome} {k}: {rotulo} já passa")
        if i == len(o["etapas"]) and ("___" not in ex["base"]["pt"] or not ex.get("sozinho")):
            falhas.append(f"{nome}: a última etapa precisa ser escrita do zero")
        if len(ex["_erradas"]) < 2:
            falhas.append(f"{nome}: faltam enganos comuns para testar as provas")
        for a, troca in ex["_erradas"]:
            sol = ex["solucao"]["pt"]
            if a not in sol:
                falhas.append(f"{nome}: engano com trecho que não existe: {a!r}")
                continue
            r, _ = rodar(ex, "pt", sol.replace(a, troca))
            enganos += 1
            if r["ok"] and r["verifica"] == -1:
                falhas.append(f"{nome}: o engano passou: {a!r} -> {troca!r}")
            elif "-v" in sys.argv:
                print(f"    engano {troca[:50]!r}: prova {r['verifica']} {(r['erro'] or r.get('falha') or {}).get('tipo', '')}")
print(f"oficinas: {n} soluções e {enganos} enganos conferidos; a mais lenta levou {lento[0]:.2f} s ({lento[1]})")
if falhas:
    sys.exit("\n".join(falhas))
