"""Oficina 13 (mundo 17): quantização, poda e LoRA."""
from oficinas.base import *  # noqa: F403

REDE = '''
import synapse
from synapse import Tensor, param, AdamW, cross_entropy, no_grad
_X, _y = digitos(); _o = np.random.default_rng(0).permutation(1797); _X, _y = _X[_o].reshape(-1, 64), _y[_o]
Xtr, ytr, Xva, yva = _X[:1200], _y[:1200], _X[1200:], _y[1200:]
def forward(weights, X):
    W1, b1, W2, b2, W3, b3 = weights
    if any(isinstance(w, Tensor) for w in weights): return ((Tensor(X) @ W1 + b1).relu() @ W2 + b2).relu() @ W3 + b3
    return np.maximum(0, np.maximum(0, X @ W1 + b1) @ W2 + b2) @ W3 + b3
def accuracy(weights, X=Xva, y=yva): return round(float((forward(weights, X).argmax(axis=1) == y).mean()), 3)
_r = np.random.default_rng(0)
_P = [param((64, 128), rng=_r), Tensor(np.zeros(128), True), param((128, 128), rng=_r), Tensor(np.zeros(128), True), param((128, 10), .05, _r), Tensor(np.zeros(10), True)]
_opt = AdamW(_P, lr=.004, weight_decay=.01)
for _k in range(300):
    _i = _r.integers(0, 1200, 64); _l = cross_entropy(forward(_P, Xtr[_i]), ytr[_i]); _opt.zero_grad(); _l.backward(); _opt.lr = .004 * (1 - .9 * _k / 300); _opt.step()
weights = [q.data for q in _P]
'''

