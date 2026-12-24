"""Oficina 8 (mundo 9): convolução, pooling, resíduo e uma CNN que ganha da rede densa."""
from oficinas.base import *  # noqa: F403

O = oficina("cnn", 9, "lente", L("A convolução por dentro", "Inside the convolution"),
  L("O filtro que desliza, escrito por você; o campo receptivo, o atalho residual e uma CNN pequena que ganha de uma rede densa.", "The sliding filter, written by you; the receptive field, the residual shortcut and a small CNN that beats a dense network."),
  "axolotl", 80,
  L("O leitor de etiquetas do aquário precisa reconhecer dígitos escritos à mão numa câmera barata: imagens de 8 × 8 e um orçamento de **6.000 parâmetros**. Uma rede densa cabe, mas se perde quando o papel sai um pixel do lugar. O Axolotl aposta numa lente que desliza.",
    "The aquarium's label reader must recognise handwritten digits on a cheap camera: 8 × 8 images and a budget of **6,000 parameters**. A dense network fits, but it gets lost when the paper shifts by one pixel. Axolotl bets on a sliding lens."),
  [p("**O tamanho da saída.** Entrada de lado n, filtro k, borda p (padding), passo s (stride): a saída tem lado ⌊(n + 2p − k) / s⌋ + 1. Entrada 8, filtro 3, borda 1, passo 1: (8 + 2 − 3) + 1 = **8**, o mesmo tamanho. Com passo 2: ⌊7 / 2⌋ + 1 = **4**.",
     "**The output size.** Input side n, filter k, border p (padding), stride s: the output side is ⌊(n + 2p − k) / s⌋ + 1. Input 8, filter 3, padding 1, stride 1: (8 + 2 − 3) + 1 = **8**, the same size. With stride 2: ⌊7 / 2⌋ + 1 = **4**."),
   p("**Por que tão poucos pesos?** Uma camada densa de 8 × 8 para 8 × 8 × 16 tem 64 × 1024 = 65.536 pesos. Uma convolução 3 × 3 com 16 filtros tem 3 · 3 · 1 · 16 + 16 = **160**. O filtro é o mesmo em todas as posições: um traço vertical é um traço vertical em qualquer canto.",
     "**Why so few weights?** A dense layer from 8 × 8 to 8 × 8 × 16 has 64 × 1024 = 65,536 weights. A 3 × 3 convolution with 16 filters has 3 · 3 · 1 · 16 + 16 = **160**. The filter is the same at every position: a vertical stroke is a vertical stroke in any corner."),
   ler('''
   # «um filtro de borda vertical sobre uma imagem clara à esquerda e escura à direita|a vertical-edge filter over an image that is bright on the left and dark on the right»
   image  = [[9, 9, 0, 0],          kernel = [[1, 0, -1],
             [9, 9, 0, 0],                    [1, 0, -1],
             [9, 9, 0, 0]]                    [1, 0, -1]]
   # «posição 0: 3·9 − 3·0 = 27     posição 1: 3·9 − 3·0 = 27|position 0: 3·9 − 3·0 = 27     position 1: 3·9 − 3·0 = 27»
   # «numa região lisa: 3·9 − 3·9 = 0. O filtro só responde à mudança.|on a flat region: 3·9 − 3·9 = 0. The filter only responds to change.»
   ''', "Multiplicar, somar, andar uma casa. As bibliotecas chamam de convolução, mas não viram o filtro: a rigor, é correlação cruzada.", "Multiply, add, move one step. Libraries call it convolution but do not flip the filter: strictly, it is cross-correlation."),
   p("O shape padrão do PyTorch é **(B, C, H, W)**: lote, canais, altura, largura. O peso é (saídas, entradas, k, k).", "PyTorch's standard shape is **(B, C, H, W)**: batch, channels, height, width. The weight is (outputs, inputs, k, k).")],
  [termo(L("Campo receptivo", "Receptive field"), L("O pedaço da imagem original que influencia um único número lá na frente.", "The piece of the original image that influences a single number further on.")),
   termo(L("Atalho residual", "Residual shortcut"), L("Somar a entrada à saída do bloco: x + f(x). O gradiente ganha um caminho direto.", "Adding the input to the block's output: x + f(x). The gradient gains a direct path."))],
  [codigo(L("O filtro que desliza", "The sliding filter"), '''
     def conv2d(image, kernel, stride=1, padding=0):
         """image (H, W), kernel (k, k) -> «imagem de respostas|image of responses»"""
         image = np.pad(image, padding)
         k = kernel.shape[0]
         H, W = image.shape
         out = np.zeros(((H - k) // stride + 1, «=(W - k) // stride + 1=»))
         for i in range(out.shape[0]):
             for j in range(out.shape[1]):
                 #+ patch = ___
                 patch = image[i * stride:i * stride + k, j * stride:j * stride + k]  #!
                 out[i, j] = «=(patch * kernel).sum()=»
         return out

     vertical = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]])
     digit = X[2]
     answer = conv2d(digit, vertical, padding=1)
     half = conv2d(digit, vertical, stride=2, padding=1)
     print(digit.shape, "->", answer.shape, "->", half.shape)
     imagem([digit, answer, answer.clip(0)], ["«dígito|digit»", "«borda|edge»", "relu"])
     ''',
     [("conv2d(np.ones((5, 7)), np.ones((3, 3))).shape == (3, 5) and conv2d(np.ones((8, 8)), np.ones((3, 3)), 2, 1).shape == (4, 4)", L("O shape da saída está errado. Largura: (W − k) // stride + 1, e o padding já entrou em W.", "The output shape is wrong. Width: (W − k) // stride + 1, and the padding is already inside W.")),
      ("_igual(1, 0)", L("Com passo 1 as respostas não batem. O recorte tem k linhas e k colunas a partir de (i, j), multiplicado casa a casa pelo filtro e somado.", "With stride 1 the responses do not match. The patch has k rows and k columns from (i, j), multiplied cell by cell by the filter and summed.")),
      ("_igual(2, 1) and _igual(3, 2)", L("Com passo 1 deu certo; com passo maior, não. A posição na imagem é i · stride, e não i.", "It worked with stride 1 but not with a larger stride. The position in the image is i · stride, not i."))],
     L("Quatro laços escondidos: linhas, colunas e os dois dentro do `sum`. Repare na imagem do meio: positivo onde o traço termina à direita, negativo onde ele começa. Um filtro só já descreve a forma do dígito.",
       "Four hidden loops: rows, columns and the two inside `sum`. Look at the middle image: positive where the stroke ends on the right, negative where it starts. A single filter already describes the digit's shape."),
     [L("O canto do recorte é (i·stride, j·stride).", "The patch's corner is (i·stride, j·stride)."), L("image[a:a + k, b:b + k] recorta k × k.", "image[a:a + k, b:b + k] cuts a k × k piece."), L("Multiplique casa a casa com * e some tudo.", "Multiply cell by cell with * and add everything.")],
     licao=[p("Escreva a convolução do jeito mais literal: para cada posição da saída, recorte um pedaço k × k da imagem, multiplique casa a casa pelo filtro e some. Com `stride` 2, o recorte anda de dois em dois.", "Write convolution in the most literal way: for each output position, cut a k × k patch of the image, multiply it cell by cell by the filter and add. With `stride` 2, the patch moves two steps at a time.")],
     dados=["digitos"], pronto=L("`X`: 1797 dígitos de 8 × 8, com valores de 0 a 1; `y`: o dígito de cada um.", "`X`: 1797 digits of 8 × 8, with values from 0 to 1; `y`: the digit of each."), antes="X, y = digitos()",
     prova='''
     def _igual(s, p):
         r = np.random.default_rng(s); a, k = r.normal(size=(9, 7)), r.normal(size=(3, 3)); q = np.pad(a, p); f = conv2d(a, k, s, p)
         return all(abs(f[i, j] - sum(q[i*s+u, j*s+v] * k[u, v] for u in range(3) for v in range(3))) < 1e-9 for i in range(f.shape[0]) for j in range(f.shape[1]))
     ''', erradas=[("image[i * stride:i * stride + k, j * stride:j * stride + k]", "image[i:i + k, j:j + k]"), ("(patch * kernel).sum()", "(patch @ kernel).sum()"), ("(W - k) // stride + 1", "W // stride")]),
   codigo(L("Sem laço de pixels: canais, lotes e max pooling", "No pixel loops: channels, batches and max pooling"), '''
     from numpy.lib.stride_tricks import sliding_window_view

     def conv_forward(x, W, b):
         """x (B, C, H, W_), W (O, C, k, k), b (O,) -> (B, O, H-k+1, W_-k+1)"""
         k = W.shape[-1]
         windows = sliding_window_view(x, (k, k), axis=(2, 3))    # (B, C, H', W', k, k)
         return np.einsum("«=bchwij,ocij->bohw=»", windows, W, optimize=True) + b[:, None, None]

     def max_pool(x, k=2):
         B, C, H, W_ = x.shape
         #+ ___
         #+ return ___
         blocks = x[:, :, :H // k * k, :W_ // k * k].reshape(B, C, H // k, k, W_ // k, k)  #!
         return blocks.max(axis=(3, 5))  #!

     def pool_backward(x, dout, k=2):
         """«devolve o gradiente só para quem venceu em cada bloco|returns the gradient only to the winner of each block»"""
         up = max_pool(x, k).repeat(k, axis=2).repeat(k, axis=3)
         winners = (x == up)
         return winners * dout.repeat(k, axis=2).repeat(k, axis=3)

     rng = np.random.default_rng(0)
     x = rng.normal(size=(2, 3, 8, 8))
     h = conv_forward(x, rng.normal(size=(5, 3, 3, 3)), np.zeros(5))
     print(x.shape, "-> conv ->", h.shape, "-> pool ->", max_pool(h).shape)
     ''',
     [("_conv()", L("A saída não bate com o laço. No einsum: b, h, w sobrevivem; c, i, j aparecem na janela e no filtro, e somem (são somados); o entra pelo filtro.", "The output does not match the loop. In the einsum: b, h, w survive; c, i, j appear in the window and the filter, and vanish (they are summed); o comes from the filter.")),
      ("max_pool(np.zeros((2, 3, 8, 6))).shape == (2, 3, 4, 3)", L("O pooling 2 × 2 precisa dividir altura e largura por 2 e manter lote e canais.", "The 2 × 2 pooling must halve height and width and keep batch and channels.")),
      ("_pool()", L("O shape está certo, mas os valores não. Ao dobrar em blocos, a ordem dos eixos é (B, C, H/k, **k**, W/k, **k**): os dois k ficam ao lado do seu lado da imagem.", "The shape is right but the values are not. When folding into blocks, the axis order is (B, C, H/k, **k**, W/k, **k**): each k sits next to its own side of the image.")),
      ("pool_backward(np.arange(16.).reshape(1, 1, 4, 4), np.ones((1, 1, 2, 2))).sum() == 4", L("Na volta, só o vencedor de cada bloco recebe gradiente: 4 blocos, 4 vencedores.", "On the way back, only each block's winner gets gradient: 4 blocks, 4 winners."))],
     L("`einsum` diz a conta em letras: quem não aparece à direita da seta é somado. Na volta, o max pooling manda a culpa inteira para o vencedor e zero para os outros (num empate, esta versão manda a todos os empatados; o PyTorch escolhe um só). Uma convolução na placa de vídeo faz exatamente esta conta, com multiplicações de matriz por trás.",
       "`einsum` spells the computation in letters: whatever is missing on the right of the arrow is summed. On the way back, max pooling sends all the blame to the winner and zero to the rest (on a tie, this version sends it to every tied value; PyTorch picks just one). A convolution on a GPU does exactly this computation, with matrix multiplications underneath."),
     [L("Janelas: b c h w i j. Filtros: o c i j. O que sobra na saída?", "Windows: b c h w i j. Filters: o c i j. What remains in the output?"), L("O texto do einsum é \"bchwij,ocij->bohw\".", "The einsum string is \"bchwij,ocij->bohw\"."), L("x.reshape(B, C, H//k, k, W_//k, k).max(axis=(3, 5))", "x.reshape(B, C, H//k, k, W_//k, k).max(axis=(3, 5))")],
     licao=[p("A versão com laços é clara e lenta. Reescreva sem laço: a convolução com `einsum`, em que cada letra é um eixo (b lote, c canal, h e w posição, i e j dentro da janela, o filtro de saída), e o pooling dobrando a imagem em blocos k × k com `reshape`. Exemplo de einsum: `\"ij,jk->ik\"` é a multiplicação de matrizes, porque o j some.", "The version with loops is clear and slow. Rewrite it with no loop: convolution with `einsum`, where each letter is an axis (b batch, c channel, h and w position, i and j inside the window, o output filter), and pooling by folding the image into k × k blocks with `reshape`. An einsum example: `\"ij,jk->ik\"` is matrix multiplication, because j vanishes.")],
     prova='''
     def _conv():
         r = np.random.default_rng(1); x, W, b = r.normal(size=(2, 3, 6, 5)), r.normal(size=(4, 3, 3, 3)), r.normal(size=4); f = conv_forward(x, W, b)
         return f.shape == (2, 4, 4, 3) and all(abs(f[n, o, i, j] - ((x[n, :, i:i+3, j:j+3] * W[o]).sum() + b[o])) < 1e-9 for n in range(2) for o in range(4) for i in range(4) for j in range(3))
     def _pool():
         x = np.random.default_rng(2).normal(size=(2, 3, 6, 4)); f = max_pool(x); return all(f[n, c, i, j] == x[n, c, 2*i:2*i+2, 2*j:2*j+2].max() for n in range(2) for c in range(3) for i in range(3) for j in range(2))
     ''', erradas=[("H // k, k, W_ // k, k)", "H // k, W_ // k, k, k)"), ("bchwij,ocij->bohw", "bchwij,ocji->bohw"), (".max(axis=(3, 5))", ".mean(axis=(3, 5))")]),
   com(numero(L("Uma rede tem, em ordem: conv 3 × 3, conv 3 × 3, max pool 2 × 2 (passo 2) e conv 3 × 3. As convoluções têm passo 1. Qual é o lado, em pixels, do campo receptivo de um número da saída?",
                "A network has, in order: 3 × 3 conv, 3 × 3 conv, 2 × 2 max pool (stride 2) and 3 × 3 conv. The convolutions have stride 1. What is the side, in pixels, of the receptive field of one output number?"), 10,
     L("1 → 3 → 5 → 6 → **10**. O pooling soma só 1, mas dobra o salto: depois dele, a conv 3 × 3 enxerga 2 casas × 2 pixels = 4 pixels a mais. É assim que redes de 3 × 3 enxergam objetos inteiros.",
       "1 → 3 → 5 → 6 → **10**. The pooling adds only 1, but doubles the jump: after it, the 3 × 3 conv sees 2 cells × 2 pixels = 4 more pixels. This is how 3 × 3 networks see whole objects."),
     [L("Cada camada soma (k − 1) × salto. O salto começa em 1 e é multiplicado pelo stride de cada camada.", "Each layer adds (k − 1) × jump. The jump starts at 1 and is multiplied by each layer's stride."), L("conv: +2; conv: +2; pool: +1 e o salto vira 2; conv: +2 × 2.", "conv: +2; conv: +2; pool: +1 and the jump becomes 2; conv: +2 × 2.")], unidade=L("pixels", "pixels"), tolerancia=0),
     p("Antes de treinar, vale perguntar o que um número da saída **consegue ver**. Se o defeito que você procura tem 40 pixels e o campo receptivo tem 10, nenhuma quantidade de dados resolve.", "Before training, it is worth asking what one output number **can see**. If the defect you are looking for is 40 pixels wide and the receptive field is 10, no amount of data will help."),
     p("**Exemplo.** Duas convs 3 × 3 com passo 2: a primeira soma 2 × 1 e o salto vira 2; a segunda soma 2 × 2. Total: 1 + 2 + 4 = **7**.", "**Example.** Two 3 × 3 convs with stride 2: the first adds 2 × 1 and the jump becomes 2; the second adds 2 × 2. Total: 1 + 2 + 4 = **7**.")),
   codigo(L("Vinte camadas, com e sem atalho", "Twenty layers, with and without a shortcut"), '''
     def gradient_sizes(residual, depth=20, width=32):
         """«tamanho do gradiente que chega em cada camada, da primeira à última|size of the gradient that reaches each layer, from first to last»"""
         rng = np.random.default_rng(0)
         Ws = [rng.normal(0, 0.5 * np.sqrt(2 / width), (width, width)) for _ in range(depth)]
         h, cache = rng.normal(size=(64, width)), []
         for W in Ws:                                  # «ida|forward»
             z = h @ W
             cache.append(z)
             out = np.maximum(0, z)
             h = «=h + out=» if residual else out
         g = np.ones_like(h)
         sizes = []
         for W, z in zip(Ws[::-1], cache[::-1]):       # «volta|backward»
             branch = (g * (z > 0)) @ W.T
             g = «=g + branch=» if residual else branch
             sizes.append(np.linalg.norm(g))
         return sizes[::-1]

     plain, shortcut = gradient_sizes(False), gradient_sizes(True)
     print(f"«sem atalho|no shortcut»: {plain[0]:.2e}    «com atalho|with shortcut»: {shortcut[0]:.2e}")
     layers = np.arange(1, 21)
     plotar(layers, np.log10(plain), nome="«sem atalho|no shortcut»", tinta="ambar")
     plotar(layers, np.log10(shortcut), nome="«com atalho|with shortcut»", tinta="ciano")
     ''',
     [("np.allclose(gradient_sizes(False, 5, 8), _ref(False, 5, 8))", L("O caminho sem atalho mudou. Mexa só nos casos `if residual`.", "The path without a shortcut changed. Only touch the `if residual` cases.")),
      ("_ida()", L("Na ida, o bloco residual devolve a entrada **mais** a saída da ReLU: h + out.", "In the forward pass, the residual block returns the input **plus** the ReLU's output: h + out.")),
      ("np.allclose(gradient_sizes(True, 6, 8), _ref(True, 6, 8))", L("Na volta, a soma copia o gradiente para os dois caminhos. A entrada recebe g pelo atalho e `branch` pelo ramo; os dois se somam.", "On the way back, a sum copies the gradient to both paths. The input receives g through the shortcut and `branch` through the branch; the two add up."))],
     L("Sem atalho, cada camada encolhe o gradiente e a primeira quase não recebe nada. Com x + f(x), a derivada é 1 + f′(x): existe sempre uma estrada sem pedágio até o começo. Foi o que permitiu sair de 20 para 152 camadas em 2015, e está em todo Transformer. Repare que ele também pode **crescer**: por isso vem sempre acompanhado de normalização.",
       "Without a shortcut, each layer shrinks the gradient and the first receives almost nothing. With x + f(x), the derivative is 1 + f′(x): there is always a toll-free road to the start. It is what made the jump from 20 to 152 layers possible in 2015, and it is in every Transformer. Notice that it can also **grow**: that is why it always comes with normalisation."),
     [L("Residual: a saída do bloco é entrada + ramo.", "Residual: the block's output is input + branch."), L("Uma soma, na volta, entrega o mesmo gradiente aos dois lados.", "A sum, on the way back, delivers the same gradient to both sides."), L("h + out na ida; g + branch na volta.", "h + out in the forward pass; g + branch in the backward pass.")],
     licao=[p("A função empilha 20 camadas e mede o gradiente que chega em cada uma. Complete só o caso residual, na ida e na volta: o bloco devolve x + f(x).", "The function stacks 20 layers and measures the gradient that reaches each one. Complete only the residual case, forward and backward: the block returns x + f(x).")],
     visor={"eixos": {"x": L("camada", "layer"), "y": L("log₁₀ do gradiente", "log₁₀ of the gradient")}},
     prova='''
     def _ref(res, depth, width, volta=True):
         rng = np.random.default_rng(0); Ws = [rng.normal(0, 0.5 * np.sqrt(2 / width), (width, width)) for _ in range(depth)]
         h, c = rng.normal(size=(64, width)), []
         for W in Ws: z = h @ W; c.append(z); o = np.maximum(0, z); h = h + o if res else o
         g, s = np.ones_like(h), []
         for W, z in zip(Ws[::-1], c[::-1]):
             b = (g * (z > 0)) @ W.T; g = (g + b if volta else b) if res else b; s.append(np.linalg.norm(g))
         return s[::-1]
     def _ida(): f = gradient_sizes(True, 6, 8)[-1]; return any(np.isclose(f, _ref(True, 6, 8, v)[-1]) for v in (True, False))
     ''', erradas=[("h + out", "out"), ("g + branch", "branch"), ("g + branch", "g * branch")]),
   codigo(L("Sozinho: a CNN de 6.000 parâmetros", "On your own: the 6,000-parameter CNN"), '''
     class CNN:
         """x (B, 1, 8, 8) -> logits (B, 10), «com no máximo 6000 parâmetros|with at most 6000 parameters»"""
         def __init__(self, seed=0):
             #+ ___
             #+ self.params = ___
             rng = np.random.default_rng(seed)  #!
             self.params = [param((12, 1, 3, 3), rng=rng), Tensor(np.zeros((12, 1, 1)), True),  #!
                            param((24, 12, 3, 3), rng=rng), Tensor(np.zeros((24, 1, 1)), True),  #!
                            param((96, 10), 0.05, rng), Tensor(np.zeros(10), True)]  #!

         def __call__(self, x):
             #+ return ___
             W1, b1, W2, b2, W3, b3 = self.params  #!
             h = (conv2d(as_tensor(x), W1) + b1).relu()              # (B, 12, 6, 6)  #!
             h = (conv2d(h, W2) + b2).relu()                         # (B, 24, 4, 4)  #!
             h = max_pool2d(h, 2)                                    # (B, 24, 2, 2)  #!
             return h.reshape(len(h.data), -1) @ W3 + b3  #!

     def train(model, X, y, epochs=8, lr=0.004, batch=64, seed=0):
         #+ ___
         rng = np.random.default_rng(seed)  #!
         opt = AdamW(model.params, lr=lr, weight_decay=0.01)  #!
         for _ in range(epochs):  #!
             order = rng.permutation(len(X))  #!
             for i in range(0, len(X), batch):  #!
                 idx = order[i:i + batch]  #!
                 loss = cross_entropy(model(X[idx]), y[idx])  #!
                 opt.zero_grad()  #!
                 loss.backward()  #!
                 opt.step()  #!

     model = CNN()
     train(model, Xtr, ytr)
     print("«parâmetros|parameters»:", count(model), "  «densa|dense»:", count(dense))
     print(f"«validação|validation»:     CNN {accuracy(model, Xva, yva):.1%}  «densa|dense» {accuracy(dense, Xva, yva):.1%}")
     print(f"«deslocada|shifted»:     CNN {accuracy(model, shift(Xva), yva):.1%}"
           f"  «densa|dense» {accuracy(dense, shift(Xva), yva):.1%}")
     imagem(list(model.params[0].data[:6, 0]), [f"«filtro|filter» {i}" for i in range(6)])
     ''',
     [("CNN()(Xtr[:5]).data.shape == (5, 10)", L("Para 5 imagens (5, 1, 8, 8), a rede precisa devolver 10 logits por imagem: (5, 10). Imprima o shape depois de cada camada.", "For 5 images (5, 1, 8, 8), the network must return 10 logits per image: (5, 10). Print the shape after each layer.")),
      ("count(CNN()) <= 6000", L("O modelo passou de 6.000 parâmetros. Quase sempre o culpado é a camada densa do fim: um pooling antes dela corta o tamanho.", "The model exceeds 6,000 parameters. The usual culprit is the final dense layer: pooling before it cuts the size.")),
      ("any(q.data.ndim == 4 for q in CNN().params)", L("Não há nenhum filtro (peso de 4 eixos) em `params`. Use `conv2d`.", "There is no filter (a weight with 4 axes) in `params`. Use `conv2d`.")),
      ("_seguro()", L("Alguma coisa em `params` não recebe gradiente. Todo peso precisa participar da conta e ter `requires_grad=True` (o `param` já faz isso).", "Something in `params` gets no gradient. Every weight must take part in the computation and have `requires_grad=True` (`param` already does that).")),
      ("accuracy(model, Xva, yva) >= .95", L("Validação abaixo de 95%. Confira a ReLU entre as convoluções, mais épocas ou uma taxa entre 0,002 e 0,01.", "Validation below 95%. Check the ReLU between convolutions, more epochs or a rate between 0.002 and 0.01.")),
      ("_teste() >= .94", L("A validação passou, mas o **teste** guardado (300 dígitos que você não viu) ficou abaixo de 94%, treinando de novo com outra semente. Seu resultado dependeu de sorte?", "Validation passed, but the held-out **test** (300 digits you have not seen) came below 94% when retrained with another seed. Was your result luck?"))],
     L("Com menos parâmetros, a CNN empata ou ganha da densa nas imagens centradas e cai menos quando a imagem anda um pixel. Mas cai bastante: a convolução acompanha o deslocamento, e quem lê as posições no fim é uma camada densa. Pooling e dados deslocados no treino (aumento de dados) resolvem o resto.",
       "With fewer parameters, the CNN matches or beats the dense network on centred images and drops less when the image moves by one pixel. But it still drops a lot: convolution follows the shift, yet a dense layer reads the positions at the end. Pooling and shifted training data (augmentation) handle the rest."),
     [L("Um desenho que cabe: conv 12 filtros → relu → conv 24 → relu → max pool → densa para 10.", "A design that fits: conv 12 filters → relu → conv 24 → relu → max pool → dense to 10."), L("8 → 6 → 4 → 2 de lado, com 24 canais: a densa recebe 24 · 2 · 2 = 96 números.", "Side 8 → 6 → 4 → 2, with 24 channels: the dense layer receives 24 · 2 · 2 = 96 numbers."), L("O viés de uma conv precisa ter shape (filtros, 1, 1) para somar em cada canal.", "A conv's bias needs shape (filters, 1, 1) to add to each channel."), L("O treino é o laço de sempre com AdamW, em lotes de 64.", "Training is the usual loop with AdamW, in batches of 64.")],
     licao=[p("Monte a rede e o treino. O que se cobra: no máximo **6.000 parâmetros**, pelo menos um filtro convolucional, **95%** na validação e **94%** num teste guardado, com o treino refeito em outra semente. A rede densa da bancada tem 5.860 parâmetros e é a marca a bater.", "Build the network and the training. What is required: at most **6,000 parameters**, at least one convolutional filter, **95%** on validation and **94%** on a held-out test, with training redone from another seed. The dense network on the bench has 5,860 parameters and is the mark to beat.")],
     dados=["digitos"], pronto=L("`Xtr`, `ytr` (1197), `Xva`, `yva` (300) com shape (N, 1, 8, 8); do synapse: `Tensor`, `param(shape, std, rng)`, `conv2d(x, W)`, `max_pool2d(x, k)`, `AdamW`, `cross_entropy`; `count`, `accuracy`, `shift` e a rede densa `dense`, já treinada.", "`Xtr`, `ytr` (1197), `Xva`, `yva` (300) with shape (N, 1, 8, 8); from synapse: `Tensor`, `param(shape, std, rng)`, `conv2d(x, W)`, `max_pool2d(x, k)`, `AdamW`, `cross_entropy`; `count`, `accuracy`, `shift` and the dense network `dense`, already trained."), sozinho=True,
     antes='''
     import synapse
     from synapse import Tensor, as_tensor, param, conv2d, max_pool2d, AdamW, cross_entropy, no_grad
     _X, _y = digitos(); _o = np.random.default_rng(0).permutation(len(_X)); _X, _y = _X[_o][:, None], _y[_o]
     Xtr, ytr, Xva, yva, _Xte, _yte = _X[:1197], _y[:1197], _X[1197:1497], _y[1197:1497], _X[1497:], _y[1497:]
     def count(m): return int(sum(q.data.size for q in m.params))
     def accuracy(m, X, y):
         with no_grad(): return float((m(X).data.argmax(axis=1) == y).mean())
     def shift(X): return np.pad(X, ((0, 0), (0, 0), (0, 0), (1, 0)))[..., :-1]
     class _Dense:
         def __init__(self):
             r = np.random.default_rng(0); self.params = [param((64, 78), rng=r), Tensor(np.zeros(78), True), param((78, 10), .05, r), Tensor(np.zeros(10), True)]
             opt = AdamW(self.params, lr=.004, weight_decay=.01)
             for _ in range(12):
                 o = r.permutation(1197)
                 for i in range(0, 1197, 64):
                     l = cross_entropy(self(Xtr[o[i:i+64]]), ytr[o[i:i+64]]); opt.zero_grad(); l.backward(); opt.step()
         def __call__(self, X): a, b, c, d = self.params; return (Tensor(np.asarray(X).reshape(len(X), -1)) @ a + b).relu() @ c + d
     dense = _Dense()
     ''',
     prova='''
     def _seguro():
         m = CNN(); cross_entropy(m(Xtr[:32]), ytr[:32]).backward(); return all(q.grad is not None and np.any(q.grad) for q in m.params)
     def _teste():
         try: m = CNN(3)
         except TypeError: m = CNN()
         train(m, Xtr, ytr); return accuracy(m, _Xte, _yte)
     ''', erradas=[("(conv2d(as_tensor(x), W1) + b1).relu()", "conv2d(as_tensor(x), W1)"), ("            opt.step()\n", ""), ("h = max_pool2d(h, 2)", "h = h * 1")])],
  L("Convolução é **o mesmo filtro em todo lugar**: poucos pesos e tolerância a deslocamento. Campo receptivo cresce (k − 1) × salto por camada; o **atalho** mantém o gradiente vivo.", "Convolution is **the same filter everywhere**: few weights and tolerance to shifts. The receptive field grows (k − 1) × jump per layer; the **shortcut** keeps the gradient alive."),
  [L("Na prática quase ninguém treina uma CNN do zero: parte-se de uma ResNet ou ConvNeXt pré-treinada e se ajustam as últimas camadas com algumas centenas de fotos próprias.", "In practice almost nobody trains a CNN from scratch: people start from a pretrained ResNet or ConvNeXt and tune the last layers with a few hundred of their own photos."),
   L("Limite: dígitos de 8 × 8 são fáceis. 96% aqui não diz nada sobre uma câmera de rua. O teste precisa vir do lugar onde o modelo vai trabalhar.", "Limit: 8 × 8 digits are easy. 96% here says nothing about a street camera. The test must come from where the model will work.")],
  ["https://arxiv.org/abs/1512.03385", "https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html", "https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits"])
