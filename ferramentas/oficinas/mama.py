"""Oficina 19 (mundo 16): caso real, o Breast Cancer Wisconsin (Diagnostic). MLP contra regressão logística, sem vazamento,
com validação estratificada e o limiar escolhido pela sensibilidade."""
from oficinas.base import *  # noqa: F403

BASE = '''
import synapse
from synapse import Tensor, param, AdamW, cross_entropy, no_grad
X, y, names = breast_cancer()
'''

MODELOS = '''
def stratified_split(y, test=0.2, seed=0):
    r = np.random.default_rng(seed); m = np.zeros(len(y), bool)
    for c in (0, 1):
        i = r.permutation(np.flatnonzero(y == c)); m[i[:round(len(i) * test)]] = True
    return ~m, m
def stratified_folds(y, k=5, seed=0):
    r = np.random.default_rng(seed); o = [r.permutation(np.flatnonzero(y == c)) for c in (0, 1)]
    return [np.concatenate([q[f::k] for q in o]) for f in range(k)]
def fit_scaler(X): return X.mean(axis=0), X.std(axis=0)
def transform(X, stats): return (X - stats[0]) / stats[1]
class Logistic:
    def __init__(self, d=30, seed=0): r = np.random.default_rng(seed); self.params = [param((d, 2), .01, r), Tensor(np.zeros(2), True)]
    def __call__(self, x): return Tensor(x) @ self.params[0] + self.params[1]
class MLP:
    def __init__(self, d=30, h=16, seed=0):
        r = np.random.default_rng(seed); self.params = [param((d, h), rng=r), Tensor(np.zeros(h), True), param((h, 2), .05, r), Tensor(np.zeros(2), True)]
    def __call__(self, x): a, b, c, e = self.params; return (Tensor(x) @ a + b).relu() @ c + e
def fit(model, X, y, epochs=60, lr=0.01, seed=0):
    r, opt = np.random.default_rng(seed), AdamW(model.params, lr=lr, weight_decay=0.01)
    for _ in range(epochs):
        o = r.permutation(len(X))
        for i in range(0, len(X), 32):
            j = o[i:i + 32]; l = cross_entropy(model(X[j]), y[j]); opt.zero_grad(); l.backward(); opt.step()
    return model
def proba(model, X):
    """P(maligno) para cada exame"""
    with no_grad(): return model(X).softmax().data[:, 1]
def recall(pred, y): return float((pred & (y == 1)).sum() / max(1, (y == 1).sum()))
def specificity(pred, y): return float((~pred & (y == 0)).sum() / max(1, (y == 0).sum()))
'''

PRONTO = L("`X` (569, 30): as medidas de cada exame; `y`: 1 = maligno, 0 = benigno; `names`: o nome das 30 colunas.", "`X` (569, 30): each exam's measurements; `y`: 1 = malignant, 0 = benign; `names`: the names of the 30 columns.")
PRONTO_M = L(" Também `stratified_split(y, test, seed)` → máscaras (treino, teste); `fit_scaler(X)` e `transform(X, stats)`; `Logistic()` e `MLP(h=16)`; `fit(model, X, y, epochs, lr, seed)`; `proba(model, X)`, a probabilidade de maligno; `recall(pred, y)` e `specificity(pred, y)`, com `pred` booleano.",
             " Also `stratified_split(y, test, seed)` → masks (train, test); `fit_scaler(X)` and `transform(X, stats)`; `Logistic()` and `MLP(h=16)`; `fit(model, X, y, epochs, lr, seed)`; `proba(model, X)`, the probability of malignant; `recall(pred, y)` and `specificity(pred, y)`, with boolean `pred`.")


def _mais(a, b):
    return {k: a[k] + b[k] for k in a}