O = oficina("quantizar", 17, "molde", L("Encolher e adaptar", "Shrink and adapt"),
  L("Pesos em 8 bits, poda e LoRA: as três contas que põem um modelo grande numa máquina pequena.", "Weights in 8 bits, pruning and LoRA: the three computations that put a large model on a small machine."),
  "teo", 80,
  L("O leitor de dígitos ficou bom, e agora o Téo precisa que ele rode num sensor com pouca memória. E um cliente pendurou a câmera ao contrário: os números chegam **espelhados**. Comprimir sem estragar e adaptar sem treinar tudo de novo é o trabalho de quem põe modelo no mundo real.",
    "The digit reader is good, and now Téo needs it to run on a sensor with little memory. And one client hung the camera the wrong way round: the numbers arrive **mirrored**. Compressing without breaking and adapting without retraining everything is the work of whoever puts models in the real world."),
  [p("**Quantizar é medir com uma régua grossa.** Um peso de 32 bits vira um inteiro de 8 bits, e guarda-se o tamanho de cada risco da régua: a **escala**. Peso ≈ escala · inteiro. A conta de memória é direta: um modelo de 7 bilhões de pesos ocupa 14 GB em 16 bits, 7 GB em 8 bits e 3,5 GB em 4 bits.",
     "**Quantising is measuring with a coarse ruler.** A 32-bit weight becomes an 8-bit integer, and we store the size of each mark on the ruler: the **scale**. Weight ≈ scale · integer. The memory sums are direct: a model with 7 billion weights takes 14 GB in 16 bits, 7 GB in 8 bits and 3.5 GB in 4 bits."),
   ler('''
   # «simétrica, 8 bits: inteiros de −127 a 127|symmetric, 8 bits: integers from −127 to 127»
   w = [0.50, -1.27, 0.013]
   scale = 1.27 / 127        # = 0.01
   q = round(w / scale)      # [50, -127, 1]
   w_ = q * scale            # [0.50, -1.27, 0.01]   «erro máximo: meia escala|largest error: half a scale»
   ''', "O maior peso define a régua. Um único valor extremo engrossa a régua de todos.", "The largest weight sets the ruler. A single extreme value makes everyone's ruler coarser."),
   p("**Poda** zera pesos pequenos; só economiza memória e tempo se o formato ou o hardware souber pular zeros. **LoRA** congela os pesos W e aprende uma correção de posto baixo: **W + A·B · (α/r)**, com A (entrada, r) e B (r, saída). (O artigo usa vetores em coluna e escreve B·A; a ideia é a mesma.)", "**Pruning** zeroes small weights; it only saves memory and time if the format or hardware knows how to skip zeros. **LoRA** freezes the weights W and learns a low-rank correction: **W + A·B · (α/r)**, with A (input, r) and B (r, output). (The paper uses column vectors and writes B·A; the idea is the same.)"),
   p("**Exemplo de LoRA.** Uma camada 1000 × 1000 tem 1 milhão de pesos. Com r = 4: A tem 4.000 e B tem 4.000. Treina-se **0,8%** da camada.", "**LoRA example.** A 1000 × 1000 layer has 1 million weights. With r = 4: A has 4,000 and B has 4,000. You train **0.8%** of the layer.")],
  [termo(L("Escala e ponto zero", "Scale and zero point"), L("O tamanho de cada degrau e o inteiro que representa o número 0.", "The size of each step and the integer that stands for the number 0.")),
   termo(L("Posto", "Rank"), L("Quantas direções independentes uma matriz tem. A·B com r colunas tem posto no máximo r.", "How many independent directions a matrix has. A·B with r columns has rank at most r."))],
  [codigo(L("Da régua fina à grossa, e de volta", "From the fine ruler to the coarse one, and back"), '''
     def quantize(x):
         """«assimétrica, uint8: devolve (q, scale, zero), com 0,0 exato|asymmetric, uint8: returns (q, scale, zero), with 0.0 exact»"""
         low, high = min(x.min(), 0.0), max(x.max(), 0.0)
         scale = max((high - low) / «=255=», 1e-12)
         zero = int(round(«=-low / scale=»))
         q = np.clip(np.round(x / scale) «=+ zero=», 0, 255).astype(np.uint8)
         return q, scale, zero

     def dequantize(q, scale, zero):
         return «=(q.astype(float) - zero) * scale=»

     activation = np.array([-0.50, 0.0, 0.013, 1.0, 2.05])
     q, scale, zero = quantize(activation)
     back = dequantize(q, scale, zero)
     print("scale", round(scale, 5), " zero", zero, " q", q)
     print("«volta|back»", back.round(3), " «maior erro|largest error»", np.abs(back - activation).max().round(4))
     W = weights[0]
     err = np.abs(dequantize(*quantize(W)) - W)
     print("«pesos|weights»:", W.nbytes // 2, "->", W.size,
           "bytes;  «maior erro / escala|largest error / scale»:", (err.max() / quantize(W)[1]).round(3))
     ''',
     [("np.isclose(quantize(_a)[1], .01) and quantize(_a)[2] == 50", L("Para valores de −0,50 a 2,05, a escala é 2,55 / 255 = 0,01 e o ponto zero é 50: o inteiro que representa 0,0.", "For values from −0.50 to 2.05, the scale is 2.55 / 255 = 0.01 and the zero point is 50: the integer that stands for 0.0.")),
      ("quantize(_a)[0].dtype == np.uint8 and quantize(_a)[0].tolist() == [0, 50, 51, 150, 255]", L("Os inteiros não batem com [0, 50, 51, 150, 255]. Primeiro divide e arredonda, depois soma o ponto zero.", "The integers do not match [0, 50, 51, 150, 255]. Divide and round first, then add the zero point.")),
      ("_volta()", L("A volta não chega perto. Desfaça na ordem contrária: tire o ponto zero, depois multiplique pela escala. Cuidado com uint8: 3 − 50 dá 209 se você não converter antes.", "The way back does not come close. Undo in reverse order: remove the zero point, then multiply by the scale. Careful with uint8: 3 − 50 gives 209 if you do not convert first."))],
     L("O erro nunca passa de meia escala. O zero precisa ser exato porque aparece o tempo todo: na saída da ReLU, no padding e nos pesos podados. Um zero \"quase zero\" somado milhões de vezes vira um viés.",
       "The error never exceeds half a scale. Zero must be exact because it is everywhere: in the ReLU's output, in padding and in pruned weights. An \"almost zero\" added millions of times becomes a bias."),
     [L("uint8 tem 256 valores, ou seja, 255 degraus.", "uint8 has 256 values, that is, 255 steps."), L("O menor valor deve cair no inteiro 0: zero = −low / scale.", "The lowest value must land on integer 0: zero = −low / scale."), L("(q.astype(float) − zero) * scale", "(q.astype(float) − zero) * scale")],
     licao=[p("A régua do guia é simétrica. Quando os valores não são, como na saída de uma ReLU, desperdiça-se metade dela. A versão **assimétrica** usa os 256 inteiros de 0 a 255 e um **ponto zero**: q = round(x / escala) + zero. Exemplo: de −0,50 a 2,05 são 2,55; a escala é 0,01, o zero é 50 e 1,0 vira 150.", "The guide's ruler is symmetric. When the values are not, as in a ReLU's output, half of it is wasted. The **asymmetric** version uses the 256 integers from 0 to 255 and a **zero point**: q = round(x / scale) + zero. Example: from −0.50 to 2.05 is 2.55; the scale is 0.01, the zero is 50 and 1.0 becomes 150.")],
     dados=["digitos"], pronto=L("`weights`: [W1, b1, W2, b2, W3, b3] de uma rede 64 → 128 → 128 → 10 que lê dígitos.", "`weights`: [W1, b1, W2, b2, W3, b3] of a 64 → 128 → 128 → 10 network that reads digits."),
     antes=REDE, prova='''
     _a = np.array([-.5, 0, .013, 1., 2.05])
     def _volta():
         x = np.random.default_rng(0).normal(1, 2, 500); q, s, z = quantize(x); return np.abs(dequantize(q, s, z) - x).max() <= s * .5001 and dequantize(*quantize(np.array([-3., 0, 7])))[1] == 0
     ''', erradas=[("/ 255", "/ 256"), ("(q.astype(float) - zero) * scale", "(q - np.uint8(zero)) * scale"), ("(q.astype(float) - zero) * scale", "q.astype(float) * scale - zero"), ("-low / scale", "low / scale")]),
   codigo(L("Uma régua por matriz ou uma por canal?", "One ruler per matrix or one per channel?"), '''
     def fake_quant(W, bits, per_channel):
         """«simétrica: devolve W já desquantizada. Um canal é um neurônio de saída (uma coluna)|symmetric: returns W already dequantised. A channel is an output neuron (a column)»"""
         levels = «=2 ** (bits - 1) - 1=»                    # 8 bits -> 127
         if per_channel:
             biggest = np.abs(W).max(axis=«=0=», keepdims=True)
         else:
             biggest = np.abs(W).max()
         scale = np.maximum(biggest, 1e-12) / levels      # «canal todo em zero não pode dividir por zero|an all-zero channel must not divide by zero»
         return np.clip(np.round(W / scale), -levels, levels) * scale

     print("«original|original»:", accuracy(uneven))
     for bits in (8, 6, 4):
         row = []
         for per_channel in (False, True):
             small = [fake_quant(w, bits, per_channel) if w.ndim == 2 else w for w in uneven]
             row.append(accuracy(small))
         print(f"{bits} bits   «uma régua|one ruler»: {row[0]:.3f}   «por canal|per channel»: {row[1]:.3f}")
     sizes = np.abs(uneven[0]).max(axis=0)
     plotar(np.sort(np.log10(sizes)), nome="«maior peso de cada neurônio|largest weight of each neuron»", tinta="ambar")
     ''',
     [("_niveis()", L("Simétrica com b bits vai de −(2^(b−1) − 1) a +(2^(b−1) − 1): 127 em 8 bits, 7 em 4 bits.", "Symmetric with b bits goes from −(2^(b−1) − 1) to +(2^(b−1) − 1): 127 in 8 bits, 7 in 4 bits.")),
      ("_canal()", L("A régua por canal está no eixo errado. Os pesos têm shape (entrada, saída); um neurônio de saída é uma **coluna**, e a sua escala vem do máximo dentro dela.", "The per-channel ruler is on the wrong axis. Weights have shape (input, output); an output neuron is a **column**, and its scale comes from the maximum inside it."))],
     L("Nesta rede os neurônios têm escalas muito diferentes, como acontece em convoluções separáveis. Com uma régua só, o neurônio mais forte dita o degrau e os fracos viram zero: em 8 bits o acerto cai de 97% para 83%. Uma escala por canal custa 128 números a mais por camada e devolve quase tudo. É uma escolha comum para os pesos de camadas assim.",
       "In this network the neurons have very different scales, as happens in separable convolutions. With a single ruler, the strongest neuron sets the step and the weak ones become zero: at 8 bits accuracy drops from 97% to 83%. One scale per channel costs 128 extra numbers per layer and gives back almost everything. It is a common choice for the weights of layers like these."),
     [L("Um bit guarda o sinal: sobram bits − 1.", "One bit stores the sign: bits − 1 remain."), L("O máximo de cada coluna: axis = 0.", "The maximum of each column: axis = 0."), L("2 ** (bits - 1) - 1", "2 ** (bits - 1) - 1")],
     licao=[p("Complete a quantização simétrica com qualquer número de bits, com uma escala para a matriz toda ou uma por neurônio de saída. Depois compare as duas colunas da saída, de 8 a 4 bits.", "Complete symmetric quantisation for any number of bits, with one scale for the whole matrix or one per output neuron. Then compare the two output columns, from 8 to 4 bits.")],
     dados=["digitos"], pronto=L("`uneven`: a mesma rede, com o mesmo acerto, em que cada neurônio foi multiplicado por um fator e o peso seguinte dividido por ele (a ReLU permite); `accuracy(weights)`.", "`uneven`: the same network, with the same accuracy, in which each neuron was multiplied by a factor and the next weight divided by it (ReLU allows this); `accuracy(weights)`."),
     visor={"eixos": {"x": L("neurônio, em ordem", "neuron, sorted"), "y": L("log₁₀ do maior peso", "log₁₀ of the largest weight")}},
     antes=REDE + '''
_s, _t = np.exp(np.random.default_rng(1).normal(0, 1.2, 128)), np.exp(np.random.default_rng(2).normal(0, 1.2, 128)); _w = weights
uneven = [_w[0] * _s, _w[1] * _s, _w[2] / _s[:, None] * _t, _w[3] * _t, _w[4] / _t[:, None], _w[5]]
''', prova='''
     def _niveis(): W = np.random.default_rng(0).normal(size=(200, 50)); return len(np.unique(np.round(fake_quant(np.linspace(-1, 1, 999).reshape(-1, 3), 4, False), 9))) == 15 and np.abs(fake_quant(W, 8, False) - W).max() <= np.abs(W).max() / 127 * .5001
     def _canal(): W = np.random.default_rng(1).normal(size=(30, 4)) * [1, 10, 100, 1000]; return np.all(np.abs(fake_quant(W, 8, True) - W).max(0) <= np.abs(W).max(0) / 127 * .5001)
     ''', erradas=[("2 ** (bits - 1) - 1", "2 ** bits - 1"), ("axis=0", "axis=1"), ("2 ** (bits - 1) - 1", "2 ** (bits - 1)")]),
   codigo(L("Podar e treinar de novo", "Prune and train again"), '''
     def prune_mask(W, fraction):
         """«True nos pesos que ficam: tira a fração de menor módulo|True for the weights that stay: removes the fraction with the smallest magnitude»"""
         limit = np.quantile(«=np.abs(W)=», fraction)
         return np.abs(W) >= limit

     def finetune(weights, masks, steps=150, lr=0.003):
         ps = [Tensor(w * m, True) for w, m in zip(weights, masks)]
         rng, opt = np.random.default_rng(0), AdamW(ps, lr=lr)
         for _ in range(steps):
             idx = rng.integers(0, len(Xtr), 64)
             loss = cross_entropy(forward(ps, Xtr[idx]), ytr[idx])
             opt.zero_grad()
             loss.backward()
             opt.step()
             for p, m in zip(ps, masks):
                 p.data = «=p.data * m=»         # «o que foi podado continua em zero|what was pruned stays at zero»
         return [p.data for p in ps]

     print("«rede inteira|full network»:", accuracy(weights))
     for fraction in (0.5, 0.8, 0.9):
         masks = [prune_mask(w, fraction) if w.ndim == 2 else np.ones(w.shape, bool) for w in weights]
         cut = [w * m for w, m in zip(weights, masks)]
         print(f"«sem|without» {fraction:.0%}:  «só cortar|cut only» {accuracy(cut):.3f}"
               f"   «cortar e treinar|cut and train» {accuracy(finetune(weights, masks)):.3f}")
     ''',
     [("_mascara()", L("A máscara tirou os pesos errados. Importa o **módulo**: −2 é grande, 0,01 é pequeno.", "The mask removed the wrong weights. What matters is the **magnitude**: −2 is large, 0.01 is small.")),
      ("_zeros()", L("Pesos podados voltaram a ser diferentes de zero durante o treino. Aplique a máscara de novo depois de cada passo.", "Pruned weights became non-zero again during training. Apply the mask again after each step."))],
     L("Cortar 80% de uma vez derruba o acerto para uns 81%; 150 passos depois ele volta para cerca de 97%. A rede tinha muita folga. Dois avisos: uma matriz com 80% de zeros guardada do jeito comum ocupa o **mesmo** espaço, e em placas comuns não roda mais rápido. Para ganhar tempo de verdade, podam-se neurônios ou canais inteiros.",
       "Cutting 80% at once drops accuracy to about 81%; 150 steps later it is back to around 97%. The network had a lot of slack. Two warnings: a matrix with 80% zeros stored the usual way takes the **same** space, and on ordinary GPUs it runs no faster. To truly gain time, whole neurons or channels are pruned."),
     [L("np.abs(W) dentro do quantile.", "np.abs(W) inside the quantile."), L("O passo do AdamW mexe em todos os pesos, até nos zerados.", "AdamW's step moves every weight, even the zeroed ones."), L("p.data = p.data * m", "p.data = p.data * m")],
     licao=[p("Escolha quais pesos saem e garanta que eles **continuem** fora durante o novo treino. A saída mostra o acerto só com o corte e depois dos 150 passos.", "Choose which weights go and make sure they **stay** out during the new training. The output shows accuracy with the cut alone and after the 150 steps.")],
     dados=["digitos"], antes=REDE, pronto=L("`weights`, `forward`, `accuracy`, `Xtr`, `ytr`, `Tensor`, `AdamW`, `cross_entropy`.", "`weights`, `forward`, `accuracy`, `Xtr`, `ytr`, `Tensor`, `AdamW`, `cross_entropy`."), prova='''
     def _mascara(): W = np.array([[-2., .01], [.5, -.02], [3., -1.]]); return prune_mask(W, .4).tolist() == [[True, False], [True, False], [True, True]]
     def _zeros(): m = [prune_mask(w, .7) if w.ndim == 2 else np.ones(w.shape, bool) for w in weights]; f = finetune(weights, m, 5); return all(np.all(a[~b] == 0) for a, b in zip(f, m)) and not np.allclose(f[0], weights[0] * m[0])
     ''', erradas=[("np.quantile(np.abs(W), fraction)", "np.quantile(W, fraction)"), ("p.data = p.data * m", "p.data = p.data")]),
   numero(L("Uma camada de um modelo grande tem pesos 4096 × 4096. Quantos números a LoRA com posto r = 8 treina nela?", "A layer of a large model has 4096 × 4096 weights. How many numbers does LoRA with rank r = 8 train in it?"), 65536,
     L("A: 4096 · 8 e B: 8 · 4096, juntas **65.536**, contra 16.777.216 da camada: 0,39%. O otimizador Adam guarda mais dois números por peso treinado, então a economia de memória no treino é ainda maior.", "A: 4096 · 8 and B: 8 · 4096, together **65,536**, against the layer's 16,777,216: 0.39%. The Adam optimiser stores two more numbers per trained weight, so the memory saved during training is even larger."),
     [L("São duas matrizes: (4096, r) e (r, 4096).", "There are two matrices: (4096, r) and (r, 4096)."), L("2 · 4096 · 8", "2 · 4096 · 8")], tolerancia=0),
   codigo(L("Sozinho: LoRA para a câmera espelhada", "On your own: LoRA for the mirrored camera"), '''
     class LoRALinear:
         """«W e b congelados + correção A·B·(alpha/r). Começa IGUAL à camada original.|W and b frozen + correction A·B·(alpha/r). Starts EQUAL to the original layer.»"""
         def __init__(self, W, b, r=4, alpha=4, seed=0):
             #+ ___
             #+ self.params = ___        # «só o que será treinado|only what will be trained»
             rng = np.random.default_rng(seed)  #!
             self.W, self.b, self.scale = W, b, alpha / r  #!
             self.A = Tensor(rng.normal(0, 0.1, (W.shape[0], r)), True)  #!
             self.B = Tensor(np.zeros((r, W.shape[1])), True)  #!
             self.params = [self.A, self.B]  #!

         def __call__(self, x):
             """x: Tensor (n, «entrada|input») -> Tensor (n, «saída|output»)"""
             #+ return ___
             return x @ Tensor(self.W) + (x @ self.A) @ self.B * self.scale + Tensor(self.b)  #!

         def merge(self):
             """«a matriz única (array) que faz a mesma conta|the single matrix (array) that does the same computation»"""
             #+ return ___
             return self.W + self.A.data @ self.B.data * self.scale  #!

     def adapt(layers, X, y, steps=200, lr=0.02):
         """«treina só as correções|trains only the corrections»"""
         #+ ___
         rng = np.random.default_rng(0)  #!
         opt = AdamW([p for layer in layers for p in layer.params], lr=lr)  #!
         for k in range(steps):  #!
             idx = rng.integers(0, len(X), 32)  #!
             loss = cross_entropy(run(layers, X[idx]), y[idx])  #!
             opt.zero_grad()  #!
             loss.backward()  #!
             opt.lr = lr * (1 - 0.9 * k / steps)  #!
             opt.step()  #!

     W1, b1, W2, b2, W3, b3 = weights
     layers = [LoRALinear(W1, b1, seed=1), LoRALinear(W2, b2, seed=2), LoRALinear(W3, b3, seed=3)]
     print("«câmera espelhada, antes|mirrored camera, before»:", accuracy(weights, mirror(Xva)))
     adapt(layers, mirror(Xtr[:200]), ytr[:200])
     merged = [layers[0].merge(), b1, layers[1].merge(), b2, layers[2].merge(), b3]
     print("«espelhada, depois|mirrored, after»:", accuracy(merged, mirror(Xva)))
     print("«normal, sem a correção|normal, without the correction»:", accuracy(weights), "  «com ela|with it»:", accuracy(merged))
     trained = sum(p.data.size for layer in layers for p in layer.params)
     print("«números treinados|numbers trained»:", trained, "«de|of»", sum(w.size for w in weights))
     ''',
     [("_igual()", L("Uma LoRALinear recém-criada precisa dar **exatamente** a saída de x·W + b. Uma das duas matrizes, A ou B, começa em zero.", "A brand-new LoRALinear must give **exactly** the output of x·W + b. One of the two matrices, A or B, starts at zero.")),
      ("_so_ab()", L("`params` deve ter só A (entrada, r) e B (r, saída), e **as duas não podem** começar em zero: aí nenhuma recebe gradiente. W e b ficam fora.", "`params` must hold only A (input, r) and B (r, output), and they **cannot both** start at zero: then neither gets any gradient. W and b stay out.")),
      ("_funde()", L("`merge()` precisa dar uma matriz que, sozinha, faz a mesma conta da camada com correção, incluindo o fator alpha / r.", "`merge()` must give a matrix that, alone, does the same computation as the corrected layer, including the alpha / r factor.")),
      ("_congelada()", L("Os pesos originais mudaram durante o `adapt`. Quem usa a câmera normal ainda depende deles: não escreva em W.", "The original weights changed during `adapt`. Whoever uses the normal camera still depends on them: do not write into W.")),
      ("accuracy(merged, mirror(Xva)) >= .85", L("Na câmera espelhada o acerto ficou abaixo de 85%. Mais passos ou uma taxa perto de 0,02.", "On the mirrored camera accuracy stayed below 85%. More steps or a rate near 0.02."))],
     L("Menos de um décimo dos pesos treinados leva a câmera espelhada de 40% para mais de 90%. A rede original segue intacta: cada cliente recebe um arquivinho de correção, que se liga e desliga. Mas repare no preço: **com** a correção, a câmera normal piora muito. E seja honesto(a) sobre o tamanho do ganho: nesta rede minúscula, treinar do zero com as mesmas 200 fotos dá cerca de 94%. A LoRA vence quando a base é enorme e recomeçar é impossível.",
       "Training under a tenth of the weights takes the mirrored camera from 40% to over 90%. The original network stays intact: each client gets a small correction file that can be switched on and off. But notice the price: **with** the correction, the normal camera gets much worse. And be honest about the size of the gain: in this tiny network, training from scratch with the same 200 photos gives about 94%. LoRA wins when the base is huge and starting over is impossible."),
     [L("A aleatória e B em zero: a correção nasce nula, e B recebe gradiente no primeiro passo.", "A random and B at zero: the correction is born null, and B gets a gradient at the first step."), L("Saída: x @ Tensor(W) + (x @ A) @ B * escala + Tensor(b).", "Output: x @ Tensor(W) + (x @ A) @ B * scale + Tensor(b)."), L("merge: W + A.data @ B.data * escala.", "merge: W + A.data @ B.data * scale."), L("adapt: o laço de sempre, com `run(layers, X[idx])` e só os params das camadas.", "adapt: the usual loop, with `run(layers, X[idx])` and only the layers' params.")],
     licao=[p("Escreva a camada com a correção, a fusão e o treino, com só 200 fotos espelhadas. O que se cobra: a camada nasce **igual** à original, os pesos originais não mudam, `merge()` faz a mesma conta e o acerto na câmera espelhada chega a **85%**.", "Write the corrected layer, the merge and the training, with only 200 mirrored photos. What is required: the layer is born **equal** to the original, the original weights do not change, `merge()` does the same computation and accuracy on the mirrored camera reaches **85%**.")],
     dados=["digitos"], pronto=L("`weights` (rede 64 → 128 → 128 → 10), `run(layers, X)`, que passa X pelas três camadas com ReLU no meio, `mirror(X)`, `accuracy(weights, X)`, `Tensor`, `AdamW`, `cross_entropy`, `Xtr`, `ytr`, `Xva`, `yva`.", "`weights` (64 → 128 → 128 → 10 network), `run(layers, X)`, which passes X through the three layers with ReLU in between, `mirror(X)`, `accuracy(weights, X)`, `Tensor`, `AdamW`, `cross_entropy`, `Xtr`, `ytr`, `Xva`, `yva`."),
     sozinho=True, antes=REDE + '''
def mirror(X): return X.reshape(-1, 8, 8)[:, :, ::-1].reshape(-1, 64)
def run(layers, X): return layers[2](layers[1](layers[0](Tensor(X)).relu()).relu())
_copia = [w.copy() for w in weights]
''',
     prova='''
     _r = np.random.default_rng(8); _W, _b, _x = _r.normal(size=(6, 5)), _r.normal(size=5), _r.normal(size=(7, 6))
     def _c(): return LoRALinear(_W.copy(), _b.copy(), 2, 6)
     def _igual(): return np.allclose(_c()(Tensor(_x)).data, _x @ _W + _b, atol=1e-12)
     def _so_ab():
         c = _c(); (c(Tensor(_x)) ** 2).sum().backward()
         return sorted(q.data.shape for q in c.params) == [(2, 5), (6, 2)] and any(q.grad is not None and np.any(q.grad) for q in c.params)
     def _funde():
         c = _c(); g = np.random.default_rng(1)
         for q in c.params: q.data = g.normal(size=q.data.shape)
         A, B = sorted((q.data for q in c.params), key=lambda m: -m.shape[0]); return np.allclose(c.merge(), _W + 3 * A @ B) and np.allclose(_x @ c.merge() + _b, c(Tensor(_x)).data)
     def _congelada(): return all(np.array_equal(a, b) for a, b in zip(weights, _copia))
     ''', erradas=[("np.zeros((r, W.shape[1]))", "rng.normal(0, 0.1, (r, W.shape[1]))"), ("rng.normal(0, 0.1, (W.shape[0], r))", "np.zeros((W.shape[0], r))"), ("return self.W + self.A.data @ self.B.data * self.scale", "return self.W + self.A.data @ self.B.data"), ("return self.W + self.A.data @ self.B.data * self.scale", "self.W += self.A.data @ self.B.data * self.scale\n        return self.W"), ("steps=200", "steps=5")])],
  L("Quantizar: **escala · inteiro**, com uma escala por canal. Podar: cortar **e** treinar de novo. LoRA: **W parado + A·B**, com B nascendo em zero.", "Quantise: **scale · integer**, with one scale per channel. Prune: cut **and** train again. LoRA: **frozen W + A·B**, with B born at zero."),
  [L("QLoRA junta tudo: base em 4 bits, congelada, e LoRA em 16 bits por cima. É como se ajusta um modelo de bilhões de pesos numa placa só.", "QLoRA combines it all: a frozen base in 4 bits with 16-bit LoRA on top. That is how a model with billions of weights is tuned on a single GPU."),
   L("Limite: a média esconde estrago. Antes de publicar a versão comprimida, compare **classe por classe** com a original.", "Limit: averages hide damage. Before shipping the compressed version, compare it **class by class** with the original.")],
  ["https://arxiv.org/abs/2106.09685", "https://arxiv.org/abs/2305.14314", "https://arxiv.org/abs/1712.05877"])
