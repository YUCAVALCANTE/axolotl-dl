"""Oficina 2 (mundo 3): softmax estável, entropia cruzada e o gradiente p - y."""
from oficinas.base import *  # noqa: F403

O = oficina("entropia", 3, "gota", L("Entropia cruzada que não estoura", "Cross-entropy that doesn't blow up"),
  L("Do NaN à função estável que toda biblioteca usa, com o gradiente feito à mão.", "From NaN to the stable function every library uses, with a hand-made gradient."),
  "hana", 45,
  L("Às 3h da manhã o treino do classificador de espécies parou de aprender. O registro mostra: perda 0,41, 0,38, 0,36, `nan`, `nan`, `nan`. Um único lote com um número grande demais contaminou todos os pesos. A Profa. Hana quer a função de perda refeita, do jeito que as bibliotecas fazem.",
    "At 3 a.m. the species classifier stopped learning. The log shows: loss 0.41, 0.38, 0.36, `nan`, `nan`, `nan`. A single batch with one number too large contaminated every weight. Prof. Hana wants the loss function rebuilt, the way libraries do it."),
  [p("O **softmax** transforma os números crus da última camada (os **logits**, z) em probabilidades: p = exp(z) / soma de exp(z). O problema é o exp: `np.exp(710)` já é `inf`, e `inf / inf` é `nan`.",
     "**Softmax** turns the raw numbers from the last layer (the **logits**, z) into probabilities: p = exp(z) / sum of exp(z). The trouble is exp: `np.exp(710)` is already `inf`, and `inf / inf` is `nan`."),
   p("**O truque:** somar a mesma constante a todos os logits não muda o softmax, porque exp(z + c) = exp(z)·exp(c) e o exp(c) se cancela em cima e embaixo. Escolhendo c = −max(z), o maior expoente vira 0 e nada mais estoura.",
     "**The trick:** adding the same constant to every logit does not change softmax, because exp(z + c) = exp(z)·exp(c) and exp(c) cancels above and below. Choosing c = −max(z), the largest exponent becomes 0 and nothing overflows."),
   tabela([L("Passo", "Step"), "z = (1000, 1001, 998)"], [[L("Ingênuo", "Naive"), "inf / inf = nan"], ["z − max", "(−1, 0, −3)"], ["exp", "(0.368, 1, 0.050)"], ["p", "(0.260, 0.705, 0.035)"]], L("Um exemplo resolvido", "A worked example")),
   p("**O outro lado também quebra.** Se a rede erra com muita certeza, p da classe certa arredonda para 0, e log(0) = −inf. A saída é nunca calcular p para depois tirar o log: calcula-se log p direto, `z − max − log(soma(exp(z − max)))`. É o chamado **log-sum-exp**.",
     "**The other end breaks too.** If the network is wrong with great certainty, p for the right class rounds to 0, and log(0) = −inf. The way out is never to compute p and then take the log: compute log p directly, `z − max − log(sum(exp(z − max)))`. This is known as **log-sum-exp**."),
   p("**E o gradiente?** Derivando a perda L = −log p[certa] em relação a cada logit, tudo se cancela e sobra uma conta de subtração: **dL/dz = p − y**, com y igual a 1 na classe certa e 0 nas outras. Se p = (0,26, 0,70, 0,04) e a certa é a primeira, o gradiente é (−0,74, 0,70, 0,04): suba o logit certo, desça os outros na proporção em que roubaram probabilidade.",
     "**And the gradient?** Differentiating the loss L = −log p[right] with respect to each logit, everything cancels and a subtraction remains: **dL/dz = p − y**, with y equal to 1 for the right class and 0 for the others. If p = (0.26, 0.70, 0.04) and the first is right, the gradient is (−0.74, 0.70, 0.04): raise the right logit, lower the others in proportion to the probability they stole.")],
  [termo(L("Logit", "Logit"), L("O número cru que sai da última camada, antes do softmax. Pode ser qualquer valor.", "The raw number out of the last layer, before softmax. It can take any value.")),
   termo(L("Diferença finita", "Finite difference"), L("Estimar a derivada mexendo um tiquinho na entrada: (f(x+h) − f(x−h)) / 2h. Serve para conferir gradientes.", "Estimating a derivative by nudging the input: (f(x+h) − f(x−h)) / 2h. Used to check gradients."))],
  [codigo(L("Conserte o softmax que dá nan", "Fix the softmax that returns nan"), '''
     def softmax(z):
         # z: (B, C)
         shifted = z - «=z.max(axis=1, keepdims=True)=»
         e = np.exp(shifted)
         return e / «=e.sum(axis=1, keepdims=True)=»

     z = np.array([[1000.0, 1001.0, 998.0], [2.0, 1.0, 0.1]])
     naive = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
     print("«ingênuo|naive»:", naive[0])
     print("«estável|stable»:", softmax(z).round(3))
     ''',
     [("np.allclose(softmax(_z), _p(_z))", L("Os valores não batem com o softmax. Cada **linha** é um exemplo: o máximo e a soma são por linha, com `keepdims=True`.", "The values do not match softmax. Each **row** is one example: the max and the sum are per row, with `keepdims=True`.")),
      ("np.isfinite(softmax(_z * 1e4)).all() and np.allclose(softmax(_z * 1e4).sum(1), 1)", L("Com logits enormes ainda aparece `inf` ou `nan`. O deslocamento precisa usar o maior valor de cada linha.", "With huge logits, `inf` or `nan` still appears. The shift must use the largest value of each row.")),
      ("np.allclose(softmax(_z), softmax(_z + 500))", L("Somar 500 a todos os logits não pode mudar as probabilidades.", "Adding 500 to every logit must not change the probabilities."))],
     L("Depois do deslocamento o maior expoente é 0 e o resto é negativo: exp fica entre 0 e 1. O pior que pode acontecer é um valor minúsculo arredondar para 0, e isso não contamina ninguém.", "After the shift the largest exponent is 0 and the rest are negative: exp stays between 0 and 1. The worst that can happen is a tiny value rounding to 0, and that contaminates nobody."),
     [L("Qual número, subtraído, faz o maior expoente virar 0?", "Which number, when subtracted, makes the largest exponent 0?"), L("z.max(axis=1, keepdims=True)", "z.max(axis=1, keepdims=True)"), L("Para as probabilidades somarem 1, divida pela soma da linha de `e`.", "For the probabilities to add to 1, divide by the row sum of `e`.")],
     licao=[p("Complete o softmax com o deslocamento do guia. A primeira linha da saída mostra a versão ingênua quebrando; a segunda tem de mostrar números.", "Complete the softmax using the shift from the guide. The first output line shows the naive version breaking; the second must show numbers.")],
     prova='''
     _z = np.random.default_rng(0).normal(0, 3, (6, 4))
     def _p(z): e = np.exp(z); return e / e.sum(1, keepdims=True)
     ''', erradas=[("z.max(axis=1, keepdims=True)", "z.max()"), ("z.max(axis=1, keepdims=True)", "0"), ("e.sum(axis=1, keepdims=True)", "e.sum()")]),
   numero(L("Uma rede recém-criada tem 10 classes e ainda não sabe nada. Qual perda de entropia cruzada você espera no primeiro passo?", "A brand-new network has 10 classes and knows nothing yet. What cross-entropy loss do you expect at the first step?"),
     2.3026, L("Sem saber nada, a rede dá mais ou menos 1/10 a cada classe: −ln(1/10) = **2,303**. Em geral, a perda inicial esperada é **ln(C)**. Se a sua começa em 9, a última camada nasceu com pesos grandes demais; se começa em 0,1, há vazamento ou rótulo errado. É o teste mais barato que existe.",
       "Knowing nothing, the network gives about 1/10 to each class: −ln(1/10) = **2.303**. In general, the expected initial loss is **ln(C)**. If yours starts at 9, the last layer was born with weights that are too large; if it starts at 0.1, there is leakage or a wrong label. It is the cheapest test there is."),
     [L("Que probabilidade a rede dá à classe certa, se todas parecem iguais?", "What probability does the network give the right class, if all look equal?"), L("−ln(1/10) = ln(10).", "−ln(1/10) = ln(10).")], tolerancia=0.02,
     dica_erro=L("Use o logaritmo natural (ln), o mesmo de `np.log`.", "Use the natural logarithm (ln), the same as `np.log`.")),
   codigo(L("A perda direto dos logits", "The loss straight from the logits"), '''
     def log_softmax(z):
         shifted = z - z.max(axis=1, keepdims=True)
         return shifted - np.log(«=np.exp(shifted).sum(axis=1, keepdims=True)=»)

     def cross_entropy(z, y):
         # z: (B, C) logits; y: (B,) «com o número da classe certa|with the right class index»
         logp = log_softmax(z)
         right = logp[np.arange(len(y)), «=y=»]    # (B,)
         return «=-right.mean()=»

     z = np.array([[2.0, 1.0, 0.1], [0.0, 3.0, 0.0]])
     print("«perda|loss»:", round(cross_entropy(z, np.array([0, 1])), 4))
     print("«errou com certeza|confidently wrong»:", cross_entropy(np.array([[1000.0, 0.0]]), np.array([1])))
     ''',
     [("np.isclose(cross_entropy(_z, _y), _ref(_z, _y))", L("O valor não bate. A perda é a média, com sinal trocado, do log da probabilidade da classe **certa** de cada exemplo.", "The value does not match. The loss is the mean, with the sign flipped, of the log-probability of each example's **right** class.")),
      ("np.isclose(cross_entropy(np.array([[1000.0, 0.0]]), np.array([1])), 1000)", L("Quando a rede erra com muita certeza, a perda tem de ser um número grande (1000), e não `inf`. Não passe pelas probabilidades: use o log direto.", "When the network is confidently wrong, the loss must be a large number (1000), not `inf`. Do not go through the probabilities: use the log directly.")),
      ("np.isclose(cross_entropy(np.zeros((4, 7)), np.arange(4)), np.log(7))", L("Com logits iguais, a perda tem de ser ln(C).", "With equal logits, the loss must be ln(C)."))],
     L("`logp[np.arange(B), y]` é o índice que mais aparece em código de deep learning: pega, em cada linha, a coluna da classe certa. E repare: a função recebe **logits**. Se alguém passar probabilidades, ela aplica softmax duas vezes e o treino fica lento sem dar erro.",
       "`logp[np.arange(B), y]` is the most common index in deep learning code: in each row, it picks the column of the right class. And notice: the function takes **logits**. If someone passes probabilities, softmax is applied twice and training slows down without any error."),
     [L("log-sum-exp: o log da soma dos exp, linha por linha.", "log-sum-exp: the log of the sum of exps, row by row."), L("`y` já é o número da coluna certa.", "`y` already is the right column number."), L("A perda é a média de −log p.", "The loss is the mean of −log p.")],
     licao=[p("Complete `log_softmax` com o log-sum-exp e use-o na perda média do lote. `y` traz o número da classe certa de cada linha, como `[0, 1]`.", "Complete `log_softmax` using log-sum-exp and use it in the batch's mean loss. `y` holds the right class index of each row, such as `[0, 1]`.")],
     prova='''
     _r = np.random.default_rng(4); _z = _r.normal(0, 2, (9, 5)); _y = _r.integers(0, 5, 9)
     def _ref(z, y): e = np.exp(z); q = e / e.sum(1, keepdims=True); return -np.mean([np.log(q[i, y[i]]) for i in range(len(y))])
     ''', erradas=[("-right.mean()", "-right.sum()"), ("-right.mean()", "right.mean()"), ("return shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))", "return np.log(np.exp(shifted) / np.exp(shifted).sum(axis=1, keepdims=True))")]),
   codigo(L("O gradiente p − y, conferido por diferença finita", "The p − y gradient, checked by finite differences"), '''
     def grad_logits(z, y):
         """«derivada da perda MÉDIA em relação a cada logit|derivative of the MEAN loss with respect to each logit»: (B, C)"""
         #+ ___
         g = softmax(z)  #!
         g[np.arange(len(y)), y] -= 1  #!
         return g / len(y)  #!

     def numeric_grad(f, z, h=1e-5):
         """«mexe um logit por vez e mede a perda dos dois lados|nudges one logit at a time and measures the loss on both sides»"""
         g = np.zeros_like(z)
         for i in np.ndindex(z.shape):
             old = z[i]
             z[i] = old + h
             up = f(z)
             z[i] = old - h
             down = f(z)
             z[i] = old
             g[i] = «=(up - down) / (2 * h)=»
         return g

     z = np.array([[2.0, 1.0, 0.1], [0.0, 3.0, 0.0]])
     y = np.array([0, 2])
     mine = grad_logits(z, y)
     check = numeric_grad(lambda q: cross_entropy(q, y), z)
     print(mine.round(4))
     print("«maior diferença|largest gap»:", abs(mine - check).max())
     ''',
     [("np.allclose(numeric_grad(lambda q: (q ** 3).sum(), _z.copy()), 3 * _z ** 2, atol=1e-6)", L("A diferença finita não está certa: são os dois lados, divididos por **2h**.", "The finite difference is not right: use both sides, divided by **2h**.")),
      ("np.allclose(grad_logits(_z, _y).sum(1), 0)", L("Em cada linha, o gradiente p − y soma 0: o que sobe de um lado desce do outro. O seu não soma.", "In every row, the p − y gradient adds to 0: what goes up on one side comes down on the other. Yours does not.")),
      ("np.allclose(grad_logits(_z, _y), numeric_ref(_z.copy(), _y), atol=1e-6)", L("O sinal ou a escala não batem com a diferença finita. A perda é uma **média**: falta dividir pelo tamanho do lote?", "The sign or the scale does not match the finite difference. The loss is a **mean**: did you divide by the batch size?"))],
     L("Três linhas, e é por elas que passa toda a aprendizagem de um classificador. O padrão \"escrevo o gradiente à mão e confiro por diferença finita\" vale para qualquer camada nova que você inventar.", "Three lines, and all of a classifier's learning flows through them. The pattern \"I write the gradient by hand and check it by finite differences\" works for any new layer you invent."),
     [L("Comece por p = softmax(z).", "Start from p = softmax(z)."), L("y é 1 só na coluna certa: basta tirar 1 dali.", "y is 1 only in the right column: just subtract 1 there."), L("No fim, divida por len(y), porque a perda é a média do lote.", "Finally divide by len(y), because the loss is the batch mean.")],
     licao=[p("Escreva o gradiente que você viu no guia, agora para um lote. Depois complete o conferente: ele mede a mesma derivada sem usar a fórmula. Se os dois concordam, a fórmula está certa.", "Write the gradient you saw in the guide, now for a batch. Then complete the checker: it measures the same derivative without using the formula. If the two agree, the formula is right.")],
     pronto=L("`softmax` e `cross_entropy`, as versões estáveis que você escreveu.", "`softmax` and `cross_entropy`, the stable versions you wrote."),
     antes='''
     def softmax(z):
         e = np.exp(z - z.max(axis=1, keepdims=True))
         return e / e.sum(axis=1, keepdims=True)
     def cross_entropy(z, y):
         s = z - z.max(axis=1, keepdims=True)
         return -(s - np.log(np.exp(s).sum(axis=1, keepdims=True)))[np.arange(len(y)), y].mean()
     ''',
     prova='''
     _r = np.random.default_rng(5); _z = _r.normal(0, 2, (5, 4)); _y = _r.integers(0, 4, 5)
     def numeric_ref(z, y, h=1e-5):
         g = np.zeros_like(z)
         for i in np.ndindex(z.shape):
             v = z[i]; z[i] = v + h; a = cross_entropy(z, y); z[i] = v - h; b = cross_entropy(z, y); z[i] = v; g[i] = (a - b) / (2 * h)
         return g
     ''', erradas=[("return g / len(y)", "return g"), ("(up - down) / (2 * h)", "(up - down) / h"), ("return g / len(y)", "return -g / len(y)")]),
   codigo(L("Sozinho: a versão de duas classes, estável e com gradiente", "On your own: the two-class version, stable and with its gradient"), '''
     def bce_with_logits(z, y):
         """z: (B,) logits; y: (B,) «com 0 ou 1. Devolve (perda média, gradiente em z)|with 0 or 1. Returns (mean loss, gradient in z)»"""
         #+ ___
         loss = np.maximum(z, 0) - z * y + np.log1p(np.exp(-np.abs(z)))  #!
         p = np.exp(-np.logaddexp(0, -z))  #!
         return loss.mean(), (p - y) / len(z)  #!

     loss, grad = bce_with_logits(np.array([2.0, -1.0, 800.0]), np.array([1.0, 0.0, 0.0]))
     print("«perda|loss»:", loss)
     print("«gradiente|gradient»:", grad)
     ''',
     [("np.isclose(bce_with_logits(_z, _y)[0], _ref(_z, _y))", L("A perda não bate com −[y·log p + (1−y)·log(1−p)] em média, com p = 1/(1+exp(−z)).", "The loss does not match the mean of −[y·log p + (1−y)·log(1−p)], with p = 1/(1+exp(−z)).")),
      ("np.allclose(bce_with_logits(_z, _y)[1], (1 / (1 + np.exp(-_z)) - _y) / len(_z))", L("O gradiente não bate. A mesma simplificação vale aqui: p − y, dividido pelo tamanho do lote.", "The gradient does not match. The same simplification applies: p − y, divided by the batch size.")),
      ("np.isclose(bce_with_logits(np.array([800.0, -800.0]), np.array([0.0, 1.0]))[0], 800)", L("Com z = 800 e y = 0, a perda tem de ser 800. Alguma conta estourou ou arredondou para `inf`. Escreva log p sem calcular p.", "With z = 800 and y = 0, the loss must be 800. Some step overflowed or rounded to `inf`. Write log p without computing p.")),
      ("np.isclose(bce_with_logits(np.array([800.0, -800.0]), np.array([1.0, 0.0]))[0], 0) and np.isfinite(bce_with_logits(np.array([800.0, -800.0]), np.array([1.0, 0.0]))[1]).all()", L("Quando a rede acerta com z = ±800, a perda é 0 e o gradiente é finito. O seu dá `nan` ou `inf` em um dos lados.", "When the network is right with z = ±800, the loss is 0 and the gradient is finite. Yours gives `nan` or `inf` on one side."))],
     L("A forma estável é `max(z, 0) − z·y + log(1 + exp(−|z|))`: o expoente nunca é positivo. O `np.logaddexp(0, z)` resolve o mesmo problema. É exatamente o que `BCEWithLogitsLoss` do PyTorch faz por dentro, e é por isso que ela pede logits.",
       "The stable form is `max(z, 0) − z·y + log(1 + exp(−|z|))`: the exponent is never positive. `np.logaddexp(0, z)` solves the same problem. It is exactly what PyTorch's `BCEWithLogitsLoss` does inside, and that is why it asks for logits."),
     [L("Escreva log p = −log(1 + exp(−z)) e log(1−p) = −log(1 + exp(z)).", "Write log p = −log(1 + exp(−z)) and log(1−p) = −log(1 + exp(z))."), L("`np.logaddexp(0, a)` calcula log(1 + exp(a)) sem estourar.", "`np.logaddexp(0, a)` computes log(1 + exp(a)) without overflowing."), L("Perda por exemplo: y·logaddexp(0, −z) + (1−y)·logaddexp(0, z). E p = exp(−logaddexp(0, −z)).", "Loss per example: y·logaddexp(0, −z) + (1−y)·logaddexp(0, z). And p = exp(−logaddexp(0, −z)).")],
     licao=[p("Detectar uma doença ou marcar um vídeo com várias etiquetas usa **uma saída por pergunta**, com sigmoide: p = 1 / (1 + exp(−z)). Ela estoura nos mesmos dois lados. Escreva a versão estável sem consultar a anterior.",
              "Detecting a disease or giving a video several tags uses **one output per question**, with a sigmoid: p = 1 / (1 + exp(−z)). It breaks at the same two ends. Write the stable version without looking at the previous one.")], sozinho=True,
     prova='''
     _r = np.random.default_rng(6); _z = _r.normal(0, 3, 12); _y = _r.integers(0, 2, 12).astype(float)
     def _ref(z, y): q = 1 / (1 + np.exp(-z)); return -(y * np.log(q) + (1 - y) * np.log(1 - q)).mean()
     ''', erradas=[("(p - y) / len(z)", "(y - p) / len(z)"), ("loss = np.maximum(z, 0) - z * y + np.log1p(np.exp(-np.abs(z)))", "q = 1 / (1 + np.exp(-z)); loss = -(y * np.log(q) + (1 - y) * np.log(1 - q))"), ("(p - y) / len(z)", "(p - y)")])],
  L("Perda de classificação recebe **logits**, soma log-probabilidades e começa perto de **ln(C)**. O gradiente é **p − y**.", "A classification loss takes **logits**, works with log-probabilities and starts near **ln(C)**. Its gradient is **p − y**."),
  [L("No PyTorch, `F.cross_entropy` e `BCEWithLogitsLoss` já fazem isso. O erro comum é pôr um softmax no fim do modelo e usá-las assim mesmo.", "In PyTorch, `F.cross_entropy` and `BCEWithLogitsLoss` already do this. The common mistake is putting a softmax at the end of the model and using them anyway."),
   L("O limite: a função é estável, mas não conserta um treino que diverge. Se os logits chegam a 1.000, investigue a taxa de aprendizado.", "The limit: the function is stable, but it does not fix a training run that diverges. If logits reach 1,000, look at the learning rate.")],
  ["https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html"])
