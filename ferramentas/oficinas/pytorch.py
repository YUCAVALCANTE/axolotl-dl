"""Oficina 6 (mundo 7): do laço em NumPy ao laço em PyTorch."""
from oficinas.base import *  # noqa: F403

LACO = '''
model = nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Dropout(0.2), nn.Linear(32, 10))
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)

for epoch in range(10):
    model.train()
    for xb, yb in train_loader:
        logits = model(xb)
        loss = loss_fn(logits, yb)
        opt.zero_grad()
        loss.backward()
        opt.step()

    model.eval()
    right = total = 0
    with torch.no_grad():
        for xb, yb in val_loader:
            right += (model(xb).argmax(dim=1) == yb).sum().item()
            total += len(yb)
    print(epoch, right / total)
'''

O = oficina("pytorch", 7, "ponte", L("Do NumPy ao PyTorch", "From NumPy to PyTorch"),
  L("O mesmo laço nas duas línguas, os três esquecimentos clássicos e um caderno pronto para o Colab.", "The same loop in both languages, the three classic slips and a notebook ready for Colab."),
  "teo", 55,
  L("O Téo conseguiu uma vaga numa equipe que usa PyTorch e entrou em pânico: \"é tudo diferente\". Não é. Cada linha do laço dele já saiu da sua mão em NumPy; mudou o nome. Nesta bancada você traduz, encontra os erros que só existem do lado de lá e leva um caderno que treina com placa de vídeo.",
    "Téo got a position on a team that uses PyTorch and panicked: \"everything is different\". It is not. You have already written every line of that loop by hand in NumPy; only the names changed. At this bench you translate, find the mistakes that only exist on the other side, and take home a notebook that trains on a GPU."),
  [p("O PyTorch não roda dentro do navegador, então aqui você **lê** PyTorch e **escreve** em NumPy com o módulo `synapse`, que imita os mesmos nomes. O caderno no fim da oficina roda o PyTorch de verdade.",
     "PyTorch does not run inside the browser, so here you **read** PyTorch and **write** NumPy with the `synapse` module, which mimics the same names. The notebook at the end of the workshop runs real PyTorch."),
   ler(LACO, "O laço que você vai ver em quase todo projeto", "The loop you will meet in almost every project"),
   tabela([L("Você escreveu", "You wrote"), L("No PyTorch", "In PyTorch"), L("Repare", "Notice")],
     [["cross_entropy(z, y)", "nn.CrossEntropyLoss()", L("recebe logits", "takes logits")], [L("minibatches(...)", "minibatches(...)"), "DataLoader(ds, shuffle=True)", L("lê em paralelo com num_workers", "reads in parallel with num_workers")],
      ["backward(loss)", "loss.backward()", L("soma em p.grad", "adds into p.grad")], ["p.grad = None", "opt.zero_grad()", L("ninguém faz por você", "nobody does it for you")], ["axis, keepdims", "dim, keepdim", L("só o nome muda", "only the name changes")]], L("Dicionário de bolso", "Pocket dictionary")),
   p("**Dois modos.** `model.train()` liga o que só vale no treino: o dropout sorteia e o BatchNorm usa a média do lote. `model.eval()` desliga. Isso **não** tem relação com gradiente: quem desliga o registro do grafo é `torch.no_grad()`. Na avaliação usam-se os dois.",
     "**Two modes.** `model.train()` turns on what only applies in training: dropout draws at random and BatchNorm uses the batch mean. `model.eval()` turns it off. This has **nothing** to do with gradients: what stops the graph being recorded is `torch.no_grad()`. Evaluation uses both.")],
  [termo(L("Dataset e DataLoader", "Dataset and DataLoader"), L("O primeiro sabe entregar um exemplo; o segundo sorteia, empilha e entrega lotes.", "The first knows how to deliver one example; the second shuffles, stacks and delivers batches.")),
   termo(L("nn.Module", "nn.Module"), L("A classe base: guarda os parâmetros e o modo (treino ou avaliação) de todas as camadas.", "The base class: it holds the parameters and the mode (training or evaluation) of every layer."))],
  [ordenar(L("Monte uma época de treino e avaliação em PyTorch.", "Put together one PyTorch epoch of training and evaluation."),
     [L("`model.train()`", "`model.train()`"), L("`loss = loss_fn(model(xb), yb)`, para cada lote de treino", "`loss = loss_fn(model(xb), yb)`, for each training batch"), L("`opt.zero_grad()`", "`opt.zero_grad()`"),
      L("`loss.backward()`", "`loss.backward()`"), L("`opt.step()`", "`opt.step()`"), L("`model.eval()`", "`model.eval()`"), L("`with torch.no_grad():` e as previsões da validação", "`with torch.no_grad():` and the validation predictions")],
     L("O modo de treino volta no **começo de cada época**: se ficar só fora do laço, a partir da segunda época a rede treina sem dropout, porque o `eval()` da avaliação continua valendo. E o `zero_grad` pode vir em qualquer ponto depois do `step` anterior e antes do `backward`.",
       "Training mode comes back at the **start of every epoch**: if it stays outside the loop, from the second epoch on the network trains without dropout, because the `eval()` from evaluation still applies. And `zero_grad` can come anywhere after the previous `step` and before `backward`."),
     [L("O backward precisa encontrar os gradientes já limpos.", "Backward must find the gradients already clean."), L("Primeiro o modo, depois ida, limpeza, volta, passo. Então a avaliação.", "First the mode, then forward, clean, backward, step. Then evaluation.")]),
   codigo(L("Escreva um DataLoader", "Write a DataLoader"), '''
     class PairDataset:
         def __init__(self, X, y):
             self.X, self.y = X, y
         def __len__(self):
             return «=len(self.X)=»
         def __getitem__(self, i):
             return self.X[i], self.y[i]

     class DataLoader:
         def __init__(self, dataset, batch_size, shuffle=False, drop_last=False, seed=0):
             self.dataset, self.batch_size, self.shuffle, self.drop_last = dataset, batch_size, shuffle, drop_last
             self.rng = np.random.default_rng(seed)

         def __len__(self):
             # «quantos lotes há numa época|how many batches there are in an epoch»
             n = len(self.dataset)
             #+ return ___
             return n // self.batch_size if self.drop_last else -(-n // self.batch_size)  #!

         def __iter__(self):
             n = len(self.dataset)
             order = self.rng.permutation(n) if self.shuffle else np.arange(n)
             for b in range(len(self)):
                 #+ ___
                 items = [self.dataset[i] for i in order[b * self.batch_size:(b + 1) * self.batch_size]]  #!
                 xs, ys = zip(*items)  #!
                 yield np.stack(xs), np.array(ys)  #!

     ds = PairDataset(np.arange(20).reshape(10, 2), np.arange(10))
     for xb, yb in DataLoader(ds, batch_size=4):
         print(xb.shape, yb)
     print("«lotes|batches»:", len(DataLoader(ds, 4)), "| drop_last:", len(DataLoader(ds, 4, drop_last=True)))
     ''',
     [("_len()", L("`len(loader)` é o número de **lotes**. Com 10 exemplos e lote de 4 são 3 (o último tem 2), ou 2 com `drop_last=True`; com 8 exemplos são 2 nos dois casos.", "`len(loader)` is the number of **batches**. With 10 examples and batches of 4 it is 3 (the last has 2), or 2 with `drop_last=True`; with 8 examples it is 2 either way.")),
      ("_ordem()", L("Sem `shuffle`, os lotes saem em ordem, X empilhado em `(B, ...)` e y em `(B,)`, sem perder nenhum exemplo.", "Without `shuffle`, batches come in order, with X stacked as `(B, ...)` and y as `(B,)`, losing no example.")),
      ("_sorteio()", L("Com `shuffle=True`, cada época tem de cobrir todos os exemplos em ordem diferente, com X e y ainda casados.", "With `shuffle=True`, each epoch must cover all examples in a different order, with X and y still paired.")),
      ("_preguicoso()", L("O loader só pode pedir os exemplos do lote atual, um por um, com `dataset[i]`. Acessar `dataset.X` direto quebra quando os dados vêm do disco.", "The loader may only ask for the current batch's examples, one at a time, with `dataset[i]`. Reaching into `dataset.X` breaks when data comes from disk."))],
     L("O contrato é pequeno: `__len__` e `__getitem__`. Por isso o mesmo DataLoader serve para um array, uma pasta com 1 milhão de fotos ou um banco de dados. O do PyTorch acrescenta processos em paralelo (`num_workers`) e `collate_fn`, que decide como empilhar exemplos de tamanhos diferentes.",
       "The contract is small: `__len__` and `__getitem__`. That is why the same DataLoader works for an array, a folder with 1 million photos or a database. PyTorch's version adds parallel processes (`num_workers`) and `collate_fn`, which decides how to stack examples of different sizes."),
     [L("Divisão com arredondamento para cima: -(-n // b).", "Division rounding up: -(-n // b)."), L("Pegue `order[b*size:(b+1)*size]` e peça `self.dataset[i]` para cada i.", "Take `order[b*size:(b+1)*size]` and ask for `self.dataset[i]` for each i."), L("zip(*items) separa os X dos y; np.stack empilha.", "zip(*items) separates the X from the y; np.stack stacks them.")],
     prova='''
     def _ds(n): return PairDataset(np.arange(n * 3).reshape(n, 3), np.arange(n) * 3)
     def _len(): return [len(DataLoader(_ds(n), 4, drop_last=d)) for n, d in ((10, 0), (10, 1), (8, 0), (8, 1), (3, 1))] == [3, 2, 2, 2, 0]
     def _ordem():
         b = list(DataLoader(_ds(10), 4)); return [x.shape for x, _ in b] == [(4, 3), (4, 3), (2, 3)] and np.array_equal(np.concatenate([q for _, q in b]), np.arange(10) * 3) and [len(q) for _, q in DataLoader(_ds(10), 4, drop_last=True)] == [4, 4]
     def _sorteio():
         l = DataLoader(_ds(30), 7, shuffle=True); a, b = [np.concatenate([q for _, q in l]) for _ in range(2)]; return sorted(a) == sorted(b) == list(range(0, 90, 3)) and not np.array_equal(a, b) and all((x[:, 0] == q).all() for x, q in l)
     def _preguicoso():
         class D:
             pedidos = []
             def __len__(self): return 12
             def __getitem__(self, i): self.pedidos.append(int(i)); return np.zeros(2), 0
         d = D(); it = iter(DataLoader(d, 5)); next(it); return sorted(d.pedidos) == [0, 1, 2, 3, 4]
     ''', erradas=[("-(-n // self.batch_size)", "n // self.batch_size"), ("-(-n // self.batch_size)", "n // self.batch_size + 1"), ("yield np.stack(xs), np.array(ys)", "yield np.stack(xs), self.dataset.y[b * self.batch_size:(b + 1) * self.batch_size]")]),
   escolha(L("Rodar a avaliação duas vezes no mesmo modelo e nos mesmos dados deu 91,2% e 90,4%. O que falta no código?", "Running evaluation twice on the same model and data gave 91.2% and 90.4%. What is missing in the code?"),
     [(L("`opt.zero_grad()` antes de avaliar, porque o gradiente que sobrou do treino muda as previsões", "`opt.zero_grad()` before evaluating, because the gradient left over from training changes the predictions"), False, L("O gradiente guardado não entra na ida. Só `opt.step()` o usa.", "The stored gradient does not enter the forward pass. Only `opt.step()` uses it.")),
      (L("`model.eval()`, porque o dropout continua sorteando neurônios a cada passada", "`model.eval()`, because dropout keeps drawing neurons at random in every pass"), True, L("Isso: com o modo de treino ligado, a rede é sorteada de novo a cada chamada.", "Yes: with training mode on, the network is redrawn on each call.")),
      (L("`torch.no_grad()`, porque sem ele os pesos ainda são atualizados durante a avaliação", "`torch.no_grad()`, because without it the weights are still updated during evaluation"), False, L("Sem `no_grad` gasta-se memória à toa, mas ninguém muda peso sem `opt.step()`.", "Without `no_grad` you waste memory, but nobody changes a weight without `opt.step()`."))],
     L("Mesma entrada com saída diferente = modo de treino ligado. Com BatchNorm o sintoma é outro e mais traiçoeiro: o resultado de uma foto depende de **quais outras** estão no lote.",
       "Same input with different output = training mode is on. With BatchNorm the symptom is different and sneakier: the result for one photo depends on **which others** are in the batch."),
     [L("O que, dentro do modelo, é sorteado?", "What, inside the model, is random?"), L("O dropout. Quem o desliga?", "Dropout. What turns it off?")]),
   codigo(L("O laço com três esquecimentos", "The loop with three slips"), '''
     def train(model, opt, train_loader, val_loader, epochs):
         history = []
         for epoch in range(epochs):
             model.train()
             for xb, yb in train_loader:
                 loss = cross_entropy(model(xb), yb)
                 opt.zero_grad()
                 loss.backward()
                 opt.step()
             model.eval()
             right = total = 0
             with no_grad():
                 for xb, yb in val_loader:
                     right += (model(xb).data.argmax(axis=1) == yb).sum()
                     total += len(yb)
             history.append(right / total)
         return history

     model = Net(seed=0)
     history = train(model, SGD(model.parameters(), lr=0.5), Loader(X[:300], y[:300], 32), Loader(X[300:], y[300:], 32), 30)
     print("«acerto na validação|validation accuracy»:", [round(float(h), 3) for h in history[::5]], round(float(history[-1]), 3))
     ''',
     [("_espia('zero')", L("O gradiente está se acumulando de um lote para o outro. Falta uma linha antes do `backward`.", "The gradient is piling up from one batch to the next. A line is missing before `backward`.")),
      ("_espia('eval')", L("A validação ainda roda com o dropout sorteando. Troque o modo antes de avaliar.", "Validation still runs with dropout drawing at random. Switch the mode before evaluating.")),
      ("_espia('train')", L("A primeira época treina certo, mas da segunda em diante o modelo ficou em modo de avaliação e o dropout sumiu do treino. Onde o modo de treino tem de voltar?", "The first epoch trains correctly, but from the second on the model stayed in evaluation mode and dropout disappeared from training. Where must training mode come back?")),
      ("_espia('grafo')", L("A validação ainda está anotando o grafo de gradiente. Use `with no_grad():`.", "Validation is still recording the gradient graph. Use `with no_grad():`.")),
      ("history[-1] >= .9", L("Os modos estão certos, mas o resultado não chegou a 90%. Restaure o resto do laço.", "The modes are right, but the result did not reach 90%. Restore the rest of the loop."))],
     L("Nenhum dos três dá erro. O acúmulo de gradiente parece \"taxa alta\"; o modo errado na validação parece \"modelo pior\"; o modo errado no treino parece \"overfitting\". Por isso o laço de treino é o primeiro lugar a revisar, antes da arquitetura.",
       "None of the three raises an error. Gradient accumulation looks like \"rate too high\"; the wrong mode in validation looks like \"worse model\"; the wrong mode in training looks like \"overfitting\". That is why the training loop is the first place to review, before the architecture."),
     [L("Compare com o laço da abertura, linha por linha.", "Compare with the loop in the introduction, line by line."), L("zero_grad antes do backward; eval e no_grad na validação.", "zero_grad before backward; eval and no_grad in validation."), L("model.train() tem de estar **dentro** do laço de épocas.", "model.train() must be **inside** the epoch loop.")],
     licao=[p("Este laço roda, treina e imprime acertos. Mas tem **três esquecimentos** e um desperdício. Os nomes são os do PyTorch.", "This loop runs, trains and prints accuracy. But it has **three slips** and one waste. The names are PyTorch's.")],
     pronto=L("`Net` (uma MLP com dropout, `train()`, `eval()` e `parameters()`), `Loader`, `cross_entropy`, `SGD`, `no_grad`, `X` e `y`.", "`Net` (an MLP with dropout, `train()`, `eval()` and `parameters()`), `Loader`, `cross_entropy`, `SGD`, `no_grad`, `X` and `y`."),
     inicial='''
     def train(model, opt, train_loader, val_loader, epochs):
         history = []
         model.train()
         for epoch in range(epochs):
             for xb, yb in train_loader:
                 loss = cross_entropy(model(xb), yb)
                 loss.backward()
                 opt.step()
             right = total = 0
             for xb, yb in val_loader:
                 right += (model(xb).data.argmax(axis=1) == yb).sum()
                 total += len(yb)
             history.append(right / total)
         return history

     model = Net(seed=0)
     history = train(model, SGD(model.parameters(), lr=0.5), Loader(X[:300], y[:300], 32), Loader(X[300:], y[300:], 32), 30)
     print("«acerto na validação|validation accuracy»:", [round(float(h), 3) for h in history[::5]], round(float(history[-1]), 3))
     ''',
     antes='''
     import synapse
     from synapse import Tensor, SGD, cross_entropy, no_grad, param
     class Net:
         def __init__(self, seed=0, d=2, h=32, c=2):
             self.rng = np.random.default_rng(seed); self.training = True
             self.ps = [param((d, h), rng=self.rng), Tensor(np.zeros(h), True), param((h, c), .1, self.rng), Tensor(np.zeros(c), True)]
         def train(self): self.training = True
         def eval(self): self.training = False
         def parameters(self): return self.ps
         def __call__(self, x):
             h = (Tensor(x) @ self.ps[0] + self.ps[1]).relu()
             if self.training: h = h * (self.rng.random(h.shape) > .2) * 1.25
             return h @ self.ps[2] + self.ps[3]
     class Loader:
         def __init__(self, X, y, size, seed=0): self.X, self.y, self.size, self.rng = X, y, size, np.random.default_rng(seed)
         def __iter__(self):
             o = self.rng.permutation(len(self.X))
             for i in range(0, len(o), self.size): yield self.X[o[i:i + self.size]], self.y[o[i:i + self.size]]
     _r = np.random.default_rng(0); _t = _r.uniform(0, np.pi, 400); y = np.arange(400) % 2
     X = np.c_[np.where(y, 1 - np.cos(_t), np.cos(_t)) - .5, np.where(y, .5 - np.sin(_t), np.sin(_t)) - .25] + _r.normal(0, .12, (400, 2))
     ''',
     prova='''
     _log = []
     class _Net(Net):
         def __call__(self, x): _log.append((len(x) == 40, self.training, synapse._GRAD[0])); return super().__call__(x)
     class _Opt(SGD):
         sujo = 0
         def zero_grad(self): super().zero_grad(); self.limpo = True
         def step(self): _Opt.sujo += not getattr(self, 'limpo', False); self.limpo = False; super().step()
     _m = _Net(1); train(_m, _Opt(_m.parameters(), .1), Loader(X[:64], y[:64], 32), Loader(X[300:380], y[300:380], 40), 3)
     def _espia(q):
         tr = [a for a in _log if not a[0]]; va = [a for a in _log if a[0]]
         return {'zero': _Opt.sujo == 0, 'eval': bool(va) and not any(a[1] for a in va), 'train': bool(tr) and all(a[1] for a in tr), 'grafo': not any(a[2] for a in va)}[q]
     ''', erradas=[("            opt.zero_grad()\n", ""), ("        model.eval()\n", ""), ("with no_grad():", "if True:"), ("        model.train()\n", "        if epoch == 0: model.train()\n")]),
   codigo(L("Sozinho: fit() com parada antecipada", "On your own: fit() with early stopping"), '''
     def evaluate(model, loader):
         """«perda média POR EXEMPLO no loader inteiro, em modo de avaliação e sem grafo|mean loss PER EXAMPLE over the whole loader, in evaluation mode and with no graph»"""
         #+ ___
         model.eval()  #!
         total = n = 0  #!
         with no_grad():  #!
             for xb, yb in loader:  #!
                 total += cross_entropy(model(xb), yb).item() * len(yb)  #!
                 n += len(yb)  #!
         return total / n  #!

     def fit(model, opt, train_loader, val_loader, max_epochs=60, patience=5):
         """«para quando a validação fica `patience` épocas sem melhorar e devolve o modelo aos MELHORES pesos. Retorna a lista de perdas de validação|stops when validation goes `patience` epochs without improving and returns the model to its BEST weights. Returns the list of validation losses»"""
         #+ ___
         history, best, best_weights, wait = [], float("inf"), None, 0  #!
         for epoch in range(max_epochs):  #!
             model.train()  #!
             for xb, yb in train_loader:  #!
                 loss = cross_entropy(model(xb), yb)  #!
                 opt.zero_grad()  #!
                 loss.backward()  #!
                 opt.step()  #!
             history.append(evaluate(model, val_loader))  #!
             if history[-1] < best:  #!
                 best, wait = history[-1], 0  #!
                 best_weights = [p.data.copy() for p in model.parameters()]  #!
             else:  #!
                 wait += 1  #!
                 if wait >= patience:  #!
                     break  #!
         for p, w in zip(model.parameters(), best_weights):  #!
             p.data = w  #!
         return history  #!

     model = Net(seed=0, h=64)
     history = fit(model, AdamW(model.parameters(), lr=0.03), Loader(X[:60], y[:60], 16), Loader(X[60:], y[60:], 50), 80, 8)
     print(len(history), "«épocas; melhor|epochs; best»", round(min(history), 4), "«no fim|at the end»", round(evaluate(model, Loader(X[60:], y[60:], 50)), 4))
     plotar(history, nome="«perda de validação|validation loss»", tinta="rosa")
     ''',
     [("_media()", L("A média tem de ser por exemplo. O último lote é menor: média de médias dá peso demais a ele. Some perda × tamanho e divida pelo total.", "The mean must be per example. The last batch is smaller: a mean of means gives it too much weight. Add loss × size and divide by the total.")),
      ("_modos()", L("Algum modo está errado: treino em `train()`, avaliação em `eval()` e sem grafo, e `zero_grad` antes de cada `backward`.", "Some mode is wrong: training in `train()`, evaluation in `eval()` with no graph, and `zero_grad` before each `backward`.")),
      ("_para()", L("A parada não segue a paciência. Com validação 5, 4, 3, 6, 7, 8 e paciência 3, o treino para na sexta época, e não antes nem depois.", "Stopping does not follow the patience. With validation 5, 4, 3, 6, 7, 8 and patience 3, training stops at the sixth epoch, neither before nor after.")),
      ("_volta()", L("No fim, o modelo tem de estar com os pesos da melhor época, e não com os da última. Se eles não voltam, você pode ter guardado uma referência, e não uma **cópia**.", "At the end, the model must have the best epoch's weights, not the last one's. If they do not come back, you may have stored a reference instead of a **copy**."))],
     L("Guardar `p.data` sem `.copy()` (no PyTorch, `state_dict()` sem `copy.deepcopy`) é um erro famoso: a lista aponta para os pesos vivos em otimizadores que atualizam no lugar, e a \"melhor época\" vira a última. Agora leve o caderno: ele repete esta função com `nn.Module`, `DataLoader` e placa de vídeo.",
       "Storing `p.data` without `.copy()` (in PyTorch, `state_dict()` without `copy.deepcopy`) is a famous mistake: the list points at the live weights in optimisers that update in place, and the \"best epoch\" becomes the last one. Now take the notebook: it repeats this function with `nn.Module`, `DataLoader` and a GPU."),
     [L("Escreva `evaluate` primeiro e rode só ela.", "Write `evaluate` first and run just that."), L("Guarde o melhor valor, os melhores pesos e um contador de épocas sem melhora.", "Keep the best value, the best weights and a counter of epochs without improvement."), L("Melhorou: zera o contador e copia os pesos. Não melhorou: soma 1 e para ao chegar em `patience`.", "Improved: reset the counter and copy the weights. Did not: add 1 and stop on reaching `patience`.")],
     licao=[p("Esta é a função que todo projeto acaba tendo. Escreva as duas partes. As provas usam um modelo espião que anota em que modo foi chamado.", "This is the function every project ends up with. Write both parts. The checks use a spy model that records which mode it was called in.")],
     pronto=L("`Net`, `Loader`, `cross_entropy`, `AdamW`, `SGD`, `no_grad`, `X` e `y`.", "`Net`, `Loader`, `cross_entropy`, `AdamW`, `SGD`, `no_grad`, `X` and `y`."), sozinho=True,
     visor={"eixos": {"x": L("época", "epoch"), "y": L("perda", "loss")}},
     antes='''
     import synapse
     from synapse import Tensor, SGD, AdamW, cross_entropy, no_grad, param
     class Net:
         def __init__(self, seed=0, d=2, h=32, c=2):
             self.rng = np.random.default_rng(seed); self.training = True
             self.ps = [param((d, h), rng=self.rng), Tensor(np.zeros(h), True), param((h, c), .1, self.rng), Tensor(np.zeros(c), True)]
         def train(self): self.training = True
         def eval(self): self.training = False
         def parameters(self): return self.ps
         def __call__(self, x):
             h = (Tensor(x) @ self.ps[0] + self.ps[1]).relu()
             if self.training: h = h * (self.rng.random(h.shape) > .2) * 1.25
             return h @ self.ps[2] + self.ps[3]
     class Loader:
         def __init__(self, X, y, size, seed=0): self.X, self.y, self.size, self.rng = X, y, size, np.random.default_rng(seed)
         def __iter__(self):
             o = self.rng.permutation(len(self.X))
             for i in range(0, len(o), self.size): yield self.X[o[i:i + self.size]], self.y[o[i:i + self.size]]
     _r = np.random.default_rng(0); _t = _r.uniform(0, np.pi, 300); y = np.arange(300) % 2
     X = np.c_[np.where(y, 1 - np.cos(_t), np.cos(_t)) - .5, np.where(y, .5 - np.sin(_t), np.sin(_t)) - .25] + _r.normal(0, .25, (300, 2))
     ''',
     prova='''
     class _Fixo:
         """um modelo de mentira: um peso que anda 1 por passo e uma perda de validação combinada"""
         def __init__(self, plano): self.w = Tensor(np.array([0.0]), True); self.plano = plano; self.training = True; self.log = []; self.ep = 0
         def parameters(self): return [self.w]
         def train(self): self.training = True
         def eval(self): self.training = False
         def __call__(self, x):
             val = len(x) == 3; self.log.append((val, self.training, synapse._GRAD[0]))
             if not val: return Tensor(np.zeros((len(x), 1))) @ Tensor(np.zeros((1, 2))) + self.w * np.array([0.0, 0.0])
             v = self.plano[min(int(round(self.w.data[0])) - 1, len(self.plano) - 1)]; z = np.zeros((3, 2)); z[:, 1] = np.log(np.exp(v) - 1); return Tensor(z)
     class _Anda:
         def __init__(self, m): self.m, self.limpo, self.sujo = m, False, 0
         def zero_grad(self): self.limpo = True; self.m.w.grad = None
         def step(self): self.sujo += not self.limpo; self.limpo = False; self.m.w.data += 1
     class _Um:
         def __init__(self, n): self.n = n
         def __iter__(self): yield np.zeros((self.n, 1)), np.zeros(self.n, int)
     def _roda(plano, pac, maxi=20): m = _Fixo(plano); o = _Anda(m); h = fit(m, o, _Um(2), _Um(3), maxi, pac); return m, o, list(h)
     def _media():
         m = Net(3); m.eval(); Q, q = X[:50], y[:50]; v = cross_entropy(m(Q), q).item(); return np.isclose(evaluate(m, Loader(Q, q, 48)), v)
     def _modos(): m, o, _ = _roda([5, 4, 3, 2], 3, 4); return o.sujo == 0 and all((not a[1] and not a[2]) if a[0] else (a[1] and a[2]) for a in m.log)
     def _para(): return len(_roda([5, 4, 3, 6, 7, 8, 1], 3)[2]) == 6 and len(_roda([5, 6, 4, 6, 3, 6, 7, 8], 2)[2]) == 7 and len(_roda([5, 4, 3, 2], 2, 4)[2]) == 4
     def _volta(): return int(round(_roda([5, 4, 3, 6, 7, 8, 1], 3)[0].w.data[0])) == 3 and int(round(_roda([2, 3, 4], 2)[0].w.data[0])) == 1
     ''', erradas=[("total += cross_entropy(model(xb), yb).item() * len(yb)", "total += cross_entropy(model(xb), yb).item() * 50"), ("wait >= patience", "wait > patience"), ("p.data.copy()", "p.data"), ("            wait += 1", "            wait = 1"), ("        model.train()\n", "")])],
  L("O laço é sempre o mesmo: `train` → ida → `zero_grad` → `backward` → `step` → `eval` com `no_grad`. Esquecer uma linha **não dá erro**.", "The loop is always the same: `train` → forward → `zero_grad` → `backward` → `step` → `eval` with `no_grad`. Forgetting a line **raises no error**."),
  [L("**Leve o caderno para o Colab:** [abrir o caderno](https://colab.research.google.com/github/YUCAVALCANTE/axolotl-dl/blob/main/cadernos/do-numpy-ao-pytorch.ipynb). Ele treina uma MLP e uma CNN em PyTorch, com placa de vídeo se houver, e termina com exercícios em aberto.", "**Take the notebook to Colab:** [open the notebook](https://colab.research.google.com/github/YUCAVALCANTE/axolotl-dl/blob/main/cadernos/do-numpy-ao-pytorch.ipynb). It trains an MLP and a CNN in PyTorch, on a GPU if there is one, and ends with open exercises."),
   L("O limite: este curso não substitui horas de PyTorch com placa de vídeo, dados grandes e código dos outros. Ele deixa você pronto para começar, sem caixa-preta.", "The limit: this course does not replace hours of PyTorch with a GPU, large data and other people's code. It gets you ready to start, with no black box.")],
  ["https://docs.pytorch.org/tutorials/beginner/basics/intro.html", "https://docs.pytorch.org/docs/stable/data.html"])
