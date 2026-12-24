"""Gera cadernos/do-numpy-ao-pytorch.ipynb, o caderno da oficina "Do NumPy ao PyTorch" (abre no Colab, bilíngue).
Uso: python3 ferramentas/gerar_caderno.py [--conferir | --rodar]
--rodar executa as células em ordem num Python com PyTorch (o CI não instala o PyTorch; rode antes de mudar o caderno)."""
import json, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
ARQ = RAIZ / "cadernos" / "do-numpy-ao-pytorch.ipynb"
M, P = "markdown", "code"
CELULAS = [
(M, """# Do NumPy ao PyTorch / From NumPy to PyTorch

**PT.** Este é o caderno da [bancada do maçarico](https://yucavalcante.com/axolotl-dl/#/oficina) do Axolotl.dl. No jogo você escreveu o laço de treino em NumPy. Aqui ele roda no PyTorch de verdade: uma MLP, uma CNN, parada antecipada e três exercícios em aberto. No Colab: *Ambiente de execução → Alterar tipo → GPU* (opcional; na CPU leva cerca de um minuto).

**EN.** This is the notebook of Axolotl.dl's [torch bench](https://yucavalcante.com/axolotl-dl/#/oficina). In the game you wrote the training loop in NumPy. Here it runs in real PyTorch: an MLP, a CNN, early stopping and three open exercises. On Colab: *Runtime → Change runtime type → GPU* (optional; on a CPU it takes about a minute).

Dados / Data: *Optical Recognition of Handwritten Digits* (E. Alpaydin, C. Kaynak), [UCI](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), CC BY 4.0."""),
(P, """import copy, os, urllib.request
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

device = "cuda" if torch.cuda.is_available() else "cpu"
print(torch.__version__, device)"""),
(M, """## 1. Os dados e a divisão / The data and the split

**PT.** A ordem das divisões importa: o teste fica guardado até a última célula. O shape de imagem no PyTorch é `(B, C, H, W)`.

**EN.** The order of the splits matters: the test set stays locked until the last cell. PyTorch's image shape is `(B, C, H, W)`."""),
(P, """URL = "https://raw.githubusercontent.com/YUCAVALCANTE/axolotl-dl/main/conteudo/oficinas/digitos.txt"
FILE = "../conteudo/oficinas/digitos.txt"   # quem clonou o repositório já tem / already there if you cloned the repo
text = open(FILE).read() if os.path.exists(FILE) else urllib.request.urlopen(URL).read().decode()

rows = text.split()
raw = np.frombuffer("".join(rows).encode(), dtype=np.uint8).reshape(len(rows), 65) - 97
X = torch.tensor(raw[:, 1:].reshape(-1, 1, 8, 8) / 16.0, dtype=torch.float32)
y = torch.tensor(raw[:, 0].astype(np.int64))          # CrossEntropyLoss quer int64 / wants int64

order = torch.randperm(len(X), generator=torch.Generator().manual_seed(0))
tr, va, te = order[:1197], order[1197:1497], order[1497:]
train_dl = DataLoader(TensorDataset(X[tr], y[tr]), batch_size=64, shuffle=True)
val_dl = DataLoader(TensorDataset(X[va], y[va]), batch_size=256)
test_dl = DataLoader(TensorDataset(X[te], y[te]), batch_size=256)
print(X.shape, y.shape, len(tr), len(va), len(te))"""),
(M, """## 2. `evaluate` e `fit`

**PT.** É a mesma função que você escreveu na última etapa da oficina. Compare linha por linha: `model.eval()`, `no_grad`, média ponderada pelo tamanho do lote, `zero_grad` antes do `backward` e `copy.deepcopy` para guardar os melhores pesos. Os dados e o modelo precisam estar no mesmo `device`.

**EN.** This is the same function you wrote in the last stage of the workshop. Compare it line by line: `model.eval()`, `no_grad`, a mean weighted by batch size, `zero_grad` before `backward`, and `copy.deepcopy` to keep the best weights. Data and model must be on the same `device`."""),
(P, """loss_fn = nn.CrossEntropyLoss()   # recebe logits: não ponha softmax antes / takes logits: no softmax before it

@torch.no_grad()
def evaluate(model, dl):
    model.eval()
    loss = hits = n = 0
    for xb, yb in dl:
        xb, yb = xb.to(device), yb.to(device)
        logits = model(xb)
        loss += loss_fn(logits, yb).item() * len(yb)
        hits += (logits.argmax(1) == yb).sum().item()
        n += len(yb)
    return loss / n, hits / n

def fit(model, opt, train_dl, val_dl, max_epochs=60, patience=8):
    best, best_state, wait, history = float("inf"), None, 0, []
    for epoch in range(max_epochs):
        model.train()
        for xb, yb in train_dl:
            xb, yb = xb.to(device), yb.to(device)
            loss = loss_fn(model(xb), yb)
            opt.zero_grad()
            loss.backward()
            opt.step()
        val, _ = evaluate(model, val_dl)
        history.append(val)
        if val < best:
            best, best_state, wait = val, copy.deepcopy(model.state_dict()), 0
        else:
            wait += 1
            if wait >= patience:
                break
    model.load_state_dict(best_state)
    return history

def count(model):
    return sum(p.numel() for p in model.parameters())"""),
(M, """## 3. Uma MLP e uma CNN / An MLP and a CNN

**PT.** Os dois orçamentos são parecidos, para a comparação ser justa. Repita com três sementes antes de dizer qual é melhor.

**EN.** The two budgets are similar, so the comparison is fair. Repeat with three seeds before saying which one is better."""),
(P, """def make_mlp():
    return nn.Sequential(nn.Flatten(), nn.Linear(64, 78), nn.ReLU(), nn.Dropout(0.1), nn.Linear(78, 10))

def make_cnn():
    return nn.Sequential(
        nn.Conv2d(1, 12, 3, padding=1), nn.ReLU(),
        nn.Conv2d(12, 24, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),   # 8 x 8 -> 4 x 4
        nn.Flatten(), nn.Dropout(0.1), nn.Linear(24 * 4 * 4, 8), nn.ReLU(), nn.Linear(8, 10))

results = {}
for name, make in [("MLP", make_mlp), ("CNN", make_cnn)]:
    accs = []
    for seed in range(3):
        torch.manual_seed(seed)
        model = make().to(device)
        history = fit(model, torch.optim.AdamW(model.parameters(), lr=3e-3), train_dl, val_dl)
        accs.append(evaluate(model, val_dl)[1])
    results[name] = (model, accs)
    print(f"{name}: {count(model)} params, val {np.mean(accs):.1%} ± {np.std(accs):.1%}, {len(history)} epochs")"""),
(M, """## 4. Guardar e abrir de novo / Save and load again

**PT.** Guarde o `state_dict`, e não o objeto inteiro. Ao abrir, use `weights_only=True` (o padrão desde o PyTorch 2.6): um arquivo de pesos de origem desconhecida pode executar código.

**EN.** Save the `state_dict`, not the whole object. When loading, use `weights_only=True` (the default since PyTorch 2.6): a weights file from an unknown source can run code."""),
(P, """torch.save(results["CNN"][0].state_dict(), "cnn.pt")
again = make_cnn().to(device)
again.load_state_dict(torch.load("cnn.pt", map_location=device, weights_only=True))
assert evaluate(again, val_dl) == evaluate(results["CNN"][0], val_dl)
print("ok")"""),
(M, """## 5. Exercícios em aberto / Open exercises

**PT.** Escolha tudo olhando só a validação. Cada um tem uma conferência no fim.
1. **Imagem deslocada.** Meça a acurácia da validação com a imagem um pixel para a direita (`torch.roll` com a coluna que entra zerada). Depois treine com deslocamentos sorteados e tente passar de 90% nela, sem perder mais de 2 pontos na imagem centrada.
2. **Metade dos parâmetros.** Faça uma CNN com menos de 2.000 parâmetros e 94% ou mais na validação, na média de 3 sementes. Uma pista: troque a camada densa por `nn.AdaptiveAvgPool2d(1)`.
3. **O seu AdamW.** Escreva `class MyAdamW` com `step()` e `zero_grad()`, usando só tensores, e compare os pesos com os de `torch.optim.AdamW` depois de 20 passos.

**EN.** Choose everything by looking at validation only. Each one has a check at the end.
1. **Shifted image.** Measure validation accuracy with the image one pixel to the right (`torch.roll`, with the incoming column set to zero). Then train with random shifts and try to pass 90% on it, losing no more than 2 points on the centred image.
2. **Half the parameters.** Build a CNN with under 2,000 parameters and 94% or more on validation, averaged over 3 seeds. A hint: replace the dense layer with `nn.AdaptiveAvgPool2d(1)`.
3. **Your own AdamW.** Write `class MyAdamW` with `step()` and `zero_grad()`, using tensors only, and compare its weights with `torch.optim.AdamW` after 20 steps."""),
(P, """def shift_right(x):
    x = torch.roll(x, 1, dims=3)
    x[..., 0] = 0
    return x

shifted_dl = DataLoader(TensorDataset(shift_right(X[va].clone()), y[va]), batch_size=256)
for name, (model, _) in results.items():
    print(name, f"centred {evaluate(model, val_dl)[1]:.1%}  shifted {evaluate(model, shifted_dl)[1]:.1%}")

# exercício 1 / exercise 1
my_model = None      # o seu modelo treinado / your trained model
if my_model is not None:
    a, b = evaluate(my_model, val_dl)[1], evaluate(my_model, shifted_dl)[1]
    print("exercício/exercise 1:", "ok" if b > .90 and a > np.mean(results["CNN"][1]) - .02 else "ainda não / not yet", a, b)"""),
(P, """# exercício 2 / exercise 2
make_small = None    # uma função que devolve a sua CNN / a function returning your CNN
if make_small is not None:
    accs = []
    for seed in range(3):
        torch.manual_seed(seed); m = make_small().to(device)
        fit(m, torch.optim.AdamW(m.parameters(), lr=1e-2), train_dl, val_dl)
        accs.append(evaluate(m, val_dl)[1])
    print("exercício/exercise 2:", "ok" if count(m) < 2000 and np.mean(accs) >= .94 else "ainda não / not yet", count(m), np.mean(accs))

# exercício 3 / exercise 3
MyAdamW = None       # class MyAdamW: __init__(self, params, lr, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01), step, zero_grad
if MyAdamW is not None:
    torch.manual_seed(0); a = make_mlp().to(device).eval(); b = copy.deepcopy(a)
    oa, ob = MyAdamW(list(a.parameters()), lr=1e-2), torch.optim.AdamW(b.parameters(), lr=1e-2, weight_decay=0.01)
    xb, yb = X[tr[:64]].to(device), y[tr[:64]].to(device)
    for _ in range(20):
        for m, o in ((a, oa), (b, ob)):
            o.zero_grad(); loss_fn(m(xb), yb).backward(); o.step()
    print("exercício/exercise 3:", "ok" if all(torch.allclose(p, q, atol=1e-5) for p, q in zip(a.parameters(), b.parameters())) else "ainda não / not yet")"""),
(M, """## 6. O teste, uma vez só / The test set, only once

**PT.** Rode esta célula quando já tiver decidido o modelo final. Se você voltar e mudar algo depois de ver o número, ele deixa de ser um teste.

**EN.** Run this cell once you have decided on the final model. If you go back and change something after seeing the number, it stops being a test."""),
(P, """FINAL = "CNN"
loss, acc = evaluate(results[FINAL][0], test_dl)
print(f"{FINAL}: test {acc:.1%} (loss {loss:.3f})")"""),
]


