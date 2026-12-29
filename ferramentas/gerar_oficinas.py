"""Gera as oficinas de código (nível avançado): conteudo/oficinas/indice.json, lido na abertura do jogo, e um arquivo por
oficina, baixado só quando a pessoa abre. É um gerador à parte de propósito: nada aqui muda conteudo/jogo.json, então
nenhuma opção ou etapa das missões troca de lugar. Uso: python3 ferramentas/gerar_oficinas.py [--conferir]"""
import hashlib, json, re, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from oficinas import todas
PASTA = AQUI.parent / "conteudo" / "oficinas"
JOGO = json.loads((AQUI.parent / "conteudo" / "jogo.json").read_text(encoding="utf-8"))

junta = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":"))
limpa = lambda ex: {k: v for k, v in ex.items() if not k.startswith("_") and v is not None and v is not False and v != []}
CODIGO = {"codigo", "base", "solucao", "antes", "prova", "teste"}   # aqui cada espaço conta: não se mexe


def tipografia(v, chave=""):
    """nos textos, "8 × 8" não pode quebrar no meio da linha"""
    if chave in CODIGO:
        return v
    if isinstance(v, dict):
        return {k: tipografia(x, k) for k, x in v.items()}
    if isinstance(v, list):
        return [tipografia(x) for x in v]
    return re.sub(r"(?<=[\w)]) × (?=[\w(])", "\u00a0×\u00a0", v) if isinstance(v, str) else v


arquivos, indice = {}, []
for o in todas():
    assert o["mundo"] == 18 or any(m["numero"] == o["mundo"] for m in JOGO["mundos"]), o["id"]
    assert o["id"] not in JOGO["missoes"], o["id"]
    o = tipografia(o)
    txt = junta({**o, "etapas": [limpa(ex) for ex in o["etapas"]]})
    arquivos[f"{o['id']}.json"] = txt
    indice.append({k: o[k] for k in ("id", "mundo", "peca", "titulo", "resumo", "minutos")} | {"etapas": len(o["etapas"]), "v": hashlib.sha256(txt.encode()).hexdigest()[:8]})
# na bancada, a ordem é a dos mundos: as peças novas (acrescentadas ao fim de NOMES, para não mover nenhuma opção antiga)
# entram na prateleira do mundo delas, e o projeto, do mundo 18, continua sendo a última peça
indice.sort(key=lambda o: o["mundo"])
assert len({o["id"] for o in indice}) == len({o["peca"] for o in indice}) == len(indice)
arquivos["indice.json"] = junta(indice)

sobra = [p.name for p in PASTA.glob("*.json") if p.name not in arquivos]
if "--conferir" in sys.argv:
    velhos = [n for n, t in arquivos.items() if not (PASTA / n).exists() or (PASTA / n).read_text(encoding="utf-8") != t] + sobra
    if velhos:
        sys.exit(f"conteudo/oficinas desatualizado ({', '.join(velhos)}): rode python3 ferramentas/gerar_oficinas.py")
    print(f"conteudo/oficinas em dia: {len(indice)} oficinas, {sum(o['etapas'] for o in indice)} exercícios.")
else:
    for n in sobra:
        (PASTA / n).unlink()
    for n, t in arquivos.items():
        (PASTA / n).write_text(t, encoding="utf-8")
    print(f"conteudo/oficinas gerado: {len(indice)} oficinas, {sum(o['etapas'] for o in indice)} exercícios, {sum(map(len, arquivos.values())) // 1024} KB.")
