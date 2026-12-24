"""Oficina 14 (mundo 18): o projeto final, agora com dados de verdade e o teste num cofre."""
from oficinas.base import *  # noqa: F403

DADOS = '''
import synapse
from synapse import Tensor, param, conv2d, max_pool2d, AdamW, cross_entropy, no_grad
_R, _yr = digitos(); _r = np.random.default_rng(42); _o = _r.permutation(1797)[:700]; _R, _yr = _R[_o], _yr[_o]
def _foto(im, noite):
    a, b = _r.integers(0, 3), _r.integers(0, 3); d = np.pad(im, 1)[a:a + 8, b:b + 8] * _r.uniform(.8, 1.1) + _r.normal(0, .08, (8, 8))
    return np.clip(d * .45 + .1 + _r.normal(0, .16, (8, 8)) if noite else d, 0, 1)
tag = np.repeat(np.arange(700), 3)
X = np.array([_foto(_R[g], g % 4 == 0) for g in tag])[:, None]
_p = _r.permutation(2100); X, tag = X[_p], tag[_p]; y, night = _yr[tag], tag % 4 == 0
'''
MODELOS = '''
class Dense:
    def __init__(self, seed=0, width=48):
        r = np.random.default_rng(seed); self.params = [param((64, width), rng=r), Tensor(np.zeros(width), True), param((width, 10), .05, r), Tensor(np.zeros(10), True)]
    def __call__(self, X): a, b, c, d = self.params; return (Tensor(np.asarray(X).reshape(len(X), -1)) @ a + b).relu() @ c + d
class CNN:
    def __init__(self, seed=0, filters=16):
        r = np.random.default_rng(seed); self.params = [param((filters, 1, 3, 3), rng=r), Tensor(np.zeros((filters, 1, 1)), True), param((filters * 9, 10), .05, r), Tensor(np.zeros(10), True)]
    def __call__(self, X): a, b, c, d = self.params; return max_pool2d((conv2d(Tensor(X), a) + b).relu(), 2).reshape(len(X), -1) @ c + d
def predict(model, X):
    with no_grad(): return model(X).data.argmax(axis=1)
def size(model): return int(sum(w.data.size for w in model.params))
def fit(model, Xtr, ytr, Xva, yva, seed=0, epochs=10, lr=.006, patience=3):
    r, opt, best, wait = np.random.default_rng(seed), AdamW(model.params, lr=lr, weight_decay=.01), np.inf, 0; keep = [w.data.copy() for w in model.params]
    for _ in range(epochs):
        o = r.permutation(len(Xtr))
        for i in range(0, len(Xtr), 64):
            l = cross_entropy(model(Xtr[o[i:i + 64]]), ytr[o[i:i + 64]]); opt.zero_grad(); l.backward(); opt.step()
        with no_grad(): v = cross_entropy(model(Xva), yva).item()
        if v < best - 1e-4: best, wait, keep = v, 0, [w.data.copy() for w in model.params]
        else:
            wait += 1
            if wait >= patience: break
    for w, k in zip(model.params, keep): w.data = k
    return model
'''
CORTE = '''
class Vault:
    def __init__(self, X, y, night): self._d, self.opened = (X, y, night), 0
    def open(self):
        self.opened += 1
        if self.opened > 1: raise RuntimeError("«o cofre do teste já foi aberto uma vez. Rode de novo e abra só no fim.|the test vault has already been opened once. Run again and open it only at the end.»")
        return self._d
_g = np.random.default_rng(7).permutation(700); _t, _v = np.isin(tag, _g[:105]), np.isin(tag, _g[105:210]); _k = ~_t & ~_v
Xtr, ytr, Xva, yva, night_va = X[_k], y[_k], X[_v], y[_v], night[_v]
vault = Vault(X[_t], y[_t], night[_t]); _Xte, _yte, _nte = X[_t], y[_t], night[_t]
del X, y, night
'''

