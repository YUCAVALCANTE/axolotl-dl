"""Oficina 16 (mundo 10): data augmentation e transfer learning com uma rede pré-treinada, medidos contra treinar do zero."""
from oficinas.base import *  # noqa: F403

BASE = '''
import synapse
from synapse import Tensor, param, AdamW, cross_entropy, no_grad, conv2d, max_pool2d
_X, _y = digitos(); _o = np.random.default_rng(0).permutation(len(_X)); _X, _y = _X[_o][:, None], _y[_o]
XB, yB = _X[_y >= 5], _y[_y >= 5] - 5
def few(n, seed=0):
    r = np.random.default_rng(seed); i = np.concatenate([r.choice(np.flatnonzero(yB[:400] == c), n, replace=False) for c in range(5)])
    return XB[i], yB[i]
def _camera(X, r):
    P = np.pad(X, ((0, 0), (0, 0), (1, 1), (1, 1))); a = r.integers(0, 3, (len(X), 2))
    return np.stack([P[k, :, a[k, 0]:a[k, 0] + 8, a[k, 1]:a[k, 1] + 8] for k in range(len(X))])
Xtest, ytest = XB[400:], yB[400:]
Xcam, ycam = _camera(Xtest, np.random.default_rng(9)), ytest
'''

MODELO = '''
class Body:
    """conv 1→8, ReLU, conv 8→16, ReLU, max pool: (B, 1, 8, 8) -> (B, 64)"""
    def __init__(self, seed=0):
        r = np.random.default_rng(seed); self.params = [param((8, 1, 3, 3), rng=r), Tensor(np.zeros((8, 1, 1)), True), param((16, 8, 3, 3), rng=r), Tensor(np.zeros((16, 1, 1)), True)]
    def load(self, weights):
        for p, w in zip(self.params, weights): p.data = np.array(w, dtype=float)
        return self
    def __call__(self, x):
        a, b, c, d = self.params; x = x if isinstance(x, Tensor) else Tensor(x)
        return max_pool2d((conv2d((conv2d(x, a) + b).relu(), c) + d).relu(), 2).reshape(len(x.data), -1)
class Head:
    def __init__(self, n=5, seed=0):
        r = np.random.default_rng(seed); self.params = [param((64, n), .05, r), Tensor(np.zeros(n), True)]
    def __call__(self, f): return (f if isinstance(f, Tensor) else Tensor(f)) @ self.params[0] + self.params[1]
def fit(params, forward, X, y, epochs, lr, seed=0, batch=32):
    r, opt = np.random.default_rng(seed), AdamW(list(params), lr=lr, weight_decay=.01)
    for _ in range(epochs):
        o = r.permutation(len(X))
        for i in range(0, len(X), batch):
            j = o[i:i + batch]; l = cross_entropy(forward(X[j]), y[j]); opt.zero_grad(); l.backward(); opt.step()
def accuracy(forward, X, y):
    with no_grad(): return float((np.asarray(forward(X).data).argmax(axis=1) == y).mean())
def random_shift(X, rng):
    P = np.pad(X, ((0, 0), (0, 0), (1, 1), (1, 1))); a = rng.integers(0, 3, (len(X), 2))
    return np.stack([P[k, :, a[k, 0]:a[k, 0] + 8, a[k, 1]:a[k, 1] + 8] for k in range(len(X))])
def scratch(Xf, yf, seed=0, epochs=40):
    b, h = Body(seed + 10), Head(5, seed); fit(b.params + h.params, lambda x: h(b(x)), Xf, yf, epochs, .01, seed); return lambda x: h(b(x))
'''

def _mais(a, b):
    return {k: a[k] + b[k] for k in a}


PRONTO_MOD = L("`Body` (conv 1→8, conv 8→16, max pool: 64 números por imagem) com `.load(pesos)`; `Head(n)`, uma densa 64 → n; `fit(params, forward, X, y, epochs, lr, seed)`, que treina só os `params` que recebe; `accuracy(forward, X, y)`; `few(n, seed)`, n imagens por classe dos dígitos 5 a 9 (rótulos 0 a 4); `Xtest`, `ytest` (496 centradas) e `Xcam`, `ycam` (as mesmas, deslocadas pela câmera nova); `pretrained_body()`, os pesos já treinados nos dígitos 0 a 4.",
               "`Body` (conv 1→8, conv 8→16, max pool: 64 numbers per image) with `.load(weights)`; `Head(n)`, a dense layer 64 → n; `fit(params, forward, X, y, epochs, lr, seed)`, which trains only the `params` it receives; `accuracy(forward, X, y)`; `few(n, seed)`, n images per class of digits 5 to 9 (labels 0 to 4); `Xtest`, `ytest` (496 centred) and `Xcam`, `ycam` (the same ones, shifted by the new camera); `pretrained_body()`, the weights already trained on digits 0 to 4.")

