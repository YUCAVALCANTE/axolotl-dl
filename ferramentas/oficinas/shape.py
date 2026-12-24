"""Oficina 1 (mundo 1): shapes, broadcasting e o erro que não dá erro."""
from oficinas.base import *  # noqa: F403

O = oficina("shape", 1, "prisma", L("O erro de shape", "The shape error"),
  L("Broadcasting, eixo de lote e o defeito que roda sem reclamar.", "Broadcasting, the batch axis and the bug that runs without complaint."),
  "teo", 35,
  L("O sensor de temperatura do tanque manda leituras em lotes, e o programa do Téo **roda sem erro**. Só que a perda sai errada há três dias. Nenhuma linha vermelha, nenhum aviso: um eixo a mais fez o NumPy comparar cada previsão com **todas** as respostas do lote.",
    "The tank's temperature sensor sends readings in batches, and Téo's program **runs without errors**. Yet the loss has been wrong for three days. No red line, no warning: one extra axis made NumPy compare each prediction with **every** answer in the batch."),
  [p("Um tensor é uma grade de números, e cada **eixo** tem um significado: `(lote, atributos)`, `(lote, linhas, colunas)`. Quase todo erro de iniciante em deep learning é trocar o significado de um eixo. Por isso vale escrever o shape num comentário ao lado de cada linha.",
     "A tensor is a grid of numbers, and each **axis** has a meaning: `(batch, features)`, `(batch, rows, columns)`. Almost every beginner error in deep learning is mixing up what an axis means. That is why it pays to write the shape in a comment next to every line."),
   p("**Multiplicação de matrizes:** `(B, D) @ (D, K)` dá `(B, K)`. Os eixos de dentro têm de ser iguais e somem; sobram os de fora.",
     "**Matrix multiplication:** `(B, D) @ (D, K)` gives `(B, K)`. The inner axes must match and vanish; the outer ones remain."),
   p("**Broadcasting:** ao somar ou subtrair shapes diferentes, o NumPy (e o PyTorch) alinha os eixos **pela direita**. Dois eixos combinam se forem iguais ou se um deles for 1; o de tamanho 1 é repetido. Eixo que falta à esquerda conta como 1.",
     "**Broadcasting:** when adding or subtracting different shapes, NumPy (and PyTorch) lines the axes up **from the right**. Two axes are compatible if they are equal or if one of them is 1; the size-1 axis is repeated. A missing axis on the left counts as 1."),
   tabela([L("Conta", "Operation"), L("Alinhado pela direita", "Aligned from the right"), L("Resultado", "Result")],
     [["(32, 8) + (8,)", "(32, 8) + (1, 8)", "(32, 8)"], ["(32, 8) + (32, 1)", "(32, 8) + (32, 1)", "(32, 8)"],
      ["(32, 8) + (32,)", "(32, 8) + (1, 32)", L("erro: 8 e 32", "error: 8 and 32")], ["(32,) − (32, 1)", "(1, 32) − (32, 1)", L("(32, 32), sem aviso!", "(32, 32), no warning!")]],
     L("Quatro casos que você vai ver toda semana", "Four cases you will meet every week")),
   p("A última linha é a do Téo. Subtrair `(32,)` de `(32, 1)` é uma conta válida: cada número contra cada número. A média de 1.024 diferenças erradas é um número com cara de perda.",
     "The last row is Téo's. Subtracting `(32,)` from `(32, 1)` is a valid operation: every number against every number. The mean of 1,024 wrong differences is a number that looks just like a loss.")],
  [termo(L("Eixo de lote", "Batch axis"), L("O primeiro eixo: quantos exemplos passam juntos pela rede.", "The first axis: how many examples go through the network together.")),
   termo(L("keepdims", "keepdims"), L("Pede para a soma ou a média deixar o eixo no lugar, com tamanho 1, pronto para o broadcasting.", "Asks a sum or a mean to leave the axis in place, with size 1, ready for broadcasting."))],
  [numero(L("a tem shape (32, 1, 8) e b tem shape (5, 8). Quantos números há em a + b?", "a has shape (32, 1, 8) and b has shape (5, 8). How many numbers are there in a + b?"),
     1280, L("Pela direita: 8 com 8 combina; 1 com 5 vira 5; 32 com nada vira 32. Resultado `(32, 5, 8)`: 32 × 5 × 8 = **1.280** números.", "From the right: 8 with 8 matches; 1 with 5 becomes 5; 32 with nothing stays 32. Result `(32, 5, 8)`: 32 × 5 × 8 = **1,280** numbers."),
     [L("Escreva b como (1, 5, 8) e compare eixo por eixo.", "Write b as (1, 5, 8) and compare axis by axis."), L("O shape do resultado é (32, 5, 8). Multiplique.", "The result has shape (32, 5, 8). Multiply.")], tolerancia=0.1,
     dica_erro=L("Alinhe pela direita e troque cada 1 pelo tamanho do outro lado.", "Line up from the right and replace every 1 with the size on the other side.")),
   codigo(L("Padronize os sensores e proteja a perda", "Standardise the sensors and protect the loss"), '''
     def standardize(X):
         # X: (B, D). «cada coluna é um sensor|each column is one sensor»
         mean = X.mean(axis=«=0=»)               # (D,)
         std = X.std(axis=«=0=»)                 # (D,)
         return (X - mean) / (std + 1e-8)     # (B, D)

     def row_share(X):
         # «que fração do total da linha cada valor representa|what fraction of the row total each value is»
         total = X.sum(axis=1, keepdims=«=True=»)
         return X / total                     # (B, D)

     def mse(pred, y):
         # «pred pode vir (B, 1) e y pode vir (B,): deixe os dois com um eixo só|pred may come as (B, 1) and y as (B,): give both a single axis»
         pred, y = pred.reshape(-1), y.reshape(«=-1=»)
         assert pred.shape == y.shape, f"{pred.shape} x {y.shape}"
         return ((pred - y) ** 2).mean()

     X = np.array([[20.0, 7.0, 300.0], [22.0, 7.4, 280.0], [24.0, 7.2, 350.0], [26.0, 6.8, 310.0]])
     Z = standardize(X)
     print("«média por sensor|mean per sensor»:", Z.mean(axis=0).round(6))
     print("«frações da linha 0|shares of row 0»:", row_share(X)[0].round(3))
     print("mse:", mse(np.array([[1.0], [2.0], [3.0]]), np.array([1.0, 2.0, 5.0])))
     ''',
     [("_std()", L("A padronização tem de ser por sensor: cada coluna sai com média 0 e desvio 1. Confira o eixo: `axis=0` percorre as linhas e deixa um número por coluna.", "Standardisation must be per sensor: every column ends with mean 0 and deviation 1. Check the axis: `axis=0` runs over the rows and leaves one number per column.")),
      ("_share()", L("As frações de cada linha têm de somar 1, também quando o lote não é quadrado. Sem `keepdims=True`, o total vira `(B,)` e é alinhado com as colunas.", "The shares in each row must add to 1, including when the batch is not square. Without `keepdims=True`, the total becomes `(B,)` and lines up with the columns.")),
      ("_mse()", L("`mse` tem de dar o mesmo valor com `(B, 1)` e com `(B,)`. Achate os dois antes de subtrair.", "`mse` must give the same value for `(B, 1)` and `(B,)`. Flatten both before subtracting."))],
     L("`axis` diz qual eixo **some**. Com `keepdims=True` ele fica como 1 e o broadcasting faz a coisa certa. E o `assert` na perda é o seguro mais barato que existe: transforma um erro silencioso num erro com linha e número.",
       "`axis` says which axis **vanishes**. With `keepdims=True` it stays as 1 and broadcasting does the right thing. And the `assert` in the loss is the cheapest insurance there is: it turns a silent error into one with a line number."),
     [L("Para cada sensor, a média percorre as linhas (os exemplos).", "For each sensor, the mean runs over the rows (the examples)."), L("As duas primeiras lacunas são 0; a terceira guarda o eixo.", "The first two blanks are 0; the third keeps the axis."), L("Para achatar um array num eixo só, use -1.", "To flatten an array into a single axis, use -1.")],
     licao=[p("Três funções curtas, cada uma com um eixo a decidir: padronizar por **sensor** (coluna), calcular frações por **linha** e comparar previsão com resposta sem cair no defeito do Téo.", "Three short functions, each with an axis to decide: standardise per **sensor** (column), compute shares per **row** and compare prediction with answer without falling into Téo's bug.")],
     prova='''
     def _std():
         r = np.random.default_rng(1); X = r.normal(5, 3, (40, 6)) * np.arange(1, 7)
         Z = standardize(X); return Z.shape == X.shape and np.allclose(Z.mean(0), 0, atol=1e-6) and np.allclose(Z.std(0), 1, atol=1e-5)
     def _share():
         r = np.random.default_rng(2)
         return all(np.allclose(row_share(r.random(s) + .1).sum(1), 1) for s in ((3, 3), (4, 7), (7, 2)))
     def _mse():
         r = np.random.default_rng(3); a, b = r.normal(size=9), r.normal(size=9); v = ((a - b) ** 2).mean()
         return all(np.isclose(mse(p, y), v) for p in (a, a[:, None]) for y in (b, b[:, None]))
     ''', erradas=[("X.mean(axis=0)", "X.mean(axis=1, keepdims=True)"), ("keepdims=True", "keepdims=False"), ("y.reshape(-1)", "y")]),
   escolha(L("pred tem shape (64, 1) e y tem shape (64,). O que faz ((pred - y) ** 2).mean()?", "pred has shape (64, 1) and y has shape (64,). What does ((pred - y) ** 2).mean() do?"),
     [(L("Para com erro de shape, porque 64 linhas não combinam com um vetor de 64 posições", "Stops with a shape error, because 64 rows do not match a vector with 64 positions"), False, L("Pela direita, 1 combina com 64. Não há erro nenhum para avisar você.", "From the right, 1 is compatible with 64. There is no error to warn you.")),
      (L("Dá a perda certa, porque o NumPy percebe que os dois têm 64 números e emparelha", "Gives the right loss, because NumPy sees that both have 64 numbers and pairs them up"), False, L("O NumPy não adivinha a intenção: ele só segue a regra do alinhamento pela direita.", "NumPy does not guess intent: it just follows the right-alignment rule.")),
      (L("Roda e devolve a média de 4.096 diferenças, cada previsão contra todas as respostas", "Runs and returns the mean of 4,096 differences, each prediction against every answer"), True, L("Isso: (64, 1) com (1, 64) dá (64, 64).", "Yes: (64, 1) with (1, 64) gives (64, 64)."))],
     L("O resultado é `(64, 64)`, com 4.096 diferenças. Uma rede treinada nessa perda aprende a prever a **média** de y para tudo, porque é isso que minimiza o erro contra todas as respostas ao mesmo tempo. Se a sua rede só prevê a média, confira o shape da perda primeiro.",
       "The result is `(64, 64)`, with 4,096 differences. A network trained on that loss learns to predict the **mean** of y for everything, because that minimises the error against all answers at once. If your network only predicts the mean, check the loss shape first."),
     [L("Alinhe (64, 1) com (1, 64).", "Line up (64, 1) with (1, 64)."), L("Os dois eixos de tamanho 1 são esticados.", "Both size-1 axes get stretched.")]),
   codigo(L("Cinco defeitos numa rede só", "Five bugs in one network"), '''
     def predict(images, mean, std, W, b):
         """images: (B, 8, 8); mean, std: (64,); W: (64, K); b: (K,) -> «probabilidades|probabilities» (B, K)"""
         B = images.shape[0]
         x = images.reshape(B, -1)                       # (B, 64)
         x = (x - mean) / std                            # (B, 64)
         z = x @ W + b                                   # (B, K)
         e = np.exp(z - z.max(axis=1, keepdims=True))    # (B, K)
         return e / e.sum(axis=1, keepdims=True)         # (B, K)

     rng = np.random.default_rng(0)
     P = predict(rng.random((5, 8, 8)), np.full(64, .5), np.full(64, .3),
                 rng.normal(0, .1, (64, 3)), np.zeros(3))
     print(P.shape)
     print(P.sum(axis=1).round(3))
     ''',
     [("_pred(1, 3) is not None", L("Com uma imagem só, o resultado tem de ter shape `(1, K)`. Mantenha o eixo do lote em toda conta: `images.reshape(B, -1)`.", "With a single image, the result must have shape `(1, K)`. Keep the batch axis in every step: `images.reshape(B, -1)`.")),
      ("np.allclose(_pred(6, 3).sum(1), 1)", L("As probabilidades de **cada imagem** têm de somar 1. Olhe o eixo do máximo e o da soma.", "The probabilities of **each image** must add to 1. Look at the axis of the max and of the sum.")),
      ("_igual(6, 3) and _igual(3, 3) and _igual(64, 5)", L("Os shapes estão certos, mas os números não. Compare uma imagem sozinha com a mesma imagem dentro de um lote: tem de dar igual. O `reshape` precisa separar as imagens, e não os pixels.", "The shapes are right but the numbers are not. Compare an image on its own with the same image inside a batch: they must match. The `reshape` must separate images, not pixels."))],
     L("Dois defeitos davam erro: `W @ x` na ordem errada e o máximo sem `keepdims=True`. Três passavam calados: o `reshape(64, -1).T` embaralhava pixels de imagens diferentes; a normalização tirava a média do lote em vez da média de treino recebida; e a soma sem eixo dividia pelo total do lote. O teste que pega quase todos é simples: **o lote não pode mudar a resposta de uma imagem**.",
       "Two bugs raised an error: `W @ x` in the wrong order and the max without `keepdims=True`. Three slipped by: `reshape(64, -1).T` scrambled pixels from different images; the normalisation used the batch mean instead of the training mean it received; and the sum without an axis divided by the batch total. The test that catches almost all of them is simple: **the batch must not change one image's answer**."),
     [L("Comece pelo que quebra: que shape `x` precisa ter para `x @ W` funcionar com W (64, K)?", "Start with what breaks: what shape must `x` have for `x @ W` to work with W (64, K)?"),
      L("reshape(64, -1).T dá (B, 64), mas mistura as imagens. O certo é reshape(B, -1).", "reshape(64, -1).T gives (B, 64), but mixes up the images. The right one is reshape(B, -1)."),
      L("Use as `mean` e `std` que chegam na função, e `axis=1, keepdims=True` no máximo e na soma.", "Use the `mean` and `std` the function receives, and `axis=1, keepdims=True` in the max and the sum.")],
     licao=[p("Este programa tem **cinco** defeitos: dois param com erro, três passam calados. Leia a mensagem, conserte, rode de novo. Quando parar de reclamar, desconfie: os outros três só aparecem se você conferir os números.",
              "This program has **five** bugs: two stop with an error, three slip by silently. Read the message, fix it, run again. When it stops complaining, be suspicious: the other three only show up if you check the numbers.")],
     inicial='''
     def predict(images, mean, std, W, b):
         """images: (B, 8, 8); mean, std: (64,); W: (64, K); b: (K,) -> «probabilidades|probabilities» (B, K)"""
         B = images.shape[0]
         x = images.reshape(64, -1).T                    # (B, 64)
         x = (x - x.mean(axis=0)) / std                  # (B, 64)
         z = W @ x + b                                   # (B, K)
         e = np.exp(z - z.max(axis=1))                   # (B, K)
         return e / e.sum()                              # (B, K)

     rng = np.random.default_rng(0)
     P = predict(rng.random((5, 8, 8)), np.full(64, .5), np.full(64, .3),
                 rng.normal(0, .1, (64, 3)), np.zeros(3))
     print(P.shape)
     print(P.sum(axis=1).round(3))
     ''',
     prova='''
     def _dados(B, K):
         r = np.random.default_rng(B + K); return r.random((B, 8, 8)), r.random(64), r.random(64) + .2, r.normal(0, .2, (64, K)), r.normal(size=K)
     def _pred(B, K):
         P = predict(*_dados(B, K)); return P if P.shape == (B, K) else None
     def _igual(B, K):
         im, m, s, W, b = _dados(B, K)
         z = ((im.reshape(B, 64) - m) / s) @ W + b; e = np.exp(z - z.max(1, keepdims=True)); return np.allclose(predict(im, m, s, W, b), e / e.sum(1, keepdims=True))
     ''', erradas=[("images.reshape(B, -1)", "images.reshape(64, -1).T"), ("(x - mean)", "(x - x.mean(axis=0))"), ("e / e.sum(axis=1, keepdims=True)", "e / e.sum()")]),
   codigo(L("Distâncias entre dois cardumes, sem laço", "Distances between two shoals, with no loop"), '''
     def pairwise_sq(A, B):
         """A: (N, D), B: (M, D) -> (N, M) «com a soma dos quadrados das diferenças|with the sum of squared differences»"""
         #+ ___
         diff = A[:, None, :] - B[None, :, :]   # (N, M, D)  #!
         return (diff ** 2).sum(axis=-1)        # (N, M)  #!

     def nearest(A, B):
         """«para cada linha de A, o índice da linha mais próxima em B|for each row of A, the index of the closest row in B»: (N,)"""
         #+ ___
         return pairwise_sq(A, B).argmin(axis=1)  #!

     A = np.array([[0.0, 0.0], [3.0, 4.0]])
     B = np.array([[0.0, 1.0], [3.0, 3.0], [9.0, 9.0]])
     print(pairwise_sq(A, B))
     print(nearest(A, B))
     ''',
     [("_certo(4, 7, 3)", L("Confira com o laço: a posição [i, j] é a soma de `(A[i] - B[j]) ** 2` sobre os D atributos, e o shape é `(N, M)`.", "Check against the loop: position [i, j] is the sum of `(A[i] - B[j]) ** 2` over the D features, and the shape is `(N, M)`.")),
      ("_certo(5, 5, 5) and _certo(1, 6, 2)", L("Funciona quando N, M e D são diferentes, mas falha quando dois eixos têm o mesmo tamanho ou tamanho 1. Diga explicitamente onde entra o eixo novo.", "It works when N, M and D differ, but fails when two axes have the same size or size 1. State explicitly where the new axis goes.")),
      ("_perto()", L("`nearest` devolve um índice de B para cada linha de A: o menor valor ao longo do eixo de B.", "`nearest` returns one index of B for each row of A: the smallest value along B's axis.")),
      ("_rapido()", L("O resultado está certo, mas a conta está lenta: há um laço de Python aí. Com `A[:, None, :]` o NumPy faz tudo de uma vez.", "The result is right, but the computation is slow: there is a Python loop in there. With `A[:, None, :]` NumPy does it all at once."))],
     L("`A[:, None, :]` tem shape `(N, 1, D)` e `B[None, :, :]` tem `(1, M, D)`. O broadcasting que estragava a perda do Téo agora trabalha para você: todos contra todos, **de propósito**. É a mesma conta de uma busca por vizinhos e a prima da matriz de atenção.",
       "`A[:, None, :]` has shape `(N, 1, D)` and `B[None, :, :]` has `(1, M, D)`. The broadcasting that spoiled Téo's loss now works for you: everyone against everyone, **on purpose**. It is the same computation as a nearest-neighbour search and a cousin of the attention matrix."),
     [L("Você quer uma grade (N, M, D) de diferenças antes de somar.", "You want an (N, M, D) grid of differences before adding up."), L("Um `None` no índice cria um eixo de tamanho 1.", "A `None` in the index creates a size-1 axis."), L("A[:, None, :] - B[None, :, :], depois some o último eixo.", "A[:, None, :] - B[None, :, :], then sum the last axis.")],
     licao=[p("Agora o broadcasting trabalha a seu favor. Escreva as duas funções sem nenhum `for`.", "Now broadcasting works in your favour. Write both functions without a single `for`.")], sozinho=True,
     prova='''
     def _laco(A, B): return np.array([[((a - b) ** 2).sum() for b in B] for a in A])
     def _certo(n, m, d):
         r = np.random.default_rng(n * 7 + m); A, B = r.normal(size=(n, d)), r.normal(size=(m, d)); D = pairwise_sq(A, B); return D.shape == (n, m) and np.allclose(D, _laco(A, B))
     def _perto():
         r = np.random.default_rng(5); A, B = r.normal(size=(20, 3)), r.normal(size=(9, 3)); q = np.asarray(nearest(A, B)); return q.shape == (20,) and (q == _laco(A, B).argmin(1)).all()
     def _passos(n):
         import sys; r = np.random.default_rng(6); A, B = r.normal(size=(n, 4)), r.normal(size=(n, 4)); c = [0]
         def olho(*_): c[0] += 1; return olho
         antes = sys.gettrace(); sys.settrace(olho)
         try: pairwise_sq(A, B); nearest(A, B)
         finally: sys.settrace(antes)
         return c[0]
     def _rapido(): return _passos(90) - _passos(30) < 30
     ''', erradas=[("sum(axis=-1)", "sum(axis=0)"), ("argmin(axis=1)", "argmin(axis=0)"), ("diff = A[:, None, :] - B[None, :, :]   # (N, M, D)", "diff = np.array([[a - b for b in B] for a in A])"), ("diff = A[:, None, :] - B[None, :, :]   # (N, M, D)", "diff = np.array([a - B for a in A])")])],
  L("Escreva o shape ao lado de cada linha. O pior erro de shape é o que **roda**: confira se o lote muda a resposta de um exemplo.", "Write the shape next to every line. The worst shape error is the one that **runs**: check whether the batch changes one example's answer."),
  [L("No trabalho, isso aparece como `assert x.shape == (B, D)`, anotações de tipo como `jaxtyping` e testes que comparam lote de 1 com lote de 32.", "At work this shows up as `assert x.shape == (B, D)`, type annotations such as `jaxtyping` and tests comparing a batch of 1 with a batch of 32."),
   L("O limite: a grade (N, M, D) ocupa memória. Para milhões de pontos, usa-se a identidade |a−b|² = |a|² + |b|² − 2a·b, que troca um pouco de precisão por muito menos memória.", "The limit: the (N, M, D) grid takes memory. For millions of points, people use the identity |a−b|² = |a|² + |b|² − 2a·b, trading a little precision for far less memory.")],
  ["https://numpy.org/doc/stable/user/basics.broadcasting.html"])