O = oficina("projeto", 18, "cofre", L("Projeto final: agora com código", "Final project: now with code"),
  L("O relatório que você decidiu no projeto final, desta vez executado: divisão por etiqueta, linha de base, sementes, erro por classe e um teste que só abre uma vez.", "The report you decided on in the final project, this time carried out: split by tag, baseline, seeds, per-class errors and a test that opens only once."),
  "hana", 100,
  L("No projeto final você **escolheu** o que era certo fazer. A Profa. Hana empurra agora uma caixa de verdade: 2.100 fotos de etiquetas numeradas do aquário. Cada etiqueta foi fotografada 3 vezes, e um quarto delas à noite. \"Escolher é a metade fácil. Quero ver os números, e quero poder confiar neles.\"",
    "In the final project you **chose** the right thing to do. Now Prof. Hana pushes over a real box: 2,100 photos of numbered aquarium tags. Each tag was photographed 3 times, a quarter of them at night. \"Choosing is the easy half. I want to see the numbers, and I want to be able to trust them.\""),
  [p("Um projeto honesto cabe em seis perguntas. As cinco primeiras etapas respondem uma de cada vez; na sexta, você junta tudo sem ajuda.", "An honest project fits in six questions. The first five stages answer one at a time; in the sixth, you put it all together without help."),
   tabela([L("Pergunta", "Question"), L("O que entrega", "What it delivers")],
     [[L("O teste é mesmo novo?", "Is the test really new?"), L("divisão por etiqueta, com o teste no cofre", "split by tag, with the test in the vault")],
      [L("Melhor que o quê?", "Better than what?"), L("linha de base simples, na mesma divisão", "a simple baseline, on the same split")],
      [L("Foi sorte?", "Was it luck?"), L("média e desvio de várias sementes", "mean and deviation over several seeds")],
      [L("Onde falha?", "Where does it fail?"), L("erro por classe e por condição", "errors by class and by condition")],
      [L("Quanto custa?", "What does it cost?"), L("parâmetros, tempo, memória", "parameters, time, memory")],
      [L("O que **não** dá para concluir?", "What can we **not** conclude?"), L("limites concretos", "concrete limits")]], L("As seis perguntas do relatório", "The report's six questions")),
   p("**Conta que evita vexame.** Com n fotos de teste e acerto p, o erro-padrão é √(p(1 − p)/n). Com p = 0,75 e n = 315: √(0,1875 / 315) = **2,4 pontos**. Uma diferença de 1 ponto entre dois modelos, nesse teste, não quer dizer nada.", "**The sum that avoids embarrassment.** With n test photos and accuracy p, the standard error is √(p(1 − p)/n). With p = 0.75 and n = 315: √(0.1875 / 315) = **2.4 points**. A 1-point difference between two models, on this test, means nothing."),
   aviso("Aqui as 3 fotos de uma etiqueta não são independentes: a incerteza verdadeira é maior do que essa conta diz.", "Here the 3 photos of a tag are not independent: the true uncertainty is larger than this sum says.")],
  [termo(L("Cofre do teste", "Test vault"), L("O teste fica trancado até a escolha estar feita. Abrir duas vezes já é treinar nele.", "The test stays locked until the choice is made. Opening it twice is already training on it.")),
   termo(L("Fatia", "Slice"), L("Um pedaço do teste com algo em comum, como as fotos noturnas. A média esconde fatias ruins.", "A piece of the test with something in common, such as the night photos. The average hides bad slices."))],
  [codigo(L("Três partes, nenhuma etiqueta repetida", "Three parts, no repeated tag"), '''
     def split(tag, val=0.15, test=0.15, seed=7):
         """«três máscaras (treino, validação, teste); as fotos de uma etiqueta ficam juntas|three masks (train, validation, test); a tag's photos stay together»"""
         rng = np.random.default_rng(seed)
         tags = rng.permutation(«=np.unique(tag)=»)
         n_test, n_val = int(len(tags) * test), int(len(tags) * val)
         te = np.isin(tag, «=tags[:n_test]=»)
         va = np.isin(tag, «=tags[n_test:n_test + n_val]=»)
         return ~te & ~va, va, te

     def leaked(tag, a, b):
         """«quantas etiquetas aparecem nos dois lados|how many tags appear on both sides»"""
         return len(«=np.intersect1d(tag[a], tag[b])=»)

     tr, va, te = split(tag)
     print("«fotos|photos»:", tr.sum(), va.sum(), te.sum(), "  «vazamento|leakage»:", leaked(tag, tr, te))
     for name, m in (("«treino|train»", tr), ("«validação|validation»", va), ("«teste|test»", te)):
         print(f"{name:10s} «noite|night» {night[m].mean():.0%}  «por dígito|per digit»", np.bincount(y[m], minlength=10))
     by_photo = np.random.default_rng(0).permutation(len(tag))
     print("«sorteando fotos, vazariam|drawing photos would leak»", leaked(tag, by_photo[:1470], by_photo[1470:]), "«etiquetas|tags»")
     ''',
     [("_partes()", L("Cada foto precisa cair em exatamente uma parte: treino, validação ou teste.", "Each photo must fall in exactly one part: train, validation or test.")),
      ("_juntas()", L("Alguma etiqueta tem fotos em duas partes. Sorteie etiquetas **únicas** e use fatias que não se cruzam.", "Some tag has photos in two parts. Draw **unique** tags and use slices that do not overlap.")),
      ("leaked(np.array([1, 1, 2, 3, 3]), np.array([0, 1, 2, 3]), np.array([1, 4])) == 2", L("`leaked` deve contar **etiquetas** presentes nos dois lados, sem repetir.", "`leaked` must count the **tags** present on both sides, without repeats.")),
      ("_tamanho()", L("As partes saíram com tamanho errado: 15% das etiquetas para o teste e 15% para a validação.", "The parts have the wrong size: 15% of the tags for the test and 15% for validation."))],
     L("Sorteando foto por foto, centenas de etiquetas do teste teriam uma irmã quase idêntica no treino. Confira também as proporções: se a noite ou um dígito sumir de uma parte, a divisão está mal sorteada, e isso se vê **antes** de treinar.",
       "Drawing photo by photo, hundreds of test tags would have a near-identical sibling in training. Check the proportions too: if night or a digit vanishes from one part, the split is badly drawn, and you can see that **before** training."),
     [L("np.unique(tag) lista cada etiqueta uma vez.", "np.unique(tag) lists each tag once."), L("Teste: as primeiras n_test etiquetas sorteadas; validação: as n_val seguintes.", "Test: the first n_test drawn tags; validation: the next n_val."), L("np.intersect1d devolve o que há em comum, sem repetir.", "np.intersect1d returns what is in common, without repeats.")],
     licao=[p("Divida as **etiquetas**, e não as fotos: 15% para o teste, 15% para a validação e o resto para o treino. Escreva também o fiscal que conta quantas etiquetas aparecem dos dois lados.", "Split the **tags**, not the photos: 15% for the test, 15% for validation and the rest for training. Also write the inspector that counts how many tags appear on both sides.")],
     dados=["digitos"], pronto=L("`X` (2100, 1, 8, 8), `y` (o dígito), `tag` (de 0 a 699) e `night` (True nas fotos noturnas).", "`X` (2100, 1, 8, 8), `y` (the digit), `tag` (0 to 699) and `night` (True for night photos)."), antes=DADOS,
     prova='''
     _tg = np.random.default_rng(3).integers(0, 200, 3000)
     def _partes(): m = split(_tg, seed=4); return np.all(np.sum(m, axis=0) == 1) and all(q.sum() > 0 for q in m)
     def _juntas(): a, b, c = (set(_tg[q].tolist()) for q in split(_tg, seed=4)); return not (a & b or a & c or b & c)
     def _tamanho(): a, b, c = (len(set(_tg[q].tolist())) for q in split(_tg, .1, .2, seed=5)); return (a, b, c) == (140, 20, 40)
     ''', erradas=[("rng.permutation(np.unique(tag))", "rng.permutation(tag)"), ("tags[n_test:n_test + n_val]", "tags[:n_val]"), ("len(np.intersect1d(tag[a], tag[b]))", "np.isin(tag[a], tag[b]).sum()")]),
   codigo(L("Melhor que o quê?", "Better than what?"), '''
     def most_common(ytr, n):
         """«responde sempre a classe mais comum do TREINO|always answers the most common class in TRAINING»"""
         return np.full(n, «=np.bincount(ytr).argmax()=»)

     def nearest_mean(Xtr, ytr, X):
         """«compara com a foto média de cada dígito, calculada no treino|compares with the mean photo of each digit, computed on training»"""
         means = np.stack([«=Xtr[ytr == c].mean(axis=0)=» for c in range(10)])       # (10, 1, 8, 8)
         distance = ((X[:, None] - means[None]) ** 2).reshape(len(X), 10, -1).sum(axis=2)
         return distance.«=argmin=»(axis=1)

     def scores(pred, y, night):
         return {"«tudo|all»": (pred == y).mean(), "«dia|day»": (pred == y)[~night].mean(),
                 "«noite|night»": (pred == y)[«=night=»].mean()}

     for name, pred in (("«mais comum|most common»", most_common(ytr, len(yva))),
                        ("«média mais próxima|nearest mean»", nearest_mean(Xtr, ytr, Xva))):
         print(f"{name:20s}", {k: round(float(v), 3) for k, v in scores(pred, yva, night_va).items()})
     imagem([Xtr[ytr == c].mean(axis=0)[0] for c in range(10)], list("0123456789"))
     ''',
     [("most_common(np.array([3, 3, 1, 9]), 4).tolist() == [3, 3, 3, 3]", L("`most_common` conta as classes do **treino** e repete a mais frequente n vezes.", "`most_common` counts the **training** classes and repeats the most frequent one n times.")),
      ("_media()", L("`nearest_mean` errou num caso fácil: cada classe vira a média das **suas** fotos, e vence a **menor** distância.", "`nearest_mean` failed on an easy case: each class becomes the mean of **its own** photos, and the **smallest** distance wins.")),
      ("_fatias()", L("As fatias estão trocadas: `night` marca as noturnas e `~night` as diurnas.", "The slices are swapped: `night` marks the night photos and `~night` the day ones."))],
     L("Sem nenhuma rede, comparar com a foto média já acerta bem mais que chutar. É **esse** o número que a rede precisa vencer. E a noite já aparece como problema antes de existir modelo, o que muda o projeto: talvez uma lâmpada valha mais que uma camada.",
       "Without any network, comparing with the mean photo already does much better than guessing. **That** is the number the network must beat. And night already shows up as a problem before any model exists, which changes the project: perhaps a lamp is worth more than a layer."),
     [L("np.bincount(ytr).argmax() é a classe mais comum.", "np.bincount(ytr).argmax() is the most common class."), L("Xtr[ytr == c] são as fotos da classe c; tire a média no eixo 0.", "Xtr[ytr == c] are the photos of class c; take the mean on axis 0."), L("Distância: vence a menor, argmin.", "Distance: the smallest wins, argmin.")],
     licao=[p("Escreva duas linhas de base sem rede nenhuma: responder sempre a classe mais comum e comparar a foto com a foto média de cada dígito. Meça as duas no total, de dia e à noite.", "Write two baselines with no network at all: always answer the most common class, and compare the photo with each digit's mean photo. Measure both overall, by day and at night.")],
     dados=["digitos"], pronto=L("`Xtr`, `ytr`, `Xva`, `yva`, `night_va`, já separados por etiqueta. O teste está no cofre.", "`Xtr`, `ytr`, `Xva`, `yva`, `night_va`, already split by tag. The test is in the vault."), antes=DADOS + CORTE,
     prova='''
     def _media():
         r = np.random.default_rng(0); m = r.normal(0, 3, (10, 1, 8, 8)); b = np.repeat(np.arange(10), 5); a = m[b] + r.normal(0, .5, (50, 1, 8, 8)); return nearest_mean(a, b, m + .1).tolist() == list(range(10))
     def _fatias(): s = list(scores(np.array([1, 1, 0, 0]), np.array([1, 1, 1, 0]), np.array([False, False, True, True])).values()); return s == [.75, 1., .5]
     ''', erradas=[(".argmin(axis=1)", ".argmax(axis=1)"), ("np.bincount(ytr).argmax()", "ytr.max()"), ("[night].mean()", "[~night].mean()"), ("Xtr[ytr == c].mean(axis=0)", "Xtr[c]")]),
   codigo(L("Foi sorte?", "Was it luck?"), '''
     def experiment(make, seeds):
         """«treina uma rede por semente; devolve o acerto de validação de cada uma e os modelos|trains one network per seed; returns the validation accuracy of each and the models»"""
         found, models = [], []
         for seed in seeds:
             #+ model = ___
             model = fit(make(seed), Xtr, ytr, Xva, yva, seed=seed)  #!
             found.append(float(«=(predict(model, Xva) == yva).mean()=»))
             models.append(model)
         return found, models

     def summary(values):
         """«média e desvio amostral (divide por n − 1)|mean and sample deviation (divides by n − 1)»"""
         return float(np.mean(values)), float(«=np.std(values, ddof=1)=»)

     for name, make, ink in (("Dense", Dense, "ambar"), ("CNN", CNN, "ciano")):
         found, models = experiment(make, range(3))
         mean, dev = summary(found)
         print(f"{name:6s} {mean:.1%} ± {dev:.1%}   {size(models[0])} «parâmetros|parameters»"
               f"   {[round(v, 3) for v in found]}")
         plotar([1, 2, 3], found, tipo="pontos", tinta=ink, nome=name)
     ''',
     [("_sementes()", L("Cada volta precisa criar um modelo **novo** com make(seed) e treiná-lo com `fit(modelo, Xtr, ytr, Xva, yva, seed=seed)`.", "Each round must create a **new** model with make(seed) and train it with `fit(model, Xtr, ytr, Xva, yva, seed=seed)`.")),
      ("_acerto()", L("O acerto devolvido não é o da validação. Compare predict(model, Xva) com yva.", "The accuracy returned is not the validation one. Compare predict(model, Xva) with yva.")),
      ("np.allclose(summary([.7, .72, .77]), (.73, .0360555))", L("O desvio de poucas amostras divide por n − 1: `ddof=1`. Com 3 sementes, dividir por n subestima o desvio em 18%.", "The deviation of a few samples divides by n − 1: `ddof=1`. With 3 seeds, dividing by n underestimates the deviation by 18%."))],
     L("Só trocar a semente muda o acerto em alguns pontos. Quem publica a melhor semente está publicando a sorte. Três sementes são o mínimo para desconfiar; em trabalho sério, cinco ou mais.",
       "Just changing the seed moves accuracy by a few points. Whoever publishes the best seed is publishing luck. Three seeds are the minimum to get suspicious; in serious work, five or more."),
     [L("make(seed) cria; fit treina e devolve o modelo.", "make(seed) creates; fit trains and returns the model."), L("(predict(model, Xva) == yva).mean()", "(predict(model, Xva) == yva).mean()"), L("np.std tem o argumento ddof.", "np.std has the argument ddof.")],
     licao=[p("Treine o mesmo modelo com três sementes e resuma em média e desvio. Cada semente precisa de um modelo **novo**; reaproveitar o anterior continuaria o treino dele.", "Train the same model with three seeds and summarise as mean and deviation. Each seed needs a **new** model; reusing the previous one would continue its training.")],
     dados=["digitos"], pronto=L("`Dense(seed)` e `CNN(seed)`; `fit(model, Xtr, ytr, Xva, yva, seed)`, que treina com parada antecipada e devolve o modelo; `predict(model, X)`; `size(model)`.", "`Dense(seed)` and `CNN(seed)`; `fit(model, Xtr, ytr, Xva, yva, seed)`, which trains with early stopping and returns the model; `predict(model, X)`; `size(model)`."), antes=DADOS + CORTE + MODELOS,
     visor={"eixos": {"x": L("semente", "seed"), "y": L("acerto na validação", "validation accuracy")}},
     prova='''
     def _faz(s): m = Dense(s, 8); _criados.append(m); return m
     _criados = []
     def _sementes():
         _criados.clear(); f, m = experiment(_faz, [4, 7]); a = fit(Dense(7, 8), Xtr, ytr, Xva, yva, seed=7)
         return len(f) == len(m) == len(_criados) == 2 and np.allclose(m[1].params[0].data, a.params[0].data)
     def _acerto(): f, m = experiment(_faz, [1]); return np.isclose(f[0], (predict(m[0], Xva) == yva).mean())
     ''', erradas=[("fit(make(seed), Xtr, ytr, Xva, yva, seed=seed)", "fit(make(0), Xtr, ytr, Xva, yva, seed=0)"), ("ddof=1", "ddof=0"), ("(predict(model, Xva) == yva)", "(predict(model, Xtr) == ytr)")]),
   escolha(L("No teste de 315 fotos, com 5 sementes: rede A, 72,4% ± 1,9, com 1.600 parâmetros; rede B, 73,3% ± 2,2, com 48.000. O que o relatório recomenda?", "On the 315-photo test, with 5 seeds: network A, 72.4% ± 1.9, with 1,600 parameters; network B, 73.3% ± 2.2, with 48,000. What does the report recommend?"),
     [(L("A rede A: a diferença de 0,9 ponto cabe na variação entre sementes, e ela custa 30 vezes menos", "Network A: the 0.9-point difference fits inside the seed-to-seed variation, and it costs 30 times less"), True, L("Com desvios de 2 pontos e erro-padrão de 2,5 no teste, 0,9 não separa as duas. Sobra o custo, e ele decide.", "With deviations of 2 points and a standard error of 2.5 on the test, 0.9 does not separate them. What remains is the cost, and it decides.")),
      (L("A rede B: a média é maior, e o tamanho pouco importa quando o objetivo é acertar mais fotos", "Network B: its mean is higher, and size matters little when the goal is to get more photos right"), False, L("A média é maior por menos do que o ruído da medida. Repetindo o experimento, a ordem pode se inverter.", "Its mean is higher by less than the measurement noise. Repeat the experiment and the order may flip.")),
      (L("Nenhuma ainda: rodar mais sementes até uma das duas abrir vantagem e então relatar esse resultado", "Neither yet: run more seeds until one of them pulls ahead and then report that result"), False, L("Parar quando o resultado agrada é escolher a sorte com mais passos. O número de sementes se decide antes.", "Stopping when you like the result is picking luck with extra steps. The number of seeds is decided beforehand."))],
     L("\"Não dá para separar\" é um resultado. Diante dele, escolha o mais barato e **escreva isso**. Se 0,9 ponto fosse importante, o caminho seria um teste maior.", "\"We cannot separate them\" is a result. Faced with it, pick the cheaper one and **write that down**. If 0.9 points mattered, the way forward would be a larger test."),
     [L("Compare a diferença com o desvio entre sementes.", "Compare the difference with the seed-to-seed deviation."), L("Se os dois empatam no acerto, o que mais separa as redes?", "If the two tie on accuracy, what else separates the networks?")]),
   codigo(L("Onde ela falha?", "Where does it fail?"), '''
     def confusion(y, pred):
         """(10, 10): «linha = verdade, coluna = resposta|row = truth, column = answer»"""
         M = np.zeros((10, 10), int)
         np.add.at(M, («=y, pred=»), 1)
         return M

     def recall(M):
         """«de cada dígito verdadeiro, a fração que a rede acertou|for each true digit, the fraction the network got right»"""
         return np.diag(M) / np.maximum(M.sum(axis=«=1=»), 1)

     def worst_swap(M):
         """«(verdade, resposta) do erro mais comum|(truth, answer) of the most common error»"""
         E = M.copy()
         np.fill_diagonal(E, «=0=»)
         return tuple(int(i) for i in np.unravel_index(E.argmax(), E.shape))

     pred = predict(model, Xva)
     M = confusion(yva, pred)
     r = recall(M)
     print("«acerto geral|overall accuracy»:", round((pred == yva).mean(), 3))
     print("«pior dígito|worst digit»:", int(r.argmin()), round(r.min(), 2), "  «troca mais comum|most common swap»:", worst_swap(M))
     print("«dia|day»:", round((pred == yva)[~night_va].mean(), 3),
           "  «noite|night»:", round((pred == yva)[night_va].mean(), 3))
     plotar([str(c) for c in range(10)], r, tipo="barras", tinta="ciano", nome="«acerto por dígito|accuracy per digit»")
     ''',
     [("_conf()", L("A matriz está transposta ou errada: a verdade escolhe a **linha**, a resposta escolhe a **coluna**.", "The matrix is transposed or wrong: the truth picks the **row**, the answer picks the **column**.")),
      ("np.allclose(recall(_M), [.5, .75] + [0] * 8)", L("O acerto por dígito divide pelo total de casos **verdadeiros** daquele dígito: a soma da linha.", "Per-digit accuracy divides by the total of **true** cases of that digit: the row's sum.")),
      ("worst_swap(_M) == (0, 1) and _M[1, 1] == 6", L("A troca mais comum está fora da diagonal: os acertos precisam ser zerados na cópia antes de procurar o máximo.", "The most common swap is off the diagonal: the correct ones must be zeroed in the copy before looking for the maximum."))],
     L("A mesma rede acerta mais de 80% de dia e menos da metade à noite. O número geral, perto de 77%, não descreve nenhuma das duas situações. O relatório que mostra só a média está escondendo a única informação que muda a decisão.",
       "The same network gets over 80% by day and less than half at night. The overall figure, close to 77%, describes neither situation. A report that shows only the average is hiding the one piece of information that changes the decision."),
     [L("np.add.at(M, (linhas, colunas), 1): linhas = verdade.", "np.add.at(M, (rows, columns), 1): rows = truth."), L("Somar a linha é somar no eixo 1.", "Summing a row is summing over axis 1."), L("Zere a diagonal de E.", "Zero E's diagonal.")],
     licao=[p("Abra a média: monte a matriz de confusão (linha = verdade, coluna = resposta), o acerto de cada dígito e a troca mais comum. Exemplo: um 4 lido como 6 soma 1 em M[4, 6].", "Open up the average: build the confusion matrix (row = truth, column = answer), each digit's accuracy and the most common swap. Example: a 4 read as a 6 adds 1 to M[4, 6].")],
     dados=["digitos"], pronto=L("`model`: uma CNN já treinada; `predict`, `Xva`, `yva`, `night_va`.", "`model`: a trained CNN; `predict`, `Xva`, `yva`, `night_va`."), antes=DADOS + CORTE + MODELOS + "\nmodel = fit(CNN(1), Xtr, ytr, Xva, yva, seed=1)\n",
     visor={"eixos": {"x": L("dígito", "digit"), "y": L("acerto", "accuracy")}},
     prova='''
     _M = np.zeros((10, 10), int); _M[0, 0], _M[0, 1], _M[1, 1], _M[1, 0] = 4, 4, 6, 2
     def _conf(): m = confusion(np.array([2, 2, 5]), np.array([2, 7, 7])); return m[2, 2] == 1 and m[2, 7] == 1 and m[5, 7] == 1 and m.sum() == 3
     ''', erradas=[("np.add.at(M, (y, pred), 1)", "np.add.at(M, (pred, y), 1)"), ("M.sum(axis=1)", "M.sum(axis=0)"), ("np.fill_diagonal(E, 0)", "pass")]),
   codigo(L("Sozinho: o relatório inteiro", "On your own: the whole report"), '''
     hypothesis = «=""=»
     #+ # «1. linha de base na validação   2. dois modelos ou mais, três sementes cada|1. baseline on validation   2. two models or more, three seeds each»
     #+ # «3. escolha pela validação|3. choose by validation»
     #+ # «4. abra o cofre UMA vez: Xte, yte, night_te = vault.open()   5. preencha o relatório|4. open the vault ONCE: Xte, yte, night_te = vault.open()   5. fill in the report»
     hypothesis = "«A CNN ganha da densa em pelo menos 3 pontos, porque as etiquetas saem do lugar entre as fotos.|The CNN beats the dense network by at least 3 points, because the tags shift between photos.»"  #!
     means = np.stack([Xtr[ytr == c].mean(axis=0) for c in range(10)])  #!
     nearest = lambda X: ((X[:, None] - means[None]) ** 2).reshape(len(X), 10, -1).sum(axis=2).argmin(axis=1)  #!
     makers = {"Dense": Dense, "CNN": CNN}  #!
     results, trained = {}, {}  #!
     for name, make in makers.items():  #!
         nets = [fit(make(s), Xtr, ytr, Xva, yva, seed=s) for s in range(3)]  #!
         results[name] = {"val": [float((predict(m, Xva) == yva).mean()) for m in nets],  #!
                          "params": size(nets[0])}  #!
         trained[name] = nets  #!
     best = max(results, key=lambda k: np.mean(results[k]["val"]))  #!
     final = trained[best][0]  #!
     Xte, yte, night_te = vault.open()  #!
     pred = predict(final, Xte)  #!
     per_class = [float((pred == yte)[yte == c].mean()) for c in range(10)]  #!
     night_acc = float((pred == yte)[night_te].mean())  #!
     worst = int(np.argmin(per_class))  #!

     report = {
         "hypothesis": hypothesis,
         "baseline": «=float((nearest(Xte) == yte).mean())=»,      # «no teste: um método sem rede|on the test: a method without a network»
         "models": «=results=»,        # {"«nome|name»": {"val": [«uma por semente|one per seed»], "params": int}}
         "chosen": «=best=»,        # «uma chave de models|a key of models»
         "model": «=final=»,         # «a rede treinada que você entregaria|the trained network you would ship»
         "test": «=float((pred == yte).mean())=»,
         "per_class": «=per_class=»,     # «lista com 10 números, no teste|list of 10 numbers, on the test»
         "night": «=night_acc=»,         # «acerto nas fotos noturnas do teste|accuracy on the test's night photos»
         "limits": «=[]=»,        # «pelo menos dois, concretos e com número|at least two, concrete and with a number»
     }
     report["limits"] = [f"«À noite o acerto cai para {night_acc:.0%}; não usar sem iluminação.|At night accuracy falls to {night_acc:.0%}; do not use without lighting.»",  #!
                         f"«O dígito {worst} acerta só {min(per_class):.0%}, e o teste tem 105 etiquetas: a margem é de vários pontos.|Digit {worst} only gets {min(per_class):.0%}, and the test has 105 tags: the margin is several points.»"]  #!
     show(report)
     ''',
     [("vault.opened == 1", L("O cofre precisa ser aberto exatamente uma vez, depois de a escolha estar feita pela validação.", "The vault must be opened exactly once, after the choice has been made on validation.")),
      ("_modelos()", L("`models` precisa de pelo menos dois modelos, com 3 ou mais sementes cada (`val` é uma lista de acertos entre 0 e 1 que não sejam todos iguais) e `params` igual ao número de pesos do modelo entregue.", "`models` needs at least two models, with 3 or more seeds each (`val` is a list of accuracies between 0 and 1 that are not all equal) and `params` equal to the number of weights of the model you ship.")),
      ("_escolhido()", L("O escolhido não se justifica pela validação. Vale o de maior média, ou um **menor** que empate com ele (dentro de um desvio-padrão).", "The chosen one is not justified by validation. It should be the one with the highest mean, or a **smaller** one that ties with it (within one standard deviation).")),
      ("_teste()", L("Refiz a conta com `report['model']` nas fotos do cofre, e `test`, `per_class` ou `night` não batem. Os três saem do mesmo modelo e só do teste.", "I redid the sums with `report['model']` on the vault's photos, and `test`, `per_class` or `night` do not match. All three come from the same model and only from the test.")),
      ("_base()", L("A linha de base tem de ser medida nas mesmas fotos do teste, ficar acima do chute (cerca de 11%) e abaixo do seu modelo.", "The baseline must be measured on the same test photos, sit above guessing (about 11%) and below your model.")),
      ("report['test'] >= .62", L("Abaixo de 62% no teste. Antes de aumentar a rede, confira se todas as sementes usaram `fit` com a validação certa.", "Below 62% on the test. Before making the network bigger, check that every seed used `fit` with the right validation set.")),
      ("_texto()", L("Falta texto que ajude alguém a decidir: uma hipótese de ao menos 40 letras e dois limites concretos, com número. Um deles precisa falar da noite ou do pior dígito.", "The text does not yet help anyone decide: a hypothesis of at least 40 characters and two concrete limits, with a number. One of them must mention night or the worst digit."))],
     L("Este relatório responde às seis perguntas e pode ser refeito por outra pessoa com o mesmo código. Compare a sua hipótese com o resultado: se ela caiu, diga. Na nossa rodada a CNN ganhou por uns 3 pontos na validação, mas o desvio dela entre sementes também é de uns 3: com três sementes, a hipótese não está confirmada nem derrubada, e é isso que se escreve. Para continuar sozinho(a): deslocar as fotos no treino, treinar com mais fotos noturnas ou um modelo só para a noite. Qualquer uma pede uma **divisão nova**, porque este teste já foi aberto.",
       "This report answers the six questions and can be redone by someone else with the same code. Compare your hypothesis with the result: if it fell, say so. In our run the CNN won by about 3 points on validation, but its seed-to-seed deviation is also about 3: with three seeds the hypothesis is neither confirmed nor refuted, and that is what you write. To go on by yourself: shift the photos in training, train with more night photos or build a model just for night. Any of these calls for a **new split**, because this test has already been opened."),
     [L("Junte as etapas 2, 3 e 5. Guarde as redes de cada nome para não treinar duas vezes.", "Combine stages 2, 3 and 5. Keep each name's networks so you do not train twice."), L("Escolha com a validação e só então vault.open().", "Choose on validation and only then vault.open()."), L("max(results, key=lambda k: np.mean(results[k][\"val\"]))", "max(results, key=lambda k: np.mean(results[k][\"val\"]))"), L("Por classe: (pred == yte)[yte == c].mean() para c de 0 a 9.", "Per class: (pred == yte)[yte == c].mean() for c from 0 to 9.")],
     licao=[p("Projeto aberto: você escolhe os modelos (pode mudar `Dense(seed, width)`, `CNN(seed, filters)` ou escrever o seu), a linha de base e a hipótese. As provas não conferem **qual** resultado saiu, e sim se dá para confiar nele.", "Open project: you choose the models (you may change `Dense(seed, width)`, `CNN(seed, filters)` or write your own), the baseline and the hypothesis. The checks do not look at **which** result came out, but at whether it can be trusted."),
            p("Cada execução leva alguns segundos, porque treina de seis redes para cima.", "Each run takes a few seconds, because it trains six networks or more.")],
     dados=["digitos"], pronto=L("`Xtr`, `ytr`, `Xva`, `yva`, `night_va`; `vault.open()` → (X, y, night) do teste, **uma vez só**; `Dense(seed, width=48)`, `CNN(seed, filters=16)`, `fit`, `predict`, `size`; `show(report)` imprime o relatório.", "`Xtr`, `ytr`, `Xva`, `yva`, `night_va`; `vault.open()` → the test's (X, y, night), **only once**; `Dense(seed, width=48)`, `CNN(seed, filters=16)`, `fit`, `predict`, `size`; `show(report)` prints the report."), sozinho=True,
     antes=DADOS + CORTE + MODELOS + '''
def show(r):
    print("«HIPÓTESE|HYPOTHESIS»:", r["hypothesis"]); print("«LINHA DE BASE|BASELINE»:", round(r["baseline"], 3))
    for k, m in r["models"].items(): print(f"  {k}: {np.mean(m['val']):.1%} ± {np.std(m['val'], ddof=1):.1%}   {m['params']} «parâmetros|parameters»" + ("   <- «escolhido|chosen»" if k == r["chosen"] else ""))
    print("«TESTE|TEST»:", round(r["test"], 3), "  «noite|night»:", round(r["night"], 3)); print("«POR DÍGITO|PER DIGIT»:", [round(v, 2) for v in r["per_class"]])
    for l in r["limits"]: print("«LIMITE|LIMIT»:", l)
    plotar([str(c) for c in range(10)], r["per_class"], tipo="barras", tinta="ciano", nome="«teste, por dígito|test, per digit»")
''',
     prova='''
     import re as _re
     def _modelos():
         m = report["models"]; return len(m) >= 2 and all(len(q["val"]) >= 3 and all(0 <= v <= 1 for v in q["val"]) and len(set(q["val"])) > 1 for q in m.values()) and m[report["chosen"]]["params"] == size(report["model"])
     def _escolhido():
         m = report["models"]; c = m[report["chosen"]]; b = max(m.values(), key=lambda q: np.mean(q["val"])); return np.mean(c["val"]) >= np.mean(b["val"]) or (c["params"] < b["params"] and np.mean(c["val"]) >= np.mean(b["val"]) - np.std(b["val"], ddof=1))
     def _teste():
         a = predict(report["model"], _Xte) == _yte; p = [a[_yte == c].mean() for c in range(10)]; return np.isclose(report["test"], a.mean(), atol=.006) and len(report["per_class"]) == 10 and np.allclose(report["per_class"], p, atol=.006) and np.isclose(report["night"], a[_nte].mean(), atol=.006)
     def _base(): return .13 < report["baseline"] < report["test"] and np.isclose(report["baseline"] * len(_yte), round(report["baseline"] * len(_yte)), atol=.35)
     def _texto():
         l = [str(q) for q in report["limits"]]; w = str(int(np.argmin(report["per_class"]))); return len(str(report["hypothesis"]).strip()) >= 40 and len(l) >= 2 and all(len(q) >= 30 and _re.search(r"\\d", q) for q in l) and any(_re.search(r"noite|noturn|night|dark|escur", q, _re.I) or _re.search(r"\\b" + w + r"\\b", q) for q in l)
     ''', erradas=[("range(3)", "range(1)"), ("max(results, key", "min(results, key"), ("pred = predict(final, Xte)", "pred = predict(trained[best][1], Xte)"), ("float((nearest(Xte) == yte).mean())", "0.5"), ("hypothesis = \"A CNN ganha", "hypothesis = \"\" # \"A CNN ganha"), ("Xte, yte, night_te = vault.open()", "Xte, yte, night_te = vault._d")])],
  L("Um número só vale com **o que o cerca**: divisão sem vazamento, linha de base, várias sementes, erro por fatia, custo e limites. E o teste abre **uma vez**.", "A number is only worth **what surrounds it**: a split without leakage, a baseline, several seeds, per-slice errors, cost and limits. And the test opens **once**."),
  [L("Este relatório é uma peça de portfólio. Copie o código, troque os dados por um conjunto público do seu interesse e publique também o que deu errado.", "This report is a portfolio piece. Copy the code, swap the data for a public dataset you care about and publish what went wrong too."),
   L("Limite: dígitos pequenos com ruído fabricado não são uma câmera real. O método é o mesmo; os defeitos dos dados reais, não.", "Limit: small digits with made-up noise are not a real camera. The method is the same; the flaws of real data are not.")],
  ["https://arxiv.org/abs/1909.03004", "https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits"])
