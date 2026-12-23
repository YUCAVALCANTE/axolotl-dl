"""Oficina 7 (mundo 8): depuração de treino."""
from oficinas.base import *  # noqa: F403

DADOS = '''
import synapse
from synapse import Tensor, SGD, AdamW, cross_entropy, no_grad, param
_r = np.random.default_rng(0)
_c = np.array([[0, 2.0], [2, 0], [0, -2], [-2, 0]]); y = np.arange(480) % 4
X = _c[y] + _r.normal(0, .7, (480, 2))
X, y, Xv, yv = X[:320], y[:320], X[320:], y[320:]
def accuracy(params, X, y): return float((forward(params, X).data.argmax(axis=1) == y).mean())
'''
REDE = '''
def forward(ps, X): return (Tensor(X) @ ps[0] + ps[1]).relu() @ ps[2] + ps[3]
def new_params(seed=0):
    r = np.random.default_rng(seed); return [param((2, 24), rng=r), Tensor(np.zeros(24), True), param((24, 4), .1, r), Tensor(np.zeros(4), True)]
'''

O = oficina("quebrado", 8, "rachada", L("Treino quebrado", "Broken training"),
  L("Programas que rodam, não dão erro e não aprendem. Ache o defeito com método.", "Programs that run, raise no errors and do not learn. Find the bug with a method."),
  "hana", 60,
  L("Quatro estagiários deixaram quatro treinos rodando no fim de semana. Segunda-feira: nenhum erro na tela, nenhum modelo que preste. \"Deve ser falta de dados\", dizem. A Profa. Hana discorda: um programa normal quebra e avisa; **uma rede quebrada apenas aprende mal**. Quem trabalha com isso precisa de um roteiro, e não de sorte.",
    "Four interns left four training runs going over the weekend. On Monday: no errors on screen, no usable model. \"It must be lack of data\", they say. Prof. Hana disagrees: a normal program breaks and tells you; **a broken network just learns badly**. Whoever does this for a living needs a procedure, not luck."),
  [p("**O roteiro, do mais barato ao mais caro.**", "**The procedure, from cheapest to most expensive.**"),
   tabela([L("Teste", "Test"), L("O que esperar", "What to expect"), L("Se falhar", "If it fails")],
     [[L("1. Perda antes de treinar", "1. Loss before training"), "ln(C)", L("logits grandes, softmax a mais ou rótulo fora de lugar", "large logits, an extra softmax or misplaced labels")],
      [L("2. Decorar um lote só", "2. Memorise a single batch"), L("perda perto de 0 em poucas centenas de passos", "loss near 0 within a few hundred steps"), L("defeito no gradiente, no passo ou na rede", "a bug in the gradient, the step or the network")],
      [L("3. Embaralhar os rótulos", "3. Shuffle the labels"), L("validação cai para 1/C", "validation drops to 1/C"), L("há vazamento", "there is leakage")],
      [L("4. Razão passo / peso", "4. Step / weight ratio"), L("perto de 0,001", "around 0.001"), L("taxa ou inicialização erradas", "wrong rate or initialisation")],
      [L("5. Curvas de treino e validação", "5. Training and validation curves"), L("as duas caem", "both fall"), L("aí sim: capacidade, dados, regularização", "only then: capacity, data, regularisation")]], L("Um defeito aparece no primeiro teste que ele quebra", "A bug shows up in the first test it breaks")),
   p("**Por que decorar um lote é tão poderoso?** Com 8 exemplos e milhares de pesos, qualquer rede saudável chega a perda quase zero. Se ela não consegue nem isso, o problema **não** é falta de dados nem regularização: é defeito. Um teste de 10 segundos poupa um fim de semana.",
     "**Why is memorising one batch so powerful?** With 8 examples and thousands of weights, any healthy network reaches almost zero loss. If it cannot even do that, the problem is **not** lack of data or regularisation: it is a bug. A 10-second test saves a weekend."),
   p("**Exemplo resolvido.** Perda inicial 1,386 com 4 classes: normal, ln(4). Decorar 8 exemplos: a perda para em 0,74. Isso é −ln(e/(e+3)), a menor perda possível quando os \"logits\" só vão de 0 a 1. Ou seja, alguém passou probabilidades para a entropia cruzada. O número contou a história inteira.",
     "**Worked example.** Initial loss 1.386 with 4 classes: normal, ln(4). Memorising 8 examples: the loss stops at 0.74. That is −ln(e/(e+3)), the lowest possible loss when the \"logits\" only range from 0 to 1. In other words, someone passed probabilities to the cross-entropy. The number told the whole story.")],
  [termo(L("Teste de sanidade", "Sanity check"), L("Uma conferência rápida cujo resultado você já sabe antes de rodar.", "A quick check whose result you already know before running it.")),
   termo(L("Simetria", "Symmetry"), L("Neurônios com pesos iguais recebem gradientes iguais e nunca se diferenciam.", "Neurons with equal weights get equal gradients and never become different."))],
  [classificar(L("Ligue cada sintoma à causa mais provável.", "Match each symptom to its most likely cause."),
     [("dados", L("Dados ou rótulos", "Data or labels")), ("passo", L("Gradiente ou passo", "Gradient or step")), ("rede", L("Rede ou inicialização", "Network or initialisation"))],
     [(L("Não decora nem 8 exemplos: a perda sobe a cada passo, desde o primeiro", "It cannot memorise even 8 examples: the loss rises at every step, from the first"), "passo"),
      (L("Decora 8 exemplos sem problema, mas a validação fica em 1/C até com milhares de fotos", "It memorises 8 examples with no trouble, but validation stays at 1/C even with thousands of photos"), "dados"),
      (L("Todos os 64 neurônios da camada têm exatamente os mesmos pesos depois de 100 passos", "All 64 neurons in the layer have exactly the same weights after 100 steps"), "rede"),
      (L("A perda inicial é 41 num problema de 10 classes", "The initial loss is 41 on a 10-class problem"), "rede"),
      (L("Funciona com 1 lote por época e piora quanto mais lotes há na época", "It works with 1 batch per epoch and gets worse the more batches there are"), "passo"),
      (L("Com os rótulos embaralhados, a validação continua em 90%", "With shuffled labels, validation stays at 90%"), "dados")],
     L("O raciocínio é sempre \"o que **não** pode ser?\". Se decora um lote, gradiente e rede estão vivos: sobra o dado. Se piora com o número de lotes, algo se acumula entre passos. Se prevê rótulos aleatórios, a resposta vazou por outro caminho.",
       "The reasoning is always \"what can it **not** be?\". If it memorises a batch, gradient and network are alive: what remains is the data. If it gets worse with more batches, something accumulates between steps. If it predicts random labels, the answer leaked by another route."),
     [L("Decorar um lote prova que gradiente, passo e rede funcionam.", "Memorising a batch proves that gradient, step and network work."), L("Perda inicial alta existe antes de qualquer passo: só pode ser a rede.", "A high initial loss exists before any step: it can only be the network.")]),
   codigo(L("Escreva o exame: a rede está viva?", "Write the check-up: is the network alive?"), '''
     def checkup(forward, make_params, X, y, classes):
         """«devolve {'start': perda inicial, 'expected': ln(C), 'memorised': perda após decorar 8 exemplos, 'verdict': ...}|returns {'start': initial loss, 'expected': ln(C), 'memorised': loss after memorising 8 examples, 'verdict': ...}»"""
         ps = make_params()
         start = cross_entropy(forward(ps, X), y).item()
         expected = «=np.log(classes)=»
         xb, yb = X[:8], y[:8]
         opt = AdamW(ps, lr=0.02)
         for _ in range(200):
             #+ ___
             loss = cross_entropy(forward(ps, xb), yb)  #!
             opt.zero_grad()  #!
             loss.backward()  #!
             opt.step()  #!
         memorised = cross_entropy(forward(ps, xb), yb).item()
         if abs(start - expected) > 0.5 * expected:
             verdict = "start"
         elif memorised > «=0.05=»:
             verdict = "gradient"
         else:
             verdict = "ok"
         return {"start": start, "expected": expected, "memorised": memorised, "verdict": verdict}

     for name, (f, make) in suspects.items():
         r = checkup(f, make, X, y, 4)
         print(f"{name:8s} «início|start» {r['start']:7.2f}   «decorou até|memorised to» {r['memorised']:.4f}   -> {r['verdict']}")
     ''',
     [("np.isclose(_v('A')['expected'], np.log(4)) and np.isclose(checkup(*suspects['A'], X, y, 7)['expected'], np.log(7))", L("A perda esperada de quem ainda não sabe nada é ln(classes).", "The expected loss of a network that knows nothing yet is ln(classes).")),
      ("_v('A')['verdict'] == 'ok' and _v('A')['memorised'] < .05", L("A rede A é saudável e seu exame a reprovou. O laço precisa treinar **só nos 8 exemplos**: ida, limpar, volta, passo.", "Network A is healthy and your check-up failed it. The loop must train **only on the 8 examples**: forward, clean, backward, step.")),
      ("_v('B')['verdict'] == 'start'", L("A rede B nasce com a perda muito acima de ln(4). O exame tinha de acusar no início.", "Network B is born with a loss far above ln(4). The check-up should have flagged the start.")),
      ("_v('C')['verdict'] == _v('D')['verdict'] == 'gradient'", L("C e D não conseguem decorar 8 exemplos e passaram no exame. Qual limite separa \"decorou\" de \"empacou\"? Uma rede viva chega bem abaixo de 0,1.", "C and D cannot memorise 8 examples and yet passed. Which threshold separates \"memorised\" from \"stuck\"? A living network gets well below 0.1."))],
     L("C começa toda em zero: os neurônios nunca se diferenciam e a ReLU não deixa passar gradiente nenhum. D passa probabilidades no lugar de logits e empaca em 0,74. Guarde esta função: ela é o primeiro bloco de qualquer caderno sério.",
       "C starts entirely at zero: the neurons never become different and ReLU lets no gradient through. D passes probabilities instead of logits and gets stuck at 0.74. Keep this function: it is the first cell of any serious notebook."),
     [L("O laço é o de sempre, mas com xb e yb.", "The loop is the usual one, but with xb and yb."), L("Um limite entre 0,01 e 0,1 separa bem.", "A threshold between 0.01 and 0.1 separates them well."), L("loss = cross_entropy(forward(ps, xb), yb); zero_grad; backward; step.", "loss = cross_entropy(forward(ps, xb), yb); zero_grad; backward; step.")],
     pronto=L("`X`, `y` (4 classes), `AdamW`, `cross_entropy` e o dicionário `suspects`, com quatro redes: nome → (forward, make_params).", "`X`, `y` (4 classes), `AdamW`, `cross_entropy` and the `suspects` dictionary with four networks: name → (forward, make_params)."),
     antes=DADOS + REDE + '''
def _grande(): ps = new_params(); ps[2].data = ps[2].data * 200; return ps
def _zero(): return [Tensor(np.zeros(q.data.shape), True) for q in new_params()]
suspects = {"A": (forward, new_params), "B": (forward, _grande), "C": (forward, _zero), "D": (lambda ps, X: forward(ps, X).softmax(), new_params)}
''',
     prova="def _v(k): return checkup(*suspects[k], X, y, 4)",
     erradas=[("memorised > 0.05", "memorised > 1.0"), ("        opt.zero_grad()\n        loss.backward()\n", ""), ("np.log(classes)", "np.log2(classes)")]),
   codigo(L("Treino 1: quanto mais lotes, pior", "Run 1: the more batches, the worse"), '''
     def train(params, X, y, epochs=15, lr=0.05, batch=16):
         rng = np.random.default_rng(0)
         history = []
         for epoch in range(epochs):
             order = rng.permutation(len(X))
             for i in range(0, len(X), batch):
                 idx = order[i:i + batch]
                 loss = cross_entropy(forward(params, X[idx]), y[idx])
                 for p in params:
                     p.grad = None
                 loss.backward()
                 for p in params:
                     p.data = p.data - lr * p.grad
             history.append(cross_entropy(forward(params, X), y).item())
         return history

     params = new_params()
     history = train(params, X, y)
     print("«perda por época|loss per epoch»:", [round(h, 3) for h in history])
     print("«acerto na validação|validation accuracy»:", accuracy(params, Xv, yv))
     plotar(history, nome="«perda|loss»", tinta="rosa")
     ''',
     [("_um_passo()", L("Um passo com um lote só ainda não é w − lr·g. O sinal ou a escala da atualização está errado.", "A single step with one batch is still not w − lr·g. The sign or the scale of the update is wrong.")),
      ("_dois_passos()", L("O primeiro passo está certo, mas o segundo não. O que sobrou do lote anterior?", "The first step is right, but the second is not. What was left over from the previous batch?")),
      ("_acc() >= .93", L("Os passos estão certos, mas o treino completo não chega a 93% de validação. X e y saem sempre com os mesmos índices?", "The steps are right, but the full run does not reach 93% on validation. Do X and y always use the same indices?"))],
     L("Havia dois defeitos. `p.grad` nunca era limpo, e cada passo andava pela soma de **todos** os gradientes desde o começo. Por isso piorava com mais lotes. E a atualização somava em vez de subtrair: subia a ladeira. Quando dois defeitos convivem, consertar um só às vezes **piora** a perda, e muita gente desfaz o conserto certo. Teste um passo de cada vez.",
       "There were two bugs. `p.grad` was never cleared, so each step moved along the sum of **all** gradients since the start. That is why it got worse with more batches. And the update added instead of subtracting: it climbed the hill. When two bugs coexist, fixing just one sometimes makes the loss **worse**, and many people undo the right fix. Test one step at a time."),
     [L("Compare o que muda entre o primeiro e o segundo lote.", "Compare what changes between the first and the second batch."), L("backward() **soma** em p.grad. Quem limpa?", "backward() **adds** into p.grad. Who cleans it?"), L("p.grad = None antes do backward, e a atualização desce: p.data − lr · p.grad.", "p.grad = None before backward, and the update goes down: p.data − lr · p.grad.")],
     licao=[p("O estagiário jura que o código é igual ao do tutorial. A perda explode. Rode, olhe a curva, e conserte.", "The intern swears the code matches the tutorial. The loss explodes. Run it, look at the curve, and fix it.")],
     pronto=L("`forward`, `new_params`, `cross_entropy`, `accuracy`, treino `X`, `y` e validação `Xv`, `yv`.", "`forward`, `new_params`, `cross_entropy`, `accuracy`, training `X`, `y` and validation `Xv`, `yv`."),
     inicial='''
     def train(params, X, y, epochs=15, lr=0.05, batch=16):
         rng = np.random.default_rng(0)
         history = []
         for epoch in range(epochs):
             order = rng.permutation(len(X))
             for i in range(0, len(X), batch):
                 idx = order[i:i + batch]
                 loss = cross_entropy(forward(params, X[idx]), y[idx])
                 loss.backward()
                 for p in params:
                     p.data = p.data + lr * p.grad
             history.append(cross_entropy(forward(params, X), y).item())
         return history

     params = new_params()
     history = train(params, X, y)
     print("«perda por época|loss per epoch»:", [round(h, 3) for h in history])
     print("«acerto na validação|validation accuracy»:", accuracy(params, Xv, yv))
     plotar(history, nome="«perda|loss»", tinta="rosa")
     ''',
     antes=DADOS + REDE, visor={"eixos": {"x": L("época", "epoch"), "y": L("perda", "loss")}},
     prova='''
     def _g(ps, a, b):
         for q in ps: q.grad = None
         cross_entropy(forward(ps, a), b).backward(); return [q.grad.copy() for q in ps]
     def _ref(n):
         a, b = new_params(), new_params(); train(a, X[:16], y[:16], epochs=n, lr=.05, batch=16)
         for _ in range(n):
             for q, g in zip(b, _g(b, X[:16], y[:16])): q.data = q.data - .05 * g
         return all(np.allclose(u.data, v.data) for u, v in zip(a, b))
     def _um_passo(): return _ref(1)
     def _dois_passos(): return _ref(3)
     def _acc(): ps = new_params(1); train(ps, X, y); return accuracy(ps, Xv, yv)
     ''', erradas=[("p.data - lr * p.grad", "p.data + lr * p.grad"), ("            for p in params:\n                p.grad = None\n", ""), ("forward(params, X[idx]), y[idx]", "forward(params, X[idx]), y[i:i + batch]")]),
   codigo(L("Treino 2: a perda que não passa de 0,75", "Run 2: the loss that will not go below 0.75"), '''
     def forward(ps, X):
         h = (Tensor(X) @ ps[0] + ps[1]).relu()
         return h @ ps[2] + ps[3]

     def new_params(seed=0):
         rng = np.random.default_rng(seed)
         return [param((2, 24), rng=rng), Tensor(np.zeros(24), True),
                 param((24, 4), 0.1, rng), Tensor(np.zeros(4), True)]

     def train(params, X, y, steps=300, lr=0.02):
         rng = np.random.default_rng(0)
         opt = AdamW(params, lr=lr)
         history = []
         for _ in range(steps):
             idx = rng.integers(0, len(X), 32)
             loss = cross_entropy(forward(params, X[idx]), y[idx])
             opt.zero_grad()
             loss.backward()
             opt.step()
             history.append(loss.item())
         return history

     params = new_params()
     history = train(params, X, y)
     print("«começou em|started at»", round(history[0], 3), " «terminou em|ended at»", round(np.mean(history[-20:]), 3))
     print("«acerto na validação|validation accuracy»:", accuracy(params, Xv, yv))
     plotar(history, nome="«perda|loss»", tinta="rosa")
     ''',
     [("_logits()", L("A saída da rede ainda são probabilidades (cada linha soma 1). `cross_entropy` recebe **logits**: ela já faz o softmax.", "The network's output is still probabilities (each row adds to 1). `cross_entropy` takes **logits**: it already applies softmax.")),
      ("_vivos()", L("Neurônios da camada escondida ainda são cópias uns dos outros, ou estão todos mortos. Os pesos precisam nascer **diferentes**: use `param((2, 24), rng=rng)`.", "Hidden-layer neurons are still copies of each other, or all dead. The weights must be born **different**: use `param((2, 24), rng=rng)`.")),
      ("_acc() >= .93 and _fim() < .35", L("A rede está certa, mas o treino ainda não chega lá. Confira se a taxa é razoável para o AdamW: 1,0 é cem vezes maior que o costume.", "The network is right, but training still does not get there. Check that the rate is reasonable for AdamW: 1.0 is a hundred times larger than usual."))],
     L("Três defeitos empilhados: softmax duplo, pesos iguais (24 neurônios fazendo o papel de um só) e taxa 1,0 no AdamW, em que cada peso anda cerca de 1,0 por passo. Em nenhum momento apareceu uma mensagem de erro. Repare na ordem em que as provas os encontraram: a mesma do roteiro.",
       "Three stacked bugs: double softmax, equal weights (24 neurons doing the job of one) and a rate of 1.0 in AdamW, where each weight moves about 1.0 per step. At no point did an error message appear. Notice the order in which the checks found them: the same as in the procedure."),
     [L("Olhe primeiro para a saída de `forward`.", "Look at the output of `forward` first."), L("Depois: `np.ones` faz todos os neurônios iguais, e o gradiente deles também.", "Then: `np.ones` makes every neuron equal, and their gradients too."), L("Por fim, a taxa: comece em 0,01 a 0,03 para esta rede.", "Finally, the rate: start at 0.01 to 0.03 for this network.")],
     licao=[p("Aqui há **três** defeitos, e cada um esconde o seguinte. Siga o roteiro, na ordem.", "There are **three** bugs here, and each hides the next. Follow the procedure, in order.")],
     pronto=L("`Tensor`, `param`, `AdamW`, `cross_entropy`, `accuracy`, `X`, `y`, `Xv`, `yv`.", "`Tensor`, `param`, `AdamW`, `cross_entropy`, `accuracy`, `X`, `y`, `Xv`, `yv`."),
     inicial='''
     def forward(ps, X):
         h = (Tensor(X) @ ps[0] + ps[1]).relu()
         return (h @ ps[2] + ps[3]).softmax()

     def new_params(seed=0):
         rng = np.random.default_rng(seed)
         return [Tensor(np.ones((2, 24)) * 0.1, True), Tensor(np.zeros(24), True),
                 Tensor(np.ones((24, 4)) * 0.1, True), Tensor(np.zeros(4), True)]

     def train(params, X, y, steps=300, lr=1.0):
         rng = np.random.default_rng(0)
         opt = AdamW(params, lr=lr)
         history = []
         for _ in range(steps):
             idx = rng.integers(0, len(X), 32)
             loss = cross_entropy(forward(params, X[idx]), y[idx])
             opt.zero_grad()
             loss.backward()
             opt.step()
             history.append(loss.item())
         return history

     params = new_params()
     history = train(params, X, y)
     print("«começou em|started at»", round(history[0], 3), " «terminou em|ended at»", round(np.mean(history[-20:]), 3))
     print("«acerto na validação|validation accuracy»:", accuracy(params, Xv, yv))
     plotar(history, nome="«perda|loss»", tinta="rosa")
     ''',
     antes=DADOS, visor={"eixos": {"x": L("passo", "step"), "y": L("perda", "loss")}},
     prova='''
     def _logits(): return not np.allclose(forward(new_params(), X[:20]).data.sum(1), 1)
     def _vivos():
         ps = new_params(); train(ps, X, y, 30); W = ps[0].data; return len({tuple(np.round(c, 6)) for c in W.T}) >= 20
     def _acc(): return min(accuracy(q, Xv, yv) for q in [new_params(s) for s in (1, 2)] if train(q, X, y))
     def _fim(): return np.mean(history[-30:])
     ''', erradas=[("return h @ ps[2] + ps[3]", "return (h @ ps[2] + ps[3]).softmax()"), ("param((2, 24), rng=rng), Tensor(np.zeros(24), True),\n            param((24, 4), 0.1, rng)", "Tensor(np.ones((2, 24)) * .1, True), Tensor(np.zeros(24), True),\n            Tensor(np.ones((24, 4)) * .1, True)"), ("lr=0.02", "lr=1.0")]),
   codigo(L("Sozinho: o relatório de 100% que não vale nada", "On your own: the 100% report that is worth nothing"), '''
     def prepare(X, y, groups, seed=0):
         """«groups[i] é o vídeo de onde saiu o exemplo i. Devolve (Xtr, ytr, Xva, yva), já padronizados|groups[i] is the video example i came from. Returns (Xtr, ytr, Xva, yva), already standardised»"""
         rng = np.random.default_rng(seed)
         videos = rng.permutation(np.unique(groups))
         val = np.isin(groups, videos[:len(videos) // 4])
         Xtr, ytr, Xva, yva = X[~val], y[~val], X[val], y[val]
         mean, std = Xtr.mean(axis=0), Xtr.std(axis=0) + 1e-8
         return (Xtr - mean) / std, ytr, (Xva - mean) / std, yva

     def train(Xtr, ytr, steps=250, lr=0.02, seed=0):
         rng = np.random.default_rng(seed)
         ps = new_params(Xtr.shape[1], seed)
         opt = AdamW(ps, lr=lr, weight_decay=0.01)
         for _ in range(steps):
             idx = rng.integers(0, len(Xtr), 32)
             loss = cross_entropy(forward(ps, Xtr[idx]), ytr[idx])
             opt.zero_grad()
             loss.backward()
             opt.step()
         return ps

     Xtr, ytr, Xva, yva = prepare(videos_X, videos_y, videos_g)
     ps = train(Xtr, ytr)
     print("«validação|validation»:", round(accuracy(ps, Xva, yva), 3))
     # «o teste do rótulo embaralhado: aqui o certo é ficar perto de 0,5|the shuffled-label test: here the right answer is close to 0.5»
     scores = []
     for s in range(6):
         shuffled = shuffle_by_video(videos_y, videos_g, seed=s)
         Xtr, ytr, Xva, yva = prepare(videos_X, shuffled, videos_g, seed=s)
         scores.append(accuracy(train(Xtr, ytr), Xva, yva))
     print("«com rótulo embaralhado (média de 6)|with shuffled labels (mean of 6)»:", round(np.mean(scores), 3))
     ''',
     [("_grupos()", L("Há fotos do mesmo vídeo no treino e na validação. Sorteie **vídeos**, e não fotos: `groups` diz de onde veio cada uma.", "There are photos from the same video in both training and validation. Draw **videos**, not photos: `groups` tells where each came from.")),
      ("_casados()", L("X e y se desencontraram em algum ponto. Cada linha de X tem de continuar com o seu rótulo.", "X and y got separated somewhere. Each row of X must keep its own label.")),
      ("_sem_rotulo()", L("Mudei só os rótulos da validação e as **entradas** da validação mudaram junto. Alguma coluna de X foi feita com y, e na câmera não existe y.", "I changed only the validation labels and the validation **inputs** changed too. Some column of X was built from y, and on the camera there is no y.")),
      ("_escala()", L("A média e o desvio têm de sair **só do treino** e ser aplicados aos dois. Calcular com tudo deixa a validação espiar.", "The mean and deviation must come **only from training** and be applied to both. Computing them with everything lets validation peek.")),
      ("_embaralhado() < .62", L("Com rótulos embaralhados por vídeo, a validação ainda acerta demais. Algum vazamento continua.", "With labels shuffled per video, validation still scores too high. Some leakage remains.")),
      ("_treina() >= .68", L("O vazamento sumiu, mas a rede não aprende mais. Você mexeu no `train` ou jogou fora dados bons?", "The leakage is gone, but the network no longer learns. Did you change `train` or throw away good data?"))],
     L("Os três defeitos eram de dados: uma coluna feita com o próprio rótulo, a divisão que sorteava fotos em vez de vídeos e a padronização que usava a validação. O número honesto é **menor** que o do relatório original, e é o único que vai se repetir na câmera. O teste do rótulo embaralhado, que devia dar perto de 50%, foi o que denunciou o vazamento.",
       "All three bugs were in the data: a column built from the label itself, a split that drew photos instead of videos, and a standardisation that used validation. The honest number is **lower** than the original report's, and it is the only one that will hold up on the camera. The shuffled-label test, which should give about 50%, is what exposed the leak."),
     [L("Comece por `prepare`: o que é sorteado, fotos ou vídeos?", "Start with `prepare`: what gets drawn, photos or videos?"), L("np.unique(groups) dá os vídeos; np.isin(groups, escolhidos) dá as fotos deles.", "np.unique(groups) gives the videos; np.isin(groups, chosen) gives their photos."), L("Calcule mean e std com Xtr e use nos dois. E alguma coluna sabe a resposta?", "Compute mean and std with Xtr and use them on both. And does any column know the answer?")],
     licao=[p("O quarto estagiário está feliz: 100% de validação. A Profa. Hana embaralhou os rótulos **por vídeo**, treinou de novo, e o modelo continuou acertando bem mais que 50%. Impossível, a menos que a resposta esteja vazando. Conserte `prepare`; o `train` está certo.",
              "The fourth intern is happy: 100% on validation. Prof. Hana shuffled the labels **per video**, trained again, and the model still scored well above 50%. Impossible, unless the answer is leaking. Fix `prepare`; `train` is correct.")],
     pronto=L("`videos_X`, `videos_y`, `videos_g` (120 vídeos, 5 fotos cada), `shuffle_by_video`, `new_params`, `forward`, `accuracy`, `AdamW`, `cross_entropy`.", "`videos_X`, `videos_y`, `videos_g` (120 videos, 5 photos each), `shuffle_by_video`, `new_params`, `forward`, `accuracy`, `AdamW`, `cross_entropy`."),
     inicial='''
     def prepare(X, y, groups, seed=0):
         """«groups[i] é o vídeo de onde saiu o exemplo i. Devolve (Xtr, ytr, Xva, yva), já padronizados|groups[i] is the video example i came from. Returns (Xtr, ytr, Xva, yva), already standardised»"""
         rng = np.random.default_rng(seed)
         # «coluna extra: a fração de rótulos 1 no vídeo da foto. Melhorou muito a rede!|extra column: the fraction of 1 labels in the photo's video. It improved the network a lot!»
         rate = np.array([y[groups == g].mean() for g in groups])
         X = np.c_[X, rate]
         X = (X - X.mean(axis=0)) / (X.std(axis=0) + 1e-8)
         order = rng.permutation(len(X))
         cut = len(X) // 4
         val, tr = order[:cut], order[cut:]
         return X[tr], y[tr], X[val], y[val]

     def train(Xtr, ytr, steps=250, lr=0.02, seed=0):
         rng = np.random.default_rng(seed)
         ps = new_params(Xtr.shape[1], seed)
         opt = AdamW(ps, lr=lr, weight_decay=0.01)
         for _ in range(steps):
             idx = rng.integers(0, len(Xtr), 32)
             loss = cross_entropy(forward(ps, Xtr[idx]), ytr[idx])
             opt.zero_grad()
             loss.backward()
             opt.step()
         return ps

     Xtr, ytr, Xva, yva = prepare(videos_X, videos_y, videos_g)
     ps = train(Xtr, ytr)
     print("«validação|validation»:", round(accuracy(ps, Xva, yva), 3))
     # «o teste do rótulo embaralhado: aqui o certo é ficar perto de 0,5|the shuffled-label test: here the right answer is close to 0.5»
     scores = []
     for s in range(6):
         shuffled = shuffle_by_video(videos_y, videos_g, seed=s)
         Xtr, ytr, Xva, yva = prepare(videos_X, shuffled, videos_g, seed=s)
         scores.append(accuracy(train(Xtr, ytr), Xva, yva))
     print("«com rótulo embaralhado (média de 6)|with shuffled labels (mean of 6)»:", round(np.mean(scores), 3))
     ''', sozinho=True,
     antes='''
     import synapse
     from synapse import Tensor, AdamW, cross_entropy, param
     _r = np.random.default_rng(7)
     videos_g = np.repeat(np.arange(120), 5)[_r.permutation(600)]
     _vy = np.arange(120) % 2
     _vc = _r.normal(0, 1.0, (120, 8)); _vc[:, 0] += np.where(_vy, 1.0, -1.0)
     videos_X = (_vc[videos_g] + _r.normal(0, .35, (600, 8))) * np.array([1, 5, .2, 3, 1, 1, 10, 1]) + 4
     videos_y = _vy[videos_g]
     def shuffle_by_video(y, g, seed=5): return np.random.default_rng(seed).permutation(np.arange(120) % 2)[g]
     def forward(ps, X): return (Tensor(X) @ ps[0] + ps[1]).relu() @ ps[2] + ps[3]
     def new_params(d, seed=0):
         r = np.random.default_rng(seed); return [param((d, 32), rng=r), Tensor(np.zeros(32), True), param((32, 2), .1, r), Tensor(np.zeros(2), True)]
     def accuracy(ps, X, y): return float((forward(ps, X).data.argmax(axis=1) == y).mean())
     ''',
     prova='''
     _marca = np.c_[videos_g.astype(float), np.arange(600.0), videos_y, np.random.default_rng(0).normal(size=(600, 5))]
     def _liga(col):
         """descobre, pela correlação, a que linha original cada linha padronizada corresponde"""
         a = prepare(_marca, np.arange(600), videos_g); return a[1], a[3]
     def _grupos(): t, v = _liga(1); return len(v) >= 75 and len(t) + len(v) == 600 and not set(videos_g[t]) & set(videos_g[v])
     def _casados():
         a = prepare(_marca, np.arange(600), videos_g); q = np.r_[a[0][:, 1], a[2][:, 1]]; i = np.r_[a[1], a[3]]; return abs(np.corrcoef(q, i)[0, 1]) > .999999
     def _escala():
         a = prepare(videos_X, videos_y, videos_g); return np.allclose(a[0].mean(0), 0, atol=1e-6) and np.allclose(a[0].std(0), 1, atol=1e-5) and not np.allclose(a[2].mean(0), 0, atol=.02)
     def _sem_rotulo():
         a = prepare(_marca, np.arange(600), videos_g); q = videos_y.copy(); q[a[3]] = 1 - q[a[3]]
         return np.allclose(prepare(videos_X, videos_y, videos_g)[2], prepare(videos_X, q, videos_g)[2])
     def _embaralhado(): return np.mean([(lambda a: accuracy(train(a[0], a[1]), a[2], a[3]))(prepare(videos_X, shuffle_by_video(videos_y, videos_g, s), videos_g, s)) for s in (5, 6, 7, 8)])
     def _treina(): return np.mean([(lambda a: accuracy(train(a[0], a[1]), a[2], a[3]))(prepare(videos_X, videos_y, videos_g, s)) for s in (0, 1, 2)])
     ''', erradas=[("val = np.isin(groups, videos[:len(videos) // 4])", "val = rng.random(len(X)) < .25"), ("mean, std = Xtr.mean(axis=0), Xtr.std(axis=0) + 1e-8", "mean, std = X.mean(axis=0), X.std(axis=0) + 1e-8"), ("    rng = np.random.default_rng(seed)\n    videos", "    X = np.c_[X, [y[groups == g].mean() for g in groups]]\n    rng = np.random.default_rng(seed)\n    videos"), ("X[val], y[val]", "X[val][::-1], y[val]")])],
  L("Antes de mudar a arquitetura: perda inicial = **ln(C)**, **decorar um lote**, **embaralhar os rótulos**. O primeiro teste que falha aponta o defeito.", "Before changing the architecture: initial loss = **ln(C)**, **memorise one batch**, **shuffle the labels**. The first test that fails points at the bug."),
  [L("No trabalho, esses três testes viram testes automáticos do repositório. A conta é simples: um minuto de CI contra dias de placa de vídeo.", "At work, these three tests become automated tests in the repository. The sums are simple: one minute of CI versus days of GPU time."),
   L("O limite: o roteiro acha defeitos, e não garante um bom modelo. Dado enviesado ou objetivo errado passam por todos os testes.", "The limit: the procedure finds bugs, it does not guarantee a good model. Biased data or the wrong objective pass every test.")],
  ["https://karpathy.github.io/2019/04/25/recipe/"])
