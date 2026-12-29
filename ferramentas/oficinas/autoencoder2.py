"""Oficina 18 (mundo 15): autoencoder denoising, contrativo, empilhado e profundo, e onde cada um é usado."""
from oficinas.base import *  # noqa: F403

DIG = '''
import synapse
from synapse import Tensor, param, AdamW, no_grad
_X, _y = digitos(); _o = np.random.default_rng(0).permutation(len(_X))
Xtr, Xva = _X[_o][:1200].reshape(-1, 64), _X[_o][1200:1500].reshape(-1, 64)
def mse(a, b):
    d = a - b; return (d * d).mean()
class AE:
    """d -> k -> d, «código sigmoide e saída sigmoide (pixels de 0 a 1)|sigmoid code and sigmoid output (pixels from 0 to 1)»"""
    def __init__(self, d, k, seed=0):
        r = np.random.default_rng(seed); self.params = [param((d, k), rng=r), Tensor(np.zeros(k), True), param((k, d), (1 / k) ** .5, r), Tensor(np.zeros(d), True)]
    def encode(self, x): return ((x if isinstance(x, Tensor) else Tensor(x)) @ self.params[0] + self.params[1]).sigmoid()
    def decode(self, h): return (h @ self.params[2] + self.params[3]).sigmoid()
    def __call__(self, x): return self.decode(self.encode(x))
def error(f, X, Y=None):
    with no_grad(): return float(((np.asarray(getattr(f(X), "data", f(X))) - (X if Y is None else Y)) ** 2).mean())
'''

