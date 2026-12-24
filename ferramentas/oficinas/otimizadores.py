"""Oficina 4 (mundo 6): minilotes, momento, Adam/AdamW, agendamento da taxa e corte de gradiente."""
from oficinas.base import *  # noqa: F403

O = oficina("otimizadores", 6, "pesos", L("Otimizadores por dentro", "Optimisers from the inside"),
  L("Escreva momento, Adam e AdamW, com aquecimento da taxa e corte de gradiente.", "Write momentum, Adam and AdamW, with learning-rate warmup and gradient clipping."),
  "axolotl", 60,
  L("O laboratório comprou mais câmeras e o conjunto não cabe mais na memória de uma vez. O treino passa a ser em **minilotes**, a perda fica nervosa e o SGD simples empaca num vale comprido. O Axolotl quer que você pare de tratar `Adam` como palavra mágica: escreva um.",
    "The lab bought more cameras and the dataset no longer fits in memory at once. Training moves to **minibatches**, the loss gets jumpy and plain SGD stalls in a long valley. Axolotl wants you to stop treating `Adam` as a magic word: write one."),
  [p("**O problema do vale.** Imagine uma perda muito íngreme num peso e quase plana no outro. A taxa que não explode no íngreme é pequena demais para o plano. Quase toda evolução do SGD é uma resposta a isso.",
     "**The valley problem.** Imagine a loss that is very steep in one weight and almost flat in the other. The rate that does not explode on the steep one is far too small for the flat one. Nearly every improvement over SGD is an answer to this."),
   tabela([L("Método", "Method"), L("O que guarda", "What it stores"), L("Passo", "Step")],
     [["SGD", L("nada", "nothing"), "w −= lr · g"], [L("Momento", "Momentum"), L("v: a velocidade", "v: the velocity"), "v = β·v + g;  w −= lr · v"],
      ["Adam", L("m: média de g; s: média de g²", "m: mean of g; s: mean of g²"), "w −= lr · m̂ / (√ŝ + ε)"], ["AdamW", L("o mesmo de Adam", "same as Adam"), L("encolhe w antes: w −= lr · λ · w", "shrinks w first: w −= lr · λ · w")]]),
   p("**Momento:** se o gradiente aponta sempre para o mesmo lado, a velocidade cresce até 1/(1−β) vezes (10 vezes com β = 0,9). Se ele oscila, as idas e vindas se cancelam.",
     "**Momentum:** if the gradient keeps pointing the same way, the velocity grows up to 1/(1−β) times (10 times with β = 0.9). If it oscillates, the back-and-forth cancels out."),
   p("**Adam:** divide cada peso pelo tamanho típico do próprio gradiente. Peso com gradiente enorme anda menos; peso com gradiente minúsculo anda mais.",
     "**Adam:** divides each weight by the typical size of its own gradient. A weight with a huge gradient moves less; one with a tiny gradient moves more."),
   p("**Correção de viés, com número.** As médias começam em 0. No primeiro passo, com β₁ = 0,9 e g = 5, m = 0,1 · 5 = 0,5: dez vezes menor que o gradiente. Dividindo por 1 − 0,9¹ = 0,1 volta a ser 5. No passo t, divide-se por 1 − βᵗ, que logo chega perto de 1 e deixa de fazer diferença.",
     "**Bias correction, with numbers.** The averages start at 0. At the first step, with β₁ = 0.9 and g = 5, m = 0.1 · 5 = 0.5: ten times smaller than the gradient. Dividing by 1 − 0.9¹ = 0.1 brings it back to 5. At step t, you divide by 1 − βᵗ, which soon gets close to 1 and stops mattering.")],
  [termo(L("Época", "Epoch"), L("Uma passada por todos os exemplos, em minilotes sorteados de novo a cada vez.", "One pass over every example, in minibatches reshuffled each time.")),
   termo(L("Aquecimento (warmup)", "Warmup"), L("Subir a taxa aos poucos no começo, quando as médias do Adam ainda são ruído.", "Raising the rate gradually at the start, while Adam's averages are still noise."))],
  [codigo(L("Minilotes: ninguém fica de fora", "Minibatches: nobody left out"), '''
     def minibatches(X, y, size, rng):
         order = rng.«=permutation=»(len(X))
         for start in range(0, len(X), «=size=»):
             idx = order[start:start + size]
             yield X[idx], «=y[idx]=»

     rng = np.random.default_rng(0)
     X = rng.normal(size=(1000, 2)) * [3.0, 0.3]            # «um atributo grande, um pequeno|one large feature, one small»
     y = X @ np.array([1.0, -2.0]) + rng.normal(0, .3, 1000)

     def grad(w, xb, yb):
         return 2 * xb.T @ (xb @ w - yb) / len(xb)

     for size in (1000, 32):
         w, losses = np.zeros(2), []
         for epoch in range(4):
             for xb, yb in minibatches(X, y, size, rng):
                 w = w - 0.05 * grad(w, xb, yb)
                 losses.append(((X @ w - y) ** 2).mean())
         print(f"«lote|batch» {size}: {len(losses)} «passos, perda|steps, loss» {losses[-1]:.3f}, w = {w.round(2)}")
         plotar(np.arange(1, len(losses) + 1), np.log10(losses),
                nome=f"«lote|batch» {size}", tinta="rosa" if size == 32 else "ciano")
     ''',
     [("_cobre(10, 3) and _cobre(64, 32) and _cobre(7, 7)", L("Numa época, cada exemplo tem de aparecer exatamente uma vez, inclusive os do último lote, que pode ser menor.", "In one epoch, each example must appear exactly once, including those in the last batch, which may be smaller.")),
      ("_par()", L("X e y se desencontraram: use os **mesmos** índices nos dois.", "X and y got separated: use the **same** indices for both.")),
      ("_sorteia()", L("Os lotes saem sempre na mesma ordem. Sorteie uma ordem nova a cada época, com o `rng` recebido.", "The batches always come in the same order. Draw a new order each epoch, with the `rng` you receive."))],
     L("Com o lote inteiro são 4 passos em 4 épocas; com 32, são 128 passos com o mesmo trabalho de leitura. Cada um é mais ruidoso, mas em média aponta para o lugar certo. É por isso que se treina em minilotes, e não só por falta de memória. O eixo do visor é log₁₀ da perda.",
       "With the full batch there are 4 steps in 4 epochs; with 32, there are 128 steps for the same amount of data read. Each is noisier, but on average it points the right way. That is why we train in minibatches, and not just for lack of memory. The viewer's axis is log₁₀ of the loss."),
     [L("`rng.permutation(n)` devolve os números de 0 a n−1 embaralhados.", "`rng.permutation(n)` returns the numbers 0 to n−1 shuffled."), L("O laço anda de `size` em `size`.", "The loop moves in steps of `size`."), L("y usa os mesmos idx de X.", "y uses the same idx as X.")],
     licao=[p("Complete o gerador de minilotes: sorteia a ordem dos exemplos, corta em pedaços de `size` e entrega X e y com os **mesmos** índices. O programa compara o lote inteiro com lotes de 32 em 4 épocas.", "Complete the minibatch generator: it draws the order of the examples, cuts it into pieces of `size` and delivers X and y with the **same** indices. The program compares the full batch with batches of 32 over 4 epochs.")],
     visor={"eixos": {"x": L("passo", "step"), "y": L("log₁₀ da perda", "log₁₀ of the loss")}},
     prova='''
     def _lotes(n, s, seed=0): X = np.arange(n * 2).reshape(n, 2); return list(minibatches(X, X[:, 0] * 10, s, np.random.default_rng(seed)))
     def _cobre(n, s): L_ = _lotes(n, s); return sorted(np.concatenate([a[:, 0] for a, _ in L_]).tolist()) == list(range(0, 2 * n, 2)) and all(len(a) <= s for a, _ in L_) and len(L_) == -(-n // s)
     def _par(): return all((b == a[:, 0] * 10).all() for a, b in _lotes(50, 8))
     def _sorteia():
         r = np.random.default_rng(1); X = np.arange(40).reshape(40, 1); f = lambda: np.concatenate([a[:, 0] for a, _ in minibatches(X, X[:, 0], 8, r)]); u, v = f(), f(); return not np.array_equal(u, v) and not np.array_equal(u, np.arange(40))
     ''', erradas=[("yield X[idx], y[idx]", "yield X[idx], y[start:start + size]"), ("range(0, len(X), size)", "range(0, len(X) - size + 1, size)"), ("rng.permutation(len(X))", "np.arange(len(X))")]),
   codigo(L("Momento e Adam, do papel para o código", "Momentum and Adam, from paper to code"), '''
     class Momentum:
         def __init__(self, lr, beta=0.9):
             self.lr, self.beta, self.v = lr, beta, 0.0
         def step(self, w, g):
             self.v = «=self.beta * self.v + g=»
             return w - self.lr * self.v

     class Adam:
         def __init__(self, lr, b1=0.9, b2=0.999, eps=1e-8):
             self.lr, self.b1, self.b2, self.eps = lr, b1, b2, eps
             self.m, self.s, self.t = 0.0, 0.0, 0
         def step(self, w, g):
             self.t += 1
             self.m = self.b1 * self.m + (1 - self.b1) * g
             self.s = self.b2 * self.s + (1 - self.b2) * «=g ** 2=»
             m_hat = self.m / «=(1 - self.b1 ** self.t)=»
             s_hat = self.s / «=(1 - self.b2 ** self.t)=»
             return w - self.lr * m_hat / (np.sqrt(s_hat) + self.eps)

     # «um vale: 100 vezes mais íngreme em w[0]|a valley: 100 times steeper in w[0]»
     curv = np.array([100.0, 1.0])
     for name, opt, ink in (("SGD", Momentum(0.015, 0.0), "claro"), ("«momento|momentum»", Momentum(0.015), "ciano"),
                            ("Adam", Adam(0.3), "rosa")):
         w, losses = np.array([1.0, 10.0]), []
         for _ in range(150):
             losses.append(0.5 * (curv * w ** 2).sum())
             w = opt.step(w, curv * w)
         print(f"{name:9s} «perda final|final loss» {losses[-1]:.2e}")
         plotar(np.arange(150), np.log10(losses), nome=name, tinta=ink)
     ''',
     [("_traj(Momentum(.1), _mom)", L("O momento não segue v = β·v + g. Repare que o gradiente novo entra inteiro, sem (1 − β).", "Momentum does not follow v = β·v + g. Notice that the new gradient enters in full, without (1 − β).")),
      ("np.allclose(Adam(.01).step(np.zeros(3), np.array([5.0, -.001, 80.0])), [-.01, .01, -.01], atol=1e-5)", L("No primeiro passo, com a correção de viés, o Adam anda exatamente `lr` em cada peso, seja o gradiente grande ou pequeno. O seu não.", "At the first step, with bias correction, Adam moves exactly `lr` in every weight, whether the gradient is large or small. Yours does not.")),
      ("_traj(Adam(.05), _adam)", L("O primeiro passo está certo, mas a trajetória se afasta depois. A correção usa β elevado ao número do passo, `self.t`.", "The first step is right, but the trajectory drifts afterwards. The correction uses β raised to the step number, `self.t`."))],
     L("No vale, o SGD, com uma taxa já perto do limite seguro, ainda se arrasta na direção plana; o momento acelera; o Adam trata as duas direções como se tivessem a mesma inclinação. Repare nas ondas da curva do Adam: ele passa do fundo e volta. Aqui o gradiente é limpo e as ondas morrem sozinhas; com minilotes, o ruído as mantém vivas. É por isso que a taxa precisa cair no fim, como você vai fazer adiante.",
       "In the valley, SGD, at a rate already near the safe limit, still crawls along the flat direction; momentum speeds up; Adam treats both directions as if they had the same slope. Notice the ripples in Adam's curve: it overshoots the bottom and comes back. Here the gradient is clean and the ripples die out; with minibatches, the noise keeps them alive. That is why the rate must fall towards the end, as you will do further on."),
     [L("Siga a tabela da abertura, linha por linha.", "Follow the table from the introduction, row by row."), L("s é a média de g ao quadrado.", "s is the mean of g squared."), L("m̂ = m / (1 − β₁ᵗ) e ŝ = s / (1 − β₂ᵗ).", "m̂ = m / (1 − β₁ᵗ) and ŝ = s / (1 − β₂ᵗ).")],
     licao=[p("Passe as linhas da tabela do guia para código. `step` recebe o peso e o gradiente e devolve o peso novo; o que precisa ser lembrado fica em `self`.", "Turn the rows of the guide's table into code. `step` receives the weight and the gradient and returns the new weight; whatever must be remembered lives in `self`.")],
     visor={"eixos": {"x": L("passo", "step"), "y": L("log₁₀ da perda", "log₁₀ of the loss")}},
     prova='''
     _G = np.random.default_rng(2).normal(size=(25, 4)) * [1, 10, .01, 3]
     def _traj(opt, ref):
         w = np.ones(4); r = ref()
         for g in _G:
             w = opt.step(w, g)
             if not np.allclose(w, next(r), atol=1e-9): return False
         return True
     def _mom():
         w, v = np.ones(4), 0
         for g in _G: v = .9 * v + g; w = w - .1 * v; yield w
     def _adam():
         w, m, s = np.ones(4), 0, 0
         for t, g in enumerate(_G, 1): m = .9 * m + .1 * g; s = .999 * s + .001 * g * g; w = w - .05 * (m / (1 - .9 ** t)) / (np.sqrt(s / (1 - .999 ** t)) + 1e-8); yield w
     ''', erradas=[("self.beta * self.v + g", "self.beta * self.v + (1 - self.beta) * g"), ("(1 - self.b1 ** self.t)", "1"), ("(1 - self.b2 ** self.t)", "(1 - self.b2)")]),
   numero(L("Adam com taxa 0,01 recebe, no primeiro passo de todos, um gradiente de 0,001. Quanto o peso anda (em módulo)?", "Adam with rate 0.01 receives, at its very first step, a gradient of 0.001. How far does the weight move (in absolute value)?"),
     0.01, L("m̂ = g e √ŝ = |g|, então o passo é lr · g/|g| = **0,01**. O tamanho do gradiente some da conta: sobra o sinal. Consequência prática: no começo, o Adam dá passos cheios em **qualquer** direção, inclusive nas que são puro ruído. Daí o aquecimento da taxa.",
       "m̂ = g and √ŝ = |g|, so the step is lr · g/|g| = **0.01**. The gradient's size disappears from the calculation: only the sign remains. Practical consequence: at the start, Adam takes full steps in **any** direction, including those that are pure noise. Hence the warmup."),
     [L("No passo 1, m̂ é igual a g. E ŝ?", "At step 1, m̂ equals g. What about ŝ?"), L("√(g²) = |g|. Divida um pelo outro.", "√(g²) = |g|. Divide one by the other.")], tolerancia=0.0002,
     dica_erro=L("Lembre da correção de viés: depois dela, m̂ = g e ŝ = g².", "Remember bias correction: after it, m̂ = g and ŝ = g².")),
   codigo(L("Taxa que aquece e desce, gradiente que não explode", "A rate that warms up and decays, a gradient that doesn't explode"), '''
     def lr_at(step, base, warmup, total):
         """«passos de 0 a total-1. Sobe em linha reta até base em `warmup` passos;|steps from 0 to total-1. Rises linearly to base over `warmup` steps;»
         «depois desce em cosseno até 0|then decays as a cosine to 0»"""
         if step < warmup:
             return base * «=(step + 1) / warmup=»
         progress = «=(step - warmup) / (total - warmup)=»          # «vai de 0 a 1|goes from 0 to 1»
         return base * 0.5 * (1 + np.cos(np.pi * progress))

     def clip_by_norm(grads, max_norm):
         """«grads: lista de arrays. Encolhe TODOS juntos se a norma global passar de max_norm|grads: list of arrays. Shrinks ALL together if the global norm exceeds max_norm»"""
         #+ ___
         norm = np.sqrt(sum((g ** 2).sum() for g in grads))  #!
         if norm <= max_norm:  #!
             return grads  #!
         return [g * (max_norm / norm) for g in grads]  #!

     plotar(np.arange(200), [lr_at(s, 0.01, 20, 200) for s in range(200)], nome="«taxa|rate»", tinta="ambar")
     big = [np.array([3.0, 4.0]), np.array([[12.0]])]
     print("«cortado|clipped»:", clip_by_norm(big, 1.0))
     print("«pequeno, intacto|small, untouched»:", clip_by_norm([np.array([0.3, 0.4])], 1.0))
     ''',
     [("np.isclose(lr_at(0, 1, 10, 100), .1) and np.isclose(lr_at(9, 1, 10, 100), 1)", L("No aquecimento de 10 passos, o passo 0 usa 1/10 da taxa e o passo 9 usa a taxa cheia. Nunca comece em 0: o primeiro passo seria jogado fora.", "In a 10-step warmup, step 0 uses 1/10 of the rate and step 9 uses the full rate. Never start at 0: the first step would be wasted.")),
      ("np.isclose(lr_at(10, 1, 10, 100), 1) and np.isclose(lr_at(55, 1, 10, 100), .5) and lr_at(99, 1, 10, 100) < .001", L("Depois do aquecimento, o progresso vai de 0 a 1 **contando a partir do fim do aquecimento**: metade do caminho tem de dar metade da taxa.", "After the warmup, progress goes from 0 to 1 **counting from the end of the warmup**: halfway must give half the rate.")),
      ("_direcao()", L("O corte tem de usar a norma de **todos** os arrays juntos e encolher todos pelo mesmo fator. Cortar um por um muda a direção do passo.", "Clipping must use the norm of **all** arrays together and shrink them all by the same factor. Clipping one by one changes the step's direction.")),
      ("np.allclose(clip_by_norm([np.array([.3, .4])], 1.0)[0], [.3, .4]) and np.isfinite(clip_by_norm([np.zeros(3)], 1.0)[0]).all()", L("Gradiente pequeno ou zero tem de passar intacto, sem divisão por zero.", "A small or zero gradient must pass through untouched, with no division by zero."))],
     L("O corte pela norma global muda o **tamanho** do passo e preserva a **direção**. É o cinto de segurança das redes recorrentes e dos transformers, onde um lote raro pode produzir um gradiente mil vezes maior que o normal.",
       "Clipping by the global norm changes the **size** of the step and preserves its **direction**. It is the seat belt of recurrent networks and transformers, where a rare batch can produce a gradient a thousand times larger than usual."),
     [L("No aquecimento, a fração é (passo + 1) sobre warmup.", "During warmup, the fraction is (step + 1) over warmup."), L("Depois: quanto já andou desde o aquecimento, dividido pelo que faltava andar.", "Afterwards: how far you have gone since the warmup, divided by what was left."), L("Norma global: raiz da soma de todos os quadrados de todos os arrays.", "Global norm: the square root of the sum of all squares across all arrays.")],
     licao=[p("Duas proteções do treino. **Agendamento:** com base 0,01 e aquecimento de 10 passos, o passo 0 usa 0,001 e o passo 9 usa 0,01; depois a taxa desce em cosseno. **Corte:** com gradientes [3, 4] e [12], a norma global é √(9 + 16 + 144) = **13**; com limite 6,5, tudo é multiplicado por 0,5.", "Two protections for training. **Schedule:** with base 0.01 and a 10-step warmup, step 0 uses 0.001 and step 9 uses 0.01; then the rate decays as a cosine. **Clipping:** with gradients [3, 4] and [12], the global norm is √(9 + 16 + 144) = **13**; with a limit of 6.5, everything is multiplied by 0.5.")],
     visor={"eixos": {"x": L("passo", "step"), "y": L("taxa", "rate")}},
     prova='''
     def _direcao():
         g = [np.array([3.0, 4.0]), np.array([[12.0]])]; c = clip_by_norm([a.copy() for a in g], 6.5); return np.allclose(np.concatenate([a.ravel() for a in c]), np.array([3, 4, 12]) / 2)
     ''', erradas=[("(step + 1) / warmup", "step / warmup"), ("(step - warmup) / (total - warmup)", "step / total"), ("return [g * (max_norm / norm) for g in grads]", "return [g * min(1, max_norm / np.linalg.norm(g)) for g in grads]")]),
   escolha(L("Por que o decaimento de pesos do AdamW fica fora da média do gradiente, em vez de somar λ·w ao gradiente como na L2 clássica?", "Why does AdamW keep weight decay outside the gradient average, instead of adding λ·w to the gradient as in classic L2?"),
     [(L("Porque somar λ·w ao gradiente exige um backward a mais por passo e dobra o custo do treino", "Because adding λ·w to the gradient needs one extra backward per step and doubles the training cost"), False, L("λ·w é só uma soma, sem backward. O motivo é o que o Adam faz com essa soma depois.", "λ·w is just an addition, with no backward. The reason is what Adam does with that sum afterwards.")),
      (L("Porque o Adam dividiria λ·w por √ŝ, e pesos com gradiente grande quase não encolheriam", "Because Adam would divide λ·w by √ŝ, and weights with large gradients would barely shrink"), True, L("Isso: a regularização ficaria mais fraca justamente onde há mais gradiente.", "Yes: regularisation would be weakest exactly where the gradient is largest.")),
      (L("Porque a L2 clássica só funciona em redes sem viés e sem camadas de normalização", "Because classic L2 only works in networks without biases and without normalisation layers"), False, L("A L2 funciona em qualquer rede treinada com SGD. O problema é a combinação com o Adam.", "L2 works in any network trained with SGD. The problem is its combination with Adam."))],
     L("No SGD as duas formas são iguais. No Adam, não: o termo λ·w entra na média e é dividido pelo tamanho do gradiente. O artigo *Decoupled Weight Decay Regularization* (Loshchilov e Hutter) propôs tirar o encolhimento de dentro: w −= lr · λ · w, direto. Por isso AdamW virou o padrão para transformers.",
       "In SGD the two forms are the same. In Adam they are not: the λ·w term enters the average and gets divided by the gradient size. The paper *Decoupled Weight Decay Regularization* (Loshchilov and Hutter) proposed taking the shrinking out: w −= lr · λ · w, directly. That is why AdamW became the default for transformers."),
     [L("O que o Adam faz com tudo que entra no gradiente?", "What does Adam do with everything that enters the gradient?"), L("Ele divide pelo tamanho típico do gradiente daquele peso.", "It divides by that weight's typical gradient size.")]),
   codigo(L("Sozinho: um AdamW completo que treina a rede", "On your own: a full AdamW that trains the network"), '''
     class AdamW:
         """«params: lista de Tensor, cada um com .data e .grad. step(lr) atualiza todos|params: list of Tensor, each with .data and .grad. step(lr) updates them all»"""
         def __init__(self, params, betas=(0.9, 0.99), eps=1e-8, weight_decay=0.01):
             #+ ___
             self.params, self.betas, self.eps, self.wd = params, betas, eps, weight_decay  #!
             self.m = [np.zeros_like(p.data) for p in params]  #!
             self.s = [np.zeros_like(p.data) for p in params]  #!
             self.t = 0  #!

         def zero_grad(self):
             #+ ___
             for p in self.params:  #!
                 p.grad = None  #!

         def step(self, lr):
             #+ ___
             self.t += 1  #!
             b1, b2 = self.betas  #!
             for i, p in enumerate(self.params):  #!
                 if p.grad is None:  #!
                     continue  #!
                 self.m[i] = b1 * self.m[i] + (1 - b1) * p.grad  #!
                 self.s[i] = b2 * self.s[i] + (1 - b2) * p.grad ** 2  #!
                 m, s = self.m[i] / (1 - b1 ** self.t), self.s[i] / (1 - b2 ** self.t)  #!
                 p.data = p.data - lr * self.wd * p.data - lr * m / (np.sqrt(s) + self.eps)  #!

     params = new_params()
     opt = AdamW(params)
     losses = []
     for step in range(300):
         idx = rng.integers(0, len(X), 32)
         loss = cross_entropy(forward(params, X[idx]), y[idx])
         opt.zero_grad()
         loss.backward()
         opt.step(lr_at(step, 0.02, 30, 300))
         losses.append(loss.item())
     acc = (forward(params, X).data.argmax(axis=1) == y).mean()
     print("«acerto|accuracy»:", acc)
     plotar(losses, nome="«perda do lote|batch loss»", tinta="rosa")
     ''',
     [("_zera()", L("`zero_grad` tem de apagar o gradiente de todos os parâmetros (None ou zeros).", "`zero_grad` must clear every parameter's gradient (None or zeros).")),
      ("_decai()", L("Com gradiente zero, o AdamW ainda encolhe o peso: w vira w · (1 − lr · λ), exatamente. O seu decaimento está passando pela média do Adam, ou falta.", "With a zero gradient, AdamW still shrinks the weight: w becomes w · (1 − lr · λ), exactly. Yours is going through Adam's average, or is missing.")),
      ("_segue()", L("A trajetória não bate com a referência quando há vários parâmetros de shapes diferentes. Cada parâmetro tem o seu m e o seu s, e `t` sobe uma vez por passo, e não uma vez por parâmetro.", "The trajectory does not match the reference when there are several parameters of different shapes. Each parameter has its own m and s, and `t` goes up once per step, not once per parameter.")),
      ("_sem_grad()", L("Um parâmetro sem gradiente (`grad` é None) tem de ficar como está, sem erro.", "A parameter with no gradient (`grad` is None) must stay as it is, without an error.")),
      ("acc >= .95", L("O otimizador está certo, mas a rede não chegou a 95%. Restaure o laço de treino original.", "The optimiser is right, but the network did not reach 95%. Restore the original training loop."))],
     L("Esse é o otimizador da maioria dos modelos de linguagem atuais, com o agendamento junto. O detalhe que mais derruba reimplementações é o contador `t`: um por passo.", "This is the optimiser of most current language models, schedule included. The detail that breaks most reimplementations is the `t` counter: one per step."),
     [L("No `__init__`, uma lista de zeros para m e outra para s, cada um com o shape do parâmetro.", "In `__init__`, one list of zeros for m and another for s, each with the parameter's shape."), L("`t` sobe uma vez no começo de `step`.", "`t` goes up once at the start of `step`."), L("O encolhimento é w −= lr · λ · w, com o w antigo, separado do passo do Adam.", "The shrinking is w −= lr · λ · w, using the old w, separate from Adam's step.")],
     licao=[p("Escreva a classe inteira. Ela guarda m e s para **cada** parâmetro, aplica a correção de viés, encolhe o peso por fora (w −= lr · λ · w, com o w antigo) e pula quem está com `grad` None. As provas comparam a trajetória com a de referência, e a rede das duas luas tem de passar de 95%.", "Write the whole class. It keeps m and s for **each** parameter, applies bias correction, shrinks the weight outside the average (w −= lr · λ · w, with the old w) and skips parameters whose `grad` is None. The checks compare the trajectory with a reference, and the two-moons network must pass 95%.")],
     pronto=L("`lr_at` (a sua), a rede `forward(params, X)`, `new_params()`, `cross_entropy`, os dados `X` e `y` (duas luas) e um `rng`.", "`lr_at` (yours), the network `forward(params, X)`, `new_params()`, `cross_entropy`, the data `X` and `y` (two moons) and an `rng`."),
     antes='''
     from synapse import Tensor, cross_entropy, param
     def lr_at(step, base, warmup, total):
         if step < warmup: return base * (step + 1) / warmup
         return base * 0.5 * (1 + np.cos(np.pi * (step - warmup) / (total - warmup)))
     rng = np.random.default_rng(0)
     _t = rng.uniform(0, np.pi, 400); y = np.arange(400) % 2
     X = np.c_[np.where(y, 1 - np.cos(_t), np.cos(_t)) - .5, np.where(y, .5 - np.sin(_t), np.sin(_t)) - .25] + rng.normal(0, .1, (400, 2))
     def new_params(seed=0):
         r = np.random.default_rng(seed); return [param((2, 24), rng=r), Tensor(np.zeros(24), True), param((24, 2), .2, r), Tensor(np.zeros(2), True)]
     def forward(ps, X): return (Tensor(X) @ ps[0] + ps[1]).relu() @ ps[2] + ps[3]
     ''', sozinho=True,
     prova='''
     def _ps(): r = np.random.default_rng(1); return [Tensor(r.normal(size=(3, 2)), True), Tensor(r.normal(size=4), True)]
     def _zera():
         ps = _ps()
         for q in ps: q.grad = np.ones_like(q.data)
         AdamW(ps).zero_grad(); return all(q.grad is None or not np.any(q.grad) for q in ps)
     def _decai():
         ps = _ps(); a = [q.data.copy() for q in ps]; o = AdamW(ps, weight_decay=.1)
         for q in ps: q.grad = np.zeros_like(q.data)
         o.step(.5); return all(np.allclose(q.data, b * .95) for q, b in zip(ps, a))
     def _segue():
         ps = _ps(); w = [q.data.copy() for q in ps]; o = AdamW(ps, (.8, .95), 1e-6, .05); m = [0, 0]; s = [0, 0]; r = np.random.default_rng(3)
         for t in range(1, 9):
             for i, q in enumerate(ps):
                 g = r.normal(size=q.data.shape) * 10 ** i; q.grad = g; m[i] = .8 * m[i] + .2 * g; s[i] = .95 * s[i] + .05 * g * g
                 w[i] = w[i] - .01 * t * .05 * w[i] - .01 * t * (m[i] / (1 - .8 ** t)) / (np.sqrt(s[i] / (1 - .95 ** t)) + 1e-6)
             o.step(.01 * t)
         return all(np.allclose(q.data, b, atol=1e-7) for q, b in zip(ps, w))
     def _sem_grad(): ps = _ps(); a = ps[1].data.copy(); ps[0].grad = np.ones((3, 2)); ps[1].grad = None; AdamW(ps).step(.1); return np.array_equal(ps[1].data, a)
     ''', erradas=[("- lr * self.wd * p.data - lr * m", "- lr * m"), ("        self.t += 1\n", ""), ("            self.m[i] = b1 * self.m[i] + (1 - b1) * p.grad", "            self.t += 1; self.m[i] = b1 * self.m[i] + (1 - b1) * p.grad"), ("            p.grad = None", "            pass")])],
  L("Momento lembra a **direção**; Adam ajusta o passo de **cada peso**; o decaimento fica **fora** da média; aquecimento e corte protegem o começo e os lotes raros.", "Momentum remembers the **direction**; Adam sizes the step for **each weight**; decay stays **outside** the average; warmup and clipping protect the start and the rare batches."),
  [L("Receita comum para ajustar um transformer: AdamW, betas (0,9, 0,95 a 0,999), λ entre 0,01 e 0,1, aquecimento em 1% a 10% dos passos, cosseno até perto de 0 e corte em 1,0.", "A common recipe for fine-tuning a transformer: AdamW, betas (0.9, 0.95 to 0.999), λ between 0.01 and 0.1, warmup over 1% to 10% of steps, cosine down to near 0 and clipping at 1.0."),
   L("O limite: nenhum otimizador salva uma taxa errada. Em imagens, SGD com momento bem ajustado ainda empata com Adam em muitos casos. A busca da taxa vem antes da troca de otimizador.", "The limit: no optimiser rescues a wrong rate. On images, well-tuned SGD with momentum still ties with Adam in many cases. Search for the rate before switching optimisers.")],
  ["https://arxiv.org/abs/1412.6980", "https://arxiv.org/abs/1711.05101"])