O = oficina("transferencia", 10, "enxerto", L("Data augmentation e transfer learning", "Data augmentation and transfer learning"),
  L("Deslocar, girar, recortar e sujar sem trocar o rótulo; congelar uma rede pré-treinada, trocar a cabeça e ajustar com 25 fotos, medindo tudo contra treinar do zero.", "Shift, rotate, crop and add noise without changing the label; freeze a pretrained network, swap the head and fine-tune with 25 photos, measuring everything against training from scratch."),
  "teo", 75,
  L("O Téo ganhou uma tarefa urgente: o laboratório recebeu **cinco espécies novas**, etiquetadas com os dígitos de 5 a 9, e só há **5 fotos de cada**. Para piorar, a câmera nova do tanque é torta e tira as fotos até um pixel fora do lugar. Na prateleira há uma rede que alguém já treinou com centenas de etiquetas de 0 a 4. \"Uso essa rede pronta? Invento mais fotos? Ou as duas coisas?\"",
    "Téo got an urgent task: the lab received **five new species**, tagged with the digits 5 to 9, and there are only **5 photos of each**. To make things worse, the tank's new camera is crooked and takes photos up to one pixel off. On the shelf there is a network someone already trained on hundreds of tags from 0 to 4. \"Do I use that ready-made network? Do I make up more photos? Or both?\""),
  [p("**Aumento de dados (data augmentation)** é ensinar à rede, com exemplos, o que **não** muda o rótulo. Um 7 deslocado um pixel continua sendo um 7; um pouco de ruído também não muda nada. Cada transformação é uma afirmação sobre o mundo: se ela for falsa, você ensina a coisa errada. Espelhar um 2 cria algo que não é dígito; girar um 6 em 180° cria um 9 com o rótulo de 6.",
     "**Data augmentation** is teaching the network, by example, what does **not** change the label. A 7 shifted by one pixel is still a 7; a little noise changes nothing either. Each transformation is a claim about the world: if it is false, you teach the wrong thing. Mirroring a 2 creates something that is not a digit; rotating a 6 by 180° creates a 9 labelled as 6."),
   p("**Transferência (transfer learning)** é reaproveitar o que outra rede já aprendeu. As primeiras camadas de uma CNN aprendem bordas, cantos e traços, que servem para quase qualquer imagem; as últimas são específicas da tarefa original. O roteiro: carregar os pesos, **congelar** o corpo, trocar a **cabeça** (a última camada) por uma nova com o número certo de classes, treinar só a cabeça e, se houver dados, **ajustar** (fine-tuning) tudo com uma taxa pequena.",
     "**Transfer learning** is reusing what another network has already learned. The first layers of a CNN learn edges, corners and strokes, which are useful for almost any image; the last ones are specific to the original task. The recipe: load the weights, **freeze** the body, replace the **head** (the last layer) with a new one with the right number of classes, train only the head and, if there is data, **fine-tune** everything with a small rate."),
   ler('''
   import torch
   from torch import nn
   from torchvision.models import resnet50, ResNet50_Weights
   from torchvision.transforms import v2

   weights = ResNet50_Weights.DEFAULT       # «hoje, IMAGENET1K_V2: 80,9% de acerto top-1 no ImageNet|today, IMAGENET1K_V2: 80.9% top-1 accuracy on ImageNet»
   model = resnet50(weights=weights)
   preprocess = weights.transforms()        # «o mesmo redimensionamento e a mesma normalização do pré-treino|the same resizing and normalisation as in pretraining»
   augment = v2.Compose([v2.RandomResizedCrop(224, antialias=True), v2.RandomHorizontalFlip()])

   for p in model.parameters():             # «congela o corpo inteiro|freezes the whole body»
       p.requires_grad = False
   model.fc = nn.Linear(model.fc.in_features, 5)   # «cabeça nova, 2048 -> 5, já treinável|new head, 2048 -> 5, already trainable»
   opt = torch.optim.AdamW(model.fc.parameters(), lr=1e-3)
   # «depois: liberar model.layer4 e treinar com uma taxa uns 10 vezes menor|later: unfreeze model.layer4 and train with a rate about 10 times smaller»
   ''', "Na prática, com o torchvision. O antigo `pretrained=True` está obsoleto desde a versão 0.13: o jeito atual é `weights=`.", "In practice, with torchvision. The old `pretrained=True` has been deprecated since version 0.13: the current way is `weights=`."),
   p("Nesta bancada, a rede pronta é bem menor: duas convoluções treinadas nos dígitos de 0 a 4. Toda decisão aqui é medida contra a linha de base mais honesta: **a mesma rede, treinada do zero, com as mesmas 25 fotos**.", "On this bench, the ready-made network is much smaller: two convolutions trained on the digits 0 to 4. Every decision here is measured against the most honest baseline: **the same network, trained from scratch, with the same 25 photos**.")],
  [termo(L("Congelar", "Freezing"), L("Não deixar o otimizador mexer em certos pesos. No PyTorch, `requires_grad = False` ou simplesmente não passar esses pesos ao otimizador.", "Not letting the optimiser touch certain weights. In PyTorch, `requires_grad = False` or simply not passing those weights to the optimiser.")),
   termo(L("Cabeça e corpo", "Head and body"), L("O corpo transforma a imagem em características; a cabeça transforma as características na resposta. Na transferência, troca-se a cabeça.", "The body turns the image into features; the head turns the features into the answer. In transfer, the head is replaced.")),
   termo(L("Esquecimento catastrófico", "Catastrophic forgetting"), L("Ajustar com taxa alta apaga o que a rede sabia. Por isso o ajuste fino usa uma taxa pequena.", "Fine-tuning with a high rate erases what the network knew. That is why fine-tuning uses a small rate."))],
  [codigo(L("Transformações que não trocam o rótulo", "Transformations that keep the label"), '''
     def shift(X, dy, dx):
         """X (N, 1, 8, 8): «desce dy linhas e anda dx colunas para a direita (de −1 a 1); o que entra é fundo (0)|moves dy rows down and dx columns right (from −1 to 1); what comes in is background (0)»"""
         P = np.pad(X, ((0, 0), (0, 0), (1, 1), (1, 1)))
         return P[:, :, «=1 - dy:9 - dy=», «=1 - dx:9 - dx=»]

     def add_noise(X, sigma, rng):
         return «=np.clip(X + rng.normal(0, sigma, X.shape), 0, 1)=»

     def random_shift(X, rng):
         """«cada imagem com o seu próprio deslocamento|each image with its own shift»"""
         moves = rng.integers(-1, 2, (len(X), 2))
         return np.concatenate([«=shift(X[i:i + 1], dy, dx)=» for i, (dy, dx) in enumerate(moves)])

     rng = np.random.default_rng(0)
     seven = XB[yB == 2][:1]
     print("«soma dos pixels|pixel sum»:", seven.sum().round(2), shift(seven, 0, 1).sum().round(2), add_noise(seven, .2, rng).sum().round(2))
     imagem([seven[0, 0], shift(seven, 0, 1)[0, 0], shift(seven, -1, 0)[0, 0], add_noise(seven, .2, rng)[0, 0], seven[0, 0, :, ::-1]],
            ["«original|original»", "«direita|right»", "«cima|up»", "«ruído|noise»", "«espelho: não!|mirror: no!»"])
     ''',
     [("_desloca()", L("O deslocamento foi para o lado errado. Com dx = 1, o pixel da coluna 3 vai para a coluna 4; com dy = −1, a linha 5 vai para a 4.", "The shift went the wrong way. With dx = 1, the pixel in column 3 goes to column 4; with dy = −1, row 5 goes to row 4.")),
      ("_sem_volta()", L("O que sai por um lado está voltando pelo outro: isso é `np.roll`, que dá a volta. Numa foto, o que entra pela borda é fundo, zero.", "What leaves on one side is coming back on the other: that is `np.roll`, which wraps around. In a photo, what comes in at the border is background, zero.")),
      ("_ruido()", L("O ruído precisa mudar os pixels, ter o desvio pedido e ficar entre 0 e 1 (`np.clip`), que é a faixa das imagens.", "The noise must change the pixels, have the requested deviation and stay between 0 and 1 (`np.clip`), which is the images' range.")),
      ("_sorteio()", L("`random_shift` deve dar a **cada** imagem um deslocamento próprio entre −1 e 1, mantendo a ordem das imagens.", "`random_shift` must give **each** image its own shift between −1 and 1, keeping the images in order."))],
     L("Um recorte aleatório (random crop) de uma imagem com borda é exatamente isto: deslocar. Em fotos grandes, o `RandomResizedCrop` recorta e redimensiona, e o giro pequeno (10 a 15 graus) entra no mesmo espírito. O espelho da última imagem é o contra-exemplo: para gatos e cachorros ele vale; para dígitos e letras, não.",
       "A random crop of an image with padding is exactly this: a shift. On large photos, `RandomResizedCrop` crops and resizes, and a small rotation (10 to 15 degrees) is in the same spirit. The mirror in the last image is the counterexample: for cats and dogs it is fine; for digits and letters, it is not."),
     [L("Com borda de 1, a janela sem deslocamento é P[:, :, 1:9, 1:9].", "With a padding of 1, the unshifted window is P[:, :, 1:9, 1:9]."), L("Para a imagem descer, a janela sobe: começa em 1 − dy.", "For the image to move down, the window moves up: it starts at 1 − dy."), L("np.clip(X + rng.normal(0, sigma, X.shape), 0, 1)", "np.clip(X + rng.normal(0, sigma, X.shape), 0, 1)")],
     licao=[p("Escreva três transformações para lotes de imagens (N, 1, 8, 8): deslocar sem dar a volta, somar ruído e deslocar cada imagem por um sorteio próprio. A borda de zeros garante que o que entra pela beirada é fundo.", "Write three transformations for batches of images (N, 1, 8, 8): shift without wrapping, add noise and shift each image by its own draw. The border of zeros makes sure that what comes in at the edge is background.")],
     dados=["digitos"], pronto=L("`XB`, `yB`: os dígitos de 5 a 9 (rótulos de 0 a 4), com shape (N, 1, 8, 8).", "`XB`, `yB`: the digits 5 to 9 (labels 0 to 4), with shape (N, 1, 8, 8)."), antes=BASE,
     prova='''
     _u = np.zeros((1, 1, 8, 8)); _u[0, 0, 5, 3] = 1
     def _desloca(): a, b = shift(_u, 0, 1), shift(_u, -1, 0); return a.shape == (1, 1, 8, 8) and a[0, 0, 5, 4] == 1 and b[0, 0, 4, 3] == 1 and a.sum() == b.sum() == 1
     def _sem_volta(): e = np.zeros((1, 1, 8, 8)); e[0, 0, 2, 7] = 1; return shift(e, 0, 1).sum() == 0 and shift(e, 1, 0)[0, 0, 3, 7] == 1
     def _ruido():
         z = add_noise(np.full((40, 1, 8, 8), .5), .1, np.random.default_rng(1)); return z.min() >= 0 and z.max() <= 1 and .08 < z.std() < .12 and add_noise(np.ones((5, 1, 8, 8)), .3, np.random.default_rng(2)).max() <= 1
     def _sorteio():
         X = np.random.default_rng(3).random((30, 1, 8, 8)); Z = random_shift(X, np.random.default_rng(4))
         ok = [[np.allclose(Z[i:i+1], shift(X[i:i+1], a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1)] for i in range(30)]
         return Z.shape == X.shape and all(any(o) for o in ok) and len({tuple(o) for o in ok}) > 3
     ''', erradas=[("1 - dx:9 - dx", "1 + dx:9 + dx"), ("np.clip(X + rng.normal(0, sigma, X.shape), 0, 1)", "X + rng.normal(0, sigma, X.shape)"), ("shift(X[i:i + 1], dy, dx)", "shift(X[i:i + 1], moves[0, 0], moves[0, 1])"), ("P[:, :, 1 - dy:9 - dy, 1 - dx:9 - dx]", "np.roll(np.roll(X, dy, axis=2), dx, axis=3)")]),
   classificar(L("Para cada caso, a transformação preserva o rótulo ou pode trocá-lo?", "For each case, does the transformation keep the label or can it change it?"),
     [("ok", L("Preserva o rótulo", "Keeps the label")), ("nao", L("Pode trocar ou estragar", "Can change or spoil it"))],
     [(L("Deslocar 1 pixel a foto de um dígito", "Shifting a digit photo by 1 pixel"), "ok"), (L("Girar 10° a foto de um dígito", "Rotating a digit photo by 10°"), "ok"),
      (L("Espelhar na horizontal a foto de um 3", "Mirroring a photo of a 3 horizontally"), "nao"), (L("Girar 180° a foto de um 6", "Rotating a photo of a 6 by 180°"), "nao"),
      (L("Espelhar a foto de um gato", "Mirroring a photo of a cat"), "ok"), (L("Espelhar uma radiografia de tórax para detectar o lado do coração", "Mirroring a chest X-ray to detect which side the heart is on"), "nao"),
      (L("Somar ruído leve à foto de uma folha doente", "Adding light noise to a photo of a diseased leaf"), "ok"), (L("Recortar só o canto de uma foto de passarinho, onde ele não aparece", "Cropping only a corner of a bird photo, where the bird does not appear"), "nao")],
     L("A pergunta é sempre a mesma: **no mundo real, essa versão ainda teria o mesmo rótulo?** Espelho vale para gatos, não para dígitos nem para anatomia; recorte vale enquanto o objeto continua lá. Quem decide é o conhecimento do problema, não a biblioteca.",
       "The question is always the same: **in the real world, would this version still have the same label?** Mirroring works for cats, not for digits or anatomy; cropping works as long as the object is still there. Knowledge of the problem decides, not the library."),
     [L("Imagine a foto transformada chegando de verdade: alguém daria o mesmo rótulo?", "Imagine the transformed photo arriving for real: would someone give it the same label?"), L("Dígitos e órgãos têm lado; gatos não.", "Digits and organs have a side; cats do not.")]),
   codigo(L("Quanto o aumento de dados rende", "How much augmentation pays off"), '''
     def augment(X, y, copies, rng):
         """«as imagens originais mais `copies` versões deslocadas de cada uma, com os rótulos alinhados|the original images plus `copies` shifted versions of each, with labels aligned»"""
         Xs = [X] + [«=random_shift(X, rng)=» for _ in range(copies)]
         return np.concatenate(Xs), «=np.tile(y, copies + 1)=»

     Xf, yf = few(5)                       # «5 fotos por classe: 25 no total|5 photos per class: 25 in all»
     plain = scratch(Xf, yf)
     Xa, ya = augment(Xf, yf, 4, np.random.default_rng(0))
     augmented = scratch(Xa, ya, epochs=10)  # «5 vezes mais imagens, 4 vezes menos épocas: o mesmo número de passos|5 times more images, 4 times fewer epochs: the same number of steps»
     for name, m in (("«do zero|from scratch»", plain), ("«do zero + aumento|from scratch + augmentation»", augmented)):
         print(f"{name:30s} «centradas|centred» {accuracy(m, Xtest, ytest):.1%}   «câmera nova|new camera» {accuracy(m, Xcam, ycam):.1%}")
     ''',
     [("_alinha()", L("Os rótulos desalinharam das imagens. As cópias vêm em blocos (todas as originais, depois todas as deslocadas), então os rótulos se repetem em bloco: `np.tile`, e não `np.repeat`.", "The labels came out of line with the images. The copies come in blocks (all the originals, then all the shifted ones), so the labels repeat in blocks: `np.tile`, not `np.repeat`.")),
      ("_tamanho()", L("Com `copies` = 4, saem 5 versões de cada imagem: as originais e mais 4 deslocadas.", "With `copies` = 4, 5 versions of each image come out: the originals plus 4 shifted ones.")),
      ("_rende()", L("Com o aumento, a câmera nova deveria melhorar vários pontos. Confira se as cópias são **deslocadas** (random_shift) e não iguais às originais.", "With augmentation, the new camera should improve by several points. Check that the copies are **shifted** (random_shift) and not equal to the originals."))],
     L("Com as mesmas 25 fotos, só por mostrar à rede versões deslocadas, o acerto na câmera nova sobe dez pontos ou mais (com outras amostras de 25 fotos, medimos de 10 a 20). A rede não ganhou informação nova sobre os dígitos: ganhou a informação de que a posição não importa, que era exatamente o que faltava. Nas fotos centradas o ganho é menor, porque lá a posição já ajudava.",
       "With the same 25 photos, just by showing the network shifted versions, accuracy on the new camera rises by ten points or more (with other samples of 25 photos, we measured 10 to 20). The network gained no new information about the digits: it gained the information that position does not matter, which was exactly what was missing. On centred photos the gain is smaller, because there the position already helped."),
     [L("Cada cópia é random_shift(X, rng), com um sorteio novo.", "Each copy is random_shift(X, rng), with a new draw."), L("np.tile([0, 1], 3) dá [0, 1, 0, 1, 0, 1]; np.repeat dá [0, 0, 0, 1, 1, 1].", "np.tile([0, 1], 3) gives [0, 1, 0, 1, 0, 1]; np.repeat gives [0, 0, 0, 1, 1, 1]."), L("np.tile(y, copies + 1)", "np.tile(y, copies + 1)")],
     licao=[p("Junte as originais e várias cópias deslocadas, com os rótulos certos, e compare duas redes treinadas do zero com as mesmas 25 fotos: uma sem aumento e outra com. As duas fazem o mesmo número de passos, para a comparação ser justa.", "Put the originals together with several shifted copies, with the right labels, and compare two networks trained from scratch on the same 25 photos: one without augmentation and one with it. Both take the same number of steps, so the comparison is fair.")],
     dados=["digitos"], pronto=_mais(PRONTO_MOD, L(" Também `random_shift(X, rng)` e `scratch(X, y, seed, epochs)`, que treina a mesma CNN do zero e devolve a função que dá os logits.", " Also `random_shift(X, rng)` and `scratch(X, y, seed, epochs)`, which trains the same CNN from scratch and returns the function that gives the logits.")),
     antes=BASE + MODELO, prova='''
     def _alinha():
         X = np.arange(3)[:, None, None, None] * np.ones((3, 1, 8, 8)); Z, y = augment(X, np.arange(3), 2, np.random.default_rng(0))
         return all(np.isclose(Z[i].sum() / max(1, (Z[i] > 0).sum()), y[i]) or (y[i] == 0 and Z[i].sum() == 0) for i in range(len(y)))
     def _tamanho(): Z, y = augment(XB[:7], yB[:7], 4, np.random.default_rng(1)); return Z.shape == (35, 1, 8, 8) and y.shape == (35,)
     def _rende():
         Xa2, ya2 = augment(Xf, yf, 4, np.random.default_rng(5)); return accuracy(scratch(Xa2, ya2, epochs=10), Xcam, ycam) > accuracy(plain, Xcam, ycam) + .06
     ''', erradas=[("np.tile(y, copies + 1)", "np.repeat(y, copies + 1)"), ("random_shift(X, rng)", "X"), ("np.tile(y, copies + 1)", "np.tile(y, copies)")]),
   codigo(L("Congelar o corpo, trocar a cabeça, ajustar", "Freeze the body, swap the head, fine-tune"), '''
     def linear_probe(body, X, y, seed=0):
         """«treina só uma cabeça nova em cima do corpo congelado|trains only a new head on top of the frozen body»"""
         with no_grad():
             F = «=body(X).data=»               # «as características, calculadas uma vez|the features, computed once»
         head = Head(5, seed)
         fit(«=head.params=», head, F, y, epochs=40, lr=0.02, seed=seed)
         return head

     def fine_tune(body, head, X, y, seed=0):
         """«libera tudo e ajusta com uma taxa 20 vezes menor|unfreezes everything and fine-tunes with a rate 20 times smaller»"""
         fit(«=body.params + head.params=», lambda x: head(body(x)), X, y, epochs=15, lr=«=0.001=», seed=seed)

     Xf, yf = few(5)
     body = Body().load(pretrained_body())
     head = linear_probe(body, Xf, yf)
     frozen = accuracy(lambda x: head(body(x)), Xcam, ycam)
     fine_tune(body, head, Xf, yf)
     tuned = accuracy(lambda x: head(body(x)), Xcam, ycam)
     base = accuracy(scratch(Xf, yf), Xcam, ycam)
     print(f"«câmera nova|new camera»   «do zero|from scratch» {base:.1%}   «congelada|frozen» {frozen:.1%}   «ajustada|fine-tuned» {tuned:.1%}")
     plotar(["«do zero|scratch»", "«congelada|frozen»", "«ajustada|fine-tuned»"], [base, frozen, tuned], tipo="barras", tinta="ciano", nome="«câmera nova|new camera»")
     ''',
     [("_congelado()", L("O corpo mudou durante `linear_probe`. Para congelar, entregue ao `fit` **só** os parâmetros da cabeça, e calcule as características dentro de `no_grad`.", "The body changed during `linear_probe`. To freeze it, give `fit` **only** the head's parameters, and compute the features inside `no_grad`.")),
      ("_cabeca()", L("A cabeça nova precisa receber as 64 características do corpo e devolver 5 logits.", "The new head must take the body's 64 features and return 5 logits.")),
      ("_ajuste_mexe()", L("`fine_tune` não mexeu no corpo: no ajuste fino, corpo **e** cabeça vão para o otimizador.", "`fine_tune` did not touch the body: in fine-tuning, body **and** head go to the optimiser.")),
      ("_ajuste_leve()", L("O ajuste fino mexeu demais no corpo (a primeira conv mudou mais de 6%). Com taxa alta e 25 fotos, a rede esquece o que sabia: use uma taxa uns 20 vezes menor que a da cabeça.", "Fine-tuning moved the body too much (the first conv changed by more than 6%). With a high rate and 25 photos, the network forgets what it knew: use a rate about 20 times smaller than the head's.")),
      ("tuned >= base and frozen >= base - .02", L("A rede pronta ficou abaixo da treinada do zero. Confira se os pesos foram carregados com `Body().load(pretrained_body())`.", "The ready-made network came out below the one trained from scratch. Check that the weights were loaded with `Body().load(pretrained_body())`."))],
     L("Na câmera nova, a rede pronta ganha da treinada do zero por alguns pontos: o corpo já tinha visto dígitos deslocados aos milhares no pré-treino, e as 25 fotos só precisaram ensinar a cabeça. Repare no tamanho do ganho: é menor que o do aumento de dados na etapa anterior. A rede pronta daqui é minúscula e aprendeu com só 5 classes; uma ResNet treinada em 1,28 milhão de fotos traz características muito mais gerais, e aí a diferença costuma ser enorme.",
       "On the new camera, the ready-made network beats the one trained from scratch by a few points: the body had already seen thousands of shifted digits in pretraining, and the 25 photos only had to teach the head. Notice the size of the gain: it is smaller than augmentation's in the previous stage. The ready-made network here is tiny and learned from only 5 classes; a ResNet trained on 1.28 million photos brings much more general features, and there the difference is usually huge."),
     [L("Congelar aqui é não entregar body.params ao fit.", "Freezing here means not giving body.params to fit."), L("Na primeira fase: fit(head.params, head, F, ...). Na segunda: fit(body.params + head.params, ...).", "In the first phase: fit(head.params, head, F, ...). In the second: fit(body.params + head.params, ...)."), L("Taxa da cabeça 0,02; do ajuste, 0,001.", "Head rate 0.02; fine-tuning rate 0.001.")],
     licao=[p("Duas fases, como no torchvision. Primeiro, o corpo pré-treinado fica congelado: calcule as características uma vez e treine só uma cabeça nova (64 → 5). Depois, libere tudo e ajuste com uma taxa bem menor. Compare com a mesma rede treinada do zero nas mesmas 25 fotos.", "Two phases, as in torchvision. First, the pretrained body stays frozen: compute the features once and train only a new head (64 → 5). Then unfreeze everything and fine-tune with a much smaller rate. Compare with the same network trained from scratch on the same 25 photos.")],
     dados=["digitos", "pretreino"], pronto=PRONTO_MOD, antes=BASE + MODELO, visor={"eixos": {"x": L("modelo", "model"), "y": L("acerto na câmera nova", "accuracy on the new camera")}},
     prova='''
     def _congelado():
         b = Body().load(pretrained_body()); w = [p.data.copy() for p in b.params]; linear_probe(b, Xf, yf, seed=2); return all(np.array_equal(a, p.data) for a, p in zip(w, b.params))
     def _cabeca(): b = Body().load(pretrained_body()); h = linear_probe(b, Xf[:6], yf[:6]); return h(b(Xf[:3])).data.shape == (3, 5)
     def _mudanca():
         b = Body().load(pretrained_body()); h = linear_probe(b, Xf, yf, seed=1); w = b.params[0].data.copy(); fine_tune(b, h, Xf, yf, seed=1)
         return np.linalg.norm(b.params[0].data - w) / np.linalg.norm(w)
     _m = _mudanca()
     def _ajuste_mexe(): return _m > 1e-4
     def _ajuste_leve(): return _m < .06
     ''', erradas=[("fit(head.params, head, F", "fit(body.params + head.params, lambda x: head(body(x)), X"), ("epochs=15, lr=0.001", "epochs=15, lr=0.03"), ("fit(body.params + head.params, lambda x: head(body(x)), X, y, epochs=15", "fit(head.params, lambda x: head(body(x)), X, y, epochs=15"), ("body = Body().load(pretrained_body())", "body = Body()")]),
   codigo(L("Sozinho: a receita completa para 5 fotos por espécie", "On your own: the full recipe for 5 photos per species"), '''
     def build(Xf, yf, seed=0):
         """«devolve uma função que recebe imagens (N, 1, 8, 8) e devolve os logits (N, 5)|returns a function that takes images (N, 1, 8, 8) and returns the logits (N, 5)»"""
         #+ ___
         #+ return ___
         rng = np.random.default_rng(seed)  #!
         Xa = np.concatenate([Xf] + [random_shift(Xf, rng) for _ in range(4)])  #!
         ya = np.tile(yf, 5)  #!
         body = Body().load(pretrained_body())  #!
         with no_grad():  #!
             F = body(Xa).data  #!
         head = Head(5, seed)  #!
         fit(head.params, head, F, ya, epochs=10, lr=0.02, seed=seed)  #!
         fit(body.params + head.params, lambda x: head(body(x)), Xa, ya, epochs=4, lr=0.001, seed=seed)  #!
         return lambda x: head(body(x))  #!

     Xf, yf = few(5)
     model = build(Xf, yf)
     print(f"«câmera nova|new camera»: «sua receita|your recipe» {accuracy(model, Xcam, ycam):.1%}   «do zero|from scratch» {accuracy(scratch(Xf, yf), Xcam, ycam):.1%}")
     print(f"«fotos centradas|centred photos»: {accuracy(model, Xtest, ytest):.1%}")
     ''',
     [("np.shape(np.asarray(getattr(model(Xf[:4]), 'data', model(Xf[:4])))) == (4, 5)", L("`build` precisa devolver uma função que, para 4 imagens, devolve 4 linhas de 5 logits.", "`build` must return a function that, for 4 images, returns 4 rows of 5 logits.")),
      ("_usa_pronta()", L("A receita não usou a rede pronta: carregue os pesos com `pretrained_body()` dentro de `build`.", "The recipe did not use the ready-made network: load the weights with `pretrained_body()` inside `build`.")),
      ("_sem_espiar()", L("`build` treinou com imagens de teste. Ele só pode ver as 25 fotos que recebe.", "`build` trained on test images. It may only see the 25 photos it receives.")),
      ("accuracy(model, Xcam, ycam) >= .65", L("Abaixo de 65% na câmera nova. As duas peças das etapas anteriores se somam: aumento de dados nas 25 fotos e a rede pronta com a cabeça nova.", "Below 65% on the new camera. The two pieces from the earlier stages add up: augmentation on the 25 photos and the ready-made network with a new head.")),
      ("_outra_amostra() >= .63", L("Com outras 25 fotos (outra amostra e outra semente), a receita ficou abaixo de 63%. Ela precisa funcionar com quaisquer 5 fotos por espécie, não só com estas.", "With another 25 photos (another sample and another seed), the recipe came below 63%. It must work with any 5 photos per species, not just these."))],
     L("Aumento de dados e transferência atacam o mesmo problema, a falta de variedade nos seus exemplos, por lados diferentes: um inventa variedade, o outro traz a de outra tarefa. Juntos, com só 25 fotos, ficam bem acima da rede do zero. Duas ressalvas honestas. Ao mudar `few(5)` para `few(10)`, a rede do zero com aumento alcança a receita (as duas ficam perto de 80%), porque esta rede pronta é pequena. E com quatro vezes mais passos, só o aumento empata com a receita mesmo com 5 fotos: a vantagem da rede pronta aqui é de poucos pontos, e só vale para estes dígitos 8 × 8. A transferência vale mais quanto menos dados você tem e quanto mais rica é a rede pronta.",
       "Augmentation and transfer attack the same problem, the lack of variety in your examples, from different sides: one invents variety, the other brings it from another task. Together, with only 25 photos, they end up well above the from-scratch network. Two honest caveats. When you change `few(5)` to `few(10)`, the from-scratch network with augmentation catches up with the recipe (both end up near 80%), because this ready-made network is small. And with four times the steps, augmentation alone ties with the recipe even with 5 photos: the ready-made network's edge here is a few points, and it holds only for these 8 × 8 digits. Transfer is worth more the less data you have and the richer the ready-made network is."),
     [L("Junte as duas etapas anteriores: primeiro aumente as 25 fotos, depois use-as no corpo pronto.", "Combine the two previous stages: first augment the 25 photos, then use them on the ready-made body."), L("Com 125 imagens, 10 épocas para a cabeça e 4 de ajuste já bastam.", "With 125 images, 10 epochs for the head and 4 of fine-tuning are enough."), L("Devolva lambda x: head(body(x)).", "Return lambda x: head(body(x)).")],
     licao=[p("Escreva `build`, que recebe 5 fotos por espécie e devolve um modelo pronto para a câmera nova. O caminho é seu. O que se cobra: usar a rede pronta, não tocar nas imagens de teste, passar de **65%** na câmera nova e de **63%** com outra amostra de 25 fotos.", "Write `build`, which takes 5 photos per species and returns a model ready for the new camera. The path is yours. What is required: use the ready-made network, do not touch the test images, beat **65%** on the new camera and **63%** with another sample of 25 photos.")],
     dados=["digitos", "pretreino"], pronto=_mais(PRONTO_MOD, L(" E também `random_shift(X, rng)` e `scratch(X, y)`.", " And also `random_shift(X, rng)` and `scratch(X, y)`.")), sozinho=True,
     antes=BASE + MODELO + '''
_pb, _usos = pretrained_body, [0]
def pretrained_body():
    _usos[0] += 1; return _pb()
_vistos = []
_fit = fit
def fit(params, forward, X, y, *a, **k):
    _vistos.append(np.asarray(X).shape); return _fit(params, forward, X, y, *a, **k)
''',
     prova='''
     def _usa_pronta(): _usos[0] = 0; build(*few(5, 1)); return _usos[0] > 0
     def _sem_espiar(): _vistos.clear(); build(*few(5, 2)); return all(s[0] < 400 for s in _vistos)
     def _outra_amostra():
         try: m = build(*few(5, 3), seed=3)
         except TypeError: m = build(*few(5, 3))
         q = np.random.default_rng(8).permutation(len(Xcam))  # as fotos da câmera em outra ordem: uma resposta decorada não acompanha
         return accuracy(m, Xcam[q], ycam[q])
     ''', erradas=[("body = Body().load(pretrained_body())", "body = Body()"), ("Xa = np.concatenate([Xf] + [random_shift(Xf, rng) for _ in range(4)])", "Xa = Xf"), ("fit(head.params, head, F, ya, epochs=10", "fit(head.params, head, F, ya[::-1], epochs=10")])],
  L("Aumento de dados ensina o que **não** muda o rótulo; transferência traz o que **outra tarefa** já ensinou. Congele, troque a cabeça, ajuste com taxa pequena, e compare sempre com a mesma rede do zero.", "Augmentation teaches what does **not** change the label; transfer brings what **another task** already taught. Freeze, swap the head, fine-tune with a small rate, and always compare with the same network from scratch."),
  [L("No trabalho, quase todo projeto de visão começa com uma rede pré-treinada do torchvision ou do timm e um conjunto de transformações; o tempo vai para juntar e limpar algumas centenas de fotos do próprio problema.", "At work, almost every vision project starts with a pretrained network from torchvision or timm and a set of transformations; the time goes into gathering and cleaning a few hundred photos of the actual problem."),
   L("Limites: a rede pronta carrega os vieses dos dados dela (o ImageNet tem poucas fotos médicas e muitas de cachorro), e a licença dos pesos vale para o seu uso. E aumento de dados nunca substitui fotos reais do lugar onde o modelo vai trabalhar. Dados: dígitos do Optical Recognition of Handwritten Digits, de E. Alpaydin e C. Kaynak (UCI Machine Learning Repository), CC BY 4.0.", "Limits: the ready-made network carries the biases of its data (ImageNet has few medical photos and many of dogs), and the weights' licence applies to your use. And augmentation never replaces real photos from where the model will work. Data: digits from Optical Recognition of Handwritten Digits, by E. Alpaydin and C. Kaynak (UCI Machine Learning Repository), CC BY 4.0.")],
  ["https://docs.pytorch.org/vision/stable/models.html", "https://docs.pytorch.org/vision/stable/transforms.html", "https://arxiv.org/abs/1411.1792", "https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits"])
