"""Oficina 9 (mundo 11): RNN, gradiente que some no tempo, GRU e corte de gradiente."""
from oficinas.base import *  # noqa: F403

O = oficina("rnn", 11, "espiral", L("A rede com memória", "The network with memory"),
  L("A célula RNN, o gradiente que some ao voltar no tempo, os portões da GRU e o corte de gradiente que segura o treino.", "The RNN cell, the gradient that vanishes going back in time, the GRU's gates and the clipping that keeps training steady."),
  "teo", 75,
  L("O Téo quer que a rede lembre a **primeira** nota de uma melodia depois de ouvir todas as outras. A RNN dele acerta melodias de 3 notas e vira loteria nas de 20. \"Ela esquece\", ele diz. Ele tem razão, e dá para medir exatamente quanto.",
    "Téo wants the network to remember the **first** note of a melody after hearing all the others. His RNN gets 3-note melodies right and becomes a lottery at 20. \"It forgets\", he says. He is right, and we can measure exactly how much."),
  [p("**A célula.** Uma RNN aplica os mesmos pesos a cada passo do tempo: **hₜ = tanh(xₜ·Wx + hₜ₋₁·Wh + b)**. O vetor h é a memória; o que não couber nele, some.", "**The cell.** An RNN applies the same weights at each time step: **hₜ = tanh(xₜ·Wx + hₜ₋₁·Wh + b)**. The vector h is the memory; whatever does not fit in it is lost."),
   ler('''
   # «exemplo com um número só: Wx = 1, Wh = 0,5, b = 0, e a sequência 1, 0, 0|an example with a single number: Wx = 1, Wh = 0.5, b = 0, and the sequence 1, 0, 0»
   h1 = tanh(1 + 0.5 * 0)      # 0.762
   h2 = tanh(0 + 0.5 * 0.762)  # 0.363
   h3 = tanh(0 + 0.5 * 0.363)  # 0.180   «a lembrança do 1 já é fraca|the memory of the 1 is already faint»
   ''', "A memória do primeiro símbolo encolhe a cada passo, mesmo sem nada novo chegando.", "The memory of the first symbol shrinks at every step, even with nothing new arriving."),
   p("**A volta no tempo (BPTT).** Desenrolada, a RNN é uma rede de T camadas com o mesmo peso. Voltar um passo multiplica o gradiente por (1 − hₜ²) e por Whᵀ. Se o produto encolhe 10% por passo, em 50 passos resta 0,9⁵⁰ = **0,5%**. Se cresce 10%, vira 1,1⁵⁰ = **117 vezes**: some ou explode.",
     "**Going back in time (BPTT).** Unrolled, the RNN is a T-layer network with one shared weight. Going back a step multiplies the gradient by (1 − hₜ²) and by Whᵀ. If the product shrinks 10% per step, after 50 steps 0.9⁵⁰ = **0.5%** remains. If it grows 10%, it becomes 1.1⁵⁰ = **117 times**: it vanishes or explodes."),
   tabela([L("Problema", "Problem"), L("Como aparece", "How it shows"), L("Remédio", "Remedy")],
     [[L("Gradiente some", "Vanishing gradient"), L("aprende o recente, ignora o distante; nenhum erro na tela", "learns the recent, ignores the distant; no error on screen"), L("portões (GRU, LSTM), atenção", "gates (GRU, LSTM), attention")],
      [L("Gradiente explode", "Exploding gradient"), L("a perda dá um salto ou vira NaN", "the loss jumps or becomes NaN"), L("cortar a norma do gradiente", "clip the gradient norm")]])],
  [termo("BPTT", L("Backpropagation through time: o backward comum numa rede desenrolada no tempo.", "Backpropagation through time: ordinary backward on a network unrolled in time.")),
   termo(L("Portão", "Gate"), L("Um número entre 0 e 1, aprendido, que decide quanto deixar passar.", "A learned number between 0 and 1 that decides how much to let through."))],
  [codigo(L("A RNN, passo a passo no tempo", "The RNN, step by step in time"), '''
     def rnn(X, Wx, Wh, b):
         """X (B, T, D) -> «todas as memórias|all the memories» H (B, T, N)"""
         B, T, D = X.shape
         h = np.zeros((B, Wh.shape[0]))
         H = []
         for t in range(T):
             h = np.tanh(«=X[:, t] @ Wx + h @ Wh + b=»)
             H.append(h)
         return np.stack(H, axis=«=1=»)

     # «o exemplo do guia|the example from the guide»
     X = np.array([1.0, 0, 0]).reshape(1, 3, 1)
     H = rnn(X, np.array([[1.0]]), np.array([[0.5]]), np.zeros(1))
     print(H[0, :, 0].round(3))
     ''',
     [("np.allclose(rnn(np.array([1.0, 0, 0]).reshape(1, 3, 1), np.array([[1.0]]), np.array([[0.5]]), np.zeros(1)).ravel(), [.76159, .36339, .17972], atol=1e-3)", L("O exemplo do guia deveria dar 0,762, 0,363 e 0,180. Entram na conta: a entrada **deste** instante, a memória anterior e o viés.", "The guide's example should give 0.762, 0.363 and 0.180. The computation takes: the input at **this** instant, the previous memory and the bias.")),
      ("rnn(np.zeros((4, 7, 3)), np.zeros((3, 5)), np.zeros((5, 5)), np.zeros(5)).shape == (4, 7, 5)", L("O resultado deveria ser (lote, tempo, memória). `np.stack` cria um eixo novo: em qual posição fica o tempo?", "The result should be (batch, time, memory). `np.stack` creates a new axis: where does time go?")),
      ("_rnn()", L("Os shapes batem, mas os valores não. Cuidado com a ordem das matrizes: X[:, t] @ Wx e h @ Wh, e o viés soma antes da tanh.", "The shapes match but the values do not. Mind the order of the matrices: X[:, t] @ Wx and h @ Wh, with the bias added before tanh."))],
     L("Os mesmos três pesos servem a uma sequência de 3 ou de 3.000 passos: é isso que \"compartilhar pesos no tempo\" compra. O preço é o laço: o passo t espera o t − 1, e nenhuma placa de vídeo consegue adiantar isso. Foi esse o gargalo que a atenção resolveu.",
       "The same three weights serve a sequence of 3 or 3,000 steps: that is what \"sharing weights over time\" buys. The price is the loop: step t waits for t − 1, and no GPU can get ahead of that. This is the bottleneck attention removed."),
     [L("X[:, t] tem shape (B, D): o instante t de todo o lote.", "X[:, t] has shape (B, D): instant t of the whole batch."), L("X[:, t] @ Wx + h @ Wh + b", "X[:, t] @ Wx + h @ Wh + b"), L("O tempo é o eixo 1.", "Time is axis 1.")],
     licao=[p("Escreva a célula do guia para um lote inteiro e devolva a memória de **todos** os instantes. A saída tem de repetir os três números do exemplo: 0,762, 0,363 e 0,180.", "Write the guide's cell for a whole batch and return the memory at **every** instant. The output must repeat the three numbers from the example: 0.762, 0.363 and 0.180.")],
     prova='''
     def _rnn():
         r = np.random.default_rng(0); X, A, W, b = r.normal(size=(2, 4, 3)), r.normal(size=(3, 5)), r.normal(size=(5, 5)), r.normal(size=5); h = np.zeros((2, 5)); f = rnn(X, A, W, b)
         for t in range(4):
             h = np.tanh(X[:, t] @ A + h @ W + b)
             if not np.allclose(f[:, t], h): return False
         return True
     ''', erradas=[("X[:, t] @ Wx + h @ Wh + b", "X[:, t] @ Wx + h @ Wh"), ("X[:, t] @ Wx + h @ Wh + b", "X[:, t] @ Wx + h @ Wh.T + b"), ("axis=1", "axis=0")]),
   codigo(L("Quanto do gradiente chega ao passado?", "How much gradient reaches the past?"), '''
     def gradient_through_time(X, Wx, Wh, b):
         """«norma média de dL/dh_t, para cada t; a perda olha só a última memória|mean norm of dL/dh_t for each t; the loss only looks at the last memory»"""
         H = rnn(X, Wx, Wh, b)
         T = X.shape[1]
         g = np.ones_like(H[:, -1])
         norms = [np.linalg.norm(g, axis=1).mean()]
         for t in range(T - 1, 0, -1):
             # «de h_t para h_(t-1): primeiro a tanh, depois o peso|from h_t to h_(t-1): first tanh, then the weight»
             g = «=(g * (1 - H[:, t] ** 2)) @ Wh.T=»
             norms.append(np.linalg.norm(g, axis=1).mean())
         return np.array(norms[::-1])

     for size, ink in ((0.6, "ambar"), (1.0, "ciano"), (1.6, "rosa")):
         Wh = orthogonal * size
         norms = gradient_through_time(X * 0.1, Wx, Wh, np.zeros(16))
         print(f"«escala de|scale of» Wh {size}: «chega ao passo 1|reaching step 1» {norms[0] / norms[-1]:.1e}")
         plotar(np.arange(1, 41), np.log10(norms / norms[-1]), nome=f"Wh × {size}", tinta=ink)
     ''',
     [("len(gradient_through_time(X[:, :6], Wx, orthogonal, np.zeros(16))) == 6", L("A função precisa devolver um número por instante.", "The function must return one number per instant.")),
      ("_volta('peso')", L("O shape está certo, mas falta atravessar o peso na volta: multiplicar por Wh **transposta**.", "The shape is right, but the way back must cross the weight: multiply by Wh **transposed**.")),
      ("_volta('tudo')", L("Falta a derivada da tanh: 1 − h², com o h do instante t, multiplicada **antes** do peso.", "The derivative of tanh is missing: 1 − h², with the h of instant t, multiplied **before** the weight."))],
     L("Com escala 0,6, o gradiente do primeiro passo é cerca de um bilionésimo do último: a rede não tem como descobrir que a primeira nota importava. Com 1,0 a tanh ainda come um pouco por passo. Com 1,6 ele cresce até a tanh saturar. Não existe um valor bom para todas as sequências, e por isso inventaram os portões.",
       "At scale 0.6, the gradient at the first step is about a billionth of the last: the network has no way to find out that the first note mattered. At 1.0, tanh still eats a bit per step. At 1.6 it grows until tanh saturates. No value is good for every sequence, which is why gates were invented."),
     [L("É a mesma volta da MLP: derivada da ativação, depois peso transposto.", "It is the same backward pass as in the MLP: the activation's derivative, then the transposed weight."), L("Derivada da tanh em termos da saída: 1 − H[:, t] ** 2.", "The derivative of tanh in terms of its output: 1 − H[:, t] ** 2."), L("(g * (1 − H[:, t]**2)) @ Wh.T", "(g * (1 − H[:, t]**2)) @ Wh.T")],
     licao=[p("Escreva um passo da volta no tempo: de hₜ para hₜ₋₁. O programa repete a medida com o peso Wh em três tamanhos e desenha quanto do gradiente sobrevive até o primeiro instante.", "Write one step of the way back in time: from hₜ to hₜ₋₁. The program repeats the measurement with weight Wh at three sizes and draws how much of the gradient survives to the first instant.")],
     pronto=L("`rnn`, da etapa anterior; `X` (32, 40, 4); `Wx`; `orthogonal`, uma matriz 16 × 16 que não muda o tamanho dos vetores.", "`rnn`, from the previous stage; `X` (32, 40, 4); `Wx`; `orthogonal`, a 16 × 16 matrix that does not change vector sizes."),
     antes='''
     def rnn(X, Wx, Wh, b):
         h, H = np.zeros((X.shape[0], Wh.shape[0])), []
         for t in range(X.shape[1]): h = np.tanh(X[:, t] @ Wx + h @ Wh + b); H.append(h)
         return np.stack(H, axis=1)
     _r = np.random.default_rng(0)
     X = _r.normal(size=(32, 40, 4)); Wx = _r.normal(0, .5, (4, 16)); orthogonal = np.linalg.qr(_r.normal(size=(16, 16)))[0]
     ''', visor={"eixos": {"x": L("instante", "instant"), "y": L("log₁₀ do gradiente", "log₁₀ of the gradient")}},
     prova='''
     def _volta(q):
         r = np.random.default_rng(1); W = r.normal(0, .4, (16, 16)); A = X[:, :5] * (1e-6 if q == 'peso' else 1.5); H = rnn(A, Wx, W, np.zeros(16)); g = np.ones((32, 16)); n = [4.]
         for t in range(4, 0, -1): g = (g * (1 - H[:, t] ** 2)) @ W.T; n.append(np.linalg.norm(g, axis=1).mean())
         return np.allclose(gradient_through_time(A, Wx, W, np.zeros(16)), n[::-1])
     ''', erradas=[("@ Wh.T", "@ Wh"), ("(g * (1 - H[:, t] ** 2))", "g"), ("H[:, t] ** 2", "H[:, t - 1] ** 2")]),
   codigo(L("Os portões da GRU", "The GRU's gates"), '''
     def sigmoid(z):
         return 1 / (1 + np.exp(-z))

     def gru_step(x, h, P):
         """«um passo. P traz os pesos (Wx, Wh, b) de cada parte: 'z', 'r' e 'n'|one step. P holds the weights (Wx, Wh, b) of each part: 'z', 'r' and 'n'»"""
         part = lambda k, memory: x @ P[k][0] + memory @ P[k][1] + P[k][2]
         z = sigmoid(part("z", h))                # «quanto trocar da memória|how much of the memory to replace»
         r = «=sigmoid(part("r", h))=»                # «quanto do passado olhar|how much of the past to look at»
         new = np.tanh(part("n", «=r * h=»))        # «a memória candidata|the candidate memory»
         return «=(1 - z) * h + z * new=»

     h = np.array([[0.9, -0.4]])
     for bias in (-6.0, 0.0, 6.0):
         P = make_weights(gate_bias=bias)
         print(f"«viés do portão|gate bias» {bias:+.0f}:", gru_step(np.array([[1.0, 0.0, 0.0]]), h, P).round(3))
     ''',
     [("_guarda()", L("Com o portão z fechado (z ≈ 0), a memória antiga precisa passar **intacta**: (1 − z) · h + z · nova. Alguns textos trocam z por 1 − z; aqui z é \"quanto trocar\".", "With gate z closed (z ≈ 0), the old memory must go through **intact**: (1 − z) · h + z · new. Some texts swap z and 1 − z; here z is \"how much to replace\".")),
      ("_reset()", L("Com o portão r fechado, a candidata tem de ignorar o passado: r multiplica h **antes** de entrar no cálculo da candidata.", "With gate r closed, the candidate must ignore the past: r multiplies h **before** entering the candidate's computation.")),
      ("_tudo()", L("Os casos extremos passam, mas um caso geral não. Confira se r usa os pesos \"r\" e a memória h inteira.", "The extreme cases pass but a general case does not. Check that r uses the \"r\" weights and the full memory h."))],
     L("O segredo está na última linha. Com z perto de 0, hₜ = hₜ₋₁, e a derivada é 1: o gradiente volta no tempo **sem encolher**. É o mesmo atalho residual da CNN, só que com uma torneira que a rede aprende a abrir e fechar. A LSTM usa a mesma ideia com uma memória separada.",
       "The secret is in the last line. With z near 0, hₜ = hₜ₋₁, and the derivative is 1: the gradient goes back in time **without shrinking**. It is the same residual shortcut as in the CNN, but with a tap the network learns to open and close. The LSTM uses the same idea with a separate memory."),
     [L("r se calcula igual a z, com os pesos \"r\".", "r is computed like z, with the \"r\" weights."), L("A candidata vê r * h em vez de h.", "The candidate sees r * h instead of h."), L("Mistura: (1 − z) * h + z * new.", "Blend: (1 − z) * h + z * new.")],
     licao=[p("A GRU tem dois portões, números entre 0 e 1 feitos com sigmoide. **z** decide quanto da memória trocar; **r** decide quanto do passado a memória candidata enxerga. A saída mistura as duas: (1 − z) · antiga + z · candidata. Exemplo: antiga 0,9, candidata −0,2 e z = 0,1 dão 0,81 − 0,02 = **0,79**.", "The GRU has two gates, numbers between 0 and 1 made with a sigmoid. **z** decides how much of the memory to replace; **r** decides how much of the past the candidate memory sees. The output blends the two: (1 − z) · old + z · candidate. Example: old 0.9, candidate −0.2 and z = 0.1 give 0.81 − 0.02 = **0.79**.")],
     pronto=L("`make_weights(gate_bias)`: pesos de uma GRU com 3 entradas e memória de 2, com o viés do portão z à sua escolha.", "`make_weights(gate_bias)`: weights for a GRU with 3 inputs and a memory of 2, with the bias of gate z of your choice."),
     antes='''
     def make_weights(gate_bias=0.0, reset_bias=0.0, seed=0, big=1.0):
         r = np.random.default_rng(seed); P = {k: [r.normal(0, big, (3, 2)), r.normal(0, big, (2, 2)), np.zeros(2)] for k in "zrn"}
         P["z"][2] = P["z"][2] + gate_bias; P["r"][2] = P["r"][2] + reset_bias; return P
     ''',
     prova='''
     _x, _h = np.random.default_rng(3).normal(size=(4, 3)), np.random.default_rng(4).normal(size=(4, 2))
     def _guarda(): return np.allclose(gru_step(_x, _h, make_weights(-60)), _h) and not np.allclose(gru_step(_x, _h, make_weights(60)), _h)
     def _reset(): P = make_weights(60, -60); return np.allclose(gru_step(_x, _h, P), gru_step(_x, _h * 0 + 5, P))
     def _tudo():
         P = make_weights(.3, -.2, 5); s = lambda q: 1 / (1 + np.exp(-q)); f = lambda k, m: _x @ P[k][0] + m @ P[k][1] + P[k][2]
         z, r = s(f("z", _h)), s(f("r", _h)); return np.allclose(gru_step(_x, _h, P), (1 - z) * _h + z * np.tanh(f("n", r * _h)))
     ''', erradas=[("(1 - z) * h + z * new", "z * h + (1 - z) * new"), ('part("n", r * h)', 'part("n", h)'), ('sigmoid(part("r", h))', 'sigmoid(part("z", h))')]),
   escolha(L("O treino de uma RNN corre bem por 400 passos. No 401, a perda salta de 0,8 para 35 e a norma do gradiente, que ficava em 2, bate 900. O que fazer primeiro?", "An RNN trains well for 400 steps. At 401, the loss jumps from 0.8 to 35 and the gradient norm, usually 2, hits 900. What should you do first?"),
     [(L("Cortar a norma do gradiente em 1: a direção fica, e só o tamanho do passo é limitado", "Clip the gradient norm at 1: the direction stays, and only the step's size is limited"), True, L("O salto é um penhasco na perda, comum em RNN. O corte protege o passo raro sem frear os outros 400.", "The jump is a cliff in the loss, common in RNNs. Clipping protects the rare step without slowing the other 400.")),
      (L("Trocar tanh por ReLU na memória: a derivada passa a ser 1 e o gradiente para de crescer", "Swap tanh for ReLU in the memory: the derivative becomes 1 and the gradient stops growing"), False, L("A derivada 1 tira o único freio que havia. Com Wh repetido, a memória e o gradiente ficam livres para explodir.", "Derivative 1 removes the only brake there was. With Wh repeated, memory and gradient become free to explode.")),
      (L("Aumentar o lote de 32 para 512: com mais exemplos, a média do gradiente nunca mais explode", "Raise the batch from 32 to 512: with more examples, the mean gradient never explodes again"), False, L("O lote reduz ruído, e a explosão vem do produto de matrizes no tempo. Uma sequência ruim ainda domina a média.", "The batch reduces noise, and the explosion comes from the product of matrices over time. One bad sequence still dominates the mean."))],
     L("Corta-se pela **norma global**: se ‖g‖ > c, multiplica-se tudo por c / ‖g‖. Cortar número por número também limita, mas muda a direção. O corte cura a explosão; para o gradiente que **some**, ele não faz nada.", "Clipping uses the **global norm**: if ‖g‖ > c, multiply everything by c / ‖g‖. Clipping number by number also limits, but changes the direction. Clipping cures explosion; for a **vanishing** gradient it does nothing."),
     [L("O problema é um passo raro e enorme, e não todos.", "The problem is one rare, huge step, not all of them."), L("Qual opção age só quando a norma passa do limite?", "Which option acts only when the norm goes over the limit?")]),
   codigo(L("Sozinho: lembrar a primeira nota depois de vinte", "On your own: remember the first note after twenty"), '''
     def clip(params, limit=1.0):
         """«corta a norma GLOBAL dos gradientes e devolve a norma original|clips the GLOBAL gradient norm and returns the original norm»"""
         #+ return ___
         norm = np.sqrt(sum((p.grad ** 2).sum() for p in params))  #!
         if norm > limit:  #!
             for p in params:  #!
                 p.grad = p.grad * (limit / norm)  #!
         return norm  #!

     class GRU:
         """x (B, T, 6) -> «logits (B, 6) da primeira nota, lidos da última memória|logits (B, 6) of the first note, read from the last memory»"""
         def __init__(self, n=16, seed=0):
             #+ ___
             #+ self.params = ___
             rng = np.random.default_rng(seed)  #!
             self.n = n  #!
             self.parts = [(param((6, n), 0.3, rng), param((n, n), 0.2, rng), Tensor(np.full(n, bias), True))  #!
                           for bias in (-2.0, 0.0, 0.0)]  #!
             self.out = param((n, 6), 0.1, rng)  #!
             self.params = [w for part in self.parts for w in part] + [self.out]  #!

         def __call__(self, x):
             #+ return ___
             Z, R, N = self.parts  #!
             h = Tensor(np.zeros((len(x), self.n)))  #!
             for t in range(x.shape[1]):  #!
                 xt = Tensor(x[:, t])  #!
                 z = (xt @ Z[0] + h @ Z[1] + Z[2]).sigmoid()  #!
                 r = (xt @ R[0] + h @ R[1] + R[2]).sigmoid()  #!
                 new = (xt @ N[0] + (r * h) @ N[1] + N[2]).tanh()  #!
                 h = (1 - z) * h + z * new  #!
             return h @ self.out  #!

     def train(model, steps=200, lr=0.02, seed=0):
         """«treina com melodies(32, rng) e devolve a lista de perdas|trains with melodies(32, rng) and returns the list of losses»"""
         #+ ___
         rng = np.random.default_rng(seed)  #!
         opt, history = AdamW(model.params, lr=lr), []  #!
         for _ in range(steps):  #!
             x, y = melodies(32, rng)  #!
             loss = cross_entropy(model(x), y)  #!
             opt.zero_grad()  #!
             loss.backward()  #!
             clip(model.params)  #!
             opt.step()  #!
             history.append(loss.item())  #!
         return history  #!

     model = GRU()
     history = train(model)
     print("GRU:", test(model), "   «acaso|chance»: 0.167")
     print("«RNN simples, seis sementes|simple RNN, six seeds»:", rnn_results)
     plotar(history, nome="GRU", tinta="ciano")
     ''',
     [("_clip()", L("O corte está errado. Junte **todos** os gradientes numa norma só, reduza todos pelo mesmo fator e só quando a norma passar do limite. Devolva a norma original.", "The clipping is wrong. Combine **all** gradients into one norm, scale them all by the same factor and only when the norm exceeds the limit. Return the original norm.")),
      ("GRU()(melodies(3, np.random.default_rng(0))[0]).data.shape == (3, 6)", L("Para 3 melodias, a rede precisa devolver (3, 6): seis logits por melodia, lidos da **última** memória.", "For 3 melodies the network must return (3, 6): six logits per melody, read from the **last** memory.")),
      ("_caminho()", L("Mudar a primeira nota não muda a saída, ou algum peso não recebe gradiente. A memória está passando de um passo para o outro?", "Changing the first note does not change the output, or some weight gets no gradient. Is the memory passed from one step to the next?")),
      ("len(history) >= 50 and test(model) >= .95", L("Ainda abaixo de 95%. Um truque clássico: comece o viés do portão z negativo (−2), para a memória nascer guardando.", "Still below 95%. A classic trick: start gate z's bias negative (−2), so the memory is born keeping things."))],
     L("Olhe os números da RNN simples: mesma tarefa, mesmos passos, mesmo corte. Em quatro sementes ela aprende, e em duas não. É uma loteria. A GRU com o portão nascendo fechado acertou nas seis sementes que medimos. E o portão sozinho não faz milagre: com viés 0, a mesma GRU ficou no acaso. O viés −2 é um truque real (na LSTM, o viés do portão de esquecimento começa em 1): a rede nasce lembrando e aprende o que esquecer.",
       "Look at the simple RNN's numbers: same task, same steps, same clipping. With four seeds it learns, and with two it does not. It is a lottery. The GRU whose gate is born closed got it right with all six seeds we measured. And the gate alone works no miracles: with bias 0, the same GRU stayed at chance. The −2 bias is a real trick (in the LSTM, the forget gate's bias starts at 1): the network is born remembering and learns what to forget."),
     [L("São três partes iguais (z, r, nova), cada uma com Wx, Wh e b.", "There are three equal parts (z, r, new), each with Wx, Wh and b."), L("É a etapa 3 com Tensor: use .sigmoid() e .tanh(), dentro do laço da etapa 1.", "It is stage 3 with Tensor: use .sigmoid() and .tanh(), inside the loop from stage 1."), L("O clip entra depois do backward e antes do opt.step().", "The clip goes after backward and before opt.step()."), L("Memória de 16, taxa 0,02 e 200 passos bastam se o viés do portão z começar em −2.", "A memory of 16, rate 0.02 and 200 steps are enough if gate z's bias starts at −2.")],
     licao=[p("Cada melodia tem 20 notas, de 6 tipos, e a resposta é a **primeira**. Escreva o corte, a rede e o treino. O que se cobra: `clip` com norma global (devolvendo a norma original) e pelo menos **95%** em 400 melodias novas. O portão não acerta sozinho: pense em como a memória deve nascer.", "Each melody has 20 notes, of 6 kinds, and the answer is the **first** one. Write the clipping, the network and the training. What is required: `clip` with the global norm (returning the original norm) and at least **95%** on 400 new melodies. The gate does not do it alone: think about how the memory should be born.")],
     pronto=L("`melodies(n, rng)` → x (n, 20, 6) em one-hot e y, a primeira nota; `test(model)`; `Tensor`, `param`, `AdamW`, `cross_entropy`; `rnn_results`: o acerto de uma RNN simples com número parecido de pesos (1.148; a GRU de 16 tem 1.200), treinada igual com seis sementes.", "`melodies(n, rng)` → x (n, 20, 6) one-hot and y, the first note; `test(model)`; `Tensor`, `param`, `AdamW`, `cross_entropy`; `rnn_results`: the accuracy of a simple RNN with a similar number of weights (1,148; the GRU of 16 has 1,200), trained the same way with six seeds."),
     sozinho=True, visor={"eixos": {"x": L("passo", "step"), "y": L("perda", "loss")}},
     antes='''
     import synapse
     from synapse import Tensor, param, AdamW, cross_entropy, no_grad
     def melodies(n, rng, T=20): k = rng.integers(0, 6, (n, T)); return np.eye(6)[k], k[:, 0]
     def test(m):
         x, y = melodies(400, np.random.default_rng(99))
         with no_grad(): return round(float((m(x).data.argmax(axis=1) == y).mean()), 3)
     rnn_results = [0.347, 0.97, 1.0, 0.557, 0.993, 1.0]
     ''',
     prova='''
     def _clip():
         a, b = Tensor(np.zeros(2), True), Tensor(np.zeros((1, 2)), True); a.grad, b.grad = np.array([3., 0]), np.array([[0, 4.]]); n = clip([a, b], 1.0)
         ok = np.isclose(n, 5) and np.allclose(a.grad, [.6, 0]) and np.allclose(b.grad, [[0, .8]]); a.grad, b.grad = np.array([.3, 0]), np.array([[0, .4]]); clip([a, b], 1.0)
         return ok and np.allclose(a.grad, [.3, 0]) and np.allclose(b.grad, [[0, .4]])
     def _caminho():
         m = GRU(); x, y = melodies(8, np.random.default_rng(1)); z = x.copy(); z[:, 0] = np.roll(z[:, 0], 1, axis=1)
         if np.allclose(m(x).data, m(z).data, atol=1e-12): return False
         cross_entropy(m(x), y).backward(); return all(w.grad is not None and np.any(w.grad) for w in m.params)
     ''', erradas=[("sum((p.grad ** 2).sum() for p in params)", "(params[0].grad ** 2).sum()"), ("h = (1 - z) * h + z * new", "h = new"), ("(r * h) @ N[1]", "h @ (N[1] * 0)"), ("(-2.0, 0.0, 0.0)", "(3.0, 0.0, 0.0)")])],
  L("Voltar no tempo multiplica T vezes: some ou explode. **Portões** criam um caminho de derivada 1; **cortar a norma global** segura a explosão. São remédios diferentes.", "Going back in time multiplies T times: it vanishes or explodes. **Gates** create a path with derivative 1; **clipping the global norm** holds the explosion. They are different remedies."),
  [L("No PyTorch é `nn.GRU`. Ao comparar, cuidado: lá o z faz o papel contrário, hₜ = (1 − z) · nova + z · hₜ₋₁, e o r é aplicado **depois** da matriz, em r · (h·Wh + b). Para nascer guardando, o viés de z lá seria positivo.", "In PyTorch this is `nn.GRU`. Careful when comparing: there z plays the opposite role, hₜ = (1 − z) · new + z · hₜ₋₁, and r is applied **after** the matrix, as r · (h·Wh + b). To be born keeping things, z's bias would be positive there."),
   L("Hoje texto é quase todo Transformer, mas GRU e LSTM seguem em sensores, áudio em aparelhos pequenos e séries curtas: a memória é de tamanho fixo e cada passo custa o mesmo.", "Today text is almost all Transformers, but GRUs and LSTMs live on in sensors, audio on small devices and short series: the memory has a fixed size and each step costs the same."),
   L("Limite: a GRU guarda uma nota por 20 passos. Com 40 passos, a mesma receita já falha em parte das sementes, e mil notas não cabem em 16 números. É o gargalo que a próxima oficina resolve.", "Limit: the GRU keeps one note for 20 steps. At 40 steps the same recipe already fails with some seeds, and a thousand notes do not fit in 16 numbers. That is the bottleneck the next workshop solves.")],
  ["https://arxiv.org/abs/1406.1078", "https://arxiv.org/abs/1211.5063"])