def caderno():
    cel = []
    for i, (tipo, txt) in enumerate(CELULAS):
        c = {"cell_type": tipo, "id": f"c{i:02d}", "metadata": {}, "source": txt.splitlines(keepends=True)}
        cel.append(c | ({"execution_count": None, "outputs": []} if tipo == P else {}))
    return json.dumps({"cells": cel, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"},
                       "colab": {"provenance": []}}, "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if "--rodar" in sys.argv:
        import os, tempfile
        ns = {"__name__": "__main__"}
        texto = json.loads(ARQ.read_text(encoding="utf-8"))
        extra = sys.argv[sys.argv.index("--rodar") + 1:]   # opcional: um .py com as respostas dos exercícios, trocadas pelo nome
        respostas = {}
        if extra:
            exec(Path(extra[0]).read_text(encoding="utf-8"), respostas)
        os.chdir(tempfile.mkdtemp())
        for c in texto["cells"]:
            if c["cell_type"] == P:
                src = "".join(c["source"]).replace('"../conteudo', f'"{RAIZ}/conteudo')
                for nome, cod in respostas.get("TROCAS", {}).items():
                    src = "\n".join(cod if l.startswith(nome + " = None") else l for l in src.split("\n"))
                exec(compile(src, c["id"], "exec"), ns)
        print("caderno rodou inteiro.")
    elif "--conferir" in sys.argv:
        if not ARQ.exists() or ARQ.read_text(encoding="utf-8") != caderno():
            sys.exit("caderno desatualizado: rode python3 ferramentas/gerar_caderno.py")
        print("caderno em dia.")
    else:
        ARQ.parent.mkdir(exist_ok=True)
        ARQ.write_text(caderno(), encoding="utf-8")
        print("caderno gerado.")
