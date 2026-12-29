"""Oficina 20 (mundo 16): caso real, o Telco Customer Churn da IBM. One-hot, classes desbalanceadas, perda ponderada e o
limiar escolhido pelo custo de reter contra o de perder o cliente."""
from oficinas.base import *  # noqa: F403

BASE = '''
import synapse
from synapse import Tensor, param, AdamW, cross_entropy, no_grad
data = telco_churn()
y = (data["Churn"] == "Yes").astype(int)
CATEGORICAL = [c for c in data if c not in ("tenure", "MonthlyCharges", "TotalCharges", "Churn")]
NUMERIC = ["tenure", "MonthlyCharges", "TotalCharges"]
_o = np.random.default_rng(0).permutation(len(y)); tr, va, te = _o[:1200], _o[1200:1600], _o[1600:]
'''

PREPARO = '''
def levels_of(idx): return {c: sorted(set(data[c][idx])) for c in CATEGORICAL}
def one_hot(col, levels): return (np.asarray(col)[:, None] == np.array(levels)[None, :]).astype(float)
def numeric(idx): return np.stack([np.nan_to_num(data[c][idx], nan=0.0) for c in NUMERIC], axis=1)
_lv, _N = levels_of(tr), numeric(tr); _st = (_N.mean(axis=0), _N.std(axis=0))
def design(idx): return np.concatenate([one_hot(data[c][idx], _lv[c]) for c in CATEGORICAL] + [(numeric(idx) - _st[0]) / _st[1]], axis=1)
Xtr, Xva, Xte = design(tr), design(va), design(te)
class Model:
    """«h = 0: regressão logística; h > 0: MLP com uma camada escondida|h = 0: logistic regression; h > 0: MLP with one hidden layer»"""
    def __init__(self, d, h=0, seed=0):
        r = np.random.default_rng(seed); self.h = h
        self.params = [param((d, h), rng=r), Tensor(np.zeros(h), True), param((h, 2), .05, r), Tensor(np.zeros(2), True)] if h else [param((d, 2), .01, r), Tensor(np.zeros(2), True)]
    def __call__(self, x):
        if self.h: a, b, c, e = self.params; return (Tensor(x) @ a + b).relu() @ c + e
        return Tensor(x) @ self.params[0] + self.params[1]
def proba(m, X):
    with no_grad(): return m(X).softmax().data[:, 1]
def precision(pred, y): return float((pred & (y == 1)).sum() / max(1, pred.sum()))
def recall(pred, y): return float((pred & (y == 1)).sum() / max(1, (y == 1).sum()))
'''

TREINO = '''
def weighted_ce(logits, y, w1):
    p = logits.softmax(); wt = np.where(np.asarray(y) == 1, w1, 1.0)
    return -(((p * np.eye(2)[y]).sum(axis=1)).log() * wt).sum() * (1 / wt.sum())
def fit(m, X, y, epochs=30, lr=0.01, w1=1.0, seed=0):
    r, opt = np.random.default_rng(seed), AdamW(m.params, lr=lr, weight_decay=.01)
    for _ in range(epochs):
        o = r.permutation(len(X))
        for i in range(0, len(X), 64):
            j = o[i:i + 64]; l = weighted_ce(m(X[j]), y[j], w1); opt.zero_grad(); l.backward(); opt.step()
    return m
'''

PRONTO_D = L("`data`: dicionário coluna → array com 2.000 clientes (texto nas categóricas, número em `tenure`, `MonthlyCharges` e `TotalCharges`); `y`: 1 se o cliente saiu; `CATEGORICAL` e `NUMERIC`, os nomes das colunas; `tr`, `va`, `te`: índices de treino (1.200), validação (400) e teste (400).",
             "`data`: dict column → array with 2,000 customers (text in the categorical ones, numbers in `tenure`, `MonthlyCharges` and `TotalCharges`); `y`: 1 if the customer left; `CATEGORICAL` and `NUMERIC`, the column names; `tr`, `va`, `te`: training (1,200), validation (400) and test (400) indices.")
PRONTO_M = L(" Também `Xtr`, `Xva`, `Xte` já codificados (46 colunas); `Model(d, h)` (h = 0 é a regressão logística); `fit(m, X, y, epochs, lr, w1, seed)`, com `w1` o peso de quem sai; `proba(m, X)`; `precision(pred, y)` e `recall(pred, y)`.",
             " Also `Xtr`, `Xva`, `Xte` already encoded (46 columns); `Model(d, h)` (h = 0 is logistic regression); `fit(m, X, y, epochs, lr, w1, seed)`, with `w1` the weight of those who leave; `proba(m, X)`; `precision(pred, y)` and `recall(pred, y)`.")


def _mais(a, b):
    return {k: a[k] + b[k] for k in a}


