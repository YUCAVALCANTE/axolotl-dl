"""Oficina 15 (mundo 9): AlexNet, VGG e ResNet contadas camada por camada, e a degradação de uma rede funda sem atalho."""
from oficinas.base import *  # noqa: F403

SPECS = '''
ALEXNET = [("conv", 3, 64, 11, 4, 2), ("pool", 3, 2), ("conv", 64, 192, 5, 1, 2), ("pool", 3, 2),
           ("conv", 192, 384, 3, 1, 1), ("conv", 384, 256, 3, 1, 1), ("conv", 256, 256, 3, 1, 1), ("pool", 3, 2),
           ("fc", 256 * 6 * 6, 4096), ("fc", 4096, 4096), ("fc", 4096, 1000)]
def vgg(cfg, c=3):
    spec = []
    for v in cfg:
        if v == "M": spec.append(("pool", 2, 2))
        else: spec.append(("conv", c, v, 3, 1, 1)); c = v
    return spec + [("fc", 512 * 7 * 7, 4096), ("fc", 4096, 4096), ("fc", 4096, 1000)]
VGG16 = vgg([64, 64, "M", 128, 128, "M", 256, 256, 256, "M", 512, 512, 512, "M", 512, 512, 512, "M"])
'''

PROVA_SPEC = '''
def _ref(l):
    return l[1] * l[2] * l[3] ** 2 + l[2] if l[0] == "conv" else l[1] * l[2] + l[2] if l[0] == "fc" else 0
def _sorteio(s):
    r = np.random.default_rng(s); out = []
    for _ in range(6):
        if r.random() < .6: out.append(("conv", int(r.integers(1, 40)), int(r.integers(1, 40)), int(r.choice([1, 3, 5, 7])), 1, 1))
        elif r.random() < .5: out.append(("pool", 2, 2))
        else: out.append(("fc", int(r.integers(1, 300)), int(r.integers(1, 300))))
    return out
'''

DEEP = '''
import synapse
from synapse import Tensor, param, SGD, cross_entropy, no_grad
_X, _y = digitos(); _o = np.random.default_rng(0).permutation(len(_X))
Xtr, ytr = _X[_o][:1000].reshape(1000, 64), _y[_o][:1000]
def count(model): return int(sum(p.data.size for p in model.params))
def train_loss(model):
    with no_grad(): return cross_entropy(model(Xtr), ytr).item()
'''