O = oficina("autoencoder2", 15, "filtro", L("Autoencoder denoising, contrativo e empilhado", "Denoising, contractive and stacked autoencoders"),
  L("Ensinar a limpar ruído, punir a sensibilidade com o Jacobiano, empilhar camada a camada como em 2006 e 2007 e escolher a aplicação certa: compressão, limpeza, pré-treino ou anomalia.", "Teaching it to clean noise, penalising sensitivity with the Jacobian, stacking layer by layer as in 2006 and 2007 and choosing the right application: compression, cleaning, pretraining or anomaly detection."),
  "hana", 75,
  L("As fotos antigas do arquivo do laboratório estão cheias de chuvisco. A Profa. Hana tem uma ideia: \"Em vez de pedir à rede que copie a foto, vamos dar a ela a foto **suja** e cobrar a foto **limpa**. Para acertar, ela vai ter de aprender como uma etiqueta de verdade é.\"",
    "The old photos in the lab's archive are full of speckle. Prof. Hana has an idea: \"Instead of asking the network to copy the photo, let us give it the **dirty** photo and demand the **clean** one. To get it right, it will have to learn what a real tag looks like.\""),
  [p("**Denoising.** Corrompa a entrada (ruído gaussiano, pixels apagados) e cobre a original: a perda é ‖x − g(f(x̃))‖², com x̃ a versão suja. Copiar deixa de funcionar, porque o ruído não está na resposta. A rede aprende a puxar cada imagem para perto das imagens que ela já viu: é essa a estrutura que interessa.",
     "**Denoising.** Corrupt the input (Gaussian noise, erased pixels) and demand the original: the loss is ‖x − g(f(x̃))‖², with x̃ the dirty version. Copying stops working, because the noise is not in the answer. The network learns to pull each image towards the images it has seen: that is the structure that matters."),
   p("**Contrativo.** Outra forma de impedir a cópia: punir o quanto o código muda quando a entrada muda um pouquinho. Essa sensibilidade é o Jacobiano J = ∂h/∂x, e a penalidade é λ‖J‖². Para um código sigmoide h = σ(Wᵀx + b), a derivada de hⱼ em relação a xᵢ é hⱼ(1 − hⱼ) · Wᵢⱼ, então **‖J‖² = Σⱼ (hⱼ(1 − hⱼ))² · Σᵢ Wᵢⱼ²**, sem precisar montar a matriz.",
     "**Contractive.** Another way to prevent copying: penalise how much the code changes when the input changes a tiny bit. That sensitivity is the Jacobian J = ∂h/∂x, and the penalty is λ‖J‖². For a sigmoid code h = σ(Wᵀx + b), the derivative of hⱼ with respect to xᵢ is hⱼ(1 − hⱼ) · Wᵢⱼ, so **‖J‖² = Σⱼ (hⱼ(1 − hⱼ))² · Σᵢ Wᵢⱼ²**, without building the matrix."),
   p("**Exemplo resolvido.** Duas unidades com h = (0,5; 0,9) e colunas de W com Σᵢ Wᵢⱼ² = (2; 4): (0,25)² · 2 + (0,09)² · 4 = 0,125 + 0,0324 = **0,157**. Repare que a unidade quase saturada (0,9) quase não conta: código saturado não muda com a entrada.",
     "**Worked example.** Two units with h = (0.5; 0.9) and columns of W with Σᵢ Wᵢⱼ² = (2; 4): (0.25)² · 2 + (0.09)² · 4 = 0.125 + 0.0324 = **0.157**. Notice that the nearly saturated unit (0.9) barely counts: a saturated code does not change with the input."),
   p("**Empilhado e profundo.** Em meados dos anos 2000, redes fundas com sigmoide não treinavam do começo. A saída foi o **pré-treino camada a camada** (com máquinas de Boltzmann restritas em Hinton e Salakhutdinov, 2006, e com autoencoders em Bengio e colegas, 2007): treina-se um autoencoder raso, usa-se o código dele como entrada do próximo, e assim por diante; no fim, empilham-se os codificadores (e os decodificadores, ao contrário) e ajusta-se tudo junto. Com ReLU, boa inicialização e Adam, isso deixou de ser necessário, mas a ideia de pré-treinar sem rótulo voltou forte, por exemplo nos masked autoencoders.",
     "**Stacked and deep.** In the mid-2000s, deep sigmoid networks did not train from scratch. The way out was **layer-by-layer pretraining** (with restricted Boltzmann machines in Hinton and Salakhutdinov, 2006, and with autoencoders in Bengio and colleagues, 2007): train a shallow autoencoder, use its code as input to the next one, and so on; at the end, stack the encoders (and the decoders, in reverse) and fine-tune everything together. With ReLU, good initialisation and Adam, this stopped being necessary, but the idea of pretraining without labels came back strong, for example in masked autoencoders.")],
  [termo(L("Corrupção", "Corruption"), L("O estrago feito de propósito na entrada: ruído gaussiano, pixels zerados, pedaços tapados.", "The damage done on purpose to the input: Gaussian noise, zeroed pixels, covered patches.")),
   termo(L("Jacobiano", "Jacobian"), L("A matriz das derivadas de cada saída em relação a cada entrada. Mede a sensibilidade.", "The matrix of derivatives of each output with respect to each input. It measures sensitivity.")),
   termo(L("Pré-treino guloso", "Greedy pretraining"), L("Treinar uma camada por vez, cada uma sobre o código da anterior, sem olhar as camadas seguintes.", "Training one layer at a time, each on the previous one's code, without looking at the following layers."))],
  [codigo(L("Sujar a entrada, cobrar a limpa", "Dirty input, clean target"), '''
     def corrupt(X, sigma, rng):
         """«ruído gaussiano, com os pixels mantidos entre 0 e 1|Gaussian noise, with pixels kept between 0 and 1»"""
         return np.clip(X + rng.normal(0, sigma, X.shape), 0, 1)

     def train(model, X, steps=500, noise=0.0, lr=0.01, seed=0):
         r, opt = np.random.default_rng(seed), AdamW(model.params, lr=lr)
         for _ in range(steps):
             xb = X[r.integers(0, len(X), 64)]
             x_in = «=corrupt(xb, noise, r) if noise else xb=»
             loss = mse(model(x_in), «=xb=»)
             opt.zero_grad(); loss.backward(); opt.step()
         return model

     dirty = corrupt(Xva, 0.3, np.random.default_rng(7))
     plain = train(AE(64, 32), Xtr)
     denoiser = train(AE(64, 32), Xtr, noise=0.3)
     print(f"«suja, sem tratar|dirty, untreated»:       {np.mean((dirty - Xva) ** 2):.4f}")
     print(f"«autoencoder comum|plain autoencoder»:     {error(plain, dirty, Xva):.4f}")
     print(f"«autoencoder denoising|denoising autoencoder»: {error(denoiser, dirty, Xva):.4f}")
     with no_grad():
         imagem([Xva[3].reshape(8, 8), dirty[3].reshape(8, 8), plain(dirty[3:4]).data.reshape(8, 8), denoiser(dirty[3:4]).data.reshape(8, 8)],
                ["«limpa|clean»", "«suja|dirty»", "«comum|plain»", "denoising"])
     ''',
     [("_entrada_suja()", L("Com `noise` > 0, a rede precisa **receber** a versão suja do lote, sorteada a cada passo com `corrupt`.", "With `noise` > 0, the network must **receive** the dirty version of the batch, drawn at each step with `corrupt`.")),
      ("_alvo_limpo()", L("O alvo da perda é a imagem **limpa**. Se o alvo for a suja, a rede aprende a reproduzir o ruído.", "The loss target is the **clean** image. If the target is the dirty one, the network learns to reproduce the noise.")),
      ("error(denoiser, dirty, Xva) < error(plain, dirty, Xva) and error(denoiser, dirty, Xva) < .6 * np.mean((dirty - Xva) ** 2)", L("O denoising deveria limpar mais que o autoencoder comum e tirar pelo menos 40% do erro da foto suja.", "The denoiser should clean more than the plain autoencoder and remove at least 40% of the dirty photo's error."))],
     L("O autoencoder comum já tira parte do chuvisco, porque o gargalo de 32 não tem lugar para tudo; o denoising tira mais, porque foi treinado exatamente para isso. Repare no preço: nas fotos limpas, ele reconstrói pior que o comum (0,016 contra 0,010). Ele aprendeu a desconfiar dos detalhes finos.",
       "The plain autoencoder already removes part of the speckle, because the 32-unit bottleneck has no room for everything; the denoiser removes more, because it was trained precisely for that. Notice the price: on clean photos, it rebuilds worse than the plain one (0.016 against 0.010). It learned to distrust fine details."),
     [L("Sem ruído, a entrada é o próprio lote.", "Without noise, the input is the batch itself."), L("x_in = corrupt(xb, noise, r) if noise else xb", "x_in = corrupt(xb, noise, r) if noise else xb"), L("O alvo é xb, sempre.", "The target is xb, always.")],
     licao=[p("Complete o laço de treino: com `noise` > 0, a rede recebe o lote sujo, sorteado de novo a cada passo, e é cobrada pelo lote limpo. Compare um autoencoder comum e um denoising nas mesmas fotos sujas.", "Complete the training loop: with `noise` > 0, the network receives the dirty batch, drawn again at every step, and is graded on the clean batch. Compare a plain autoencoder and a denoiser on the same dirty photos.")],
     dados=["digitos"], pronto=L("`Xtr` (1200, 64), `Xva` (300, 64); `AE(d, k)` com código e saída sigmoides; `mse(a, b)`; `error(f, X, Y)`, o erro de f(X) contra Y (contra X, se Y faltar).", "`Xtr` (1200, 64), `Xva` (300, 64); `AE(d, k)` with sigmoid code and output; `mse(a, b)`; `error(f, X, Y)`, the error of f(X) against Y (against X, if Y is missing)."),
     antes=DIG, prova='''
     class _Espia(AE):
         def __init__(self): super().__init__(64, 4); self.viu = []
         def __call__(self, x): self.viu.append(np.asarray(x.data if isinstance(x, Tensor) else x).copy()); return super().__call__(x)
     def _entrada_suja():
         e = _Espia(); train(e, Xtr, steps=3, noise=.3); f = _Espia(); train(f, Xtr, steps=2)
         return len(e.viu) >= 3 and all(np.abs(v - np.clip(v, 0, 1)).max() == 0 for v in e.viu) and len({round(float(v.sum()), 6) for v in e.viu}) == 3 and not any(np.isin(v, Xtr).all() for v in e.viu[:1])
     def _alvo_limpo():
         a = train(AE(64, 32, seed=3), Xtr, steps=300, noise=.3); d = corrupt(Xva, .3, np.random.default_rng(2)); return error(a, d, Xva) < error(a, d, d)
     ''', erradas=[("loss = mse(model(x_in), xb)", "loss = mse(model(x_in), x_in)"), ("x_in = corrupt(xb, noise, r) if noise else xb", "x_in = xb")]),
   codigo(L("A penalidade do Jacobiano", "The Jacobian penalty"), '''
     def jacobian_norm(W, h):
         """‖∂h/∂x‖² «para h = sigmoide(x @ W + b), na média do lote; W (d, k), h (B, k), ambos Tensor|for h = sigmoid(x @ W + b), averaged over the batch; W (d, k), h (B, k), both Tensor»"""
         slope = «=(h * (1 - h)) ** 2=»               # (B, k)
         column = «=(W * W).sum(axis=0)=»             # (k,)
         return (slope * column).sum(axis=1).mean()

     def train_cae(model, X, lam, steps=500, seed=0):
         r, opt = np.random.default_rng(seed), AdamW(model.params, lr=0.01)
         for _ in range(steps):
             xb = X[r.integers(0, len(X), 64)]
             h = model.encode(xb)
             loss = mse(model.decode(h), xb) + «=lam * jacobian_norm(model.params[0], h)=»
             opt.zero_grad(); loss.backward(); opt.step()
         return model

     def sensitivity(model, X, eps=0.01, seed=0):
         """«quanto o código anda quando cada dígito é empurrado eps numa direção aleatória|how far the code moves when each digit is nudged eps in a random direction»"""
         d = np.random.default_rng(seed).normal(size=X.shape)
         d = eps * d / np.linalg.norm(d, axis=1, keepdims=True)
         with no_grad():
             return float(np.linalg.norm(model.encode(X + d).data - model.encode(X).data, axis=1).mean() / eps)

     for lam in (0.0, 0.003, 0.03):
         m = train_cae(AE(64, 32), Xtr, lam)
         print(f"λ = {lam:<6} «erro|error» {error(m, Xva):.4f}   «sensibilidade do código|code sensitivity» {sensitivity(m, Xva):.2f}")
     ''',
     [("_formula()", L("A conta não bate com o Jacobiano montado à mão. A derivada de hⱼ em xᵢ é hⱼ(1 − hⱼ)Wᵢⱼ: ao quadrado e somada em i, fica (hⱼ(1 − hⱼ))² vezes a soma de Wᵢⱼ² na **coluna** j (eixo 0).", "The computation does not match the Jacobian built by hand. The derivative of hⱼ in xᵢ is hⱼ(1 − hⱼ)Wᵢⱼ: squared and summed over i, it becomes (hⱼ(1 − hⱼ))² times the sum of Wᵢⱼ² down **column** j (axis 0).")),
      ("_exemplo()", L("O exemplo do guia (h = 0,5 e 0,9; colunas com 2 e 4) deveria dar 0,157.", "The guide's example (h = 0.5 and 0.9; columns with 2 and 4) should give 0.157.")),
      ("_gradiente()", L("O valor está certo, mas o gradiente não volta até W: mantenha a conta em Tensor, sem `.data`.", "The value is right, but the gradient does not flow back to W: keep the computation in Tensor, with no `.data`.")),
      ("_contrai()", L("Com λ > 0 a sensibilidade do código deveria cair bastante. A penalidade precisa entrar na perda do treino.", "With λ > 0 the code's sensitivity should drop a lot. The penalty must enter the training loss."))],
     L("Com λ crescendo, o código fica cada vez menos sensível a empurrões aleatórios, e o erro de reconstrução sobe. A reconstrução puxa no sentido contrário: ela só deixa o código sensível nas direções em que os dígitos de verdade variam. O resultado é um código que acompanha a forma do dígito e ignora o resto. Com λ grande demais, o código congela e a rede devolve sempre um dígito médio.",
       "As λ grows, the code becomes less and less sensitive to random nudges, and the reconstruction error rises. Reconstruction pulls the other way: it only lets the code be sensitive in the directions in which real digits vary. The result is a code that follows the digit's shape and ignores the rest. With λ too large, the code freezes and the network always returns an average digit."),
     [L("A derivada da sigmoide é h(1 − h).", "The sigmoid's derivative is h(1 − h)."), L("A soma de W² vai pelo eixo das entradas, o 0: uma soma por unidade do código.", "The sum of W² runs along the input axis, 0: one sum per code unit."), L("(h * (1 - h)) ** 2 e (W * W).sum(axis=0)", "(h * (1 - h)) ** 2 and (W * W).sum(axis=0)")],
     licao=[p("Escreva a norma do Jacobiano do guia como conta de Tensor, ponha na perda com peso λ e meça o efeito: a sensibilidade do código (quanto ele anda quando a imagem é empurrada de leve) e o erro de reconstrução, para três valores de λ.", "Write the guide's Jacobian norm as a Tensor computation, put it into the loss with weight λ and measure the effect: the code's sensitivity (how far it moves when the image is nudged slightly) and the reconstruction error, for three values of λ.")],
     dados=["digitos"], pronto=L("`AE(d, k)` com `.encode` (sigmoide) e `.decode`; `mse`, `error`, `Xtr`, `Xva`.", "`AE(d, k)` with `.encode` (sigmoid) and `.decode`; `mse`, `error`, `Xtr`, `Xva`."),
     antes=DIG, prova='''
     def _jac_mao(W, b, x):
         h = 1 / (1 + np.exp(-(x @ W + b))); J = (h * (1 - h))[:, None, :] * W[None]; return (J ** 2).sum(axis=(1, 2)).mean()
     def _formula():
         r = np.random.default_rng(1); W, b, x = r.normal(size=(5, 3)), r.normal(size=3), r.normal(size=(4, 5)); h = 1 / (1 + np.exp(-(x @ W + b)))
         return np.isclose(jacobian_norm(Tensor(W), Tensor(h)).item(), _jac_mao(W, b, x))
     def _exemplo():
         W = np.array([[1, 2], [1, 0], [0, 0]], float); return np.isclose(jacobian_norm(Tensor(W), Tensor(np.array([[.5, .9]]))).item(), .1574)
     def _gradiente():
         W = Tensor(np.random.default_rng(2).normal(size=(4, 3)), True); h = Tensor(np.full((2, 3), .3)); jacobian_norm(W, h).backward()
         return W.grad is not None and np.allclose(W.grad, 2 * W.data * (.21 ** 2))
     def _contrai():
         a, c = train_cae(AE(64, 32, 5), Xtr, 0.0, 250), train_cae(AE(64, 32, 5), Xtr, .03, 250); return sensitivity(c, Xva) < sensitivity(a, Xva) / 3
     ''', erradas=[("(W * W).sum(axis=0)", "(W * W).sum(axis=1)"), ("(h * (1 - h)) ** 2", "h * (1 - h)"), ("lam * jacobian_norm(model.params[0], h)", "lam * 0")]),
   codigo(L("Empilhar camada a camada", "Stacking layer by layer"), '''
     def train_layer(X, k, steps=300, seed=0):
         """«um autoencoder raso d -> k treinado em X|a shallow d -> k autoencoder trained on X»"""
         r, ae = np.random.default_rng(seed), AE(X.shape[1], k, seed)
         opt = AdamW(ae.params, lr=0.01)
         for _ in range(steps):
             xb = X[r.integers(0, len(X), 64)]
             loss = mse(ae(xb), xb); opt.zero_grad(); loss.backward(); opt.step()
         return ae

     def greedy(X, sizes):
         """«pré-treino guloso: cada camada aprende a reconstruir o código da anterior|greedy pretraining: each layer learns to rebuild the previous one's code»"""
         layers, H = [], X
         for k in sizes:
             ae = «=train_layer(H, k)=»
             layers.append(ae)
             with no_grad():
                 H = «=ae.encode(H).data=»
         return layers

     def deep_encode(layers, x):
         for ae in layers:
             x = ae.encode(x)
         return x

     def deep_decode(layers, h):
         for ae in «=layers[::-1]=»:
             h = ae.decode(h)
         return h

     layers = greedy(Xtr, [32, 16])
     stack = lambda x: deep_decode(layers, deep_encode(layers, x))
     print("«formas|shapes»:", [ae.params[0].shape for ae in layers], " «código final|final code»:", deep_encode(layers, Xva[:2]).shape)
     print(f"«erro da pilha 64→32→16→32→64|stack error 64→32→16→32→64»: {error(stack, Xva):.4f}   «só a primeira camada|first layer only»: {error(layers[0], Xva):.4f}")
     ''',
     [("[ae.params[0].shape for ae in greedy(Xtr[:200], [12, 5])] == [(64, 12), (12, 5)]", L("A segunda camada deve receber o **código** da primeira (12 números), e não os 64 pixels.", "The second layer must receive the first one's **code** (12 numbers), not the 64 pixels.")),
      ("_codigo_da_anterior()", L("Cada camada precisa ser treinada sobre o código da anterior, calculado com `ae.encode`.", "Each layer must be trained on the previous one's code, computed with `ae.encode`.")),
      ("_volta()", L("Na volta, os decodificadores vêm na ordem **inversa**: primeiro o da última camada.", "On the way back, the decoders come in **reverse** order: the last layer's first.")),
      ("error(stack, Xva) < .06", L("A pilha reconstrói mal demais (erro acima de 0,06). Confira as duas ordens, na ida e na volta.", "The stack rebuilds too poorly (error above 0.06). Check both orders, forward and back."))],
     L("A pilha guarda cada dígito em 16 números, com erro maior que o de uma camada só, porque cada etapa perde um pouco e ninguém corrigiu as perdas em conjunto. Naquela época, o passo seguinte era o ajuste fino: juntar tudo e treinar a pilha inteira de ponta a ponta, partindo desses pesos. Hoje, com ReLU, inicialização de He e Adam, uma rede funda assim treina direto do zero, e o pré-treino guloso virou história. O que ficou foi a ideia: aprender sem rótulo primeiro, ajustar depois.",
       "The stack stores each digit in 16 numbers, with a larger error than a single layer, because each stage loses a little and nobody corrected the losses together. Back then, the next step was fine-tuning: put everything together and train the whole stack end to end, starting from these weights. Today, with ReLU, He initialisation and Adam, a deep network like this trains straight from scratch, and greedy pretraining became history. What stayed was the idea: learn without labels first, fine-tune later."),
     [L("A primeira camada treina em X; a segunda, no código da primeira.", "The first layer trains on X; the second, on the first one's code."), L("H = ae.encode(H).data, dentro de no_grad.", "H = ae.encode(H).data, inside no_grad."), L("layers[::-1] percorre de trás para a frente.", "layers[::-1] walks from back to front.")],
     licao=[p("Monte o pré-treino guloso: treine um autoencoder raso nos pixels, use o código dele como dados do próximo, e empilhe. Na ida, os codificadores em ordem; na volta, os decodificadores ao contrário.", "Build greedy pretraining: train a shallow autoencoder on the pixels, use its code as data for the next one, and stack. Going forward, the encoders in order; coming back, the decoders in reverse.")],
     dados=["digitos"], pronto=L("`AE(d, k)` com `.encode` e `.decode`; `mse`, `error(f, X)`, `Xtr`, `Xva`.", "`AE(d, k)` with `.encode` and `.decode`; `mse`, `error(f, X)`, `Xtr`, `Xva`."),
     antes=DIG, prova='''
     _vistos = []
     _tl = train_layer
     def train_layer(X, k, steps=300, seed=0):
         _vistos.append(np.asarray(X).copy()); return _tl(X, k, 80, seed)
     def _codigo_da_anterior():
         _vistos.clear(); L = greedy(Xtr[:100], [6, 3])
         with no_grad(): c = L[0].encode(Xtr[:100]).data
         return len(_vistos) == 2 and np.allclose(_vistos[0], Xtr[:100]) and np.allclose(_vistos[1], c)
     def _volta():
         a, b = AE(64, 6, 1), AE(6, 3, 2); h = Tensor(np.full((2, 3), .4)); return np.allclose(deep_decode([a, b], h).data, a.decode(b.decode(h)).data)
     ''', erradas=[("H = ae.encode(H).data", "H = H"), ("for ae in layers[::-1]:", "for ae in layers:"), ("ae = train_layer(H, k)", "ae = train_layer(X, k)")]),
   escolha(L("Uma fábrica de placas tem 50 mil fotos de placas boas e 30 fotos de placas com defeito, e quer um alarme para defeitos de tipos que ninguém viu ainda. Que uso de autoencoder faz sentido?", "A circuit-board factory has 50,000 photos of good boards and 30 photos of defective ones, and wants an alarm for defects of kinds nobody has seen yet. Which use of an autoencoder makes sense?"),
     [(L("Treinar um classificador com as 30 fotos de defeito e as boas, usando o código de um autoencoder sobrecompleto, que guarda todos os detalhes de cada placa", "Train a classifier on the 30 defect photos and the good ones, using the code of an overcomplete autoencoder, which keeps every detail of each board"), False, L("30 exemplos não cobrem defeitos novos, e um código que guarda tudo não destaca o que é estranho. O classificador aprende só os 30 defeitos conhecidos.", "30 examples do not cover new defects, and a code that keeps everything does not highlight what is odd. The classifier learns only the 30 known defects.")),
      (L("Treinar um autoencoder com um gargalo só nas placas boas e disparar o alarme quando o erro de reconstrução passa de um limiar escolhido nas boas", "Train a bottleneck autoencoder on the good boards only and raise the alarm when the reconstruction error passes a threshold chosen on good boards"), True, L("A rede aprende só o normal; o que ela não sabe refazer, inclusive defeitos nunca vistos, tem erro alto. As 30 fotos ficam para conferir se o alarme pega defeitos de verdade.", "The network learns only what is normal; what it cannot rebuild, including never-seen defects, has a high error. The 30 photos are kept to check that the alarm catches real defects.")),
      (L("Usar um autoencoder denoising para limpar as fotos dos defeitos antes de mostrar às pessoas da inspeção, que então decidem uma por uma", "Use a denoising autoencoder to clean up the defect photos before showing them to the quality inspection staff, who then decide on each board one by one"), False, L("Limpar pode até apagar o defeito, que para a rede parece ruído. E não cria alarme nenhum: só move o trabalho para as pessoas.", "Cleaning might even erase the defect, which to the network looks like noise. And it creates no alarm at all: it just moves the work to people."))],
     L("Muitos exemplos normais e quase nenhum anormal é o cenário clássico de detecção de anomalia por reconstrução. O limiar sai das placas boas (por exemplo, o percentil 99 do erro), e os poucos defeitos servem de teste, não de treino. Na oficina de detecção de intrusão você faz isso com tráfego de rede.",
       "Many normal examples and almost no abnormal ones is the classic setting for anomaly detection by reconstruction. The threshold comes from the good boards (for example, the 99th percentile of the error), and the few defects serve as a test, not as training. In the intrusion detection workshop you do this with network traffic."),
     [L("Quantos exemplos de cada tipo existem, e o que precisa ser pego?", "How many examples of each kind exist, and what must be caught?"), L("Uma rede que só viu placas boas reconstrói bem o quê?", "A network that has only seen good boards rebuilds what well?")]),
   codigo(L("Sozinho: o limpador de fotos do Fashion-MNIST", "On your own: the Fashion-MNIST photo cleaner"), '''
     def build_denoiser(Ftr, sigma=0.3, seed=0):
         """«treina só com as roupas limpas de Ftr (sujando-as você mesmo) e devolve f: fotos sujas (N, 196) -> limpas|trains only on the clean garments in Ftr (dirtying them yourself) and returns f: dirty photos (N, 196) -> clean»"""
         #+ ___
         #+ return ___
         r = np.random.default_rng(seed)  #!
         ae = AE(196, 32, seed)  #!
         opt = AdamW(ae.params, lr=0.005)  #!
         for _ in range(400):  #!
             xb = Ftr[r.integers(0, len(Ftr), 64)]  #!
             loss = mse(ae(np.clip(xb + r.normal(0, sigma, xb.shape), 0, 1)), xb)  #!
             opt.zero_grad(); loss.backward(); opt.step()  #!
         return lambda X: ae(X).data  #!

     clean = build_denoiser(Ftr)
     before = np.mean((dirty - Fva) ** 2)
     after = np.mean((clean(dirty) - Fva) ** 2)
     print(f"«suja|dirty» {before:.4f}  ->  «limpa|cleaned» {after:.4f}   ({1 - after / before:.0%} «a menos|less»)")
     imagem([Fva[i].reshape(14, 14) for i in range(3)] + [dirty[i].reshape(14, 14) for i in range(3)] + [clean(dirty[:3])[i].reshape(14, 14) for i in range(3)])
     ''',
     [("np.shape(clean(dirty[:4])) == (4, 196)", L("`build_denoiser` deve devolver uma função que recebe (N, 196) e devolve (N, 196).", "`build_denoiser` must return a function that takes (N, 196) and returns (N, 196).")),
      ("_so_treino()", L("O limpador usou as fotos de validação. Ele só pode aprender com `Ftr`, sujando as fotos você mesmo.", "The cleaner used the validation photos. It may only learn from `Ftr`, dirtying the photos yourself.")),
      ("after <= .55 * before", L("O limpador tirou menos de 45% do erro. Treine com entrada suja e alvo limpo, com o mesmo nível de ruído (σ = 0,3).", "The cleaner removed less than 45% of the error. Train with dirty input and clean target, at the same noise level (σ = 0.3).")),
      ("_nao_inventa()", L("Numa foto limpa, o limpador estragou demais (erro acima de 0,03). Um bom limpador quase não mexe no que já está limpo.", "On a clean photo, the cleaner spoiled too much (error above 0.03). A good cleaner barely touches what is already clean.")),
      ("_outro_ruido()", L("Com outra semente e outro sorteio de ruído, o limpador não tirou 40% do erro. Ele precisa funcionar com qualquer chuvisco desse nível.", "With another seed and another noise draw, the cleaner did not remove 40% of the error. It must work with any speckle at this level."))],
     L("Sem nunca ter visto uma foto suja de verdade, só as que ele mesmo sujou, o limpador tira mais da metade do erro. O mesmo princípio está por trás de limpadores de áudio e de imagens médicas, e é a peça central dos modelos de difusão da oficina do ruído: lá, a rede aprende a tirar ruído em muitos níveis, e gerar uma imagem é limpar o ruído puro, passo a passo. Limite: ele aprende o ruído que você simulou. Se o chuvisco de verdade tiver outro jeito (manchas, borrão), o limpador precisa ver esse jeito no treino.",
       "Without ever seeing a real dirty photo, only the ones it dirtied itself, the cleaner removes more than half of the error. The same principle is behind audio and medical-image cleaners, and it is the core of the diffusion models from the noise workshop: there, the network learns to remove noise at many levels, and generating an image is cleaning pure noise, step by step. Limit: it learns the noise you simulated. If the real speckle has another shape (blotches, blur), the cleaner needs to see that shape in training."),
     [L("É a etapa 1 com fotos de 196 pixels.", "It is stage 1 with 196-pixel photos."), L("Um código de 32 e 400 passos com taxa 0,005 bastam.", "A 32-unit code and 400 steps with rate 0.005 are enough."), L("Devolva lambda X: ae(X).data.", "Return lambda X: ae(X).data.")],
     licao=[p("Escreva `build_denoiser`: ele recebe só as roupas limpas de treino e devolve uma função que limpa fotos sujas. O que se cobra: tirar pelo menos **45%** do erro das fotos de validação sujas com σ = 0,3, não estragar fotos limpas, não usar a validação e funcionar com outro sorteio de ruído.", "Write `build_denoiser`: it receives only the clean training garments and returns a function that cleans dirty photos. What is required: remove at least **45%** of the error of the validation photos dirtied with σ = 0.3, not spoil clean photos, not use the validation set and work with another noise draw.")],
     dados=["fashion"], pronto=L("`Ftr` (400, 196) e `Fva` (100, 196): roupas limpas, de 0 a 1; `dirty`: `Fva` com ruído gaussiano σ = 0,3; `AE(d, k)`, `mse`, `AdamW`, `no_grad`.", "`Ftr` (400, 196) and `Fva` (100, 196): clean garments, from 0 to 1; `dirty`: `Fva` with Gaussian noise σ = 0.3; `AE(d, k)`, `mse`, `AdamW`, `no_grad`."), sozinho=True,
     antes=DIG.replace("_X, _y = digitos()", "_X, _y = fashion_mnist()").replace("Xtr, Xva = _X[_o][:1200].reshape(-1, 64), _X[_o][1200:1500].reshape(-1, 64)", "Ftr, Fva = _X[:400].reshape(-1, 196), _X[400:].reshape(-1, 196)").replace("_o = np.random.default_rng(0).permutation(len(_X))", "") + '''
dirty = np.clip(Fva + np.random.default_rng(7).normal(0, .3, Fva.shape), 0, 1)
''',
     prova='''
     def _segunda():
         v = []; _A = AE.__call__
         def espia(self, x): v.append(np.asarray(x.data if isinstance(x, Tensor) else x)); return _A(self, x)
         AE.__call__ = espia
         try:
             try: f = build_denoiser(Ftr, seed=4)
             except TypeError: f = build_denoiser(Ftr)
         finally: AE.__call__ = _A
         F = Fva[_q]; d = np.clip(F + np.random.default_rng(11).normal(0, .3, F.shape), 0, 1)
         return all(not np.isin(q, Fva).all() for q in v if q.shape[0] > 1) and all(q.shape[0] <= 400 for q in v), np.mean((np.asarray(f(d)) - F) ** 2) <= .6 * np.mean((d - F) ** 2)
     _q = np.random.default_rng(12).permutation(len(Fva))[:60]  # outra amostra, em outra ordem: devolver fotos decoradas não passa
     _s2 = _segunda()
     def _so_treino(): return _s2[0]
     def _nao_inventa(): return np.mean((np.asarray(clean(Fva[_q])) - Fva[_q]) ** 2) < .03
     def _outro_ruido(): return _s2[1]
     ''', erradas=[("loss = mse(ae(np.clip(xb + r.normal(0, sigma, xb.shape), 0, 1)), xb)", "loss = mse(ae(xb), xb)"), ("return lambda X: ae(X).data", "return lambda X: X"), ("for _ in range(400):", "for _ in range(5):")])],
  L("Denoising: entrada **suja**, alvo **limpo**. Contrativo: punir ‖∂h/∂x‖². Empilhado: uma camada por vez sobre o código da anterior, e depois o ajuste fino. Para anomalia, treine só no **normal**.", "Denoising: **dirty** input, **clean** target. Contractive: penalise ‖∂h/∂x‖². Stacked: one layer at a time on the previous code, then fine-tuning. For anomalies, train on what is **normal** only."),
  [L("No trabalho, a ideia de corromper e reconstruir está no BERT (palavras tapadas), nos masked autoencoders de visão (pedaços da imagem tapados) e nos modelos de difusão. Autoencoders rasos ainda aparecem em detecção de anomalia em sensores e em fraude.", "At work, the corrupt-and-rebuild idea is in BERT (masked words), in vision masked autoencoders (masked image patches) and in diffusion models. Shallow autoencoders still show up in anomaly detection on sensors and in fraud."),
   L("Limite: um limpador pode inventar detalhe que não existia, e em exame médico isso é grave. Toda imagem tratada por rede precisa avisar que foi tratada. Dados: Fashion-MNIST, © 2017 Zalando SE, licença MIT (500 peças do conjunto de teste, reduzidas a 14 × 14); dígitos do Optical Recognition of Handwritten Digits (E. Alpaydin e C. Kaynak, UCI), CC BY 4.0.", "Limit: a cleaner can invent detail that did not exist, and in medical imaging that is serious. Every image processed by a network must say that it was processed. Data: Fashion-MNIST, © 2017 Zalando SE, MIT licence (500 items from the test set, reduced to 14 × 14); digits from Optical Recognition of Handwritten Digits (E. Alpaydin and C. Kaynak, UCI), CC BY 4.0.")],
  ["https://www.jmlr.org/papers/v11/vincent10a.html", "https://icml.cc/2011/papers/455_icmlpaper.pdf", "https://www.science.org/doi/10.1126/science.1127647", "https://arxiv.org/abs/2111.06377", "https://github.com/zalandoresearch/fashion-mnist"])