O = oficina("churn", 16, "porta", L("Churn com regressão logística ponderada", "Churn with weighted logistic regression"),
  L("Prever quem vai cancelar numa operadora: codificar categorias, desconfiar da acurácia com 26% de positivos, pesar a perda e escolher o limiar pelo dinheiro, contra uma regra simples.", "Predicting who will cancel at a telecom: encode categories, distrust accuracy with 26% positives, weight the loss and choose the threshold by money, against a simple rule."),
  "teo", 75,
  L("O Téo foi parar num estágio de verão numa operadora de telefonia e internet. A gerente mostra a planilha de clientes (a base de exemplo **Telco Customer Churn**, que a IBM publica para ensino) e explica o plano: ligar para quem tem risco de cancelar e oferecer um desconto. \"Cada ligação com desconto custa R$ 100. Se o cliente fica, a empresa deixa de perder uns R$ 1.000. Mas só 3 em cada 10 aceitam. Para quem eu ligo?\"",
    "Téo ended up in a summer internship at a phone and internet company. The manager shows the customer spreadsheet (the **Telco Customer Churn** sample dataset, which IBM publishes for teaching) and explains the plan: call those at risk of cancelling and offer a discount. \"Each call with a discount costs $100. If the customer stays, the company avoids losing about $1,000. But only 3 in 10 accept. Whom do I call?\""),
  [p("**Categorias viram colunas.** Uma rede só multiplica números. \"Tipo de contrato\" tem três valores (mensal, um ano, dois anos): vira três colunas de 0 e 1, uma ligada por cliente. É o **one-hot**. Os valores possíveis saem do **treino**; um valor que só aparece depois vira tudo zero, em vez de quebrar o programa.",
     "**Categories become columns.** A network only multiplies numbers. \"Contract type\" has three values (monthly, one year, two years): it becomes three 0-or-1 columns, one switched on per customer. That is **one-hot**. The possible values come from **training**; a value that only shows up later becomes all zeros, instead of breaking the program."),
   p("**A acurácia mente quando a classe é rara.** Só 26% dos clientes saem. Um modelo que responde sempre \"fica\" acerta 74% e não serve para nada. Por isso se olham **precisão** (das ligações feitas, quantas eram de quem ia sair) e **recall** (de quem ia sair, quantos recebem a ligação).",
     "**Accuracy lies when the class is rare.** Only 26% of customers leave. A model that always answers \"stays\" is right 74% of the time and is useless. That is why we look at **precision** (of the calls made, how many went to someone who would leave) and **recall** (of those who would leave, how many get the call)."),
   p("**Exemplo resolvido: o limiar pelo dinheiro.** Ligar para um cliente com probabilidade p de sair rende, em média, p · 0,3 · 1.000 − 100. Vale a pena quando isso é positivo: p > 100 / 300 = **0,33**. Se a probabilidade do modelo for bem calibrada, o limiar certo é 0,33, e não 0,5. Mudou o custo da ligação, muda o limiar; o modelo continua o mesmo.",
     "**Worked example: the threshold by money.** Calling a customer with probability p of leaving yields, on average, p · 0.3 · 1,000 − 100. It is worth it when that is positive: p > 100 / 300 = **0.33**. If the model's probability is well calibrated, the right threshold is 0.33, not 0.5. Change the cost of the call and the threshold changes; the model stays the same."),
   p("Classes raras, limiares e custos também são assunto do Raccoon.ml, com árvores e regressão; aqui o foco é o que muda quando o modelo é uma rede: a perda ponderada e as probabilidades que saem do softmax.", "Rare classes, thresholds and costs are also covered in Raccoon.ml, with trees and regression; here the focus is on what changes when the model is a network: the weighted loss and the probabilities that come out of the softmax.")],
  [termo(L("One-hot", "One-hot"), L("Uma coluna de 0 ou 1 para cada valor possível de uma categoria.", "One 0-or-1 column for each possible value of a category.")),
   termo(L("Perda ponderada", "Weighted loss"), L("Cada exemplo pesa diferente na média: os da classe rara pesam mais, para a rede não ignorá-los.", "Each example weighs differently in the average: those from the rare class weigh more, so the network does not ignore them.")),
   termo(L("Churn", "Churn"), L("Cancelamento: o cliente que deixa o serviço num período.", "Cancellation: the customer who leaves the service within a period."))],
  [codigo(L("Do texto aos números", "From text to numbers"), '''
     def levels_of(idx):
         """«os valores possíveis de cada coluna categórica, vistos SÓ nos clientes idx|the possible values of each categorical column, seen ONLY in customers idx»"""
         return {c: sorted(set(data[c][idx])) for c in CATEGORICAL}

     def one_hot(col, levels):
         """col (n,) «de textos|of strings» -> (n, len(levels)); «valor desconhecido vira tudo zero|an unknown value becomes all zeros»"""
         return «=(np.asarray(col)[:, None] == np.array(levels)[None, :]).astype(float)=»

     def numeric(idx):
         # «TotalCharges vem vazio (nan) para quem acabou de chegar: tenure = 0, nada pago ainda|TotalCharges is empty (nan) for brand-new customers: tenure = 0, nothing paid yet»
         return np.stack([«=np.nan_to_num(data[c][idx], nan=0.0)=» for c in NUMERIC], axis=1)

     levels = «=levels_of(tr)=»
     N = numeric(tr)
     stats = (N.mean(axis=0), N.std(axis=0))

     def design(idx):
         parts = [one_hot(data[c][idx], levels[c]) for c in CATEGORICAL]
         return np.concatenate(parts + [(numeric(idx) - stats[0]) / stats[1]], axis=1)

     Xtr = design(tr)
     print("«colunas|columns»:", Xtr.shape[1], "  «contrato|contract»:", levels["Contract"])
     print("«primeiro cliente, contrato|first customer, contract»:", data["Contract"][tr[0]], "->", one_hot(data["Contract"][tr[:1]], levels["Contract"]))
     print("«TotalCharges vazios|empty TotalCharges»:", int(np.isnan(data["TotalCharges"]).sum()), "  nan «em Xtr|in Xtr»:", int(np.isnan(Xtr).sum()))
     ''',
     [("_oh()", L("`one_hot` deve pôr 1 na coluna do valor de cada linha e 0 nas outras, na ordem de `levels`.", "`one_hot` must put 1 in the column of each row's value and 0 in the others, in the order of `levels`.")),
      ("_desconhecido()", L("Um valor que não está em `levels` deve virar uma linha de zeros, sem erro.", "A value that is not in `levels` must become a row of zeros, without an error.")),
      ("not np.isnan(Xtr).any() and not np.isnan(design(te)).any()", L("Ainda há nan na matriz. Os TotalCharges vazios são de clientes novos: troque por 0 com `np.nan_to_num`.", "There is still nan in the matrix. The empty TotalCharges belong to new customers: replace them with 0 using `np.nan_to_num`.")),
      ("_do_treino()", L("Os valores possíveis precisam sair só do treino (`levels_of(tr)`), como a média e o desvio.", "The possible values must come from training only (`levels_of(tr)`), like the mean and deviation.")),
      ("Xtr.shape == (1200, 46)", L("A matriz de treino deveria ter 46 colunas: 43 de one-hot e 3 numéricas.", "The training matrix should have 46 columns: 43 one-hot and 3 numeric."))],
     L("Dezesseis colunas de texto viram 43 colunas de 0 e 1, mais 3 numéricas. Os 11 clientes com TotalCharges vazio são todos recém-chegados (tenure 0): o vazio não é erro de digitação, é \"ainda não pagou nada\", e zero conta essa história. Ler os dados antes de tratar é o que separa um zero certo de uma média que inventa dinheiro.",
       "Sixteen text columns become 43 0-or-1 columns, plus 3 numeric ones. The 11 customers with empty TotalCharges are all newcomers (tenure 0): the blank is not a typo, it means \"has not paid anything yet\", and zero tells that story. Reading the data before treating it is what separates a correct zero from an average that invents money."),
     [L("Compare a coluna (n, 1) com os níveis (1, k): o broadcasting dá (n, k) de True e False.", "Compare the column (n, 1) with the levels (1, k): broadcasting gives (n, k) of True and False."), L("(np.asarray(col)[:, None] == np.array(levels)[None, :]).astype(float)", "(np.asarray(col)[:, None] == np.array(levels)[None, :]).astype(float)"), L("np.nan_to_num(..., nan=0.0) e levels_of(tr).", "np.nan_to_num(..., nan=0.0) and levels_of(tr).")],
     licao=[p("Transforme a planilha numa matriz: one-hot nas categóricas, com os valores possíveis vistos no treino, e as numéricas padronizadas pelo treino. Antes, decida o que fazer com os TotalCharges vazios.", "Turn the spreadsheet into a matrix: one-hot on the categorical columns, with the possible values seen in training, and the numeric ones standardised by training. First, decide what to do with the empty TotalCharges.")],
     dados=["churn"], pronto=PRONTO_D, antes=BASE,
     prova='''
     def _oh(): return np.array_equal(one_hot(np.array(["b", "a", "b"]), ["a", "b", "c"]), [[0, 1, 0], [1, 0, 0], [0, 1, 0]])
     def _desconhecido(): return np.array_equal(one_hot(np.array(["z", "a"]), ["a", "b"]), [[0, 0], [1, 0]])
     def _do_treino(): return levels == levels_of(tr)
     ''', erradas=[("levels = levels_of(tr)", "levels = levels_of(np.arange(len(y)))\nlevels[\"Contract\"] = levels[\"Contract\"][:2]"), ("np.nan_to_num(data[c][idx], nan=0.0)", "data[c][idx]"), ("(np.asarray(col)[:, None] == np.array(levels)[None, :]).astype(float)", "np.array([[levels.index(v)] for v in col], float)")]),
   codigo(L("A acurácia que engana e a regra que ninguém bate fácil", "The misleading accuracy and the rule nobody beats easily"), '''
     def precision(pred, y):
         """«das ligações feitas (pred True), a fração que era de quem ia sair|of the calls made (pred True), the fraction that went to someone who would leave»"""
         return float(«=(pred & (y == 1)).sum() / max(1, pred.sum())=»)

     def recall(pred, y):
         """«de quem ia sair, a fração que recebeu a ligação|of those who would leave, the fraction that got the call»"""
         return float(«=(pred & (y == 1)).sum() / max(1, (y == 1).sum())=»)

     yv = y[va]
     never = np.zeros(len(va), bool)
     rule = «=data["Contract"][va] == "Month-to-month"=»      # «liga para todo contrato mensal|calls every monthly contract»
     model = fit(Model(Xtr.shape[1]), Xtr, y[tr])
     net = proba(model, Xva) >= 0.5
     for name, pred in (("«ninguém sai|nobody leaves»", never), ("«regra: contrato mensal|rule: monthly contract»", rule), ("«regressão logística, 0,5|logistic regression, 0.5»", net)):
         print(f"{name:30s} «acurácia|accuracy» {(pred == yv).mean():.1%}   «precisão|precision» {precision(pred, yv):.1%}   recall {recall(pred, yv):.1%}")
     ''',
     [("_prec()", L("A precisão divide os acertos (ligou e ia sair) pelo número de **ligações**, e não pelo de quem ia sair.", "Precision divides the hits (called and would leave) by the number of **calls**, not by the number of those who would leave.")),
      ("_rec()", L("O recall divide os acertos pelo número de clientes que **iam sair**.", "Recall divides the hits by the number of customers who **would leave**.")),
      ("_zero()", L("Sem nenhuma ligação, a precisão deve dar 0, sem divisão por zero: o `max(1, ...)` protege a conta.", "With no calls at all, precision must be 0, without dividing by zero: `max(1, ...)` protects the sum.")),
      ("_regra()", L("A regra liga para os clientes com contrato **Month-to-month** do conjunto de validação.", "The rule calls the customers with a **Month-to-month** contract in the validation set."))],
     L("\"Ninguém sai\" tem a melhor acurácia da tabela, ou perto disso, e recall zero. A regra do contrato mensal pega quase todos que saem, com precisão baixa: liga para muita gente que ficaria. O modelo fica no meio, e a pergunta \"qual é melhor?\" não tem resposta sem saber quanto custa cada ligação e cada cliente perdido. É o que a etapa 4 resolve.",
       "\"Nobody leaves\" has the best accuracy in the table, or close to it, and zero recall. The monthly-contract rule catches almost everyone who leaves, with low precision: it calls many people who would stay. The model sits in between, and the question \"which is better?\" has no answer without knowing what each call and each lost customer cost. That is what stage 4 settles."),
     [L("pred & (y == 1) marca quem recebeu ligação e ia sair.", "pred & (y == 1) marks whoever got a call and would leave."), L("Precisão: dividir por pred.sum(). Recall: dividir por (y == 1).sum().", "Precision: divide by pred.sum(). Recall: divide by (y == 1).sum()."), L("data[\"Contract\"][va] == \"Month-to-month\"", "data[\"Contract\"][va] == \"Month-to-month\"")],
     licao=[p("Antes de qualquer rede, duas linhas de base: não ligar para ninguém e ligar para todo cliente com contrato mensal. Escreva precisão e recall e compare com uma regressão logística no limiar 0,5.", "Before any network, two baselines: call nobody, and call every customer with a monthly contract. Write precision and recall and compare with a logistic regression at the 0.5 threshold.")],
     dados=["churn"], pronto=_mais(PRONTO_D, PRONTO_M), antes=BASE + PREPARO + TREINO,
     prova='''
     _p, _t = np.array([True, True, True, False, True]), np.array([1, 0, 0, 1, 0])
     def _prec(): return np.isclose(precision(_p, _t), 1 / 4)
     def _rec(): return np.isclose(recall(_p, _t), 1 / 2) and np.isclose(recall(np.array([True, False, False]), np.array([1, 1, 0])), .5)
     def _zero(): return precision(np.zeros(4, bool), np.array([1, 0, 1, 0])) == 0
     def _regra(): return np.array_equal(rule, data["Contract"][va] == "Month-to-month")
     ''', erradas=[("(pred & (y == 1)).sum() / max(1, pred.sum())", "(pred & (y == 1)).sum() / max(1, (y == 1).sum())"), ("data[\"Contract\"][va] == \"Month-to-month\"", "data[\"Contract\"][tr] == \"Month-to-month\""), ("(pred & (y == 1)).sum() / max(1, (y == 1).sum())", "(pred == y).mean()")]),
   codigo(L("A perda ponderada", "The weighted loss"), '''
     def weighted_ce(logits, y, w1):
         """«entropia cruzada em que cada cliente que sai pesa w1 e cada um que fica pesa 1; média ponderada|cross-entropy in which each customer who leaves weighs w1 and each who stays weighs 1; weighted mean»"""
         p = logits.softmax()                                  # (B, 2)
         right = (p * np.eye(2)[y]).sum(axis=1)                # «a probabilidade da classe certa|the probability of the right class»
         wt = «=np.where(y == 1, w1, 1.0)=»
         return «=-(right.log() * wt).sum() * (1 / wt.sum())=»

     def fit(m, X, y, epochs=30, lr=0.01, w1=1.0, seed=0):
         r, opt = np.random.default_rng(seed), AdamW(m.params, lr=lr, weight_decay=.01)
         for _ in range(epochs):
             o = r.permutation(len(X))
             for i in range(0, len(X), 64):
                 j = o[i:i + 64]
                 loss = weighted_ce(m(X[j]), y[j], w1)
                 opt.zero_grad(); loss.backward(); opt.step()
         return m

     w = (y[tr] == 0).sum() / (y[tr] == 1).sum()          # «quantos ficam para cada um que sai|how many stay for each one who leaves»
     for name, w1 in (("«sem peso|unweighted»", 1.0), (f"«peso {w:.1f}|weight {w:.1f}»", w)):
         pred = proba(fit(Model(Xtr.shape[1]), Xtr, y[tr], w1=w1), Xva) >= 0.5
         print(f"{name:12s} «precisão|precision» {precision(pred, y[va]):.1%}   recall {recall(pred, y[va]):.1%}   «ligações|calls» {pred.sum()}")
     ''',
     [("_igual()", L("Com w1 = 1, a perda deveria ser igual à entropia cruzada comum. Confira o sinal e a média ponderada: soma de (log · peso) dividida pela soma dos pesos.", "With w1 = 1, the loss should equal plain cross-entropy. Check the sign and the weighted mean: sum of (log · weight) divided by the sum of weights.")),
      ("_peso()", L("Com w1 = 3, um cliente que sai deve contar três vezes: compare com a mesma conta feita à mão.", "With w1 = 3, a customer who leaves must count three times: compare with the same sum done by hand.")),
      ("_grad()", L("O gradiente não chega aos logits. Escreva a conta com operações de Tensor; os pesos podem ser um array comum.", "The gradient does not reach the logits. Write the computation with Tensor operations; the weights can be a plain array.")),
      ("_sobe()", L("Com peso maior para quem sai, o recall no limiar 0,5 deveria subir bastante.", "With a larger weight for those who leave, recall at the 0.5 threshold should rise a lot."))],
     L("Pesar quem sai por 2,8 é quase o mesmo que ter 2,8 vezes mais exemplos dessa classe: a rede passa a errar \"para cima\", liga para mais gente, o recall sobe e a precisão cai. Repare que isso desloca as probabilidades: com peso, 0,5 já não quer dizer 50% de chance. Peso na perda e mudança de limiar são duas alavancas para o mesmo lugar; quando o custo é conhecido, mexer só no limiar costuma ser mais limpo, porque mantém as probabilidades honestas.",
       "Weighting those who leave by 2.8 is almost the same as having 2.8 times more examples of that class: the network starts erring \"upwards\", calls more people, recall rises and precision falls. Notice that this shifts the probabilities: with weights, 0.5 no longer means a 50% chance. Loss weights and threshold changes are two levers to the same place; when the cost is known, moving only the threshold is usually cleaner, because it keeps the probabilities honest."),
     [L("np.where(y == 1, w1, 1.0) dá o peso de cada cliente.", "np.where(y == 1, w1, 1.0) gives each customer's weight."), L("A média ponderada é Σ(peso · −log p) / Σ peso.", "The weighted mean is Σ(weight · −log p) / Σ weight."), L("-(right.log() * wt).sum() * (1 / wt.sum())", "-(right.log() * wt).sum() * (1 / wt.sum())")],
     licao=[p("Escreva a entropia cruzada ponderada e treine duas regressões logísticas: sem peso e com o peso que equilibra as classes (quantos ficam para cada um que sai).", "Write the weighted cross-entropy and train two logistic regressions: unweighted and with the weight that balances the classes (how many stay for each one who leaves).")],
     dados=["churn"], pronto=_mais(PRONTO_D, PRONTO_M), antes=BASE + PREPARO,
     prova='''
     _z = np.random.default_rng(2).normal(size=(6, 2)); _c = np.array([0, 1, 1, 0, 1, 0])
     def _igual(): return np.isclose(weighted_ce(Tensor(_z), _c, 1.0).item(), cross_entropy(Tensor(_z), _c).item())
     def _peso():
         lp = _z - np.log(np.exp(_z).sum(axis=1, keepdims=True)); v = -lp[np.arange(6), _c]; w = np.where(_c == 1, 3., 1.)
         return np.isclose(weighted_ce(Tensor(_z), _c, 3.0).item(), (v * w).sum() / w.sum())
     def _grad(): t = Tensor(_z.copy(), True); weighted_ce(t, _c, 2.0).backward(); return t.grad is not None and np.abs(t.grad).sum() > 0
     def _sobe():
         a = proba(fit(Model(Xtr.shape[1]), Xtr, y[tr], w1=1.0, epochs=15), Xva) >= .5; b = proba(fit(Model(Xtr.shape[1]), Xtr, y[tr], w1=2.8, epochs=15), Xva) >= .5
         return recall(b, y[va]) > recall(a, y[va]) + .1
     ''', erradas=[("np.where(y == 1, w1, 1.0)", "np.where(y == 1, 1.0, w1)"), ("-(right.log() * wt).sum() * (1 / wt.sum())", "-(right.log() * wt).mean()"), ("-(right.log() * wt).sum() * (1 / wt.sum())", "(right.log() * wt).sum() * (1 / wt.sum())")]),
   codigo(L("O limiar que dá lucro", "The threshold that makes money"), '''
     def profit(p, y, t, offer=100, accept=0.3, value=1000):
         """«ligar para quem tem p ≥ t: cada ligação custa offer; cada cliente que ia sair e recebe a ligação fica com chance accept e vale value|call those with p ≥ t: each call costs offer; each customer who would leave and gets the call stays with chance accept and is worth value»"""
         call = p >= t
         return float(«=(call & (y == 1)).sum() * accept * value - call.sum() * offer=»)

     def best_threshold(p, y, **cost):
         grid = np.linspace(0.02, 0.98, 49)
         gains = [profit(p, y, t, **cost) for t in grid]
         return float(grid[«=int(np.argmax(gains))=»])

     model = fit(Model(Xtr.shape[1]), Xtr, y[tr])
     pv, pt = proba(model, Xva), proba(model, Xte)
     t = best_threshold(«=pv, y[va]=»)                     # «escolhido na validação|chosen on validation»
     rule = data["Contract"][te] == "Month-to-month"
     print(f"«limiar escolhido|chosen threshold» {t:.2f}   («a conta do guia dá|the guide's sum gives» {100 / 300:.2f})")
     print("«lucro no teste|profit on the test»:")
     for name, value in (("«ninguém|nobody»", 0.0), ("«todos|everyone»", profit(pt, y[te], 0.0)), ("«regra do contrato|contract rule»", profit(rule.astype(float), y[te], 0.5)),
                         ("«modelo, 0,5|model, 0.5»", profit(pt, y[te], 0.5)), (f"«modelo, {t:.2f}|model, {t:.2f}»", profit(pt, y[te], t))):
         print(f"  {name:22s} R$ {value:>8,.0f}")
     ''',
     [("_lucro()", L("O lucro é (ligou e ia sair) · aceita · valor − (ligações) · custo. Confira com 2 acertos em 3 ligações: 2 · 0,3 · 1.000 − 3 · 100 = 300.", "The profit is (called and would leave) · accept · value − (calls) · cost. Check with 2 hits out of 3 calls: 2 · 0.3 · 1,000 − 3 · 100 = 300.")),
      ("_melhor()", L("`best_threshold` deve devolver o limiar da grade com o **maior** lucro.", "`best_threshold` must return the grid threshold with the **largest** profit.")),
      ("_validacao()", L("O limiar precisa ser escolhido com a validação (`pv`, `y[va]`), e não com o teste.", "The threshold must be chosen on validation (`pv`, `y[va]`), not on the test.")),
      ("_custo()", L("Com a ligação mais cara (offer = 200), o melhor limiar deveria subir. Passe o custo adiante em `best_threshold`.", "With a more expensive call (offer = 200), the best threshold should rise. Pass the cost along in `best_threshold`."))],
     L("O limiar escolhido na validação fica perto dos 0,33 que a conta do guia previa, e no teste ele rende mais que o 0,5, que a regra do contrato e muito mais que ligar para todos, que dá prejuízo. O modelo é o mesmo nas duas últimas linhas: quem mudou foi a decisão. Se a ligação custar R$ 200, o limiar sobe para perto de 0,67, sem treinar nada de novo.",
       "The threshold chosen on validation sits near the 0.33 the guide's sum predicted, and on the test it earns more than 0.5, than the contract rule and much more than calling everyone, which loses money. The model is the same in the last two rows: what changed was the decision. If the call costs $200, the threshold rises to around 0.67, without training anything new."),
     [L("(call & (y == 1)).sum() são os clientes que iam sair e receberam a ligação.", "(call & (y == 1)).sum() are the customers who would leave and got the call."), L("np.argmax devolve a posição do maior.", "np.argmax returns the position of the largest."), L("best_threshold(pv, y[va]): a validação.", "best_threshold(pv, y[va]): validation.")],
     licao=[p("Escreva o lucro de uma política de ligações e escolha, na validação, o limiar que dá mais lucro. Compare no teste com ninguém, todos, a regra do contrato e o limiar 0,5.", "Write the profit of a calling policy and choose, on validation, the threshold that earns the most. Compare on the test with nobody, everyone, the contract rule and the 0.5 threshold.")],
     dados=["churn"], pronto=_mais(PRONTO_D, PRONTO_M), antes=BASE + PREPARO + TREINO,
     prova='''
     def _lucro(): return np.isclose(profit(np.array([.9, .8, .7, .1]), np.array([1, 0, 1, 1]), .5), 300) and np.isclose(profit(np.array([.9, .2]), np.array([1, 1]), .5, offer=50, accept=.5, value=400), 150)
     def _melhor():
         p = np.linspace(0, 1, 101); q = (p > .6).astype(int); return abs(best_threshold(p, q) - .62) < .021
     def _validacao(): return np.isclose(t, best_threshold(pv, y[va]))
     def _custo(): return best_threshold(pv, y[va], offer=200) > best_threshold(pv, y[va], offer=100)
     ''', erradas=[("(call & (y == 1)).sum() * accept * value - call.sum() * offer", "(call & (y == 1)).sum() * accept * value"), ("int(np.argmax(gains))", "int(np.argmin(gains))"), ("t = best_threshold(pv, y[va])", "t = best_threshold(pt, y[te])"), ("gains = [profit(p, y, t, **cost) for t in grid]", "gains = [profit(p, y, t) for t in grid]")]),
   escolha(L("O modelo mostra que clientes de fibra óptica com contrato mensal saem muito mais. Um diretor propõe parar de vender fibra no plano mensal. O que você responde?", "The model shows that fibre customers on a monthly contract leave much more often. A director proposes to stop selling fibre on the monthly plan. What do you answer?"),
     [(L("Que é uma boa ideia: o modelo encontrou a causa do cancelamento, e retirar a causa reduz o churn na mesma proporção que a diferença de probabilidade", "That it is a good idea: the model found the cause of cancellation, and removing the cause reduces churn in the same proportion as the probability difference"), False, L("O modelo mede associação nos dados de hoje, não o efeito de mudar o produto. Quem pega fibra no mensal pode ser quem já pretende trocar de operadora.", "The model measures association in today's data, not the effect of changing the product. Those who take fibre monthly may be the ones who already plan to switch providers.")),
      (L("Que o modelo prevê quem sai, mas não diz o que acontece se o produto mudar; antes, um teste controlado com parte dos clientes", "That the model predicts who leaves, but not what happens if the product changes; first, a controlled test with some of the customers"), True, L("Prever e intervir são perguntas diferentes. Para saber o efeito de uma mudança (ou de uma ligação com desconto), mede-se num experimento, ou com modelos de uplift treinados nele.", "Predicting and intervening are different questions. To know the effect of a change (or of a discount call), you measure it in an experiment, or with uplift models trained on one.")),
      (L("Que primeiro é preciso trocar a regressão logística por uma rede mais funda, porque só um modelo mais preciso pode confirmar se a fibra é a culpada", "That logistic regression must first be replaced by a deeper network, because only a more accurate model can confirm whether fibre is to blame"), False, L("Mais acerto não transforma correlação em causa. Uma rede mais funda prevê melhor e responde a mesma pergunta.", "More accuracy does not turn correlation into cause. A deeper network predicts better and answers the same question."))],
     L("Um modelo de churn decide **quem** recebe a ligação. **O que** muda o comportamento do cliente só um experimento mostra. Até a própria ligação tem efeito: há clientes que cancelam porque foram lembrados de que podiam.", "A churn model decides **who** gets the call. Only an experiment shows **what** changes customer behaviour. Even the call itself has an effect: some customers cancel because they were reminded that they could."),
     [L("O modelo aprendeu com dados em que alguém mudou o produto de propósito?", "Did the model learn from data in which someone changed the product on purpose?"), L("Prever o futuro e mudar o futuro são a mesma pergunta?", "Are predicting the future and changing the future the same question?")]),
   codigo(L("Sozinho: a política de ligações", "On your own: the calling policy"), '''
     def build_policy(offer=100, accept=0.3, value=1000, seed=0):
         """«treina com tr, escolhe com va e devolve decide(idx) -> array booleano: ligar ou não para cada cliente idx|trains on tr, chooses on va and returns decide(idx) -> boolean array: call or not for each customer idx»"""
         #+ ___
         #+ return ___
         m = fit(Model(Xtr.shape[1], seed=seed), Xtr, y[tr], seed=seed)  #!
         pv = proba(m, Xva)  #!
         grid = np.linspace(0.02, 0.98, 49)  #!
         gains = [(((pv >= t) & (y[va] == 1)).sum() * accept * value - (pv >= t).sum() * offer) for t in grid]  #!
         t = grid[int(np.argmax(gains))]  #!
         return lambda idx: proba(m, design(idx)) >= t  #!

     def money(call, idx, offer=100, accept=0.3, value=1000):
         return float((call & (y[idx] == 1)).sum() * accept * value - call.sum() * offer)

     decide = build_policy()
     rule = data["Contract"][te] == "Month-to-month"
     print(f"«lucro no teste|profit on the test»: «sua política|your policy» R$ {money(decide(te), te):,.0f}   «regra|rule» R$ {money(rule, te):,.0f}   «ligações|calls» {decide(te).sum()}")
     d2 = build_policy(offer=250)
     print(f"«com ligação a R$ 250|with a $250 call»: R$ {money(d2(te), te, offer=250):,.0f}   «regra|rule» R$ {money(rule, te, offer=250):,.0f}   «ligações|calls» {d2(te).sum()}")
     ''',
     [("_forma()", L("`build_policy()` deve devolver uma função que, para uma lista de clientes, devolve um array booleano do mesmo tamanho.", "`build_policy()` must return a function that, for a list of customers, returns a boolean array of the same length.")),
      ("_sem_teste()", L("A política usou rótulos do teste, ao ser montada ou ao decidir. Ela só pode olhar `y[tr]` e `y[va]`.", "The policy used test labels, while being built or while deciding. It may only look at `y[tr]` and `y[va]`.")),
      ("money(decide(te), te) >= money(rule, te) + 500", L("A sua política não ganha da regra do contrato por pelo menos R$ 500 no teste. O limiar precisa sair do lucro na validação.", "Your policy does not beat the contract rule by at least $500 on the test. The threshold must come from profit on validation.")),
      ("_caro()", L("Com a ligação a R$ 250, a política precisa ligar para no máximo um terço das pessoas de antes e perder no máximo R$ 1.500 no teste (perto do limiar certo, cada ligação quase empata), enquanto a regra perde mais de R$ 10.000. Passe os custos adiante até a escolha do limiar.", "With the call at $250, the policy must call at most a third of the people it called before and lose at most $1,500 on the test (near the right threshold, each call almost breaks even), while the rule loses more than $10,000. Pass the costs along to the choice of threshold.")),
      ("_semente()", L("Com outra semente, a política perdeu para a regra do contrato. A margem varia com a semente, mas perder para a regra indica que o limiar não saiu do lucro.", "With another seed, the policy lost to the contract rule. The margin varies with the seed, but losing to the rule means the threshold did not come from profit."))],
     L("A mesma planilha, dois preços de ligação, duas políticas diferentes, e nenhum modelo novo. A R$ 250, ligar só compensa se p · 0,3 · 1.000 > 250, isto é, p acima de 0,83; quase ninguém chega lá, e a melhor política é praticamente não ligar, o que já é melhor que os R$ 23.800 de prejuízo da regra. É assim que churn funciona no trabalho: o modelo entrega probabilidades, o negócio entrega custos, e a política junta os dois. Repare também que a margem sobre a regra muda com a semente (de quase zero a mais de R$ 2.000 nas sementes que testamos): com 400 clientes na validação, o limiar escolhido balança. Por isso se repete o experimento antes de prometer um número. Duas ressalvas para o relatório: os 30% de aceite e os R$ 1.000 são suposições da gerente, e o lucro depende delas tanto quanto do modelo; e esta é uma base de exemplo, feita para ensino, que não representa os clientes de nenhuma operadora real.",
       "The same spreadsheet, two call prices, two different policies, and no new model. At $250, calling only pays off if p · 0.3 · 1,000 > 250, that is, p above 0.83; almost nobody gets there, and the best policy is practically not to call, which already beats the rule's $23,800 loss. That is how churn works at work: the model delivers probabilities, the business delivers costs, and the policy combines the two. Notice too that the margin over the rule changes with the seed (from almost zero to over $2,000 in the seeds we tried): with 400 customers in validation, the chosen threshold wobbles. That is why you repeat the experiment before promising a number. Two caveats for the report: the 30% acceptance and the $1,000 are the manager's assumptions, and the profit depends on them as much as on the model; and this is a sample dataset, made for teaching, that does not represent the customers of any real company."),
     [L("Treine com Xtr; escolha o limiar pelo lucro em Xva; devolva uma função que aplica o modelo e o limiar.", "Train on Xtr; choose the threshold by profit on Xva; return a function that applies the model and the threshold."), L("Os custos são parâmetros: o limiar muda com eles.", "The costs are parameters: the threshold changes with them."), L("lambda idx: proba(m, design(idx)) >= t", "lambda idx: proba(m, design(idx)) >= t")],
     licao=[p("Junte tudo numa função que recebe os custos e devolve a decisão para qualquer lista de clientes. O que se cobra: não olhar o teste, ganhar da regra do contrato por pelo menos R$ 500 no teste, adaptar-se quando a ligação fica cara (ligar para bem menos gente, sem prejuízo grande) e não perder para a regra com outra semente.", "Put everything into a function that receives the costs and returns the decision for any list of customers. What is required: do not look at the test, beat the contract rule by at least $500 on the test, adapt when the call gets expensive (call far fewer people, with no big loss) and not lose to the rule with another seed.")],
     dados=["churn"], pronto=_mais(PRONTO_D, _mais(PRONTO_M, L(" E `design(idx)`, que codifica qualquer lista de clientes.", " And `design(idx)`, which encodes any list of customers."))), sozinho=True, antes=BASE + PREPARO + TREINO + '''
_y0 = y
_toques = []
class _Vigia:
    def __getitem__(self, i):
        a = np.asarray(i).reshape(-1) if not isinstance(i, slice) else np.arange(len(_y0))[i]
        _toques.append(a); return _y0[i]
    def __len__(self): return len(_y0)
    def __eq__(self, o): _toques.append(np.arange(len(_y0))); return _y0 == o
    def sum(self, *a, **k): _toques.append(np.arange(len(_y0))); return _y0.sum(*a, **k)
''',
     prova='''
     def _forma():
         c = decide(te[:7]); return np.asarray(c).dtype == bool and np.shape(c) == (7,)
     def _sem_teste():
         global y
         y = _Vigia(); _toques.clear()
         try: build_policy(seed=2)(te)  # a vigia fica ligada também quando a política decide
         finally: y = _y0
         return not any(np.isin(a, te).any() for a in _toques if a.dtype.kind in "iu")
     def _caro(): c = d2(te); return c.sum() <= decide(te).sum() / 3 and money(c, te, offer=250) >= -1500 and money(rule, te, offer=250) < -10000
     def _semente():
         try: d = build_policy(seed=1)
         except TypeError: d = build_policy()
         return money(d(te), te) >= money(rule, te)
     ''', erradas=[("t = grid[int(np.argmax(gains))]", "t = 0.5"), ("gains = [(((pv >= t) & (y[va] == 1)).sum() * accept", "gains = [(((proba(m, Xte) >= t) & (y[te] == 1)).sum() * accept"), ("gains = [(((pv >= t) & (y[va] == 1)).sum() * accept * value - (pv >= t).sum() * offer) for t in grid]", "gains = [(((pv >= t) & (y[va] == 1)).sum() * 0.3 * 1000 - (pv >= t).sum() * 100) for t in grid]")])],
  L("Categorias viram **one-hot** com os valores do treino; com classe rara, a acurácia engana: olhe precisão e recall. O limiar sai do **custo**: ligar vale a pena quando p · aceite · valor > custo.", "Categories become **one-hot** with training's values; with a rare class, accuracy misleads: look at precision and recall. The threshold comes from **cost**: calling pays off when p · acceptance · value > cost."),
  [L("No trabalho, modelos de churn alimentam campanhas de retenção em telecom, bancos e assinaturas. O que separa um bom projeto é a conversa com o negócio sobre custos e a medição do efeito real da campanha, com grupo de controle.", "At work, churn models feed retention campaigns in telecoms, banks and subscriptions. What sets a good project apart is the conversation with the business about costs and measuring the campaign's real effect, with a control group."),
   L("Limites: base de exemplo da IBM, sem datas (não dá para validar no tempo, como se faria na vida real), com 2.000 dos 7.043 clientes sorteados para caber no navegador. Licença Apache-2.0 (repositório IBM/telco-customer-churn-on-icp4d).", "Limits: IBM sample dataset, without dates (you cannot validate over time, as you would in real life), with 2,000 of the 7,043 customers drawn to fit in the browser. Apache-2.0 licence (IBM/telco-customer-churn-on-icp4d repository).")],
  ["https://github.com/IBM/telco-customer-churn-on-icp4d", "https://scikit-learn.org/stable/modules/classification_threshold.html", "https://developers.google.com/machine-learning/crash-course/classification/thresholding"])
