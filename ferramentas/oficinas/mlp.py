"""Oficina 5 (mundo 7): uma MLP do zero, da inicialização ao treino."""
from oficinas.base import *  # noqa: F403

ESPIRAL = '''
def spirals(n, seed=0):
    r = np.random.default_rng(seed)
    y = np.arange(n) % 2
    k = np.sqrt(r.random(n))
    a = 1.75 * 2 * np.pi * k + np.pi * y
    X = np.c_[k * np.sin(a), k * np.cos(a)] * 1.3 + r.normal(0, .03, (n, 2))
    return X, y
'''

O = oficina("mlp", 7, "camadas", L("A MLP do zero", "The MLP from scratch"),
  L("Inicialização, forward, backward vetorizado e o laço de treino, só com NumPy.", "Initialisation, forward pass, vectorised backward pass and the training loop, with NumPy only."),
  "axolotl", 70,
  L("No mundo 7 você separou as duas espirais girando botões. Agora os botões somem. O Axolotl deixou na bancada um arquivo vazio, o NumPy e a mesma espiral: a rede inteira vai sair da sua mão, e no fim ela precisa funcionar também num conjunto que você não viu.",
    "In world 7 you separated the two spirals by turning knobs. Now the knobs are gone. Axolotl has left an empty file, NumPy and the same spiral on the bench: the whole network will come from your hands, and in the end it must also work on a dataset you have not seen."),
  [p("A rede é X → **Z1 = X·W1 + b1** → **H = relu(Z1)** → **Z2 = H·W2 + b2** → softmax → perda. Para voltar, comece por p − y e aplique as duas regras que você já conhece: G·Bᵀ para a entrada, Aᵀ·G para o peso.",
     "The network is X → **Z1 = X·W1 + b1** → **H = relu(Z1)** → **Z2 = H·W2 + b2** → softmax → loss. To go back, start from p − y and apply the two rules you already know: G·Bᵀ for the input, Aᵀ·G for the weight."),
   tabela([L("Na volta", "Backwards"), L("Conta", "Computation"), "shape", L("De onde vem", "Where it comes from")],
     [["dZ2", "(p − y) / B", "(B, C)", L("softmax com entropia cruzada", "softmax with cross-entropy")], ["dW2", "Hᵀ · dZ2", "(H, C)", L("regra do peso", "weight rule")], ["db2", L("soma de dZ2 no lote", "dZ2 summed over the batch"), "(C,)", L("broadcasting na volta soma", "broadcasting adds on the way back")],
      ["dH", "dZ2 · W2ᵀ", "(B, H)", L("regra da entrada", "input rule")], ["dZ1", "dH · (Z1 > 0)", "(B, H)", L("a ReLU deixa passar ou zera", "ReLU passes or zeroes")], ["dW1", "Xᵀ · dZ1", "(D, H)", L("regra do peso", "weight rule")]], L("O backward inteiro, em seis linhas", "The whole backward pass, in six lines")),
   p("**Inicialização, com conta.** Cada neurônio soma n parcelas x·w. Se x tem variância 1 e w tem variância v, a soma tem variância n·v. Com w ~ N(0, 1) e n = 256, o desvio salta para 16 numa camada só; em 10 camadas, explode. Para manter 1, v = 1/n: é a ideia de **Xavier** (que usa a média entre entradas e saídas). A ReLU zera metade dos valores e corta o segundo momento pela metade, então **He** usa v = 2/n.",
     "**Initialisation, with arithmetic.** Each neuron adds n terms x·w. If x has variance 1 and w has variance v, the sum has variance n·v. With w ~ N(0, 1) and n = 256, the deviation jumps to 16 in a single layer; over 10 layers, it explodes. To keep 1, v = 1/n: that is the idea of **Xavier** (which uses the average of inputs and outputs). ReLU zeroes half the values and halves the second moment, so **He** uses v = 2/n.")],
  [termo(L("He e Xavier", "He and Xavier"), L("Escalas de sorteio dos pesos que mantêm o tamanho do sinal igual de uma camada para outra.", "Weight-drawing scales that keep the signal the same size from one layer to the next.")),
   termo(L("Cache", "Cache"), L("Os valores da ida que a volta vai precisar, como H e Z1.", "The values from the forward pass that the backward pass will need, such as H and Z1."))],
  [codigo(L("O sinal em dez camadas", "The signal through ten layers"), '''
     def init(n_in, n_out, rng, kind="he"):
         std = {"one": 1.0, "small": 0.01,
                "xavier": «=np.sqrt(2 / (n_in + n_out))=», "he": «=np.sqrt(2 / n_in)=»}[kind]
         return rng.normal(0, 1, (n_in, n_out)) * std

     def signal(kind, layers=10, width=256):
         """«tamanho típico (RMS) da ativação em cada camada|typical size (RMS) of the activation in each layer»"""
         rng = np.random.default_rng(0)
         h, sizes = rng.normal(size=(200, width)), []
         for _ in range(layers):
             h = np.maximum(0, h @ init(width, width, rng, kind))
             sizes.append(np.sqrt(«=(h ** 2).mean()=»))
         return sizes

     for kind, ink in (("one", "ambar"), ("small", "claro"), ("xavier", "ciano"), ("he", "rosa")):
         s = signal(kind)
         print(f"{kind:7s} «camada 1|layer 1»: {s[0]:9.3g}   «camada 10|layer 10»: {s[-1]:9.3g}")
         plotar(np.arange(1, 11), np.log10(s), nome=kind, tinta=ink)
     ''',
     [("_std('he', 400, 100, 2 / 400) and _std('he', 100, 400, 2 / 100)", L("He depende só das **entradas**: desvio √(2 / n_in). Cuidado: `std` é o desvio, a raiz da variância.", "He depends only on the **inputs**: deviation √(2 / n_in). Careful: `std` is the deviation, the square root of the variance.")),
      ("_std('xavier', 400, 100, 2 / 500)", L("Xavier usa entradas e saídas: desvio √(2 / (n_in + n_out)).", "Xavier uses inputs and outputs: deviation √(2 / (n_in + n_out)).")),
      ("abs(signal('he')[-1] - _rms('he')) < 1e-9 and .3 < signal('he')[-1] < 3", L("O tamanho típico (RMS) é a raiz da média dos quadrados de `h`.", "The typical size (RMS) is the square root of the mean of `h` squared."))],
     L("Em log₁₀: com desvio 1 o sinal passa de 10¹⁰; com 0,01 some; Xavier perde um fator √2 por camada quando a ativação é ReLU; He fica no lugar. O gradiente faz o mesmo percurso ao contrário, com o mesmo problema.",
       "In log₁₀: with deviation 1 the signal goes past 10¹⁰; with 0.01 it vanishes; Xavier loses a factor of √2 per layer when the activation is ReLU; He stays put. The gradient makes the same trip in reverse, with the same problem."),
     [L("Variância 2/n_in significa desvio √(2/n_in).", "Variance 2/n_in means deviation √(2/n_in)."), L("Xavier: 2 dividido por (n_in + n_out), dentro da raiz.", "Xavier: 2 divided by (n_in + n_out), inside the root."), L("RMS: média de h ** 2, e a raiz já está lá.", "RMS: the mean of h ** 2, and the root is already there.")],
     licao=[p("Complete as duas escalas do guia e a medida do sinal. Depois compare as quatro linhas do gráfico: qual delas ainda está perto de 0 na camada 10?", "Complete the two scales from the guide and the signal measurement. Then compare the four lines in the chart: which one is still near 0 at layer 10?")],
     visor={"eixos": {"x": L("camada", "layer"), "y": L("log₁₀ do sinal", "log₁₀ of the signal")}},
     prova='''
     def _std(k, a, b, v): return abs(init(a, b, np.random.default_rng(1), k).var() / v - 1) < .03
     def _rms(k):
         r = np.random.default_rng(0); h = r.normal(size=(200, 256))
         for _ in range(10): h = np.maximum(0, h @ (r.normal(0, 1, (256, 256)) * np.sqrt(2 / 256)))
         return np.sqrt((h ** 2).mean())
     ''', erradas=[("np.sqrt(2 / n_in)", "np.sqrt(2 / n_out)"), ("np.sqrt(2 / n_in)", "2 / n_in"), ("(h ** 2).mean()", "h.mean()")]),
   codigo(L("Ida e volta, em matrizes", "There and back, in matrices"), '''
     def forward(ps, X):
         W1, b1, W2, b2 = ps
         Z1 = X @ W1 + b1
         H = np.maximum(0, Z1)
         Z2 = H @ W2 + b2
         return Z2, (X, Z1, H)

     def backward(ps, cache, Z2, y):
         """«devolve os gradientes na mesma ordem de ps|returns the gradients in the same order as ps»"""
         W1, b1, W2, b2 = ps
         X, Z1, H = cache
         B = len(y)
         dZ2 = softmax(Z2)
         dZ2[np.arange(B), y] -= 1
         dZ2 /= B
         dW2 = «=H.T @ dZ2=»
         db2 = «=dZ2.sum(axis=0)=»
         dH = «=dZ2 @ W2.T=»
         dZ1 = «=dH * (Z1 > 0)=»
         dW1 = X.T @ dZ1
         db1 = dZ1.sum(axis=0)
         return [dW1, db1, dW2, db2]

     rng = np.random.default_rng(0)
     ps = [rng.normal(size=(2, 5)), np.zeros(5), rng.normal(size=(5, 3)), np.zeros(3)]
     X, y = rng.normal(size=(4, 2)), np.array([0, 2, 1, 1])
     Z2, cache = forward(ps, X)
     for name, p, g in zip(("W1", "b1", "W2", "b2"), ps, backward(ps, cache, Z2, y)):
         print(name, p.shape, g.shape)
     ''',
     [("_shapes()", L("Cada gradiente tem de ter o shape do próprio parâmetro. Use a tabela: peso é `entrada.T @ culpa`; viés é a soma da culpa no lote.", "Each gradient must have its own parameter's shape. Use the table: a weight is `input.T @ blame`; a bias is the blame summed over the batch.")),
      ("_confere(2, 3)", L("Os gradientes da segunda camada (W2, b2) não batem com a diferença finita.", "The second layer's gradients (W2, b2) do not match the finite difference.")),
      ("_confere(0, 1)", L("A segunda camada está certa; o erro está no caminho até a primeira. dH usa W2 transposta, e a ReLU só deixa passar onde Z1 > 0.", "The second layer is right; the error is on the way to the first. dH uses W2 transposed, and ReLU only lets through where Z1 > 0."))],
     L("Seis linhas de conta e o gradiente de todos os pesos saiu numa passada. O custo da volta é parecido com o da ida; a diferença finita precisaria de duas idas **por peso**.", "Six lines of arithmetic and every weight's gradient came out in one pass. Going back costs about as much as going forwards; finite differences would need two forward passes **per weight**."),
     [L("O shape decide quase tudo: dW2 tem de ser (H, C).", "The shape decides almost everything: dW2 must be (H, C)."), L("dW2 = H.T @ dZ2; db2 soma o eixo do lote.", "dW2 = H.T @ dZ2; db2 sums over the batch axis."), L("dH = dZ2 @ W2.T; dZ1 = dH * (Z1 > 0).", "dH = dZ2 @ W2.T; dZ1 = dH * (Z1 > 0).")],
     licao=[p("A ida está pronta e guarda no `cache` o que a volta precisa. Complete as quatro contas da tabela do guia. As provas conferem cada gradiente por diferença finita.", "The forward pass is ready and stores in `cache` what the way back needs. Complete the four computations from the guide's table. The checks verify every gradient by finite differences.")],
     pronto=L("`softmax`, a sua versão estável.", "`softmax`, your stable version."),
     antes='''
     def softmax(z):
         e = np.exp(z - z.max(axis=1, keepdims=True))
         return e / e.sum(axis=1, keepdims=True)
     ''',
     prova='''
     def _caso(): r = np.random.default_rng(7); return [r.normal(size=(3, 6)), r.normal(size=6), r.normal(size=(6, 4)), r.normal(size=4)], r.normal(size=(8, 3)), r.integers(0, 4, 8)
     def _perda(ps, X, y): W1, b1, W2, b2 = ps; q = softmax(np.maximum(0, X @ W1 + b1) @ W2 + b2); return -np.log(q[np.arange(len(y)), y]).mean()
     def _grads(): ps, X, y = _caso(); z, c = forward(ps, X); return ps, X, y, backward(ps, c, z, y)
     def _shapes(): ps, _, _, g = _grads(); return all(np.shape(a) == q.shape for a, q in zip(g, ps))
     def _confere(*quais):
         ps, X, y, g = _grads()
         for k in quais:
             for i in np.ndindex(ps[k].shape):
                 v = ps[k][i]; ps[k][i] = v + 1e-5; a = _perda(ps, X, y); ps[k][i] = v - 1e-5; b = _perda(ps, X, y); ps[k][i] = v
                 if abs((a - b) / 2e-5 - g[k][i]) > 1e-5: return False
         return True
     ''', erradas=[("dH * (Z1 > 0)", "dH"), ("dZ2.sum(axis=0)", "dZ2.mean(axis=0)"), ("dH * (Z1 > 0)", "dH * (H.T.T >= 0)")]),
   escolha(L("Uma MLP de 2 classes começa com perda 8,4, e não 0,69. O gradiente foi conferido e está certo. Qual é a causa mais provável?", "A 2-class MLP starts with a loss of 8.4 instead of 0.69. The gradient has been checked and is right. What is the most likely cause?"),
     [(L("A taxa de aprendizado está alta demais e já no primeiro passo jogou os pesos para longe do vale", "The learning rate is too high and the very first step threw the weights far away from the valley"), False, L("A perda inicial é medida antes de qualquer passo: a taxa ainda não agiu.", "The initial loss is measured before any step: the rate has not acted yet.")),
      (L("A rede tem neurônios de menos na camada escondida para conseguir separar as duas classes", "The network has too few neurons in the hidden layer to be able to separate the two classes"), False, L("Falta de capacidade segura a perda em 0,69; não a empurra para 8,4 no começo.", "Lack of capacity keeps the loss at 0.69; it does not push it to 8.4 at the start.")),
      (L("Os pesos da última camada nasceram grandes, e a rede chuta com muita certeza, muitas vezes errada", "The last layer's weights were born large, and the network guesses with great certainty, often wrongly"), True, L("Isso: logits grandes viram probabilidades de 0,999 no lado errado.", "Yes: large logits become probabilities of 0.999 on the wrong side."))],
     L("Perda inicial muito acima de ln(C) é sinal de logits grandes. A saída usual é sortear a última camada com desvio pequeno (0,01 a 0,1) ou até começar com ela em zero: só a **última** pode, porque as anteriores ainda quebram a simetria. A rede economiza os primeiros passos, que seriam gastos só para desaprender o exagero.",
       "An initial loss far above ln(C) signals large logits. The usual fix is drawing the last layer with a small deviation (0.01 to 0.1) or even starting it at zero: only the **last** one may, because the earlier ones still break the symmetry. The network saves the first steps, which would be spent just unlearning the overconfidence."),
     [L("O que já aconteceu quando a primeira perda é medida?", "What has already happened when the first loss is measured?"), L("Só o sorteio dos pesos e uma ida.", "Only the weight draw and one forward pass.")]),
   codigo(L("Sozinho: treine a sua rede do zero", "On your own: train your network from scratch"), '''
     def train(X, y, classes, hidden=64, lr=0.02, epochs=120, batch=64, seed=0):
         """«treina uma MLP e devolve uma função predict(X) -> classes|trains an MLP and returns a function predict(X) -> classes»"""
         rng = np.random.default_rng(seed)
         #+ ___
         D = X.shape[1]  #!
         ps = [rng.normal(size=(D, hidden)) * np.sqrt(2 / D), np.zeros(hidden),  #!
               rng.normal(size=(hidden, hidden)) * np.sqrt(2 / hidden), np.zeros(hidden),  #!
               rng.normal(size=(hidden, classes)) * 0.05, np.zeros(classes)]  #!
         m, s, t = [0.0] * 6, [0.0] * 6, 0  #!
         total = epochs * -(-len(X) // batch)  #!
         for _ in range(epochs):  #!
             order = rng.permutation(len(X))  #!
             for i in range(0, len(X), batch):  #!
                 xb, yb = X[order[i:i + batch]], y[order[i:i + batch]]  #!
                 z1 = xb @ ps[0] + ps[1]; h1 = np.maximum(0, z1)  #!
                 z2 = h1 @ ps[2] + ps[3]; h2 = np.maximum(0, z2)  #!
                 d3 = softmax(h2 @ ps[4] + ps[5])  #!
                 d3[np.arange(len(yb)), yb] -= 1  #!
                 d3 /= len(yb)  #!
                 d2 = (d3 @ ps[4].T) * (z2 > 0)  #!
                 d1 = (d2 @ ps[2].T) * (z1 > 0)  #!
                 grads = [xb.T @ d1, d1.sum(0), h1.T @ d2, d2.sum(0), h2.T @ d3, d3.sum(0)]  #!
                 t += 1  #!
                 now = lr * (1 - t / (total + 1))  #!
                 for k, g in enumerate(grads):  #!
                     m[k] = 0.9 * m[k] + 0.1 * g  #!
                     s[k] = 0.99 * s[k] + 0.01 * g * g  #!
                     ps[k] = ps[k] - now * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(s[k] / (1 - 0.99 ** t)) + 1e-8)  #!
         def predict(Q):  #!
             h = np.maximum(0, Q @ ps[0] + ps[1])  #!
             return (np.maximum(0, h @ ps[2] + ps[3]) @ ps[4] + ps[5]).argmax(axis=1)  #!
         return predict  #!

     X, y = spirals(400, seed=0)
     Xv, yv = spirals(300, seed=1)          # «validação|validation»
     predict = train(X, y, classes=2)
     print("«treino|training»:", (predict(X) == y).mean(), " «validação|validation»:", (predict(Xv) == yv).mean())
     fronteira(predict, X)
     plotar(X[:, 0], X[:, 1], classes=y, tipo="pontos")
     ''',
     [("np.asarray(predict(Xv)).shape == yv.shape", L("`predict` tem de devolver uma classe por exemplo, com shape `(n,)`.", "`predict` must return one class per example, with shape `(n,)`.")),
      ("(np.asarray(predict(Xv)) == yv).mean() >= .95", L("A validação das espirais precisa de 95%. Se o treino também está baixo, falta treinar ou capacidade: duas camadas escondidas, Adam e taxa que desce ajudam. Se o treino está perto de 100%, a rede decorou.", "Spiral validation needs 95%. If training is low too, it needs more training or capacity: two hidden layers, Adam and a decaying rate help. If training is near 100%, the network memorised.")),
      ("_outro() >= .95", L("Funciona nas espirais, mas não num conjunto escondido com 3 classes e 4 atributos. Use `X.shape[1]` e `classes` em vez de números fixos.", "It works on the spirals, but not on a hidden dataset with 3 classes and 4 features. Use `X.shape[1]` and `classes` instead of fixed numbers.")),
      ("_puro()", L("`train` alterou os dados recebidos ou dá resultado diferente com a mesma semente. Trabalhe em cópias e use só o `rng`.", "`train` changed the data it received or gives different results for the same seed. Work on copies and use only the `rng`."))],
     L("A solução tem duas camadas escondidas e Adam em cerca de 25 linhas, e chega perto de 100% na validação. Uma só camada escondida também serve, com mais neurônios ou mais épocas. O laboratório do mundo 7 fazia exatamente isso por trás dos botões.",
       "The solution has two hidden layers and Adam in about 25 lines, and gets close to 100% on validation. A single hidden layer also works, with more neurons or more epochs. The world 7 lab was doing exactly this behind the knobs."),
     [L("Monte por partes: sorteio dos pesos; laço de épocas e minilotes; ida; volta; passo. Rode a cada parte.", "Build it in parts: weight draw; loop over epochs and minibatches; forward; backward; step. Run after each part."), L("Reaproveite o backward da etapa 2; a segunda camada escondida repete o mesmo padrão.", "Reuse the backward pass from stage 2; the second hidden layer repeats the same pattern."), L("Ficou perto de 60%? SGD simples é lento na espiral: use o Adam da oficina de otimizadores.", "Stuck near 60%? Plain SGD is slow on the spiral: use the Adam from the optimisers workshop.")],
     licao=[p("Você decide a arquitetura e o otimizador. O contrato é só este: `train` recebe os dados e devolve uma função `predict`. O que se cobra: **95%** na validação das espirais e **95%** num conjunto que não aparece na tela, com 3 classes e 4 atributos.",
              "You decide the architecture and the optimiser. The only contract is this: `train` receives the data and returns a `predict` function. What is required: **95%** on spiral validation and **95%** on a dataset that is not shown, with 3 classes and 4 features."),
            p("O treino tem de caber em 40 segundos no navegador. Se passar, diminua épocas ou neurônios.", "Training must fit within 40 seconds in the browser. If it goes over, reduce epochs or neurons.")],
     pronto=L("`softmax` e `spirals(n, seed)`, que devolve X e y.", "`softmax` and `spirals(n, seed)`, which returns X and y."), sozinho=True,
     visor={"eixos": {"x": "x₁", "y": "x₂"}},
     antes='''
     def softmax(z):
         e = np.exp(z - z.max(axis=1, keepdims=True))
         return e / e.sum(axis=1, keepdims=True)
     ''' + ESPIRAL.replace("\n", "\n     "),
     prova='''
     def _outro():
         r = np.random.default_rng(4); c = r.normal(0, 3, (3, 4)); q = np.arange(240) % 3; Q = c[q] + r.normal(0, .7, (240, 4)); f = train(Q[:180], q[:180], 3); return (np.asarray(f(Q[180:])) == q[180:]).mean()
     def _puro():
         Q, q = spirals(80, 3); a, b = Q.copy(), q.copy(); u = train(Q, q, 2, epochs=3)(Q); v = train(Q, q, 2, epochs=3)(Q); return np.array_equal(Q, a) and np.array_equal(q, b) and np.array_equal(u, v)
     ''', erradas=[("(z1 > 0)", "(z1 < 0)"), ("classes)) * 0.05, np.zeros(classes)", "2)) * 0.05, np.zeros(2)"), ("d3[np.arange(len(yb)), yb] -= 1", "d3[np.arange(len(yb)), yb] += 1")])],
  L("Peso: **entrada transposta vezes culpa**. Viés: soma da culpa no lote. ReLU pede **He**, e a última camada nasce pequena.", "Weight: **transposed input times blame**. Bias: blame summed over the batch. ReLU calls for **He**, and the last layer is born small."),
  [L("No trabalho, `nn.Linear` já vem com uma inicialização razoável, e as camadas de normalização toleram escolhas ruins. Ainda assim, arquiteturas novas e redes muito fundas morrem na inicialização com frequência.", "At work, `nn.Linear` already comes with a reasonable initialisation, and normalisation layers tolerate poor choices. Even so, new architectures and very deep networks often die at initialisation."),
   L("O limite: em tabelas com poucos milhares de linhas, árvores com gradient boosting costumam ganhar de uma MLP. Compare antes de escolher (o Raccoon.ml mostra como).", "The limit: on tables with a few thousand rows, gradient-boosted trees usually beat an MLP. Compare before choosing (Raccoon.ml shows how).")],
  ["https://arxiv.org/abs/1502.01852", "https://proceedings.mlr.press/v9/glorot10a.html"])