O = oficina("mama", 16, "celula", L("Câncer de mama: MLP contra regressão logística", "Breast cancer: an MLP against logistic regression"),
  L("Um caso real com 569 exames: padronizar sem vazamento, comparar com uma linha de base simples, validar com dobras estratificadas e escolher o limiar pela sensibilidade, porque o falso negativo custa mais.", "A real case with 569 exams: standardise without leakage, compare against a simple baseline, validate with stratified folds and choose the threshold by sensitivity, because a false negative costs more."),
  "hana", 80,
  L("Nos anos 1990, no hospital da Universidade de Wisconsin, um grupo de pesquisa fotografou células de nódulos de mama retiradas com agulha fina e mediu, em cada imagem, o raio, a textura, a concavidade e outras 7 características dos núcleos: a média, o erro-padrão e o pior valor de cada uma. São 569 exames, 212 malignos. A Profa. Hana traz a base para a aula: \"Este é o caso em que errar para um lado é muito pior que errar para o outro. Vamos ver se uma rede ganha de uma regressão logística, e quanto isso importa.\"",
    "In the 1990s, at the University of Wisconsin hospital, a research group photographed cells from breast lumps taken with a fine needle and measured, in each image, the radius, texture, concavity and 7 other features of the nuclei: the mean, the standard error and the worst value of each. There are 569 exams, 212 malignant. Prof. Hana brings the dataset to class: \"This is the case where erring one way is much worse than erring the other. Let us see whether a network beats a logistic regression, and how much that matters.\""),
  [p("**Os números chegam em escalas muito diferentes.** A área média vai de 144 a 2.501; a suavidade, de 0,05 a 0,16. Um gradiente que mexe nos pesos de todas as colunas com o mesmo passo vai tratar a área como a coisa mais importante do mundo. Por isso se **padroniza**: (x − média) / desvio, coluna por coluna.",
     "**The numbers arrive on very different scales.** Mean area goes from 144 to 2,501; smoothness, from 0.05 to 0.16. A gradient that moves every column's weights with the same step will treat area as the most important thing in the world. That is why we **standardise**: (x − mean) / deviation, column by column."),
   aviso("A média e o desvio saem **só do treino**. Calcular com a base inteira deixa o teste vazar para dentro do treino: pouco, mas o suficiente para enganar quem compara modelos.", "The mean and deviation come **only from training**. Computing them on the whole dataset lets the test leak into training: a little, but enough to fool whoever compares models."),
   tabela([L("", ""), L("Previsto maligno", "Predicted malignant"), L("Previsto benigno", "Predicted benign")],
     [[L("Maligno de verdade", "Truly malignant"), L("verdadeiro positivo (VP)", "true positive (TP)"), L("**falso negativo (FN)**: câncer que passa", "**false negative (FN)**: a cancer that slips by")],
      [L("Benigno de verdade", "Truly benign"), L("falso positivo (FP): biópsia a mais", "false positive (FP): an extra biopsy"), L("verdadeiro negativo (VN)", "true negative (TN)")]], L("Sensibilidade (recall) = VP / (VP + FN). Especificidade = VN / (VN + FP).", "Sensitivity (recall) = TP / (TP + FN). Specificity = TN / (TN + FP).")),
   p("**Exemplo resolvido.** Num teste com 42 malignos e 72 benignos, o modelo acerta 40 malignos e 70 benignos. Sensibilidade: 40 / 42 = **95,2%**. Especificidade: 70 / 72 = **97,2%**. Acurácia: 110 / 114 = 96,5%. Os dois malignos que passaram são o número que um médico vai querer saber primeiro.",
     "**Worked example.** On a test with 42 malignant and 72 benign cases, the model gets 40 malignant and 70 benign right. Sensitivity: 40 / 42 = **95.2%**. Specificity: 70 / 72 = **97.2%**. Accuracy: 110 / 114 = 96.5%. The two malignant cases that slipped by are the number a doctor will want to know first."),
   p("A regressão logística, que o Raccoon.ml ensina por dentro, entra aqui como **linha de base**: é uma rede sem camada escondida. A pergunta da oficina é se a camada escondida compra alguma coisa.", "Logistic regression, which Raccoon.ml teaches from the inside, comes in here as the **baseline**: it is a network with no hidden layer. The workshop's question is whether the hidden layer buys anything.")],
  [termo(L("Estratificar", "Stratify"), L("Dividir mantendo a proporção de cada classe em todas as partes. Com 37% de malignos, cada parte fica com uns 37%.", "Splitting while keeping each class's proportion in every part. With 37% malignant, each part gets about 37%.")),
   termo(L("Sensibilidade e especificidade", "Sensitivity and specificity"), L("A fração dos doentes que o teste pega e a fração dos saudáveis que ele libera.", "The fraction of sick people the test catches and the fraction of healthy people it clears.")),
   termo(L("Limiar", "Threshold"), L("A probabilidade a partir da qual o modelo diz \"maligno\". 0,5 é só o padrão, não uma lei.", "The probability from which the model says \"malignant\". 0.5 is just the default, not a law."))],
  [codigo(L("Dividir sem vazar", "Splitting without leaking"), '''
     def stratified_split(y, test=0.2, seed=0):
         """«máscaras (treino, teste) com a mesma proporção de malignos nas duas|(train, test) masks with the same proportion of malignant cases in both»"""
         rng = np.random.default_rng(seed)
         in_test = np.zeros(len(y), bool)
         for c in (0, 1):
             idx = rng.permutation(«=np.flatnonzero(y == c)=»)
             in_test[«=idx[:round(len(idx) * test)]=»] = True
         return ~in_test, in_test

     def fit_scaler(X):
         return X.mean(axis=0), X.std(axis=0)

     def transform(X, stats):
         mean, std = stats
         return (X - mean) / std

     tr, te = stratified_split(y)
     stats = «=fit_scaler(X[tr])=»
     Xtr, Xte = transform(X[tr], stats), transform(X[te], stats)
     print("«malignos|malignant»:", f"«tudo|all» {y.mean():.1%}  «treino|train» {y[tr].mean():.1%}  «teste|test» {y[te].mean():.1%}")
     print(f"{names[3]:>12s}: «cru|raw» {X[tr, 3].min():.0f} «a|to» {X[tr, 3].max():.0f}   «padronizado|standardised» {Xtr[:, 3].min():.2f} «a|to» {Xtr[:, 3].max():.2f}")
     print(f"«média do treino padronizado|standardised training mean» {abs(Xtr.mean(axis=0)).max():.1e}   «do teste|test» {abs(Xte.mean(axis=0)).max():.2f}")
     ''',
     [("_proporcao()", L("As duas partes precisam ter quase a mesma proporção de malignos: sorteie o teste **dentro de cada classe**.", "Both parts must have almost the same proportion of malignant cases: draw the test **within each class**.")),
      ("_tamanho()", L("Com test = 0,2, cerca de 20% de **cada** classe vai para o teste, e nenhum exame fica nas duas partes.", "With test = 0.2, about 20% of **each** class goes to the test, and no exam is in both parts.")),
      ("_sem_vazar()", L("A média e o desvio vieram da base inteira. Calcule com `X[tr]`: depois de padronizar, o treino tem média zero exata e o teste, não.", "The mean and deviation came from the whole dataset. Compute them with `X[tr]`: after standardising, the training set has exactly zero mean and the test does not.")),
      ("_semente()", L("Sementes diferentes deveriam dar divisões diferentes. Use o `rng` para embaralhar.", "Different seeds should give different splits. Use `rng` to shuffle."))],
     L("A proporção de malignos fica igual nas duas partes, então treino e teste respondem à mesma pergunta. A média do treino padronizado é zero até a 15ª casa; a do teste, não, e é assim que tem de ser: o teste é tratado como dado novo, com as réguas do treino.",
       "The proportion of malignant cases is the same in both parts, so training and test answer the same question. The standardised training mean is zero to the 15th decimal place; the test's is not, and that is how it must be: the test is treated as new data, with training's rulers."),
     [L("np.flatnonzero(y == c) lista os exames da classe c.", "np.flatnonzero(y == c) lists the exams of class c."), L("Depois de embaralhar, os primeiros round(len · test) vão para o teste.", "After shuffling, the first round(len · test) go to the test."), L("fit_scaler(X[tr]), nunca fit_scaler(X).", "fit_scaler(X[tr]), never fit_scaler(X).")],
     licao=[p("Separe 20% para o teste mantendo a proporção de malignos, e padronize com a média e o desvio do treino. O exemplo de coluna impresso é a área média, a que mais muda de escala.", "Set aside 20% for the test while keeping the proportion of malignant cases, and standardise with the training mean and deviation. The example column printed is the mean area, the one whose scale changes most.")],
     dados=["mama"], pronto=PRONTO, antes=BASE,
     prova='''
     def _proporcao(): a, b = stratified_split(y, .25, 3); return abs(y[a].mean() - y[b].mean()) < .01
     def _tamanho():
         a, b = stratified_split(y, .2, 1); return not np.any(a & b) and np.all(a | b) and b.sum() in (113, 114, 115) and (y[b] == 1).sum() in (42, 43)
     def _sem_vazar(): return abs(Xtr.mean(axis=0)).max() < 1e-9 and abs(Xte.mean(axis=0)).max() > 1e-3
     def _semente(): return not np.array_equal(stratified_split(y, .2, 1)[1], stratified_split(y, .2, 2)[1])
     ''', erradas=[("stats = fit_scaler(X[tr])", "stats = fit_scaler(X)"), ("rng.permutation(np.flatnonzero(y == c))", "np.flatnonzero(y == c)"), ("in_test[idx[:round(len(idx) * test)]] = True", "in_test[rng.permutation(len(y))[:round(len(y) * test)]] = True")]),
   codigo(L("A rede ganha da linha de base?", "Does the network beat the baseline?"), '''
     class MLP:
         """30 -> h (ReLU) -> 2 logits"""
         def __init__(self, d=30, h=16, seed=0):
             r = np.random.default_rng(seed)
             self.params = [param((d, h), rng=r), Tensor(np.zeros(h), True), param((h, 2), .05, r), Tensor(np.zeros(2), True)]
         def __call__(self, x):
             W1, b1, W2, b2 = self.params
             return «=(Tensor(x) @ W1 + b1).relu() @ W2 + b2=»

     def recall(pred, y):
         """«dos malignos de verdade, a fração que o modelo pegou|of the truly malignant, the fraction the model caught»"""
         return float(«=(pred & (y == 1)).sum() / (y == 1).sum()=»)

     def specificity(pred, y):
         """«dos benignos de verdade, a fração que o modelo liberou|of the truly benign, the fraction the model cleared»"""
         return float(«=(~pred & (y == 0)).sum() / (y == 0).sum()=»)

     tr, te = stratified_split(y)
     stats = fit_scaler(X[tr]); Xtr, Xte = transform(X[tr], stats), transform(X[te], stats)
     for name, model in (("«regressão logística|logistic regression»", Logistic()), ("MLP 30-16-2", MLP())):
         fit(model, Xtr, y[tr])
         pred = proba(model, Xte) >= 0.5
         print(f"{name:22s} «acurácia|accuracy» {(pred == y[te]).mean():.1%}   «sensibilidade|sensitivity» {recall(pred, y[te]):.1%}"
               f"   «especificidade|specificity» {specificity(pred, y[te]):.1%}   «parâmetros|parameters» {sum(p.data.size for p in model.params)}")
     ''',
     [("MLP()(np.zeros((3, 30))).data.shape == (3, 2) and _mlp()", L("A MLP faz x · W1 + b1, ReLU, e depois · W2 + b2: dois logits por exame.", "The MLP does x · W1 + b1, ReLU, then · W2 + b2: two logits per exam.")),
      ("_sens()", L("A sensibilidade divide os malignos que o modelo pegou pelo total de malignos **de verdade**, e não pelo total que ele previu.", "Sensitivity divides the malignant cases the model caught by the total of **truly** malignant ones, not by the total it predicted.")),
      ("_espec()", L("A especificidade olha só os benignos de verdade: quantos deles o modelo **não** marcou como malignos.", "Specificity looks only at the truly benign: how many of them the model did **not** mark as malignant.")),
      ("_treina()", L("A MLP treinada deveria passar de 93% de acurácia no teste. Confira a ReLU entre as camadas.", "The trained MLP should pass 93% accuracy on the test. Check the ReLU between the layers."))],
     L("Neste teste de 114 exames, a regressão logística, com 62 parâmetros, faz praticamente o mesmo que a MLP com 530. Com 30 medidas já bem escolhidas por especialistas, a fronteira entre benigno e maligno é quase reta, e a camada escondida tem pouco a acrescentar. Um ponto a mais ou a menos aqui é um exame: ainda não dá para dizer quem ganhou, e é isso que a próxima etapa resolve.",
       "On this 114-exam test, logistic regression, with 62 parameters, does practically the same as the MLP with 530. With 30 measurements already well chosen by experts, the boundary between benign and malignant is almost straight, and the hidden layer has little to add. One point more or less here is a single exam: we cannot yet say who won, and that is what the next stage settles."),
     [L("É a mesma MLP das outras oficinas, com 2 saídas.", "It is the same MLP as in the other workshops, with 2 outputs."), L("pred & (y == 1) marca os malignos pegos.", "pred & (y == 1) marks the malignant cases caught."), L("~pred & (y == 0) marca os benignos liberados.", "~pred & (y == 0) marks the benign cases cleared.")],
     licao=[p("Escreva a MLP e as duas medidas que importam num exame: sensibilidade e especificidade. Compare com a regressão logística, que já está pronta, na mesma divisão.", "Write the MLP and the two measures that matter in an exam: sensitivity and specificity. Compare with logistic regression, which is already written, on the same split.")],
     dados=["mama"], pronto=_mais(PRONTO, PRONTO_M), antes=BASE + MODELOS,
     prova='''
     def _mlp():
         m = MLP(h=4, seed=3); x = np.random.default_rng(1).normal(size=(5, 30)); a, b, c, e = (q.data for q in m.params); return np.allclose(m(x).data, np.maximum(0, x @ a + b) @ c + e)
     _p, _t = np.array([True, True, False, False, True]), np.array([1, 0, 1, 1, 1])
     def _sens(): return np.isclose(recall(_p, _t), .5)
     def _espec(): return np.isclose(specificity(_p, _t), 0.0) and np.isclose(specificity(~_p, _t), 1.0)
     def _treina(): m = fit(MLP(seed=2), Xtr, y[tr]); return ((proba(m, Xte) >= .5) == y[te]).mean() > .93
     ''', erradas=[("(pred & (y == 1)).sum() / (y == 1).sum()", "(pred & (y == 1)).sum() / pred.sum()"), ("(Tensor(x) @ W1 + b1).relu() @ W2 + b2", "(Tensor(x) @ W1 + b1) @ W2 + b2"), ("(~pred & (y == 0)).sum() / (y == 0).sum()", "(pred & (y == 0)).sum() / (y == 0).sum()")]),
   codigo(L("Cinco dobras estratificadas", "Five stratified folds"), '''
     def stratified_folds(y, k=5, seed=0):
         """«lista de k arrays de índices; cada classe é repartida igualmente entre as dobras|list of k index arrays; each class is shared out evenly across the folds»"""
         rng = np.random.default_rng(seed)
         folds = [[] for _ in range(k)]
         for c in (0, 1):
             idx = rng.permutation(np.flatnonzero(y == c))
             for f in range(k):
                 folds[f].extend(«=idx[f::k]=»)
         return [np.array(f) for f in folds]

     def cross_validate(make, k=5, seed=0):
         """«acurácia e sensibilidade em cada dobra; o padronizador é refeito dentro de cada uma|accuracy and sensitivity on each fold; the scaler is redone inside each one»"""
         scores = []
         for i, val in enumerate(stratified_folds(y, k, seed)):
             train = np.setdiff1d(np.arange(len(y)), val)
             stats = «=fit_scaler(X[train])=»
             model = fit(make(i), transform(X[train], stats), y[train], epochs=40)
             pred = proba(model, transform(X[val], stats)) >= 0.5
             scores.append(((pred == y[val]).mean(), recall(pred, y[val])))
         return np.array(scores)

     for name, make in (("«logística|logistic»", lambda s: Logistic(seed=s)), ("MLP", lambda s: MLP(seed=s))):
         s = cross_validate(make)
         print(f"{name:10s} «acurácia|accuracy» {s[:, 0].mean():.1%} ± {s[:, 0].std(ddof=1):.1%}   «sensibilidade|sensitivity» {s[:, 1].mean():.1%} ± {s[:, 1].std(ddof=1):.1%}")
     ''',
     [("_dobras()", L("As dobras precisam cobrir todos os exames, sem repetir nenhum, com tamanhos quase iguais.", "The folds must cover every exam, without repeating any, with almost equal sizes.")),
      ("_estratos()", L("Cada dobra deveria ter uns 37% de malignos. Reparta **cada classe** entre as dobras: idx[f::k] pega um a cada k, começando em f.", "Each fold should have about 37% malignant cases. Share out **each class** across the folds: idx[f::k] takes one in every k, starting at f.")),
      ("_padroniza_dentro()", L("O padronizador da dobra precisa sair só dos exames de treino daquela dobra.", "The fold's scaler must come only from that fold's training exams."))],
     L("Com cinco dobras, cada exame é testado exatamente uma vez, e a diferença entre os modelos aparece ao lado da variação entre dobras. Aqui as duas médias ficam a menos de um desvio uma da outra: com estes dados, a MLP não ganha da regressão logística de forma que se possa afirmar. Num relatório, isso se escreve assim, e o modelo mais simples, mais fácil de explicar a um médico, fica.",
       "With five folds, each exam is tested exactly once, and the difference between the models shows up next to the variation between folds. Here the two means sit within one deviation of each other: with this data, the MLP does not beat logistic regression in a way one could claim. In a report, that is written as such, and the simpler model, easier to explain to a doctor, stays."),
     [L("Embaralhe cada classe e distribua: um para cada dobra, em rodízio.", "Shuffle each class and deal them out: one per fold, in turn."), L("idx[f::k]", "idx[f::k]"), L("fit_scaler(X[train]), dentro do laço.", "fit_scaler(X[train]), inside the loop.")],
     licao=[p("Um teste de 114 exames é pouco para separar dois modelos bons. Divida a base em 5 dobras estratificadas, treine cinco vezes deixando uma dobra de fora, e resuma em média e desvio. O padronizador é refeito a cada dobra, só com o treino dela.", "A 114-exam test is too little to separate two good models. Split the dataset into 5 stratified folds, train five times leaving one fold out each time, and summarise with mean and deviation. The scaler is redone for each fold, with its training part only.")],
     dados=["mama"], pronto=_mais(PRONTO, PRONTO_M), antes=BASE + MODELOS,
     prova='''
     def _dobras():
         f = stratified_folds(y, 5, 1); t = np.concatenate(f); return len(f) == 5 and len(t) == len(y) and len(np.unique(t)) == len(y) and max(map(len, f)) - min(map(len, f)) <= 2
     def _estratos(): return all(abs(y[f].mean() - y.mean()) < .02 for f in stratified_folds(y, 5, 2))
     _st = []
     _fs = fit_scaler
     def fit_scaler(A):
         _st.append(len(A)); return _fs(A)
     def _padroniza_dentro():
         _st.clear(); cross_validate(lambda s: Logistic(seed=s), k=3); return len(_st) == 3 and all(370 <= n <= 382 for n in _st)
     ''', erradas=[("for c in (0, 1):", "for c in (1,):"), ("stats = fit_scaler(X[train])", "stats = fit_scaler(X)"), ("folds[f].extend(idx[f::k])", "folds[f].extend(idx[f::k + 1])")]),
   codigo(L("O limiar que não deixa câncer passar", "The threshold that lets no cancer slip by"), '''
     def threshold_for_recall(p, y, target=0.98):
         """«o MAIOR limiar t com sensibilidade ≥ target, contando como maligno quem tem p ≥ t|the LARGEST threshold t with sensitivity ≥ target, counting as malignant those with p ≥ t»"""
         malignant = np.sort(p[y == 1])[::-1]            # «as probabilidades dos malignos, da maior para a menor|the probabilities of the malignant cases, largest first»
         need = int(np.ceil(target * len(malignant)))     # «quantos malignos precisam ficar acima do limiar|how many malignant cases must stay above the threshold»
         return float(«=malignant[need - 1]=»)

     def out_of_fold(make, idx, k=5, seed=0):
         """«a probabilidade de cada exame de idx, dada por um modelo que NÃO o viu no treino|the probability of each exam in idx, given by a model that did NOT see it in training»"""
         p = np.zeros(len(idx))
         for f in stratified_folds(y[idx], k, seed):
             rest = np.setdiff1d(np.arange(len(idx)), f)
             stats = fit_scaler(X[idx[rest]])
             model = fit(make(), transform(X[idx[rest]], stats), y[idx[rest]], epochs=40)
             p[f] = «=proba(model, transform(X[idx[f]], stats))=»
         return p

     tr, te = stratified_split(y, 0.2, 0)
     idx = np.flatnonzero(tr)
     t = threshold_for_recall(«=out_of_fold(Logistic, idx), y[idx]=»)    # «o limiar sai do TREINO, nunca do teste|the threshold comes from TRAINING, never from the test»
     stats = fit_scaler(X[tr])
     model = fit(Logistic(), transform(X[tr], stats), y[tr], epochs=40)
     p_test = proba(model, transform(X[te], stats))
     for name, cut in (("0,5", 0.5), (f"{t:.3f}", t)):
         pred = p_test >= cut
         print(f"«limiar|threshold» {name:>6s}   «sensibilidade|sensitivity» {recall(pred, y[te]):.1%}   «especificidade|specificity» {specificity(pred, y[te]):.1%}"
               f"   «malignos que passaram|malignant cases missed» {int((~pred & (y[te] == 1)).sum())}")
     ''',
     [("_limiar()", L("O limiar deve ser a probabilidade do maligno de posição `need` na fila do maior para o menor (índice need − 1): assim exatamente `need` malignos ficam com p ≥ t.", "The threshold must be the probability of the malignant case at position `need` in the queue from largest to smallest (index need − 1): that way exactly `need` malignant cases have p ≥ t.")),
      ("_maior()", L("O limiar cumpre a sensibilidade, mas não é o maior possível: um limiar menor que o necessário marca benignos à toa.", "The threshold meets the sensitivity, but it is not the largest possible: a threshold lower than necessary flags benign cases for nothing.")),
      ("_fora()", L("Em `out_of_fold`, cada exame precisa receber a probabilidade do modelo treinado **sem** ele: preveja a dobra `f` com o modelo treinado em `rest`.", "In `out_of_fold`, each exam must get the probability from the model trained **without** it: predict fold `f` with the model trained on `rest`.")),
      ("_do_treino()", L("O limiar precisa sair das probabilidades fora da dobra dos exames de **treino** (`idx`), e não do teste nem do modelo final.", "The threshold must come from the out-of-fold probabilities of the **training** exams (`idx`), not from the test or the final model."))],
     L("Baixar o limiar troca biópsias a mais por cânceres a menos. Aqui, o limiar para 98% de sensibilidade fica bem abaixo de 0,5, e no teste os malignos que passam caem de 4 para 2, ao preço de uns 8 pontos de especificidade. Por que fora da dobra? Porque as probabilidades do modelo sobre os próprios exames de treino são otimistas demais: ele já os viu. E repare que o teste não chega aos 98%: o limiar veio de 170 malignos, o teste tem 42 seus. Quem decide a meta é a equipe médica, não o modelo; o modelo só mostra o preço de cada escolha.",
       "Lowering the threshold trades extra biopsies for fewer missed cancers. Here, the threshold for 98% sensitivity sits well below 0.5, and on the test the malignant cases that slip by drop from 4 to 2, at the price of about 8 points of specificity. Why out of fold? Because the model's probabilities on its own training exams are too optimistic: it has already seen them. And notice that the test does not reach 98%: the threshold came from 170 malignant cases, the test has 42 of its own. The medical team decides the target, not the model; the model only shows the price of each choice."),
     [L("Ordene as probabilidades dos malignos da maior para a menor; se `need` malignos precisam ficar acima, o limiar é a probabilidade do último deles.", "Sort the malignant cases' probabilities from largest to smallest; if `need` malignant cases must stay above, the threshold is the probability of the last of them."), L("malignant[need - 1]", "malignant[need - 1]"), L("p[f] = proba(model, transform(X[idx[f]], stats)), e o limiar com out_of_fold(Logistic, idx), y[idx].", "p[f] = proba(model, transform(X[idx[f]], stats)), and the threshold with out_of_fold(Logistic, idx), y[idx].")],
     licao=[p("Para escolher o limiar sem tocar no teste, cada exame de treino ganha uma probabilidade \"honesta\", dada por um modelo treinado sem ele (validação cruzada dentro do treino). Com essas probabilidades, ache o maior limiar que ainda pega 98% dos malignos; só então aplique ao teste e compare com o 0,5 de sempre.", "To choose the threshold without touching the test, each training exam gets an \"honest\" probability, from a model trained without it (cross-validation inside training). With those probabilities, find the largest threshold that still catches 98% of the malignant cases; only then apply it to the test and compare with the usual 0.5.")],
     dados=["mama"], pronto=_mais(PRONTO, _mais(PRONTO_M, L(" E `stratified_folds(y, k, seed)`.", " And `stratified_folds(y, k, seed)`."))), antes=BASE + MODELOS + '''
_tam = []
_fit1 = fit
def fit(model, A, b, *a, **k):
    _tam.append(len(A)); return _fit1(model, A, b, *a, **k)
''',
     prova='''
     def _limiar():
         p = np.array([.9, .8, .7, .6, .5, .4, .3, .2, .1, .05]); q = np.array([1, 1, 0, 1, 0, 1, 0, 1, 0, 1])
         return np.isclose(threshold_for_recall(p, q, .5), .6) and np.isclose(threshold_for_recall(p, q, 1.0), .05) and np.isclose(threshold_for_recall(p, q, .8), .2)
     def _maior():
         r = np.random.default_rng(4); p, q = r.random(200), r.integers(0, 2, 200); t = threshold_for_recall(p, q, .9)
         return recall(p >= t, q) >= .9 and recall(p >= t + 1e-9, q) < .9
     _sub = np.flatnonzero(stratified_split(y, .5, 3)[0])
     def _fora():
         _tam.clear(); p = out_of_fold(Logistic, _sub, k=4, seed=2)
         with no_grad(): pass
         st = fit_scaler(X[_sub]); m = _fit1(Logistic(), transform(X[_sub], st), y[_sub], epochs=40); dentro = proba(m, transform(X[_sub], st))
         return len(_tam) == 4 and all(len(_sub) * .7 < n < len(_sub) * .8 for n in _tam) and p.min() >= 0 and p.max() <= 1 and np.abs(p - dentro).mean() > 1e-4
     def _do_treino(): return np.isclose(t, threshold_for_recall(out_of_fold(Logistic, idx), y[idx]))
     ''', erradas=[("malignant[need - 1]", "malignant[need]"), ("out_of_fold(Logistic, idx), y[idx]", "p_test, y[te]"), ("malignant[need - 1]", "np.sort(p)[::-1][need - 1]"), ("p[f] = proba(model, transform(X[idx[f]], stats))", "p[f] = proba(fit(make(), transform(X[idx], stats), y[idx], epochs=40), transform(X[idx[f]], stats))")]),
   escolha(L("O hospital da cidade gostou dos números e quer usar o modelo para dispensar a biópsia de quem ele classificar como benigno. O que o relatório recomenda?", "The city hospital liked the numbers and wants to use the model to skip the biopsy for anyone it classifies as benign. What does the report recommend?"),
     [(L("Usar já, com o limiar de 98% de sensibilidade: a validação cruzada mostrou acerto alto e estável, e a equipe médica escolheu a meta", "Use it right away, with the 98% sensitivity threshold: cross-validation showed high and stable accuracy, and the medical team chose the target"), False, L("Validação cruzada mede o desempenho **nesta base**: um hospital, uma época, um jeito de preparar a lâmina. Não diz nada sobre outro hospital.", "Cross-validation measures performance **on this dataset**: one hospital, one period, one way of preparing the slide. It says nothing about another hospital.")),
      (L("Usar só para os casos em que a probabilidade de maligno for menor que 1%, porque nesses a chance de erro é praticamente nula", "Use it only for cases where the probability of malignant is below 1%, because there the chance of error is practically zero"), False, L("A probabilidade de um modelo nunca validado fora daqui não é a chance real de erro: fora da distribuição de treino, ela pode estar muito mal calibrada.", "The probability from a model never validated outside here is not the real chance of error: outside the training distribution, it can be badly calibrated.")),
      (L("Não usar para dispensar biópsia: são 569 casos de um só centro nos anos 1990. Antes, um estudo com pacientes do próprio hospital e a aprovação que a lei exige", "Do not use it to skip biopsies: these are 569 cases from a single centre in the 1990s. First, a study with the hospital's own patients and the approval the law requires"), True, L("O caso ensina o método, não entrega uma ferramenta clínica. Mudança de equipamento, de população e de preparo muda as medidas, e um software de diagnóstico é dispositivo médico regulado.", "The case teaches the method, it does not deliver a clinical tool. Changes in equipment, population and preparation change the measurements, and diagnostic software is a regulated medical device."))],
     L("Bons números numa base pública são o começo de uma pergunta, não a resposta. O que falta é validação **externa** (outro lugar, outra época) e prospectiva, com o fluxo real do hospital.", "Good numbers on a public dataset are the start of a question, not the answer. What is missing is **external** validation (another place, another time) and prospective validation, within the hospital's real workflow."),
     [L("De onde e de quando vêm os 569 exames?", "Where and when do the 569 exams come from?"), L("O que muda quando o equipamento e a população mudam?", "What changes when the equipment and the population change?")]),
   codigo(L("Sozinho: a validação inteira, sem nenhum vazamento", "On your own: the whole validation, with no leakage at all"), '''
     def evaluate(make, k=5, target=0.97, seed=0):
         """«para cada uma das k dobras estratificadas: separe ajuste e validação dentro do treino da dobra, padronize com o ajuste,|for each of the k stratified folds: split fitting and validation inside the fold's training part, standardise with fitting,»
         «treine make(i), escolha na validação o maior limiar com sensibilidade ≥ target e meça a dobra que ficou de fora.|train make(i), choose on validation the largest threshold with sensitivity ≥ target and measure the fold left out.»
         «Devolve uma lista de k pares (sensibilidade, especificidade).|Returns a list of k (sensitivity, specificity) pairs.»"""
         #+ ___
         #+ return ___
         out = []  #!
         rng = np.random.default_rng(seed)  #!
         order = [rng.permutation(np.flatnonzero(y == c)) for c in (0, 1)]  #!
         folds = [np.concatenate([o[f::k] for o in order]) for f in range(k)]  #!
         for i, held in enumerate(folds):  #!
             rest = np.setdiff1d(np.arange(len(y)), held)  #!
             a, b = stratified_split(y[rest], 0.25, seed + i)  #!
             fit_i, val_i = rest[a], rest[b]  #!
             stats = fit_scaler(X[fit_i])  #!
             model = fit(make(i), transform(X[fit_i], stats), y[fit_i], epochs=40)  #!
             pv = proba(model, transform(X[val_i], stats))  #!
             m = np.sort(pv[y[val_i] == 1])[::-1]  #!
             t = m[int(np.ceil(target * len(m))) - 1]  #!
             pred = proba(model, transform(X[held], stats)) >= t  #!
             out.append((recall(pred, y[held]), specificity(pred, y[held])))  #!
         return out  #!

     results = np.array(evaluate(lambda i: Logistic(seed=i)))
     print("«por dobra (sensibilidade, especificidade)|per fold (sensitivity, specificity)»:", results.round(3).tolist())
     print(f"«sensibilidade|sensitivity» {results[:, 0].mean():.1%} ± {results[:, 0].std(ddof=1):.1%}   «especificidade|specificity» {results[:, 1].mean():.1%} ± {results[:, 1].std(ddof=1):.1%}")
     ''',
     [("len(results) == 5 and all(0 <= v <= 1 for v in results.ravel())", L("`evaluate` deve devolver 5 pares (sensibilidade, especificidade), números entre 0 e 1.", "`evaluate` must return 5 (sensitivity, specificity) pairs, numbers between 0 and 1.")),
      ("_cobre()", L("As dobras de fora, juntas, precisam cobrir cada exame exatamente uma vez.", "The held-out folds, together, must cover each exam exactly once.")),
      ("_sem_vazar()", L("Algum modelo foi treinado com exames da dobra de fora, ou com dados padronizados por estatísticas que não são só do ajuste.", "Some model was trained with exams from the held-out fold, or with data standardised by statistics that are not from fitting only.")),
      ("results[:, 0].mean() >= .93 and results[:, 1].mean() >= .85", L("A sensibilidade média ficou abaixo de 93% ou a especificidade abaixo de 85%. O limiar precisa sair da validação de cada dobra, com a meta de 97%.", "Mean sensitivity came below 93% or specificity below 85%. The threshold must come from each fold's validation, with the 97% target.")),
      ("_meta()", L("Com meta de sensibilidade maior, a sensibilidade média deveria subir (ou ficar igual) e a especificidade, cair (ou ficar igual). O `target` precisa mudar o limiar.", "With a higher sensitivity target, mean sensitivity should rise (or stay the same) and specificity should fall (or stay the same). `target` must change the threshold."))],
     L("É esta a tabela que vai num relatório sério: cada número saiu de exames que nenhuma etapa da escolha viu, nem o padronizador, nem o limiar. A sensibilidade média fica perto da meta, com alguma variação entre dobras, e é essa variação que avisa quanto confiar. Para comparar com a MLP, basta trocar `make`: o protocolo é que é o produto.",
       "This is the table that goes into a serious report: every number came from exams that no step of the choice saw, neither the scaler nor the threshold. Mean sensitivity stays near the target, with some variation between folds, and that variation tells you how much to trust it. To compare with the MLP, just change `make`: the protocol is the product."),
     [L("Junte as etapas 3 e 4: as dobras de fora vêm da etapa 3; o limiar, da 4.", "Combine stages 3 and 4: the held-out folds come from stage 3; the threshold, from stage 4."), L("Dentro de cada dobra: stratified_split(y[rest], 0.25, ...) separa ajuste e validação.", "Inside each fold: stratified_split(y[rest], 0.25, ...) splits fitting and validation."), L("Padronize com X[fit_i]; o limiar sai de proba na validação; a medida, da dobra de fora.", "Standardise with X[fit_i]; the threshold comes from proba on validation; the measurement, from the held-out fold.")],
     licao=[p("Escreva o protocolo completo como uma função que recebe o construtor do modelo. Em cada dobra: ajuste, validação e teste separados; padronizador só do ajuste; limiar só da validação; medida só na dobra de fora.", "Write the complete protocol as a function that receives the model's constructor. In each fold: fitting, validation and test kept apart; scaler from fitting only; threshold from validation only; measurement only on the held-out fold."),
            p("As provas espiam o que o seu código entrega ao `fit`: um exame da dobra de fora ou estatísticas misturadas reprovam.", "The checks peek at what your code hands to `fit`: an exam from the held-out fold or mixed statistics fail.")],
     dados=["mama"], pronto=_mais(PRONTO, PRONTO_M), sozinho=True, antes=BASE + MODELOS + '''
_log = []
_fit0 = fit
def fit(model, A, b, *a, **k):
    _log.append((np.asarray(A).copy(), np.asarray(b).copy())); return _fit0(model, A, b, *a, **k)
_proba0 = proba
_vistos = []
def proba(model, A):
    _vistos.append(np.asarray(A).copy()); return _proba0(model, A)
''',
     prova='''
     def _cobre():
         _vistos.clear(); evaluate(lambda i: Logistic(seed=i), k=4, seed=3)
         Z = transform  # as linhas medidas: as maiores chamadas de proba em cada dobra são as dobras de fora
         return len(_vistos) == 8 and sum(len(v) for v in _vistos[1::2]) == len(y)
     def _sem_vazar():
         _log.clear(); evaluate(lambda i: Logistic(seed=i), k=4, seed=5)
         ok = len(_log) == 4
         for A, b in _log:
             ok = ok and abs(A.mean(axis=0)).max() < 1e-9 and len(A) < .6 * len(y)
         return ok
     def _meta():
         a = np.array(evaluate(lambda i: Logistic(seed=i), k=3, target=.8, seed=1)); b = np.array(evaluate(lambda i: Logistic(seed=i), k=3, target=1.0, seed=1))
         return b[:, 0].mean() >= a[:, 0].mean() and b[:, 1].mean() <= a[:, 1].mean() and (b[:, 0].mean() > a[:, 0].mean() or b[:, 1].mean() < a[:, 1].mean())
     ''', erradas=[("stats = fit_scaler(X[fit_i])", "stats = fit_scaler(X)"), ("t = m[int(np.ceil(target * len(m))) - 1]", "t = 0.5"), ("rest = np.setdiff1d(np.arange(len(y)), held)", "rest = np.arange(len(y))")])],
  L("Padronize com o **treino**; estratifique; compare com uma linha de base em várias dobras; escolha o limiar na **validação** pela sensibilidade que a equipe médica pedir. Base pública não é ferramenta clínica.", "Standardise with **training**; stratify; compare with a baseline over several folds; choose the threshold on **validation** by the sensitivity the medical team asks for. A public dataset is not a clinical tool."),
  [L("No trabalho, saúde é a área em que mais se cobra este protocolo, porque um falso negativo tem nome e sobrenome. Em produto, o mesmo raciocínio vale para fraude, segurança e qualidade: sempre há um erro mais caro que o outro.", "At work, healthcare is where this protocol is demanded most, because a false negative has a name. In products, the same reasoning applies to fraud, security and quality: there is always one error that costs more than the other."),
   L("Limites: 569 exames de um só centro, medidas feitas por um software dos anos 1990 sobre imagens de agulha fina, sem dados de quem são as pacientes. O modelo não sabe nada sobre outro aparelho, outro hospital ou outra população. Base e uso: Breast Cancer Wisconsin (Diagnostic), Wolberg, Street e Mangasarian, UCI Machine Learning Repository, CC BY 4.0.", "Limits: 569 exams from a single centre, measurements made by 1990s software on fine-needle images, with no data on who the patients are. The model knows nothing about another device, another hospital or another population. Dataset and use: Breast Cancer Wisconsin (Diagnostic), Wolberg, Street and Mangasarian, UCI Machine Learning Repository, CC BY 4.0.")],
  ["https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic", "https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/datasets/data/breast_cancer.csv", "https://scikit-learn.org/stable/modules/cross_validation.html#stratified-k-fold"])
