"""Oficina 17 (mundo 15): autoencoder subcompleto, sobrecompleto e esparso (L1 e KL), nos dígitos e no Fashion-MNIST."""
from oficinas.base import *  # noqa: F403

DIG = '''
import synapse
from synapse import Tensor, param, AdamW, no_grad
_X, _y = digitos(); _o = np.random.default_rng(0).permutation(len(_X))
Xtr, Xva = _X[_o][:1200].reshape(-1, 64), _X[_o][1200:1500].reshape(-1, 64)
def mse(a, b):
    d = a - b; return (d * d).mean()
def pca_error(k):
    m = Xtr.mean(axis=0); V = np.linalg.svd(Xtr - m, full_matrices=False)[2][:k]
    return float(((((Xva - m) @ V.T) @ V + m - Xva) ** 2).mean())
def error(model, X):
    with no_grad(): return float(((model(X).data - X) ** 2).mean())
'''

AE = '''
class AE:
    """64 -> k -> 64; act: "linear", "relu" «ou|or» "sigmoid" «no código|on the code»"""
    def __init__(self, k, act="linear", seed=0):
        r = np.random.default_rng(seed); self.act = act
        self.params = [param((64, k), rng=r), Tensor(np.zeros(k), True), param((k, 64), (1 / k) ** .5, r), Tensor(np.zeros(64), True)]
    def encode(self, x):
        z = Tensor(x) @ self.params[0] + self.params[1]
        return z.relu() if self.act == "relu" else z.sigmoid() if self.act == "sigmoid" else z
    def decode(self, h): return h @ self.params[2] + self.params[3]
    def __call__(self, x): return self.decode(self.encode(x))
def train(model, X, steps=300, lr=0.01, penalty=None, seed=0):
    r, opt = np.random.default_rng(seed), AdamW(model.params, lr=lr)
    for _ in range(steps):
        xb = X[r.integers(0, len(X), 64)]; h = model.encode(xb); loss = mse(model.decode(h), xb)
        if penalty is not None: loss = loss + penalty(h)
        opt.zero_grad(); loss.backward(); opt.step()
    return model
'''