O = oficina("arquiteturas", 9, "coluna", L("AlexNet, VGG e ResNet", "AlexNet, VGG and ResNet"),
  L("Os 61 milhões da AlexNet, os 138 milhões da VGG-16 e os 25,6 milhões da ResNet-50, refeitos camada por camada; o 3 × 3 empilhado; o bloco residual e a rede funda que treina pior que a rasa.", "AlexNet's 61 million, VGG-16's 138 million and ResNet-50's 25.6 million, redone layer by layer; stacked 3 × 3 filters; the residual block and the deep network that trains worse than the shallow one."),
  "hana", 75,
  L("A Profa. Hana precisa escolher uma rede para o novo microscópio do laboratório, que roda num computador de bancada sem placa de vídeo. Na mesa, três nomes que aparecem em todo tutorial: AlexNet, VGG-16 e ResNet-50. \"Não escolho pelo nome. Quero saber de onde vem cada parâmetro e cada multiplicação, e por que a mais funda das três é a mais leve.\"",
    "Prof. Hana must choose a network for the lab's new microscope, which runs on a desktop computer without a GPU. On the table, three names that show up in every tutorial: AlexNet, VGG-16 and ResNet-50. \"I do not choose by name. I want to know where every parameter and every multiplication comes from, and why the deepest of the three is the lightest.\""),
  [p("**Três redes, três ideias.** Em 2012, a **AlexNet** venceu o desafio ImageNet com 15,3% de erro top-5, contra 26,2% do segundo colocado: 5 convoluções, 3 camadas densas, ReLU no lugar de tanh, dropout de 0,5 nas densas, aumento de dados e duas placas de vídeo de 3 GB. Em 2014, a **VGG** mostrou que basta empilhar filtros 3 × 3 para ir a 16 ou 19 camadas. Em 2015, a **ResNet** passou de 150 camadas somando a entrada de cada bloco à saída dele.",
     "**Three networks, three ideas.** In 2012, **AlexNet** won the ImageNet challenge with a 15.3% top-5 error, against 26.2% for the runner-up: 5 convolutions, 3 dense layers, ReLU instead of tanh, dropout of 0.5 on the dense layers, data augmentation and two 3 GB GPUs. In 2014, **VGG** showed that stacking 3 × 3 filters is enough to reach 16 or 19 layers. In 2015, **ResNet** went past 150 layers by adding each block's input to its output."),
   tabela([L("Camada", "Layer"), L("Parâmetros", "Parameters"), L("Multiplicações (MACs)", "Multiplications (MACs)")],
     [[L("conv: c_in → c_out, filtro k × k", "conv: c_in → c_out, k × k filter"), "c_in · c_out · k² + c_out", "H_out · W_out · c_out · c_in · k²"],
      [L("densa: n_in → n_out", "dense: n_in → n_out"), "n_in · n_out + n_out", "n_in · n_out"],
      [L("pooling", "pooling"), "0", L("desprezível", "negligible")]], L("O + c_out e o + n_out são os vieses. Uma MAC é uma multiplicação seguida de soma.", "The + c_out and + n_out are the biases. A MAC is one multiply followed by one add.")),
   p("**Exemplo resolvido.** A primeira convolução da AlexNet do torchvision leva 3 canais a 64, com filtro 11 × 11, passo 4 e borda 2. Parâmetros: 3 · 64 · 121 + 64 = **23.296**. Saída: ⌊(224 + 4 − 11) / 4⌋ + 1 = 55, então MACs = 55 · 55 · 64 · 3 · 121 = **70,3 milhões**. Repare: poucos parâmetros, muita conta. Nas densas do fim é o contrário.",
     "**Worked example.** The first convolution of torchvision's AlexNet takes 3 channels to 64, with an 11 × 11 filter, stride 4 and padding 2. Parameters: 3 · 64 · 121 + 64 = **23,296**. Output: ⌊(224 + 4 − 11) / 4⌋ + 1 = 55, so MACs = 55 · 55 · 64 · 3 · 121 = **70.3 million**. Notice: few parameters, lots of computation. The dense layers at the end are the opposite."),
   aviso("A AlexNet do torchvision segue a variante de 2014, do artigo \"One weird trick\", sem LRN e com 64, 192, 384, 256 e 256 filtros. A do artigo de 2012 tinha 96, 256, 384, 384, 256 filtros, camadas divididas entre duas placas e cerca de 60 milhões de parâmetros. Os números desta oficina são os do torchvision, que dá para conferir na documentação.",
         "torchvision's AlexNet follows the 2014 variant, from the \"One weird trick\" paper, with no LRN and 64, 192, 384, 256 and 256 filters. The one in the 2012 paper had 96, 256, 384, 384, 256 filters, layers split across two GPUs and about 60 million parameters. The numbers in this workshop are torchvision's, which you can check in the documentation.")],
  [termo(L("MAC", "MAC"), L("Multiply-accumulate: uma multiplicação e uma soma. Muitas tabelas chamam de FLOPs o que é contado em MACs; uma MAC são duas operações.", "Multiply-accumulate: one multiplication and one addition. Many tables call FLOPs what is counted in MACs; one MAC is two operations.")),
   termo(L("Degradação", "Degradation"), L("Uma rede mais funda, sem atalhos, que erra mais **no próprio treino** do que uma rasa. Não é sobreajuste: é dificuldade de otimizar.", "A deeper network, without shortcuts, that makes more mistakes **on its own training data** than a shallow one. It is not overfitting: it is difficulty optimising.")),
   termo(L("Projeção 1 × 1", "1 × 1 projection"), L("Uma convolução 1 × 1 no atalho, usada quando o bloco muda o número de canais ou o tamanho; sem ela, x e f(x) não se somam.", "A 1 × 1 convolution on the shortcut, used when the block changes the number of channels or the size; without it, x and f(x) cannot be added."))],
  [codigo(L("De onde vêm os 61 e os 138 milhões", "Where the 61 and the 138 million come from"), '''
     def params(layer):
         """«parâmetros de uma camada: ("conv", c_in, c_out, k, passo, borda), ("fc", n_in, n_out) ou ("pool", k, passo)|parameters of one layer: ("conv", c_in, c_out, k, stride, pad), ("fc", n_in, n_out) or ("pool", k, stride)»"""
         if layer[0] == "conv":
             _, c_in, c_out, k = layer[:4]
             return «=c_in * c_out * k * k + c_out=»
         if layer[0] == "fc":
             _, n_in, n_out = layer
             return «=n_in * n_out + n_out=»
         return 0

     def count(spec):
         return «=sum(params(layer) for layer in spec)=»

     for name, spec in (("AlexNet", ALEXNET), ("VGG-16", VGG16)):
         dense = sum(params(l) for l in spec if l[0] == "fc")
         print(f"{name:8s} {count(spec):>12,}  «nas densas|in dense layers»: {dense / count(spec):.0%}")
     plotar(["AlexNet", "VGG-16"], [count(ALEXNET) / 1e6, count(VGG16) / 1e6], tipo="barras", tinta="ambar", nome="«milhões de parâmetros|millions of parameters»")
     ''',
     [("params(('conv', 3, 64, 11, 4, 2)) == 23296", L("A primeira conv da AlexNet tem 3 · 64 · 11 · 11 + 64 = 23.296. O filtro é k × k, e cada filtro de saída tem um viés.", "AlexNet's first conv has 3 · 64 · 11 · 11 + 64 = 23,296. The filter is k × k, and each output filter has one bias.")),
      ("params(('fc', 4096, 1000)) == 4097000 and params(('pool', 3, 2)) == 0", L("Uma densa de 4096 para 1000 tem 4096 · 1000 pesos mais 1000 vieses; o pooling não tem nada para aprender.", "A dense layer from 4096 to 1000 has 4096 · 1000 weights plus 1000 biases; pooling has nothing to learn.")),
      ("all(count(_sorteio(s)) == sum(map(_ref, _sorteio(s))) for s in range(5))", L("Em redes sorteadas a soma não bate. Confira o viés em **todas** as camadas e se `count` soma a lista inteira.", "On random networks the total does not match. Check the bias on **every** layer and whether `count` adds up the whole list.")),
      ("count(ALEXNET) == 61100840 and count(VGG16) == 138357544", L("Quase: os totais precisam bater com o torchvision, 61.100.840 e 138.357.544.", "Almost: the totals must match torchvision, 61,100,840 and 138,357,544."))],
     L("A VGG-16 tem 2,3 vezes os parâmetros da AlexNet, e quase 90% deles moram nas três densas: só a primeira, de 25.088 para 4.096, tem 102,8 milhões. As convoluções, que fazem o trabalho de ver, são a minoria. É por isso que redes depois de 2014 trocaram as densas por uma média global (global average pooling) antes da última camada.",
       "VGG-16 has 2.3 times AlexNet's parameters, and almost 90% of them live in the three dense layers: the first one alone, from 25,088 to 4,096, has 102.8 million. The convolutions, which do the seeing, are the minority. That is why networks after 2014 replaced the dense layers with a global average before the last layer."),
     [L("Um filtro tem c_in · k · k pesos; há c_out filtros, cada um com um viés.", "One filter has c_in · k · k weights; there are c_out filters, each with one bias."), L("Densa: uma matriz n_in × n_out e um vetor de n_out vieses.", "Dense: an n_in × n_out matrix and a vector of n_out biases."), L("c_in * c_out * k * k + c_out e n_in * n_out + n_out", "c_in * c_out * k * k + c_out and n_in * n_out + n_out")],
     licao=[p("As redes estão descritas como listas de camadas, na ordem do artigo. Escreva quantos parâmetros cada camada tem e some. Se acertar, os totais saem iguais aos que o torchvision publica.", "The networks are described as lists of layers, in the paper's order. Write how many parameters each layer has and add them up. If you get it right, the totals come out equal to the ones torchvision publishes.")],
     pronto=L("`ALEXNET` e `VGG16`: listas de camadas, como `(\"conv\", c_in, c_out, k, passo, borda)`, `(\"pool\", k, passo)` e `(\"fc\", n_in, n_out)`.", "`ALEXNET` and `VGG16`: lists of layers, such as `(\"conv\", c_in, c_out, k, stride, pad)`, `(\"pool\", k, stride)` and `(\"fc\", n_in, n_out)`."),
     visor={"eixos": {"x": L("rede", "network"), "y": L("milhões de parâmetros", "millions of parameters")}},
     antes=SPECS, prova=PROVA_SPEC, erradas=[("c_in * c_out * k * k + c_out", "c_in * c_out * k * k"), ("c_in * c_out * k * k + c_out", "c_in * c_out * k + c_out"), ("n_in * n_out + n_out", "n_in * n_out"), ("sum(params(layer) for layer in spec)", "sum(params(layer) for layer in spec[:-1])")]),
   codigo(L("Quanta conta cada uma faz", "How much computing each one does"), '''
     def out_side(n, k, stride, pad):
         """«lado da saída de uma conv ou pooling|output side of a conv or pooling»"""
         return «=(n + 2 * pad - k) // stride + 1=»

     def macs(spec, side=224):
         total = 0
         for layer in spec:
             if layer[0] == "conv":
                 _, c_in, c_out, k, stride, pad = layer
                 side = out_side(side, k, stride, pad)
                 total += «=side * side * c_out * c_in * k * k=»
             elif layer[0] == "pool":
                 side = «=out_side(side, layer[1], layer[2], 0)=»
             else:
                 total += layer[1] * layer[2]
         return total

     for name, spec in (("AlexNet", ALEXNET), ("VGG-16", VGG16)):
         print(f"{name:8s} {macs(spec) / 1e9:6.2f} «bilhões de MACs por foto de entrada|billion MACs per input photo»")
     print(f"VGG-16 / AlexNet: {macs(VGG16) / macs(ALEXNET):.0f}x «mais conta|more computing»")
     ''',
     [("out_side(224, 11, 4, 2) == 55 and out_side(55, 3, 2, 0) == 27 and out_side(8, 3, 1, 1) == 8", L("O lado da saída é ⌊(n + 2 · borda − k) / passo⌋ + 1, com divisão inteira (`//`).", "The output side is ⌊(n + 2 · pad − k) / stride⌋ + 1, with integer division (`//`).")),
      ("macs([('conv', 3, 8, 3, 1, 1)], 10) == 10 * 10 * 8 * 3 * 9", L("Uma conv faz c_out · c_in · k² MACs **em cada posição da saída**: multiplique pelo lado da saída ao quadrado, e não pelo da entrada.", "A conv does c_out · c_in · k² MACs **at every output position**: multiply by the output side squared, not the input's.")),
      ("macs([('pool', 2, 2), ('conv', 1, 1, 1, 1, 0)], 8) == 16", L("Depois do pooling a imagem encolhe: atualize `side` também no pooling.", "After pooling the image shrinks: update `side` in the pooling case too.")),
      ("abs(macs(ALEXNET) - 714188480) < 1 and abs(macs(VGG16) - 15470264320) < 1", L("Os totais não batem com o torchvision (0,714 e 15,47 bilhões). Confira a ordem: primeiro o lado novo, depois a conta.", "The totals do not match torchvision (0.714 and 15.47 billion). Check the order: first the new side, then the computation."))],
     L("A VGG-16 faz 22 vezes mais conta que a AlexNet com só 2,3 vezes mais parâmetros: as convoluções 3 × 3 rodam sobre imagens grandes (224 × 224 com 64 canais, logo no começo). Parâmetro pesa na memória e no download; MAC pesa no tempo e na bateria. Para o microscópio sem placa de vídeo, as duas contas importam, e nenhuma delas aparece no acerto.",
       "VGG-16 does 22 times more computing than AlexNet with only 2.3 times more parameters: its 3 × 3 convolutions run over large images (224 × 224 with 64 channels, right at the start). Parameters weigh on memory and download size; MACs weigh on time and battery. For the microscope without a GPU, both counts matter, and neither shows up in the accuracy."),
     [L("Mesma fórmula da oficina da convolução, com borda e passo.", "The same formula as in the convolution workshop, with padding and stride."), L("Em cada posição da saída, cada filtro faz c_in · k · k multiplicações.", "At each output position, each filter does c_in · k · k multiplications."), L("side * side * c_out * c_in * k * k, com o side já atualizado.", "side * side * c_out * c_in * k * k, with side already updated.")],
     licao=[p("Agora conte as multiplicações. Percorra a rede guardando o lado da imagem: cada conv e cada pooling mudam esse lado, e cada conv faz c_out · c_in · k² MACs por posição da saída. As densas fazem n_in · n_out.", "Now count the multiplications. Walk through the network keeping track of the image side: every conv and every pooling change that side, and every conv does c_out · c_in · k² MACs per output position. Dense layers do n_in · n_out.")],
     pronto=L("`ALEXNET` e `VGG16`, como na etapa anterior.", "`ALEXNET` and `VGG16`, as in the previous stage."),
     antes=SPECS, erradas=[("(n + 2 * pad - k) // stride + 1", "(n + 2 * pad - k) / stride + 1"), ("side = out_side(side, layer[1], layer[2], 0)", "side = side"), ("side * side * c_out * c_in * k * k", "side * side * c_out * k * k")]),
   com(numero(L("Uma camada recebe e entrega 256 canais. Trocar uma conv 7 × 7 por três convs 3 × 3 empilhadas, sem viés, economiza quantos parâmetros?", "A layer takes in and gives out 256 channels. Replacing one 7 × 7 conv with three stacked 3 × 3 convs, without bias, saves how many parameters?"), 1441792,
     L("7 × 7: 49 · 256² = 3.211.264. Três 3 × 3: 3 · 9 · 256² = 1.769.472. Diferença: 22 · 65.536 = **1.441.792**, ou 45% a menos. E as três camadas trazem duas ReLU a mais no meio, o que deixa a função mais expressiva. Foi o argumento central do artigo da VGG.",
       "7 × 7: 49 · 256² = 3,211,264. Three 3 × 3: 3 · 9 · 256² = 1,769,472. Difference: 22 · 65,536 = **1,441,792**, or 45% fewer. And the three layers bring two extra ReLUs in between, which makes the function more expressive. It was the central argument of the VGG paper."),
     [L("Sem viés, uma conv tem k² · c_in · c_out parâmetros. Faça as duas contas.", "Without bias, a conv has k² · c_in · c_out parameters. Do both sums."), L("49 · 65.536 menos 27 · 65.536.", "49 · 65,536 minus 27 · 65,536.")], unidade=L("parâmetros", "parameters"), tolerancia=0),
     p("**Campo receptivo empilhado.** Duas convs 3 × 3 seguidas, com passo 1, enxergam 5 × 5 da imagem; três enxergam 7 × 7 (cada uma soma 2 ao lado). Então três 3 × 3 veem a mesma região que uma 7 × 7, com menos pesos e mais não linearidades.", "**Stacked receptive field.** Two 3 × 3 convs in a row, with stride 1, see 5 × 5 of the image; three see 7 × 7 (each one adds 2 to the side). So three 3 × 3 convs see the same region as one 7 × 7, with fewer weights and more non-linearities."),
     p("**Exemplo.** Com 64 canais, uma 5 × 5 tem 25 · 64² = 102.400 pesos; duas 3 × 3, 18 · 64² = 73.728.", "**Example.** With 64 channels, a 5 × 5 has 25 · 64² = 102,400 weights; two 3 × 3, 18 · 64² = 73,728."),
     p("**E o que ficou para a história.** A AlexNet usou também a LRN (normalização de resposta local), que o próprio artigo da VGG mediu e não viu ganho; a BatchNorm, de 2015, tomou o lugar. Já a ReLU e o dropout ficaram: no mesmo artigo, uma rede convolucional de 4 camadas com ReLU chegou a 25% de erro de treino no CIFAR-10 seis vezes mais depressa que a mesma rede com tanh.", "**And what became history.** AlexNet also used LRN (local response normalisation), which the VGG paper itself measured and found no gain from; BatchNorm, from 2015, took its place. ReLU and dropout stayed: in the same paper, a 4-layer convolutional network with ReLU reached 25% training error on CIFAR-10 six times faster than the same network with tanh.")),
   codigo(L("Os 25,6 milhões da ResNet-50", "ResNet-50's 25.6 million"), '''
     def conv(c_in, c_out, k):
         return c_in * c_out * k * k          # «as convs da ResNet não têm viés: a BatchNorm logo depois já soma um|ResNet convs have no bias: the BatchNorm right after already adds one»

     def bn(c):
         return 2 * c                         # «ganho e deslocamento por canal (média e variância corridas não são parâmetros)|scale and shift per channel (running mean and variance are not parameters)»

     def bottleneck(c_in, mid, stride):
         """1×1 (c_in -> mid), 3×3 (mid -> mid, «passo|stride» stride), 1×1 (mid -> 4·mid), «cada uma com BN|each with BN»"""
         p = conv(c_in, mid, 1) + bn(mid) + conv(mid, mid, 3) + bn(mid) + conv(mid, 4 * mid, 1) + bn(4 * mid)
         if «=stride != 1 or c_in != 4 * mid=»:
             p += «=conv(c_in, 4 * mid, 1) + bn(4 * mid)=»      # «projeção 1×1 no atalho|1×1 projection on the shortcut»
         return p

     def resnet(blocks=(3, 4, 6, 3), classes=1000):
         total = conv(3, 64, 7) + bn(64)      # «entrada: conv 7×7 com passo 2, depois max pool|stem: 7×7 conv with stride 2, then max pool»
         c_in = 64
         for mid, n, stride in zip((64, 128, 256, 512), blocks, (1, 2, 2, 2)):
             for i in range(n):
                 total += bottleneck(c_in, mid, stride if i == 0 else 1)
                 c_in = «=4 * mid=»
         return total + c_in * classes + classes

     print(f"ResNet-50:  {resnet():,}")
     print(f"ResNet-101: {resnet((3, 4, 23, 3)):,}")
     print(f"ResNet-152: {resnet((3, 8, 36, 3)):,}")
     ''',
     [("bottleneck(256, 64, 1) == 70400", L("Um bloco que entra e sai com 256 canais, passo 1, não precisa de projeção: 1×1, 3×3, 1×1 e três BN dão 70.400.", "A block that goes in and out with 256 channels, stride 1, needs no projection: 1×1, 3×3, 1×1 and three BNs give 70,400.")),
      ("bottleneck(64, 64, 1) == 75008 and bottleneck(256, 128, 2) == 379392", L("Quando o número de canais muda (64 → 256) ou o passo é 2, o atalho precisa de uma conv 1 × 1 com BN para x e f(x) terem o mesmo shape.", "When the number of channels changes (64 → 256) or the stride is 2, the shortcut needs a 1 × 1 conv with BN so that x and f(x) have the same shape.")),
      ("resnet() == 25557032", L("Os blocos batem, mas o total não. Depois do primeiro bloco de cada estágio, a entrada dos seguintes já tem 4 · mid canais.", "The blocks match, but the total does not. After the first block of each stage, the input of the next ones already has 4 · mid channels.")),
      ("resnet((3, 4, 23, 3)) == 44549160 and resnet((2, 2, 2, 2), 10) == _r((2, 2, 2, 2), 10)", L("A ResNet-50 bateu, mas outras profundidades não: deixe a função valer para qualquer lista de blocos e qualquer número de classes.", "ResNet-50 matched, but other depths do not: make the function work for any list of blocks and any number of classes."))],
     L("50 camadas e 25,6 milhões de parâmetros, contra 16 camadas e 138 milhões da VGG: o gargalo 1 × 1 espreme os canais antes da 3 × 3 cara, e no fim uma média global entrega só 2.048 números à densa (2,05 milhões de parâmetros, contra 123,6 milhões nas três densas da VGG). As projeções aparecem só 4 vezes, uma por estágio; nos outros 12 blocos o atalho é a identidade, sem nenhum peso. Em conta, a ResNet-50 faz cerca de 4,1 bilhões de MACs, um quarto da VGG-16.",
       "50 layers and 25.6 million parameters, against VGG's 16 layers and 138 million: the 1 × 1 bottleneck squeezes the channels before the expensive 3 × 3, and at the end a global average hands only 2,048 numbers to the dense layer (2.05 million parameters, against 123.6 million in VGG's three dense layers). Projections show up only 4 times, one per stage; in the other 12 blocks the shortcut is the identity, with no weights at all. In computing, ResNet-50 does about 4.1 billion MACs, a quarter of VGG-16."),
     [L("A projeção entra quando a forma muda: passo diferente de 1 ou canais diferentes de 4 · mid.", "The projection comes in when the shape changes: stride other than 1 or channels other than 4 · mid."), L("A projeção é uma conv 1 × 1 de c_in para 4 · mid, com a sua BN.", "The projection is a 1 × 1 conv from c_in to 4 · mid, with its own BN."), L("Depois de cada bloco, c_in = 4 * mid.", "After each block, c_in = 4 * mid.")],
     licao=[p("Um bloco gargalo (bottleneck) faz 1 × 1 para encolher os canais, 3 × 3 no meio e 1 × 1 para devolver 4 vezes mais. Se a entrada já tem esse shape, o atalho é a própria entrada; se não, uma projeção 1 × 1 acerta os canais e o tamanho. Complete a conta e confira com os números do torchvision: 25.557.032 para a ResNet-50 e 44.549.160 para a ResNet-101.", "A bottleneck block does a 1 × 1 to shrink the channels, a 3 × 3 in the middle and a 1 × 1 to give back 4 times as many. If the input already has that shape, the shortcut is the input itself; if not, a 1 × 1 projection fixes the channels and the size. Complete the count and check it against torchvision's numbers: 25,557,032 for ResNet-50 and 44,549,160 for ResNet-101.")],
     prova='''
     def _r(bl, cl):
         cv = lambda a, b, k: a * b * k * k; t, c = cv(3, 64, 7) + 128, 64
         for m, n, s in zip((64, 128, 256, 512), bl, (1, 2, 2, 2)):
             for i in range(n):
                 t += cv(c, m, 1) + cv(m, m, 3) + cv(m, 4 * m, 1) + 2 * (6 * m) + ((cv(c, 4 * m, 1) + 8 * m) if (i == 0 and s != 1) or c != 4 * m else 0); c = 4 * m
         return t + c * cl + cl
     ''', erradas=[("stride != 1 or c_in != 4 * mid", "stride != 1"), ("stride != 1 or c_in != 4 * mid", "True"), ("conv(c_in, 4 * mid, 1) + bn(4 * mid)", "conv(c_in, 4 * mid, 1)"), ("c_in = 4 * mid", "c_in = mid")]),
   codigo(L("Sozinho: a rede funda que treina pior que a rasa", "On your own: the deep network that trains worse than the shallow one"), '''
     class Deep:
         """x (B, 64) -> logits (B, 10): «entrada 64→32 com ReLU, depth blocos 32→32 e saída 32→10|input 64→32 with ReLU, depth blocks 32→32 and output 32→10»"""
         def __init__(self, depth, residual, seed=0):
             #+ ___
             r = np.random.default_rng(seed)  #!
             self.residual = residual  #!
             std = (2 / 32) ** 0.5 / (depth ** 0.5 if residual else 1)  #!
             self.inp = [param((64, 32), rng=r), Tensor(np.zeros(32), True)]  #!
             self.blocks = [[param((32, 32), std, r), Tensor(np.zeros(32), True)] for _ in range(depth)]  #!
             self.out = [param((32, 10), 0.05, r), Tensor(np.zeros(10), True)]  #!
             self.params = self.inp + [w for b in self.blocks for w in b] + self.out  #!

         def __call__(self, x):
             #+ return ___
             h = (Tensor(x) @ self.inp[0] + self.inp[1]).relu()  #!
             for W, b in self.blocks:  #!
                 f = (h @ W + b).relu()  #!
                 h = h + f if self.residual else f  #!
             return h @ self.out[0] + self.out[1]  #!

     def train(model, steps=150, lr=0.03, seed=0):
         """«SGD com momento 0,9, lotes de 64; devolve a perda final no treino inteiro|SGD with momentum 0.9, batches of 64; returns the final loss on the whole training set»"""
         #+ ___
         rng = np.random.default_rng(seed)  #!
         opt = SGD(model.params, lr=lr, momentum=0.9)  #!
         for _ in range(steps):  #!
             idx = rng.integers(0, len(Xtr), 64)  #!
             loss = cross_entropy(model(Xtr[idx]), ytr[idx])  #!
             opt.zero_grad()  #!
             loss.backward()  #!
             opt.step()  #!
         return train_loss(model)  #!

     results = {
         "«plana, 3 blocos|plain, 3 blocks»": «=train(Deep(3, False))=»,
         "«plana, 12 blocos|plain, 12 blocks»": «=train(Deep(12, False))=»,
         "«residual, 12 blocos|residual, 12 blocks»": «=train(Deep(12, True))=»,
     }
     for name, loss in results.items():
         print(f"{name:22s} «perda no treino|training loss» {loss:.3f}")
     print("«parâmetros|parameters»:", count(Deep(12, False)), count(Deep(12, True)))
     plotar(list(results), list(results.values()), tipo="barras", tinta="rosa", nome="«perda no treino|training loss»")
     ''',
     [("Deep(3, False)(Xtr[:5]).data.shape == (5, 10) and Deep(12, True)(Xtr[:5]).data.shape == (5, 10)", L("Para 5 imagens (5, 64), a rede devolve 10 logits por imagem: (5, 10).", "For 5 images (5, 64), the network returns 10 logits per image: (5, 10).")),
      ("count(Deep(12, False)) == count(Deep(12, True)) == 64 * 32 + 32 + 12 * (32 * 32 + 32) + 32 * 10 + 10", L("As duas redes de 12 blocos precisam ter exatamente os mesmos parâmetros: 64→32, doze blocos 32→32 e 32→10, todos com viés. O atalho identidade não tem peso nenhum.", "The two 12-block networks must have exactly the same parameters: 64→32, twelve 32→32 blocks and 32→10, all with bias. The identity shortcut has no weights at all.")),
      ("_atalho()", L("Com `residual=True` a saída de cada bloco precisa ser h + f(h), e com `residual=False`, só f(h). Confira os dois caminhos.", "With `residual=True` each block's output must be h + f(h), and with `residual=False`, just f(h). Check both paths.")),
      ("len(results) == 3 and all(np.isfinite(v) for v in results.values())", L("`results` precisa das três perdas, todas números finitos. Se apareceu nan, a rede residual explodiu: comece o ramo com pesos menores (divida o desvio de He por √profundidade).", "`results` needs the three losses, all finite numbers. If nan showed up, the residual network blew up: start the branch with smaller weights (divide the He deviation by √depth).")),
      ("_degrada()", L("A degradação não apareceu, ou os números de `results` não saíram do `train`: a plana de 12 blocos deveria terminar com perda de treino bem maior que a de 3, e a residual de 12, bem menor que a plana de 12. Use SGD com momento 0,9, taxa 0,03, 150 passos em lotes de 64, e pesos He na plana.", "Degradation did not show up, or the numbers in `results` did not come from `train`: the 12-block plain network should end with a much higher training loss than the 3-block one, and the 12-block residual one much lower than the plain 12. Use SGD with momentum 0.9, rate 0.03, 150 steps in batches of 64, and He weights in the plain network.")),
      ("_outra()", L("Com outra semente, a residual de 12 blocos não treinou (perda acima de 0,5). O resultado não pode depender de sorte.", "With another seed, the 12-block residual network did not train (loss above 0.5). The result cannot depend on luck."))],
     L("Mais blocos, mais parâmetros, e a rede plana erra **mais no treino**, não só na validação: é a degradação que o artigo da ResNet mostrou com 20 e 56 camadas no CIFAR-10. Com o atalho, os mesmos 12 blocos treinam tão bem quanto a rede rasa, porque cada bloco só precisa aprender uma correção em cima da identidade. Duas ressalvas honestas: aqui não há BatchNorm, então o ramo residual começa com pesos menores, o mesmo papel do `zero_init_residual` do torchvision; e esta é uma rede densa pequena: em CNNs grandes o efeito é o mesmo, com números maiores.",
       "More blocks, more parameters, and the plain network makes **more mistakes in training**, not just on validation: this is the degradation the ResNet paper showed with 20 and 56 layers on CIFAR-10. With the shortcut, the same 12 blocks train as well as the shallow network, because each block only has to learn a correction on top of the identity. Two honest caveats: there is no BatchNorm here, so the residual branch starts with smaller weights, the same role as torchvision's `zero_init_residual`; and this is a small dense network: in large CNNs the effect is the same, with bigger numbers."),
     [L("A estrutura é a mesma nas duas: só o `if residual` muda o h de cada bloco.", "The structure is the same in both: only the `if residual` changes each block's h."), L("Ramo: f = relu(h @ W + b). Plana: h = f. Residual: h = h + f.", "Branch: f = relu(h @ W + b). Plain: h = f. Residual: h = h + f."), L("Sem BatchNorm, somar f a cada bloco faz a variância crescer: na residual, use desvio √(2/32) / √depth no ramo.", "Without BatchNorm, adding f at each block makes the variance grow: in the residual one, use deviation √(2/32) / √depth in the branch."), L("O treino é o laço de sempre: sortear 64 índices, perda, zero_grad, backward, step.", "Training is the usual loop: draw 64 indices, loss, zero_grad, backward, step.")],
     licao=[p("Monte o experimento da ResNet em miniatura, com 1.000 dígitos achatados em 64 números. A mesma classe faz a rede plana e a residual: entrada 64 → 32 com ReLU, `depth` blocos 32 → 32 com ReLU e saída 32 → 10. Treine três redes nas mesmas condições e compare a **perda no treino**: plana com 3 blocos, plana com 12 e residual com 12.", "Build the ResNet experiment in miniature, with 1,000 digits flattened to 64 numbers. The same class makes the plain and the residual network: input 64 → 32 with ReLU, `depth` blocks 32 → 32 with ReLU and output 32 → 10. Train three networks under the same conditions and compare the **training loss**: plain with 3 blocks, plain with 12 and residual with 12."),
            p("O que se cobra: os mesmos parâmetros nas duas redes de 12 blocos; a plana de 12 pior que a de 3 no treino; a residual de 12 bem melhor que a plana de 12, também com outra semente.", "What is required: the same parameters in both 12-block networks; the 12-block plain network worse than the 3-block one in training; the 12-block residual network much better than the plain 12, also with another seed.")],
     dados=["digitos"], pronto=L("`Xtr` (1000, 64) e `ytr`; do synapse: `Tensor`, `param(shape, std, rng)`, `SGD(params, lr, momentum)`, `cross_entropy`, `no_grad`; `count(model)` e `train_loss(model)`, a perda no treino inteiro.", "`Xtr` (1000, 64) and `ytr`; from synapse: `Tensor`, `param(shape, std, rng)`, `SGD(params, lr, momentum)`, `cross_entropy`, `no_grad`; `count(model)` and `train_loss(model)`, the loss on the whole training set."), sozinho=True,
     visor={"eixos": {"x": L("rede", "network"), "y": L("perda no treino", "training loss")}},
     antes=DEEP, prova='''
     def _atalho():
         m, x = Deep(2, True, seed=4), Xtr[:3]
         h = (Tensor(x) @ m.inp[0] + m.inp[1]).relu().data
         for W, b in m.blocks: h = h + np.maximum(0, h @ W.data + b.data)
         p = Deep(2, False, seed=4); g = (Tensor(x) @ p.inp[0] + p.inp[1]).relu().data
         for W, b in p.blocks: g = np.maximum(0, g @ W.data + b.data)
         return np.allclose(m(x).data, h @ m.out[0].data + m.out[1].data) and np.allclose(p(x).data, g @ p.out[0].data + p.out[1].data)
     def _degrada():
         v = list(results.values()); return v[1] > v[0] + 0.3 and v[2] < v[1] / 2 and v[0] < 0.5 and np.isclose(v[0], train(Deep(3, False)))
     def _outra():
         try: m = Deep(12, True, seed=7)
         except TypeError: m = Deep(12, True)
         try: return train(m, seed=7) < 0.5
         except TypeError: return train(m) < 0.5
     ''', erradas=[("h = h + f if self.residual else f", "h = f"), ("h = h + f if self.residual else f", "h = h + f"), ("std = (2 / 32) ** 0.5 / (depth ** 0.5 if residual else 1)", "std = (2 / 32) ** 0.5"), ("        opt.zero_grad()\n", ""), ("idx = rng.integers(0, len(Xtr), 64)", "idx = np.arange(64)")])],
  L("Parâmetro mora nas **densas**, conta mora nas **convs grandes**. Três 3 × 3 veem o mesmo que uma 7 × 7 com menos pesos. Sem atalho, mais camadas podem treinar **pior**; com x + f(x), não.", "Parameters live in the **dense layers**, computing lives in the **large convs**. Three 3 × 3 convs see the same as one 7 × 7 with fewer weights. Without a shortcut, more layers can train **worse**; with x + f(x), they do not."),
  [L("No trabalho, a escolha da arquitetura começa pela tabela de pesos do torchvision (acerto, parâmetros, GFLOPS) e pelo aparelho onde o modelo vai rodar. Uma ResNet-50 roda em CPU; uma VGG-16 raramente vale a pena hoje: pesa 528 MB e acerta menos.", "At work, choosing an architecture starts from torchvision's weights table (accuracy, parameters, GFLOPS) and from the device where the model will run. A ResNet-50 runs on a CPU; a VGG-16 is rarely worth it today: it weighs 528 MB and is less accurate."),
   L("Limite: parâmetros e MACs não são o tempo de verdade. Memória, tamanho de lote e a biblioteca mudam muito o relógio: meça no aparelho final antes de decidir. Dados: dígitos do Optical Recognition of Handwritten Digits, de E. Alpaydin e C. Kaynak (UCI Machine Learning Repository), CC BY 4.0.", "Limit: parameters and MACs are not real time. Memory, batch size and the library change the clock a lot: measure on the final device before deciding. Data: digits from Optical Recognition of Handwritten Digits, by E. Alpaydin and C. Kaynak (UCI Machine Learning Repository), CC BY 4.0.")],
  ["https://papers.nips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html", "https://arxiv.org/abs/1409.1556", "https://arxiv.org/abs/1512.03385", "https://docs.pytorch.org/vision/stable/models.html"])