O = oficina("autoencoder", 15, "ampulheta", L("Autoencoder subcompleto, sobrecompleto e esparso", "Undercomplete, overcomplete and sparse autoencoders"),
  L("A rede que aprende a se copiar e por que a cópia perfeita não serve: o gargalo, a identidade do sobrecompleto e a esparsidade com L1 e KL, nos dígitos e no Fashion-MNIST.", "The network that learns to copy itself and why a perfect copy is useless: the bottleneck, the overcomplete identity and sparsity with L1 and KL, on digits and Fashion-MNIST."),
  "axolotl", 75,
  L("O Axolotl quer guardar o arquivo de etiquetas do laboratório num cartão minúsculo. \"E se uma rede aprendesse a espremer cada imagem em poucos números e a refazer a imagem a partir deles?\" A Profa. Hana avisa: \"Cuidado com o que você pede. Se deixar espaço demais, ela aprende a copiar, e copiar não ensina nada.\"",
    "Axolotl wants to store the lab's tag archive on a tiny card. \"What if a network learned to squeeze each image into a few numbers and to rebuild the image from them?\" Prof. Hana warns: \"Careful what you ask for. If you leave too much room, it learns to copy, and copying teaches nothing.\""),
  [p("**Autoencoder** é uma rede treinada para devolver a própria entrada: um **codificador** leva x ao código h, um **decodificador** leva h a x̂, e a perda é o erro de reconstrução, ‖x − x̂‖². Não precisa de rótulo. O que interessa não é x̂, e sim o que a rede foi obrigada a aprender para chegar nele.",
     "An **autoencoder** is a network trained to give back its own input: an **encoder** takes x to the code h, a **decoder** takes h to x̂, and the loss is the reconstruction error, ‖x − x̂‖². No label needed. What matters is not x̂, but what the network was forced to learn to get there."),
   tabela([L("Tipo", "Type"), L("Código", "Code"), L("O que impede a cópia", "What prevents copying")],
     [[L("Subcompleto", "Undercomplete"), L("menor que a entrada", "smaller than the input"), L("o próprio gargalo", "the bottleneck itself")],
      [L("Sobrecompleto", "Overcomplete"), L("maior ou igual à entrada", "larger than or equal to the input"), L("nada: aprende a identidade", "nothing: it learns the identity")],
      [L("Esparso", "Sparse"), L("pode ser maior", "can be larger"), L("poucas unidades ligadas por vez (L1 ou KL)", "few units on at a time (L1 or KL)")]], L("Três jeitos de dar tamanho ao código", "Three ways of sizing the code")),
   p("**Exemplo resolvido.** Um autoencoder **linear** com erro quadrático é um velho conhecido: o melhor que ele pode fazer com k números é projetar no subespaço das k primeiras componentes principais, o PCA que o Raccoon.ml ensina. Se a sua rede linear com k = 8 erra mais que o PCA com 8 componentes, ela ainda não terminou de treinar; se erra menos, há um engano na conta. É a régua desta oficina.",
     "**Worked example.** A **linear** autoencoder with squared error is an old friend: the best it can do with k numbers is to project onto the subspace of the first k principal components, the PCA that Raccoon.ml teaches. If your linear network with k = 8 makes more error than PCA with 8 components, it has not finished training; if it makes less, there is a mistake in the sums. That is this workshop's ruler."),
   p("**Esparsidade.** Com L1, soma-se λ · Σ|hⱼ| à perda: cada unidade ligada custa. Com KL, usa-se código sigmoide e compara-se a ativação média ρ̂ⱼ de cada unidade com um alvo pequeno ρ (por exemplo 0,05): KL(ρ‖ρ̂ⱼ) = ρ · log(ρ / ρ̂ⱼ) + (1 − ρ) · log((1 − ρ) / (1 − ρ̂ⱼ)). Com ρ = 0,05 e ρ̂ = 0,5: 0,05 · log 0,1 + 0,95 · log 1,9 = −0,115 + 0,610 = **0,495**; com ρ̂ = 0,05, zero.",
     "**Sparsity.** With L1, λ · Σ|hⱼ| is added to the loss: every unit that is on costs something. With KL, the code is sigmoid and each unit's mean activation ρ̂ⱼ is compared with a small target ρ (for example 0.05): KL(ρ‖ρ̂ⱼ) = ρ · log(ρ / ρ̂ⱼ) + (1 − ρ) · log((1 − ρ) / (1 − ρ̂ⱼ)). With ρ = 0.05 and ρ̂ = 0.5: 0.05 · log 0.1 + 0.95 · log 1.9 = −0.115 + 0.610 = **0.495**; with ρ̂ = 0.05, zero.")],
  [termo(L("Gargalo", "Bottleneck"), L("A camada mais estreita do autoencoder. Tudo o que a rede sabe sobre a imagem precisa passar por ela.", "The narrowest layer of the autoencoder. Everything the network knows about the image has to pass through it.")),
   termo(L("Identidade", "Identity"), L("A função que devolve a entrada sem mudar nada. Reconstrução perfeita, aprendizado nenhum.", "The function that returns the input unchanged. Perfect reconstruction, no learning.")),
   termo(L("Ativação média ρ̂", "Mean activation ρ̂"), L("Com que frequência uma unidade do código fica ligada, medida num lote.", "How often a code unit is on, measured over a batch."))],
  [codigo(L("O gargalo e a régua do PCA", "The bottleneck and the PCA ruler"), '''
     class LinearAE:
         def __init__(self, k, seed=0):
             r = np.random.default_rng(seed)
             self.params = [param((64, k), rng=r), Tensor(np.zeros(k), True), param((k, 64), (1 / k) ** .5, r), Tensor(np.zeros(64), True)]

         def encode(self, x):
             W, b = self.params[:2]
             return «=Tensor(x) @ W + b=»                  # (B, k)

         def decode(self, h):
             V, c = self.params[2:]
             return «=h @ V + c=»                          # (B, 64)

         def __call__(self, x):
             return self.decode(self.encode(x))

     def fit(model, X, steps=400, lr=0.01, seed=0):
         r, opt = np.random.default_rng(seed), AdamW(model.params, lr=lr)
         for _ in range(steps):
             xb = X[r.integers(0, len(X), 64)]
             loss = «=mse(model(xb), xb)=»                 # «a resposta certa é a própria entrada|the right answer is the input itself»
             opt.zero_grad(); loss.backward(); opt.step()
         return model

     for k in (2, 8, 16):
         m = fit(LinearAE(k), Xtr)
         print(f"k = {k:2d}   «autoencoder|autoencoder» {error(m, Xva):.4f}   PCA {pca_error(k):.4f}")
     m8 = fit(LinearAE(8), Xtr)
     with no_grad():
         imagem([Xva[0].reshape(8, 8), m8(Xva[:1]).data.reshape(8, 8), Xva[1].reshape(8, 8), m8(Xva[1:2]).data.reshape(8, 8)], ["x", "x̂ (k = 8)", "x", "x̂ (k = 8)"])
     ''',
     [("LinearAE(5).encode(Xva[:3]).shape == (3, 5) and LinearAE(5)(Xva[:3]).shape == (3, 64)", L("O código de 3 imagens com k = 5 tem shape (3, 5), e a reconstrução volta a (3, 64).", "The code of 3 images with k = 5 has shape (3, 5), and the reconstruction goes back to (3, 64).")),
      ("_conta()", L("O codificador é x · W + b e o decodificador é h · V + c, sem nada no meio: aqui o autoencoder é linear.", "The encoder is x · W + b and the decoder is h · V + c, with nothing in between: here the autoencoder is linear.")),
      ("_perda()", L("A perda compara a reconstrução com a **própria entrada** do lote, e não com outra coisa.", "The loss compares the reconstruction with the batch's **own input**, not with something else.")),
      ("pca_error(8) <= error(m8, Xva) <= 1.3 * pca_error(8)", L("Com k = 8, o autoencoder linear deveria chegar perto do PCA (até 30% acima) e nunca abaixo dele.", "With k = 8, the linear autoencoder should get close to PCA (up to 30% above) and never below it."))],
     L("O erro cai quando o gargalo alarga, e o autoencoder linear encosta no PCA sem nunca passar dele: é o mesmo subespaço, achado por gradiente. Com 8 números no lugar de 64, o 3 ainda é um 3, um pouco borrado. A vantagem do autoencoder aparece quando ele fica **não linear** e fundo, e quando você troca o gargalo por outras restrições, como nas próximas etapas.",
       "The error falls as the bottleneck widens, and the linear autoencoder gets close to PCA without ever beating it: it is the same subspace, found by gradient. With 8 numbers instead of 64, the 3 is still a 3, a little blurred. The autoencoder's advantage shows up when it becomes **non-linear** and deep, and when you replace the bottleneck with other constraints, as in the next stages."),
     [L("Mesmo desenho de uma camada densa, sem ativação.", "The same shape as a dense layer, with no activation."), L("Tensor(x) @ W + b e h @ V + c.", "Tensor(x) @ W + b and h @ V + c."), L("mse(model(xb), xb)", "mse(model(xb), xb)")],
     licao=[p("Escreva o autoencoder linear e o laço de treino, e compare o erro de reconstrução na validação com o do PCA para 2, 8 e 16 números de código.", "Write the linear autoencoder and the training loop, and compare the validation reconstruction error with PCA's for 2, 8 and 16 code numbers.")],
     dados=["digitos"], pronto=L("`Xtr` (1200, 64) e `Xva` (300, 64): dígitos achatados, de 0 a 1; `mse(a, b)`; `error(model, X)`, o erro quadrático médio de reconstrução; `pca_error(k)`, o do PCA com k componentes.", "`Xtr` (1200, 64) and `Xva` (300, 64): flattened digits, from 0 to 1; `mse(a, b)`; `error(model, X)`, the mean squared reconstruction error; `pca_error(k)`, PCA's with k components."),
     antes=DIG, prova='''
     def _conta():
         m = LinearAE(3, seed=2); W, b, V, c = (q.data for q in m.params); x = Xva[:4]
         return np.allclose(m.encode(x).data, x @ W + b) and np.allclose(m(x).data, (x @ W + b) @ V + c)
     def _perda():
         return error(fit(LinearAE(4, seed=1), Xtr, steps=200), Xva) < 1.5 * pca_error(4)
     ''', erradas=[("mse(model(xb), xb)", "mse(model(xb), xb * 0)"), ("Tensor(x) @ W + b", "(Tensor(x) @ W + b).relu()"), ("h @ V + c", "h @ V")]),
   codigo(L("Sobrecompleto: a cópia perfeita que não aprende nada", "Overcomplete: the perfect copy that learns nothing"), '''
     def scratch(X):
         """«risca uma linha vertical (coluna 4, linhas 1 a 6) com o valor máximo, 1, em cada dígito|draws a vertical line (column 4, rows 1 to 6) with the maximum value, 1, on each digit»"""
         Y = X.copy().reshape(-1, 8, 8)
         «=Y[:, 1:7, 4] = 1=»
         return Y.reshape(-1, 64)

     LINE = scratch(np.zeros((1, 64)))[0] > 0         # «os pixels da linha|the line's pixels»

     def kept(model, X):
         """«que fração do risco sobrevive à reconstrução: 1 = copiou, 0 = apagou|what fraction of the scratch survives reconstruction: 1 = copied, 0 = erased»"""
         with no_grad():
             added = «=(scratch(X) - X)[:, LINE]=»
             came_back = «=(model(scratch(X)).data - model(X).data)[:, LINE]=»
         return float(came_back.mean() / added.mean())

     under = train(AE(8), Xtr, steps=400)
     over = train(AE(96), Xtr)
     for name, m in (("«subcompleto, k = 8|undercomplete, k = 8»", under), ("«sobrecompleto, k = 96|overcomplete, k = 96»", over)):
         print(f"{name:26s} «erro|error» {error(m, Xva):.4f}   «risco que sobrevive|scratch that survives» {kept(m, Xva):.0%}")
     with no_grad():
         s = scratch(Xva[:1])
         imagem([s.reshape(8, 8), under(s).data.reshape(8, 8), over(s).data.reshape(8, 8)], ["«riscado|scratched»", "k = 8", "k = 96"])
     ''',
     [("_risco()", L("O risco é a coluna 4, das linhas 1 a 6 (fatia 1:7), com valor 1. Confira os índices: linhas primeiro, colunas depois.", "The scratch is column 4, rows 1 to 6 (slice 1:7), with value 1. Check the indices: rows first, then columns.")),
      ("abs(kept(_Id(), Xva[:20]) - 1) < 1e-9 and abs(kept(_Zero(), Xva[:20])) < 1e-9", L("`kept` deve dar 1 para uma rede que copia tudo e 0 para uma que ignora a entrada. Compare a reconstrução da imagem riscada com a da limpa, só nos pixels da linha.", "`kept` must give 1 for a network that copies everything and 0 for one that ignores the input. Compare the reconstruction of the scratched image with that of the clean one, only on the line's pixels.")),
      ("_metade()", L("Para uma rede que devolve metade da entrada, `kept` deveria dar 0,5. Divida o que voltou pelo que foi acrescentado.", "For a network that returns half its input, `kept` should give 0.5. Divide what came back by what was added.")),
      ("kept(over, Xva) > .9 and kept(under, Xva) < kept(over, Xva) - .2", L("O sobrecompleto deveria copiar quase todo o risco, e o subcompleto, bem menos.", "The overcomplete one should copy almost all of the scratch, and the undercomplete one far less."))],
     L("Com 96 números para guardar 64 pixels, a rede acha a saída mais fácil: copiar. O erro na validação vai a quase zero e o risco passa inteiro, como passaria qualquer coisa. O subcompleto apaga quase metade do risco, porque o gargalo só tem lugar para o que é comum nos dígitos. Erro de reconstrução baixo, sozinho, não prova que a rede aprendeu alguma estrutura.",
       "With 96 numbers to store 64 pixels, the network finds the easiest way out: copying. The validation error goes almost to zero and the scratch passes through whole, as anything would. The undercomplete one erases almost half of the scratch, because the bottleneck only has room for what is common in digits. A low reconstruction error, alone, does not prove the network learned any structure."),
     [L("Y[:, 1:7, 4] = 1 marca a linha nas imagens 8 × 8.", "Y[:, 1:7, 4] = 1 marks the line on the 8 × 8 images."), L("O que foi acrescentado: scratch(X) − X. O que voltou: model(scratch(X)) − model(X).", "What was added: scratch(X) − X. What came back: model(scratch(X)) − model(X)."), L("Só nos pixels da linha: [:, LINE].", "Only on the line's pixels: [:, LINE].")],
     licao=[p("Um teste simples para saber se a rede copia ou entende: risque uma linha reta, de brilho máximo, por cima do dígito e veja quanto dela volta na reconstrução. Escreva o risco e a medida, e compare um subcompleto (k = 8) com um sobrecompleto (k = 96).", "A simple test to find out whether the network copies or understands: draw a straight, full-brightness line over the digit and see how much of it comes back in the reconstruction. Write the scratch and the measure, and compare an undercomplete (k = 8) with an overcomplete (k = 96) network.")],
     dados=["digitos"], pronto=L("`AE(k, act)` com `.encode` e `.decode`; `train(model, X, steps, lr, penalty)`; `Xtr`, `Xva`, `error(model, X)`.", "`AE(k, act)` with `.encode` and `.decode`; `train(model, X, steps, lr, penalty)`; `Xtr`, `Xva`, `error(model, X)`."),
     antes=DIG + AE, prova='''
     class _Id:
         def __call__(self, x): return Tensor(x)
     class _Zero:
         def __call__(self, x): return Tensor(np.zeros_like(np.asarray(x)))
     class _Half:
         def __call__(self, x): return Tensor(np.asarray(x) * .5)
     def _risco():
         z = scratch(np.zeros((2, 64))).reshape(2, 8, 8); return z.sum() == 12 and np.all(z[:, 1:7, 4] == 1) and z[:, 0, 4].sum() == 0
     def _metade(): return abs(kept(_Half(), Xva[:30]) - .5) < 1e-9
     ''', erradas=[("Y[:, 1:7, 4] = 1", "Y[:, 4, 1:7] = 1"), ("(model(scratch(X)).data - model(X).data)[:, LINE]", "model(scratch(X)).data[:, LINE]"), ("(scratch(X) - X)[:, LINE]", "scratch(X)[:, LINE]")]),
   codigo(L("Esparso: L1 e KL", "Sparse: L1 and KL"), '''
     def l1_penalty(h, lam=0.02):
         """«λ vezes a soma de h em cada exemplo, na média do lote (depois da ReLU, h ≥ 0, então a soma de h já é a soma de abs(h))|λ times the sum of h for each example, averaged over the batch (after the ReLU, h ≥ 0, so the sum of h is already the sum of abs(h))»"""
         return lam * «=h.sum(axis=1).mean()=»

     def kl_penalty(h, rho=0.05, beta=0.5):
         """«h sigmoide (B, k): β · Σⱼ KL(ρ ‖ ρ̂ⱼ), com ρ̂ⱼ a ativação média da unidade j no lote|sigmoid h (B, k): β · Σⱼ KL(ρ ‖ ρ̂ⱼ), with ρ̂ⱼ the mean activation of unit j over the batch»"""
         q = «=h.mean(axis=0)=»
         kl = rho * (rho / q).log() + (1 - rho) * «=((1 - rho) / (1 - q)).log()=»
         return beta * kl.sum()

     dense = train(AE(96, "sigmoid"), Xtr)
     sparse_kl = train(AE(96, "sigmoid"), Xtr, penalty=kl_penalty)
     sparse_l1 = train(AE(96, "relu"), Xtr, penalty=l1_penalty)
     for name, m in (("«sem restrição|no constraint»", dense), ("KL, ρ = 0,05", sparse_kl), ("L1, λ = 0,02", sparse_l1)):
         with no_grad():
             H = m.encode(Xva).data
         print(f"{name:16s} «erro|error» {error(m, Xva):.4f}  «ativação média|mean activation» {H.mean():.3f}"
               f"  «ligadas (> 0,1)|on (> 0.1)» {(H > .1).mean():.0%}  «risco|scratch» {kept(m, Xva):.0%}")
     ''',
     [("_l1()", L("A L1 é λ vezes a soma de h em cada exemplo (eixo 1), tirando a média no lote.", "L1 is λ times the sum of h over each example (axis 1), averaged over the batch.")),
      ("_kl_valor()", L("O valor da KL não bate. ρ̂ é a média de cada **unidade** no lote (eixo 0), e o segundo termo é (1 − ρ) · log((1 − ρ) / (1 − ρ̂)). Com ρ = 0,05 e ρ̂ = 0,5 cada unidade vale 0,495.", "The KL value does not match. ρ̂ is the mean of each **unit** over the batch (axis 0), and the second term is (1 − ρ) · log((1 − ρ) / (1 − ρ̂)). With ρ = 0.05 and ρ̂ = 0.5 each unit is worth 0.495.")),
      ("_kl_grad()", L("O valor está certo, mas o gradiente não volta pelo h: escreva a conta com as operações de Tensor (`.mean`, `.log`, `/`), sem `.data` nem NumPy no meio.", "The value is right, but the gradient does not flow back through h: write the computation with Tensor operations (`.mean`, `.log`, `/`), with no `.data` or NumPy in between.")),
      ("_esparsos()", L("As redes esparsas deveriam ter ativação média bem menor que a sem restrição e deixar passar menos risco. Confira se a penalidade entra no treino (`penalty=`).", "The sparse networks should have a much lower mean activation than the unconstrained one and let less of the scratch through. Check that the penalty enters training (`penalty=`)."))],
     L("O mesmo código de 96 números, mas agora cada imagem acende só umas poucas unidades. A rede não consegue mais copiar pixel a pixel, porque copiar exigiria muitas unidades ligadas ao mesmo tempo, e o risco volta bem mais fraco. O preço é um erro de reconstrução maior: a esparsidade troca fidelidade por estrutura. Com KL, a ativação média encosta no alvo ρ; com L1, a maioria das unidades fica exatamente em zero.",
       "The same 96-number code, but now each image lights up only a few units. The network can no longer copy pixel by pixel, because copying would require many units on at the same time, and the scratch comes back much weaker. The price is a higher reconstruction error: sparsity trades fidelity for structure. With KL, the mean activation settles near the target ρ; with L1, most units sit exactly at zero."),
     [L("ρ̂ é h.mean(axis=0): uma média por unidade.", "ρ̂ is h.mean(axis=0): one mean per unit."), L("Os dois termos da KL usam .log() de Tensor; números comuns podem ficar do lado de fora.", "Both KL terms use the Tensor .log(); plain numbers can stay outside."), L("((1 - rho) / (1 - q)).log()", "((1 - rho) / (1 - q)).log()")],
     licao=[p("Escreva as duas penalidades como contas de Tensor, para o gradiente passar por elas, e treine três redes de 96 unidades: sem restrição, com KL e com L1. Meça a ativação média, a fração de unidades ligadas e o teste do risco da etapa anterior.", "Write both penalties as Tensor computations, so the gradient flows through them, and train three 96-unit networks: unconstrained, with KL and with L1. Measure the mean activation, the fraction of units on and the scratch test from the previous stage.")],
     dados=["digitos"], pronto=L("`AE(k, act)`, `train(model, X, steps, lr, penalty)`, `error(model, X)` e `kept(model, X)`, o teste do risco.", "`AE(k, act)`, `train(model, X, steps, lr, penalty)`, `error(model, X)` and `kept(model, X)`, the scratch test."),
     antes=DIG + AE + '''
LINE = np.zeros((8, 8), bool); LINE[1:7, 4] = True; LINE = LINE.ravel()
def kept(model, X):
    S = X.copy(); S[:, LINE] = 1
    with no_grad(): return float((model(S).data - model(X).data)[:, LINE].mean() / (S - X)[:, LINE].mean())
''',
     visor=None,
     prova='''
     _h = np.random.default_rng(3).uniform(.01, .99, (20, 6))
     def _l1(): return np.isclose(l1_penalty(Tensor(_h), .1).item(), .1 * _h.sum(axis=1).mean())
     def _kl_ref(h, rho=.05): q = h.mean(axis=0); return (rho * np.log(rho / q) + (1 - rho) * np.log((1 - rho) / (1 - q))).sum()
     def _kl_valor(): return np.isclose(kl_penalty(Tensor(_h), .05, 1.0).item(), _kl_ref(_h)) and np.isclose(kl_penalty(Tensor(np.full((4, 3), .5)), .05, 2.0).item(), 2 * 3 * .4946, atol=1e-3)
     def _kl_grad():
         t = Tensor(_h.copy(), True); kl_penalty(t, .05, 1.0).backward(); e = 1e-6; d = np.zeros_like(_h); d[2, 1] = e
         return t.grad is not None and np.isclose(t.grad[2, 1], (_kl_ref(_h + d) - _kl_ref(_h - d)) / (2 * e), rtol=1e-4)
     def _esparsos():
         with no_grad(): a, b, c = (m.encode(Xva).data.mean() for m in (dense, sparse_kl, sparse_l1))
         return b < a / 3 and c < a / 3 and kept(sparse_kl, Xva) < kept(dense, Xva) - .2
     ''', erradas=[("h.mean(axis=0)", "h.mean(axis=1, keepdims=True)"), ("((1 - rho) / (1 - q)).log()", "((1 - rho) / q).log()"), ("h.sum(axis=1).mean()", "h.sum()"), ("sparse_kl = train(AE(96, \"sigmoid\"), Xtr, penalty=kl_penalty)", "sparse_kl = train(AE(96, \"sigmoid\"), Xtr)")]),
   escolha(L("Um colega mostra um autoencoder 784 → 1.000 → 784, sem nenhuma restrição, com erro de reconstrução quase zero também no teste, e propõe usar o código de 1.000 números como entrada de um classificador. O que você responde?", "A colleague shows a 784 → 1,000 → 784 autoencoder, with no constraint at all, with almost zero reconstruction error on the test set too, and proposes using the 1,000-number code as input to a classifier. What do you answer?"),
     [(L("Que o erro baixo não prova nada: sem restrição e com código maior que a entrada, copiar já zera o erro. Teste se ele refaz até um risco", "That the low error proves nothing: with no constraint and a code larger than the input, copying zeroes the error. Test if it rebuilds a scratch"), True, L("É o teste do risco: se ele copia qualquer coisa, o código é só os pixels reembaralhados. Esparsidade, ruído na entrada ou um gargalo dão estrutura ao código.", "It is the scratch test: if it copies anything, the code is just the pixels reshuffled. Sparsity, input noise or a bottleneck give the code structure.")),
      (L("Que o resultado é ótimo: erro quase zero no conjunto de teste mostra que o código guardou toda a informação útil das imagens e generaliza para imagens novas", "That the result is great: almost zero error on the test set shows the code kept all the useful information in the images and generalises to new images"), False, L("Guardou toda a informação, inclusive a inútil: a identidade generaliza para qualquer imagem, porque não aprendeu nada sobre elas.", "It kept all the information, useless included: the identity generalises to any image, because it learned nothing about them.")),
      (L("Que é preciso diminuir a taxa de aprendizado e treinar mais épocas, porque erro tão baixo no teste costuma indicar vazamento entre treino e teste", "That the learning rate must be lowered and more epochs trained, because such a low test error usually indicates leakage between training and test"), False, L("Não é vazamento: a cópia zera o erro em qualquer conjunto. Treinar mais só aperfeiçoa a cópia.", "It is not leakage: copying zeroes the error on any set. Training more only perfects the copy."))],
     L("Um autoencoder é julgado pelo que o código **serve** para fazer, e não pela reconstrução. Erro perto de zero com código grande é sinal de alerta, não de sucesso.", "An autoencoder is judged by what its code is **good for**, not by the reconstruction. An error near zero with a large code is a warning sign, not a success."),
     [L("O que uma rede com mais números de código do que pixels consegue fazer sem aprender nada?", "What can a network with more code numbers than pixels do without learning anything?"), L("Lembre do risco da etapa 2.", "Remember the scratch from stage 2.")]),
   codigo(L("Sozinho: um gargalo para o Fashion-MNIST", "On your own: a bottleneck for Fashion-MNIST"), '''
     class Squeeze:
         """«x (B, 196) -> código (B, k) -> x̂ (B, 196), com k ≤ 16|x (B, 196) -> code (B, k) -> x̂ (B, 196), with k ≤ 16»"""
         #+ ___
         def __init__(self, k=16, seed=0):  #!
             r = np.random.default_rng(seed)  #!
             self.params = [param((196, k), rng=r), Tensor(np.zeros(k), True), param((k, 196), (1 / k) ** .5, r), Tensor(np.zeros(196), True)]  #!
         def encode(self, x):  #!
             return Tensor(x) @ self.params[0] + self.params[1]  #!
         def __call__(self, x):  #!
             return self.encode(x) @ self.params[2] + self.params[3]  #!

     def fit(model, X, steps=400, lr=0.01, seed=0):
         #+ ___
         r, opt = np.random.default_rng(seed), AdamW(model.params, lr=lr)  #!
         for _ in range(steps):  #!
             xb = X[r.integers(0, len(X), 64)]  #!
             loss = mse(model(xb), xb)  #!
             opt.zero_grad(); loss.backward(); opt.step()  #!
         return model  #!

     def per_class(model, X, y):
         """«erro de reconstrução médio de cada uma das 10 classes|mean reconstruction error of each of the 10 classes»"""
         #+ return ___
         with no_grad():  #!
             e = ((model(X).data - X) ** 2).mean(axis=1)  #!
         return [float(e[y == c].mean()) for c in range(10)]  #!

     model = fit(Squeeze(), Ftr)
     errs = per_class(model, Fva, yva)
     print("«código|code»:", model.encode(Fva[:1]).shape[1], "  «erro na validação|validation error»:", round(error(model, Fva), 4), "  PCA:", round(pca_error(16), 4))
     for c in np.argsort(errs)[::-1][:3]:
         print(f"  «pior|worst»: {FASHION[c]:12s} {errs[c]:.4f}")
     with no_grad():
         imagem([Fva[i].reshape(14, 14) for i in range(3)] + [model(Fva[:3]).data[i].reshape(14, 14) for i in range(3)])
     ''',
     [("Squeeze()(Fva[:3]).shape == (3, 196) and Squeeze().encode(Fva[:3]).shape[1] <= 16", L("`Squeeze` precisa devolver (3, 196) para 3 roupas, com um código de no máximo 16 números.", "`Squeeze` must return (3, 196) for 3 garments, with a code of at most 16 numbers.")),
      ("error(model, Fva) <= .016", L("O erro na validação passou de 0,016. Treine mais passos, ajuste a taxa ou alargue o código até 16.", "The validation error is above 0.016. Train more steps, tune the rate or widen the code up to 16.")),
      ("_nao_copia()", L("A reconstrução de ruído puro saiu boa demais: a rede está copiando, e não comprimindo. O gargalo precisa ser de verdade.", "The reconstruction of pure noise came out too good: the network is copying, not compressing. The bottleneck must be real.")),
      ("_classes()", L("`per_class` precisa devolver 10 erros, um por classe, iguais à média do erro quadrático das peças daquela classe.", "`per_class` must return 10 errors, one per class, equal to the mean squared error of that class's garments.")),
      ("_semente()", L("Com outra semente, o seu modelo ficou acima de 0,017. O resultado não pode depender de sorte.", "With another seed, your model came above 0.017. The result cannot depend on luck."))],
     L("Com 16 números no lugar de 196, as roupas voltam reconhecíveis, e o erro por classe conta onde o gargalo aperta: sandálias, bolsas e botas, cheias de detalhe e de forma variada, erram mais; casacos e tênis, de forma mais regular, menos. Em poucos segundos e com 400 peças, o PCA ainda ganha de um autoencoder simples. A vantagem dele aparece com dezenas de milhares de imagens, camadas não lineares e convoluções, e quando o código serve para outra coisa: busca de parecidos, detecção de anomalia, pré-treino.",
       "With 16 numbers instead of 196, the garments come back recognisable, and the per-class error tells where the bottleneck pinches: sandals, bags and boots, full of detail and varied in shape, make more error; coats and sneakers, more regular in shape, less. In a few seconds and with 400 items, PCA still beats a simple autoencoder. Its advantage shows up with tens of thousands of images, non-linear layers and convolutions, and when the code is used for something else: finding similar items, anomaly detection, pretraining."),
     [L("O desenho da etapa 1 serve: 196 → k → 196.", "The design from stage 1 works: 196 → k → 196."), L("400 passos com AdamW e taxa 0,01 bastam para um código de 16.", "400 steps with AdamW and a rate of 0.01 are enough for a 16-number code."), L("Erro por classe: ((x̂ − x)²).mean(axis=1), depois a média de cada classe.", "Per-class error: ((x̂ − x)²).mean(axis=1), then each class's mean.")],
     licao=[p("Monte um autoencoder subcompleto para as roupas do Fashion-MNIST (14 × 14 = 196 pixels) com no máximo 16 números de código, treine e diga quais classes ele reconstrói pior. Pode ser linear ou não linear, raso ou fundo.", "Build an undercomplete autoencoder for the Fashion-MNIST garments (14 × 14 = 196 pixels) with at most 16 code numbers, train it and say which classes it rebuilds worst. It can be linear or non-linear, shallow or deep."),
            p("O que se cobra: erro de validação até **0,016**, nada de copiar (o ruído puro não pode voltar bem), o erro de cada classe certo e o mesmo resultado com outra semente.", "What is required: validation error up to **0.016**, no copying (pure noise must not come back well), the right error for each class and the same result with another seed.")],
     dados=["fashion"], pronto=L("`Ftr` (400, 196) e `Fva` (100, 196): roupas do Fashion-MNIST de 0 a 1, com rótulos `ytr` e `yva`; `FASHION`, os nomes das classes; `mse(a, b)`, `error(model, X)` e `pca_error(k)`; do synapse, `Tensor`, `param`, `AdamW`, `no_grad`.", "`Ftr` (400, 196) and `Fva` (100, 196): Fashion-MNIST garments from 0 to 1, with labels `ytr` and `yva`; `FASHION`, the class names; `mse(a, b)`, `error(model, X)` and `pca_error(k)`; from synapse, `Tensor`, `param`, `AdamW`, `no_grad`."), sozinho=True,
     antes='''
import synapse
from synapse import Tensor, param, AdamW, no_grad
_F, _fy = fashion_mnist(); Ftr, Fva, ytr, yva = _F[:400].reshape(-1, 196), _F[400:].reshape(-1, 196), _fy[:400], _fy[400:]
def mse(a, b):
    d = a - b; return (d * d).mean()
def error(model, X):
    with no_grad(): return float(((np.asarray(getattr(model(X), "data", model(X))) - X) ** 2).mean())
def pca_error(k):
    m = Ftr.mean(axis=0); V = np.linalg.svd(Ftr - m, full_matrices=False)[2][:k]
    return float(((((Fva - m) @ V.T) @ V + m - Fva) ** 2).mean())
''',
     prova='''
     def _nao_copia(): return error(model, np.random.default_rng(1).random((50, 196))) > 4 * error(model, Fva)
     def _classes():
         e = per_class(model, Fva, yva)
         with no_grad(): q = ((model(Fva).data - Fva) ** 2).mean(axis=1)
         return len(e) == 10 and np.allclose(e, [q[yva == c].mean() for c in range(10)])
     def _semente():
         try: m = fit(Squeeze(seed=4), Ftr, seed=4)
         except TypeError: m = fit(Squeeze(), Ftr)
         return error(m, Fva) <= .017
     ''', erradas=[("return Tensor(x) @ self.params[0] + self.params[1]", "return Tensor(x)"), ("loss = mse(model(xb), xb)", "loss = mse(model(xb), xb * 0)"), ("return [float(e[y == c].mean()) for c in range(10)]", "return [float(e.mean())] * 10")])],
  L("Autoencoder vale pelo que o **código** aprende, não pela reconstrução. Gargalo, esparsidade (L1 ou KL) ou ruído impedem a cópia; o sobrecompleto sem restrição aprende a **identidade**.", "An autoencoder is worth what its **code** learns, not its reconstruction. A bottleneck, sparsity (L1 or KL) or noise prevent copying; the unconstrained overcomplete one learns the **identity**."),
  [L("No trabalho, autoencoders aparecem como compressores aprendidos (o espaço latente da Stable Diffusion vem de um autoencoder), em busca por semelhança e em detecção de anomalia, quando há muitos exemplos normais e poucos defeitos.", "At work, autoencoders show up as learned compressors (Stable Diffusion's latent space comes from an autoencoder), in similarity search and in anomaly detection, when there are many normal examples and few defects."),
   L("Limite: a reconstrução mede pixel a pixel, e um deslocamento pequeno parece um erro grande. Para imagens de verdade usam-se convoluções e perdas melhores que o erro quadrático. Dados: Fashion-MNIST, © 2017 Zalando SE, licença MIT (500 peças do conjunto de teste, reduzidas a 14 × 14); dígitos do Optical Recognition of Handwritten Digits (E. Alpaydin e C. Kaynak, UCI), CC BY 4.0.", "Limit: reconstruction is measured pixel by pixel, and a small shift looks like a big error. For real images, convolutions and better losses than squared error are used. Data: Fashion-MNIST, © 2017 Zalando SE, MIT licence (500 items from the test set, reduced to 14 × 14); digits from Optical Recognition of Handwritten Digits (E. Alpaydin and C. Kaynak, UCI), CC BY 4.0.")],
  ["https://www.deeplearningbook.org/contents/autoencoders.html", "https://web.stanford.edu/class/cs294a/sparseAutoencoder.pdf", "https://github.com/zalandoresearch/fashion-mnist", "https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits"])
