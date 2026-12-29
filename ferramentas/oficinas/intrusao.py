"""Oficina 21 (mundo 16): caso real, o KDD Cup 1999. Detecção de intrusão com autoencoder treinado só no tráfego normal:
o erro de reconstrução vira alarme, o limiar sai de um percentil do normal e a conta se faz por tipo de ataque."""
from oficinas.base import *  # noqa: F403

BASE = '''
import synapse
from synapse import Tensor, param, AdamW, no_grad
data = kddcup()
y = data["label"]
CAT = ("protocol_type", "service", "flag")
NUM = [k for k in data if k not in CAT + ("label",)]
_o = np.random.default_rng(0).permutation(np.flatnonzero(y == "normal"))
tr, va, te_normal = _o[:350], _o[350:500], _o[500:]
attacks = np.flatnonzero(y != "normal")
te = np.concatenate([te_normal, attacks])
'''

PREPARO = '''
def raw(idx): return np.stack([data[k][idx] if k.endswith("_rate") else np.log1p(data[k][idx]) for k in NUM], axis=1)
def fit_scaler(R):
    lo = R.min(axis=0); span = R.max(axis=0) - lo; span[span == 0] = 1
    return lo, span
def one_hot(values, categories): return (np.asarray(values)[:, None] == np.array(categories)[None, :]).astype(float)
def make_encoder(idx): return {"scale": fit_scaler(raw(idx)), "cats": {c: sorted(set(data[c][idx])) for c in CAT}}
def design(idx, enc):
    lo, span = enc["scale"]
    return np.concatenate([(raw(idx) - lo) / span] + [one_hot(data[c][idx], enc["cats"][c]) for c in CAT], axis=1)
enc = make_encoder(tr)
Xtr = design(tr, enc)
'''

AE = '''
class AE:
    """d -> 16 -> 4 -> 16 -> d, tanh"""
    def __init__(self, d, h=16, k=4, seed=0):
        r = np.random.default_rng(seed)
        self.params = [param((d, h), rng=r), Tensor(np.zeros(h), True), param((h, k), rng=r), Tensor(np.zeros(k), True),
                       param((k, h), rng=r), Tensor(np.zeros(h), True), param((h, d), rng=r), Tensor(np.zeros(d), True)]
    def __call__(self, x):
        W1, b1, W2, b2, W3, b3, W4, b4 = self.params
        z = (Tensor(x) @ W1 + b1).tanh() @ W2 + b2
        return (z @ W3 + b3).tanh() @ W4 + b4
'''

FIT = '''
def fit(model, X, epochs=60, lr=0.01, seed=0):
    r, opt = np.random.default_rng(seed), AdamW(model.params, lr=lr, weight_decay=0)
    for _ in range(epochs):
        o = r.permutation(len(X))
        for i in range(0, len(X), 50):
            j = o[i:i + 50]; d = model(X[j]) - Tensor(X[j]); l = (d * d).mean(); opt.zero_grad(); l.backward(); opt.step()
    return model
'''

ERR = '''
def errors(model, X):
    with no_grad(): return ((model(X).data - X) ** 2).mean(axis=1)
'''

TREINADO = '''
model = fit(AE(Xtr.shape[1]), Xtr)
'''

PCA = '''
def pca_errors(Xfit, X, k=4):
    mu = Xfit.mean(axis=0); V = np.linalg.svd(Xfit - mu, full_matrices=False)[2][:k].T
    D = X - mu
    return ((D - D @ V @ V.T) ** 2).mean(axis=1)
'''

PRONTO = L("`data`: dicionário coluna → array com 1.140 conexões (texto em `protocol_type`, `service`, `flag` e `label`; número no resto); `y`: o rótulo (`normal` ou o nome do ataque); `CAT` e `NUM`: os nomes das colunas; `tr`, `va`, `te_normal`: índices de conexões **normais** para treino, validação e teste; `attacks`: os índices de todos os ataques; `te = te_normal + attacks`.",
           "`data`: dict column → array with 1,140 connections (text in `protocol_type`, `service`, `flag` and `label`; numbers in the rest); `y`: the label (`normal` or the attack's name); `CAT` and `NUM`: the column names; `tr`, `va`, `te_normal`: indices of **normal** connections for training, validation and test; `attacks`: the indices of every attack; `te = te_normal + attacks`.")
PRONTO_P = L(" Também `raw(idx)`, `fit_scaler(R)`, `one_hot(values, categories)`, `make_encoder(idx)` e `design(idx, enc)`, da etapa 1, e `enc` e `Xtr` já prontos.",
             " Also `raw(idx)`, `fit_scaler(R)`, `one_hot(values, categories)`, `make_encoder(idx)` and `design(idx, enc)`, from stage 1, and `enc` and `Xtr` ready.")
PRONTO_A = L(" E `AE(d)`, `fit(model, X, epochs, lr, seed)` e `errors(model, X)`, da etapa 2.", " And `AE(d)`, `fit(model, X, epochs, lr, seed)` and `errors(model, X)`, from stage 2.")


def _mais(a, b):
    return {k: a[k] + b[k] for k in a}


O = oficina("intrusao", 16, "sentinela", L("Detecção de intrusão com autoencoder", "Intrusion detection with an autoencoder"),
  L("Um caso real com o KDD Cup 1999: treinar um autoencoder só com tráfego normal, usar o erro de reconstrução como alarme, escolher o limiar pelo alarme falso e medir o recall de cada tipo de ataque.", "A real case with KDD Cup 1999: train an autoencoder on normal traffic only, use the reconstruction error as an alarm, choose the threshold by the false alarm rate and measure the recall of each attack type."),
  "axolotl", 80,
  L("Em 1998, o laboratório Lincoln, do MIT, montou uma rede que imitava a de uma base militar americana e, durante nove semanas, gerou tráfego de gente trabalhando no meio de ataques encenados: inundações que derrubam servidores, varreduras de portas, tentativas de senha. Cada conexão virou uma linha com 41 medidas, e a base foi a competição KDD Cup de 1999. O Axolotl abre o arquivo: \"Os ataques de amanhã não estão nesta tabela. Então a ideia é aprender bem o que é **normal** e desconfiar do resto.\"",
    "In 1998, MIT's Lincoln Laboratory built a network that imitated a US military base's and, for nine weeks, generated traffic of people working in the middle of staged attacks: floods that bring servers down, port scans, password guessing. Each connection became a row with 41 measurements, and the dataset became the 1999 KDD Cup competition. Axolotl opens the file: \"Tomorrow's attacks are not in this table. So the idea is to learn well what is **normal** and distrust the rest.\""),
  [p("**Por que um autoencoder.** Um classificador aprende as classes que viu. Um autoencoder com gargalo, treinado só no tráfego normal, aprende a refazer o normal; uma conexão que ele não sabe refazer, de qualquer tipo, tem erro de reconstrução alto. É o mesmo truque da fábrica de placas da oficina dos autoencoders denoising, agora com uma tabela de rede.",
     "**Why an autoencoder.** A classifier learns the classes it has seen. A bottleneck autoencoder trained on normal traffic only learns to rebuild normal traffic; a connection it cannot rebuild, of any kind, has a high reconstruction error. It is the same trick as the circuit-board factory from the denoising autoencoders workshop, now with a network table."),
   p("**As escalas.** Os bytes enviados vão de 0 a milhões, e as taxas, de 0 a 1. Bytes e contagens passam por log(1 + x), e depois cada coluna é levada para 0 a 1 com o **mínimo e o máximo do tráfego normal de treino**. Um ataque pode cair fora dessa faixa, e é bom que caia: é exatamente o que o alarme deve notar.",
     "**The scales.** Bytes sent go from 0 to millions, and rates from 0 to 1. Bytes and counts go through log(1 + x), and then each column is brought to 0 to 1 with the **minimum and maximum of normal training traffic**. An attack can land outside that range, and it is good that it does: that is exactly what the alarm should notice."),
   aviso("Padronizar com média e desvio parece igual, mas aqui atrapalha: colunas quase sempre zero no normal, como `root_shell`, têm desvio minúsculo, e a única conexão normal com valor 1 vira um número enorme. O limiar sobe para acomodá-la, e ataques inteiros passam por baixo. Medimos: com a padronização, o alarme pegou 0% do smurf e 62% dos ataques; com mínimo e máximo, 100% do smurf e 86% dos ataques.",
         "Standardising with mean and deviation looks the same, but here it gets in the way: columns that are almost always zero in normal traffic, like `root_shell`, have a tiny deviation, and the single normal connection with value 1 becomes a huge number. The threshold rises to accommodate it, and whole attacks slip under it. We measured it: with standardisation, the alarm caught 0% of smurf and 62% of attacks; with minimum and maximum, 100% of smurf and 86% of attacks."),
   p("**Exemplo resolvido do limiar.** Com 150 conexões normais na validação, o percentil 98 do erro deixa 3 delas acima da linha. Espera-se então uns 2% de alarmes falsos em tráfego normal novo. Numa rede com 1 milhão de conexões por dia, isso são 20 mil alarmes falsos: o percentil é uma decisão de quantas pessoas vão olhar alarmes, não um detalhe técnico.",
     "**Worked example of the threshold.** With 150 normal connections in validation, the 98th percentile of the error leaves 3 of them above the line. So you expect about 2% false alarms on new normal traffic. On a network with 1 million connections a day, that is 20,000 false alarms: the percentile is a decision about how many people will look at alarms, not a technical detail."),
   p("Segurança de redes de verdade (regras, assinaturas, resposta a incidente) é assunto do Mantis.sec, e Isolation Forest e outros detectores clássicos estão no Raccoon.ml. Aqui o foco é o que a rede neural traz: aprender o normal sem rótulo de ataque.",
     "Real network security (rules, signatures, incident response) is Mantis.sec's subject, and Isolation Forest and other classic detectors are in Raccoon.ml. Here the focus is what the neural network brings: learning normal traffic without attack labels.")],
  [termo(L("Detecção de anomalia", "Anomaly detection"), L("Aprender como é o comum e marcar o que foge dele, sem precisar de exemplos de cada tipo de problema.", "Learning what is common and flagging what departs from it, without needing examples of each kind of problem.")),
   termo(L("Erro de reconstrução", "Reconstruction error"), L("A distância entre a entrada e o que o autoencoder devolve. Baixo para o que ele aprendeu, alto para o resto.", "The distance between the input and what the autoencoder returns. Low for what it learned, high for the rest.")),
   termo(L("Taxa de alarme falso", "False alarm rate"), L("A fração das conexões normais que disparam o alarme. É quem decide se a equipe vai confiar no sistema.", "The fraction of normal connections that set off the alarm. It decides whether the team will trust the system.")),
   termo(L("Taxa-base", "Base rate"), L("Quão comum é o evento procurado. Quando ataques são raros, até um alarme falso pequeno domina os alarmes.", "How common the event you look for is. When attacks are rare, even a small false alarm rate dominates the alarms."))],
  [codigo(L("Preparar o tráfego com as réguas do normal", "Preparing the traffic with normal traffic's rulers"), '''
     def raw(idx):
         """«bytes e contagens em escala log; taxas como estão|bytes and counts on a log scale; rates as they are»"""
         return np.stack([data[k][idx] if k.endswith("_rate") else «=np.log1p(data[k][idx])=» for k in NUM], axis=1)

     def fit_scaler(R):
         """«mínimo e amplitude de cada coluna|minimum and range of each column»"""
         lo = R.min(axis=0)
         span = «=R.max(axis=0) - lo=»
         span[span == 0] = 1          # «coluna constante no normal: fica em zero|constant column in normal traffic: stays at zero»
         return lo, span

     def one_hot(values, categories):
         """«uma coluna por categoria vista no treino; categoria nova vira só zeros|one column per category seen in training; a new category becomes all zeros»"""
         return «=(np.asarray(values)[:, None] == np.array(categories)[None, :]).astype(float)=»

     def make_encoder(idx):
         return {"scale": «=fit_scaler(raw(idx))=», "cats": {c: sorted(set(data[c][idx])) for c in CAT}}

     def design(idx, enc):
         lo, span = enc["scale"]
         return np.concatenate([(raw(idx) - lo) / span] + [one_hot(data[c][idx], enc["cats"][c]) for c in CAT], axis=1)

     enc = make_encoder(tr)                  # «só o tráfego normal de treino|normal training traffic only»
     Xtr = design(tr, enc)
     print("Xtr:", Xtr.shape, f"«de|from» {Xtr.min():.1f} «a|to» {Xtr.max():.1f}")
     for lab in ("normal", "smurf", "neptune", "portsweep"):
         R = design(np.flatnonzero(y == lab), enc)
         print(f"{lab:10s} {len(R):4d} «linhas|rows», {len(np.unique(R, axis=0)):4d} «diferentes|distinct», «maior valor|largest value» {R.max():6.2f}")
     ''',
     [("_log()", L("Bytes e contagens passam por `np.log1p`; só as colunas que terminam em `_rate` ficam como estão.", "Bytes and counts go through `np.log1p`; only the columns ending in `_rate` stay as they are.")),
      ("_escala()", L("Com a régua do treino normal, cada coluna de `Xtr` vai de 0 a 1. Use o mínimo e a **amplitude** (máximo − mínimo), não o desvio.", "With normal training's ruler, each column of `Xtr` goes from 0 to 1. Use the minimum and the **range** (maximum − minimum), not the deviation.")),
      ("_so_treino()", L("A régua precisa sair de `raw(idx)` com os índices recebidos, isto é, só do tráfego normal de treino. Os ataques não podem entrar nela.", "The ruler must come from `raw(idx)` with the indices received, that is, from normal training traffic only. Attacks cannot go into it.")),
      ("_onehot()", L("`one_hot` compara cada valor com cada categoria: uma coluna por categoria, e um serviço nunca visto vira uma linha só de zeros.", "`one_hot` compares each value with each category: one column per category, and a never-seen service becomes a row of zeros only."))],
     L("O treino ocupa exatamente de 0 a 1. Os ataques, medidos com a mesma régua, passam de 1 em várias colunas: o neptune abre centenas de conexões com o mesmo destino em dois segundos, muito acima de qualquer conexão normal. Repare também na redundância: o smurf tem 100 linhas e poucas diferentes, porque é o mesmo pacote repetido. No arquivo de 10% do KDD inteiro, 70,5% das 494.021 linhas são cópias exatas de outras, e a maior parte delas é smurf e neptune.",
       "Training occupies exactly 0 to 1. Attacks, measured with the same ruler, go above 1 in several columns: neptune opens hundreds of connections to the same host within two seconds, far above any normal connection. Notice the redundancy too: smurf has 100 rows and few distinct ones, because it is the same packet repeated. In the full KDD 10% file, 70.5% of the 494,021 rows are exact copies of others, and most of them are smurf and neptune."),
     [L("Taxas terminam em _rate; o resto passa por np.log1p.", "Rates end in _rate; the rest goes through np.log1p."), L("span = R.max(axis=0) - lo.", "span = R.max(axis=0) - lo."), L("values[:, None] == categories[None, :] dá uma matriz de verdadeiros e falsos; .astype(float).", "values[:, None] == categories[None, :] gives a matrix of trues and falses; .astype(float).")],
     licao=[p("Monte a matriz de entrada: log nos bytes e contagens, mínimo e máximo do tráfego normal de treino em cada coluna, e one-hot nas três colunas de texto com as categorias do treino.", "Build the input matrix: log on bytes and counts, the minimum and maximum of normal training traffic in each column, and one-hot on the three text columns with training's categories.")],
     dados=["kdd"], pronto=PRONTO, antes=BASE,
     prova='''
     def _log():
         R = raw(np.array([0, 1])); i, j = NUM.index("src_bytes"), NUM.index("serror_rate")
         return np.allclose(R[:, i], np.log1p(data["src_bytes"][[0, 1]])) and np.allclose(R[:, j], data["serror_rate"][[0, 1]])
     def _escala(): return Xtr.shape == (350, 56) and np.allclose(Xtr[:, :38].min(axis=0), 0) and Xtr[:, :38].max() <= 1 + 1e-9 and np.isclose(Xtr[:, NUM.index("src_bytes")].max(), 1)
     def _so_treino():
         lo, span = make_encoder(va)["scale"]; R = raw(va)
         return np.allclose(lo, R.min(axis=0)) and np.allclose(lo + span, np.where(R.max(axis=0) > R.min(axis=0), R.max(axis=0), R.min(axis=0) + 1))
     def _onehot(): return np.array_equal(one_hot(np.array(["a", "c", "b"]), ["a", "b"]), [[1, 0], [0, 0], [0, 1]])
     ''', erradas=[("span = R.max(axis=0) - lo", "span = R.std(axis=0)"), ("else np.log1p(data[k][idx]) for k in NUM", "else data[k][idx] for k in NUM"),
                   ('return {"scale": fit_scaler(raw(idx)),', 'return {"scale": fit_scaler(raw(np.arange(len(y)))),')]),
   codigo(L("Treinar só com o normal e medir o erro", "Training on normal traffic only and measuring the error"), '''
     class AE:
         """d -> 16 -> 4 -> 16 -> d, tanh: «o gargalo de 4 números obriga a rede a resumir|the 4-number bottleneck forces the network to summarise»"""
         def __init__(self, d, h=16, k=4, seed=0):
             r = np.random.default_rng(seed)
             self.params = [param((d, h), rng=r), Tensor(np.zeros(h), True), param((h, k), rng=r), Tensor(np.zeros(k), True),
                            param((k, h), rng=r), Tensor(np.zeros(h), True), param((h, d), rng=r), Tensor(np.zeros(d), True)]
         def __call__(self, x):
             W1, b1, W2, b2, W3, b3, W4, b4 = self.params
             z = «=(Tensor(x) @ W1 + b1).tanh() @ W2 + b2=»
             return «=(z @ W3 + b3).tanh() @ W4 + b4=»

     def errors(model, X):
         """«erro quadrático médio de cada linha: um número por conexão|mean squared error of each row: one number per connection»"""
         with no_grad():
             out = model(X).data
         return «=((out - X) ** 2).mean(axis=1)=»

     model = fit(AE(Xtr.shape[1]), «=Xtr=»)       # «nenhum ataque no treino|no attack in training»
     base = np.median(errors(model, design(te_normal, enc)))
     print(f"«normal (teste)|normal (test)»  «erro mediano|median error» {base:.4f}")
     for lab in sorted(set(y[attacks])):
         e = errors(model, design(np.flatnonzero(y == lab), enc))
         print(f"{lab:13s} {np.median(e):.4f}   ({np.median(e) / base:5.0f}× «o normal|normal»)")
     ''',
     [("_forma()", L("O autoencoder devolve uma matriz do mesmo tamanho da entrada: x · W1 + b1, tanh, · W2 + b2 até o gargalo, e o caminho de volta com W3 e W4.", "The autoencoder returns a matrix the same size as the input: x · W1 + b1, tanh, · W2 + b2 down to the bottleneck, and the way back with W3 and W4.")),
      ("_erros()", L("`errors` devolve **um número por linha**: a média dos quadrados ao longo das colunas (`axis=1`).", "`errors` returns **one number per row**: the mean of the squares along the columns (`axis=1`).")),
      ("_aprendeu()", L("Treinado em `Xtr`, o erro mediano do tráfego normal de teste deveria ficar bem abaixo do erro dos ataques. Confira se o treino usou só `Xtr`.", "Trained on `Xtr`, the median error of normal test traffic should sit well below the attacks' error. Check that training used only `Xtr`."))],
     L("O autoencoder nunca viu um ataque, e mesmo assim todo tipo tem erro mediano pelo menos 10 vezes maior que o do normal; neptune e nmap, milhares de vezes, porque abrem conexões num ritmo que o normal nunca tem. Os mais próximos do normal contam a história: o warezclient é um download por FTP de conteúdo proibido, e o back é uma página web pedida com um endereço enorme. As medidas de tráfego deles parecem quase normais, e o autoencoder só pode notar o que aparece nas colunas. A mediana ainda não decide nada: o que conta é quantas conexões de cada tipo passam do limiar, na próxima etapa.",
       "The autoencoder never saw an attack, and still every type has a median error at least 10 times higher than normal traffic's; neptune and nmap, thousands of times, because they open connections at a pace normal traffic never has. The ones closest to normal tell the story: warezclient is an FTP download of forbidden content, and back is a web page requested with a huge address. Their traffic measurements look almost normal, and the autoencoder can only notice what shows up in the columns. The median does not decide anything yet: what counts is how many connections of each type cross the threshold, in the next stage."),
     [L("O codificador vai de x até z; o decodificador, de z de volta ao tamanho de x.", "The encoder goes from x to z; the decoder, from z back to x's size."), L("errors: ((out - X) ** 2).mean(axis=1).", "errors: ((out - X) ** 2).mean(axis=1)."), L("fit(AE(Xtr.shape[1]), Xtr).", "fit(AE(Xtr.shape[1]), Xtr).")],
     licao=[p("Complete o autoencoder 56 → 16 → 4 → 16 → 56 e o erro de reconstrução por conexão. Treine só com o normal e compare o erro mediano de cada tipo de ataque com o do normal de teste.", "Complete the 56 → 16 → 4 → 16 → 56 autoencoder and the reconstruction error per connection. Train on normal traffic only and compare each attack type's median error with normal test traffic's.")],
     dados=["kdd"], pronto=_mais(PRONTO, _mais(PRONTO_P, L(" E `fit(model, X, epochs, lr, seed)`, que minimiza o erro quadrático médio.", " And `fit(model, X, epochs, lr, seed)`, which minimises the mean squared error."))), antes=BASE + PREPARO + FIT,
     prova='''
     def _forma(): return AE(56)(np.zeros((3, 56))).data.shape == (3, 56) and _rede()
     def _rede():
         m = AE(5, 3, 2, seed=4); W1, b1, W2, b2, W3, b3, W4, b4 = [p.data for p in m.params]; x = np.arange(10.).reshape(2, 5) / 10
         ref = np.tanh((np.tanh(x @ W1 + b1) @ W2 + b2) @ W3 + b3) @ W4 + b4
         return np.allclose(m(x).data, ref)
     def _erros():
         class _M:
             def __call__(self, X): return Tensor(np.zeros_like(X))
         X = np.array([[1., 2.], [0., 3.], [2., 2.]]); return np.allclose(errors(_M(), X), [2.5, 4.5, 4.0])
     def _aprendeu():
         en = errors(model, design(te_normal, enc)); ea = errors(model, design(attacks, enc))
         return np.median(en) < 0.01 and np.median(ea) > 10 * np.median(en)
     ''', erradas=[("return ((out - X) ** 2).mean(axis=1)", "return ((out - X) ** 2).mean(axis=0)"),
                   ("z = (Tensor(x) @ W1 + b1).tanh() @ W2 + b2", "z = (Tensor(x) @ W1 + b1) @ W2 + b2"),
                   ("model = fit(AE(Xtr.shape[1]), Xtr)", "model = fit(AE(Xtr.shape[1]), design(te, enc))")]),
   codigo(L("O limiar pelo alarme falso e o recall de cada ataque", "The threshold by false alarm rate and each attack's recall"), '''
     e_val = errors(model, design(va, enc))
     threshold = «=np.percentile(e_val, 98)=»       # «2% de alarme falso esperado no normal|2% expected false alarms on normal traffic»

     alarm = errors(model, design(te, enc)) > threshold
     is_attack = y[te] != "normal"

     def recall_by_type(alarm, labels):
         """«para cada tipo de ataque, a fração das conexões dele que dispararam o alarme|for each attack type, the fraction of its connections that set off the alarm»"""
         return {lab: «=float(alarm[labels == lab].mean())=» for lab in sorted(set(labels)) if lab != "normal"}

     false_alarm = «=alarm[~is_attack].mean()=»
     precision = «=(alarm & is_attack).sum() / alarm.sum()=»
     print(f"«limiar|threshold» {threshold:.4f}   «alarme falso|false alarms» {false_alarm:.1%}")
     print(f"«recall dos ataques|attack recall» {alarm[is_attack].mean():.1%}   «precisão|precision» {precision:.1%}")
     pca = pca_errors(Xtr, design(te, enc)) > np.percentile(pca_errors(Xtr, design(va, enc)), 98)
     print(f"{'':13s} «autoencoder|autoencoder»   PCA k=4")
     rb, rp = recall_by_type(alarm, y[te]), recall_by_type(pca, y[te])
     for lab in rb:
         print(f"{lab:13s} {rb[lab]:10.0%}   {rp[lab]:7.0%}   ({(y[te] == lab).sum()})")
     ''',
     [("_limiar()", L("O limiar é o percentil 98 dos erros da **validação normal** (`e_val`). O teste não pode entrar na escolha.", "The threshold is the 98th percentile of the errors on **normal validation** (`e_val`). The test cannot go into the choice.")),
      ("_tipos()", L("O recall de um tipo é a fração das conexões **daquele tipo** que dispararam o alarme: `alarm[labels == lab].mean()`.", "A type's recall is the fraction of connections **of that type** that set off the alarm: `alarm[labels == lab].mean()`.")),
      ("_falso()", L("O alarme falso olha só as conexões normais do teste: dos normais, quantos dispararam.", "The false alarm rate looks only at the test's normal connections: of the normal ones, how many fired.")),
      ("_precisao()", L("A precisão divide os alarmes certos (alarme e ataque) pelo total de **alarmes**.", "Precision divides the correct alarms (alarm and attack) by the total number of **alarms**."))],
     L("Com 2% de alarme falso, o alarme pega todo o neptune e o smurf e quase todas as varreduras, mas só 35% do back, 40% do warezclient e 57% do portsweep: os mais parecidos com o normal, como a etapa 2 previa. A coluna do PCA é a linha de base: um autoencoder **linear**, sem treino por gradiente. Nesta base ele empata na maioria dos tipos, ganha no back (95%) e perde no teardrop (80% contra 97%). Antes de usar uma rede, compare com o PCA: se ele empata, é mais simples e mais fácil de explicar. A precisão alta aqui é enganosa: o teste tem mais ataques que normais, o que nunca acontece numa rede de verdade. A próxima etapa faz essa conta.",
       "With 2% false alarms, the alarm catches all of neptune and smurf and almost every scan, but only 35% of back, 40% of warezclient and 57% of portsweep: the ones most like normal traffic, as stage 2 predicted. The PCA column is the baseline: a **linear** autoencoder, with no gradient training. On this dataset it ties on most types, wins on back (95%) and loses on teardrop (80% against 97%). Before using a network, compare with PCA: if it ties, it is simpler and easier to explain. The high precision here is misleading: the test has more attacks than normal connections, which never happens on a real network. The next stage does that sum."),
     [L("np.percentile(e_val, 98).", "np.percentile(e_val, 98)."), L("Uma máscara por tipo: labels == lab; a média dos alarmes nela é o recall.", "One mask per type: labels == lab; the mean of the alarms in it is the recall."), L("false_alarm = alarm[~is_attack].mean(); precision = (alarm & is_attack).sum() / alarm.sum().", "false_alarm = alarm[~is_attack].mean(); precision = (alarm & is_attack).sum() / alarm.sum().")],
     licao=[p("Escolha o limiar como o percentil 98 do erro na validação normal. No teste, calcule o alarme falso, a precisão e o recall de cada tipo de ataque, e compare com o PCA de 4 componentes.", "Choose the threshold as the 98th percentile of the error on normal validation. On the test, compute the false alarm rate, the precision and the recall of each attack type, and compare with 4-component PCA.")],
     dados=["kdd"], pronto=_mais(PRONTO, _mais(PRONTO_P, _mais(PRONTO_A, L(" O `model` já vem treinado em `Xtr`, e `pca_errors(Xfit, X, k)` dá o erro do PCA.", " The `model` comes already trained on `Xtr`, and `pca_errors(Xfit, X, k)` gives PCA's error.")))), antes=BASE + PREPARO + AE + FIT + ERR + TREINADO + PCA,
     prova='''
     def _limiar(): return np.isclose(threshold, np.percentile(e_val, 98))
     def _tipos():
         r = recall_by_type(np.array([True, False, True, True, False, False]), np.array(["normal", "a", "a", "b", "b", "b"]))
         return set(r) == {"a", "b"} and np.isclose(r["a"], .5) and np.isclose(r["b"], 1 / 3)
     def _falso(): return np.isclose(false_alarm, alarm[:len(te_normal)].mean())
     def _precisao(): return np.isclose(precision, alarm[len(te_normal):].sum() / alarm.sum())
     ''', erradas=[("threshold = np.percentile(e_val, 98)", "threshold = np.percentile(errors(model, design(te, enc)), 98)"),
                   ("float(alarm[labels == lab].mean())", "float(alarm[labels == lab].sum() / alarm.sum())"),
                   ("false_alarm = alarm[~is_attack].mean()", "false_alarm = alarm.mean()"),
                   ("precision = (alarm & is_attack).sum() / alarm.sum()", "precision = (alarm & is_attack).sum() / is_attack.sum()")]),
   numero(L("O seu detector pega 90% dos ataques com 2% de alarme falso. Numa rede de verdade, 1 conexão em cada 1.000 é ataque. Dos alarmes que tocarem, que porcentagem será ataque de verdade?", "Your detector catches 90% of attacks with 2% false alarms. On a real network, 1 connection in every 1,000 is an attack. Of the alarms that ring, what percentage will be real attacks?"), 4.31,
     L("Em 1.000.000 de conexões: 1.000 ataques, dos quais 900 tocam; 999.000 normais, dos quais 2% = 19.980 tocam. Precisão: 900 / (900 + 19.980) = **4,3%**. Mais de 95 em cada 100 alarmes são falsos. É a **falácia da taxa-base**, e é por isso que, em segurança, o alarme falso importa tanto quanto o recall: a equipe para de olhar um painel que erra quase sempre.",
       "In 1,000,000 connections: 1,000 attacks, of which 900 ring; 999,000 normal ones, of which 2% = 19,980 ring. Precision: 900 / (900 + 19,980) = **4.3%**. More than 95 in every 100 alarms are false. It is the **base rate fallacy**, and it is why, in security, the false alarm rate matters as much as recall: the team stops looking at a dashboard that is almost always wrong."),
     [L("Imagine 1 milhão de conexões. Quantas são ataques, e quantas dessas tocam o alarme?", "Imagine 1 million connections. How many are attacks, and how many of those ring the alarm?"), L("Some os alarmes falsos: 2% dos 999.000 normais. Precisão = alarmes certos / todos os alarmes.", "Add the false alarms: 2% of the 999,000 normal ones. Precision = correct alarms / all alarms.")],
     unidade="%", tolerancia=0.15),
   escolha(L("Um artigo relata 99,7% de detecção no KDD Cup 99 com um autoencoder profundo, e a sua gerente quer comprar a ferramenta para a rede da empresa. O que você diz?", "A paper reports 99.7% detection on KDD Cup 99 with a deep autoencoder, and your manager wants to buy the tool for the company network. What do you say?"),
     [(L("Que 99,7% no KDD 99 diz pouco sobre a rede de hoje: é tráfego simulado de 1998, cheio de linhas repetidas, e os ataques mais comuns são fáceis. Peço um teste com tráfego nosso", "That 99.7% on KDD 99 says little about today's network: it is simulated 1998 traffic, full of repeated rows, and the most common attacks are easy. I ask for a test with our own traffic"), True,
       L("Smurf e neptune são quase 80% do arquivo e se denunciam por uma ou duas colunas. A base também já foi criticada por artefatos da simulação. O teste que vale é na rede onde a ferramenta vai rodar, com o alarme falso medido.", "Smurf and neptune are almost 80% of the file and give themselves away through one or two columns. The dataset has also been criticised for simulation artefacts. The test that counts is on the network where the tool will run, with the false alarm rate measured.")),
      (L("Que vale comprar, desde que o fornecedor troque o autoencoder por uma rede recorrente, porque tráfego de rede é uma sequência no tempo e só uma LSTM consegue capturar isso", "That it is worth buying, provided the vendor swaps the autoencoder for a recurrent network, because network traffic is a sequence in time and only an LSTM can capture that"), False,
       L("A arquitetura não é o problema: 99,7% numa base fácil e antiga não diz nada sobre outra rede, com qualquer modelo. E as colunas de contagem do KDD já resumem a janela de tempo.", "The architecture is not the problem: 99.7% on an easy, old dataset says nothing about another network, with any model. And KDD's count columns already summarise the time window.")),
      (L("Que vale comprar: 99,7% de detecção quer dizer que só 3 em cada 1.000 alarmes serão falsos, e a equipe de segurança vai conseguir responder a todos eles no mesmo dia", "That it is worth buying: 99.7% detection means only 3 in every 1,000 alarms will be false, and the security team will be able to respond to all of them on the same day"), False,
       L("Detecção é recall: diz quantos ataques tocam, não quantos alarmes são falsos. Com ataques raros, o alarme falso domina, como a conta da etapa anterior mostrou.", "Detection is recall: it says how many attacks ring, not how many alarms are false. With rare attacks, false alarms dominate, as the previous stage's sum showed."))],
     L("Bases públicas antigas servem para aprender o método e comparar ideias, não para prometer desempenho em produção. Para segurança, mede-se no ambiente real, com alarme falso, tempo de resposta e ataques que os autores do modelo não escolheram.", "Old public datasets serve to learn the method and compare ideas, not to promise performance in production. For security, you measure in the real environment, with false alarm rate, response time and attacks the model's authors did not choose."),
     [L("De quando e de onde vem o tráfego do KDD 99?", "When and where does the KDD 99 traffic come from?"), L("O que \"detecção\" mede, e o que fica de fora?", "What does \"detection\" measure, and what is left out?")]),
   codigo(L("Sozinho: o detector inteiro, sem olhar rótulo de ataque", "On your own: the whole detector, without looking at attack labels"), '''
     def build_detector(normal_idx, rate=0.02, seed=0):
         """«recebe só índices de conexões normais; devolve flag(idx) -> array booleano, True = alarme|receives only indices of normal connections; returns flag(idx) -> boolean array, True = alarm»"""
         #+ ___
         #+ return ___
         o = np.random.default_rng(seed).permutation(normal_idx)  #!
         cut = len(o) * 7 // 10  #!
         fit_idx, val_idx = o[:cut], o[cut:]  #!
         enc = make_encoder(fit_idx)  #!
         X = design(fit_idx, enc)  #!
         model = fit(AE(X.shape[1], seed=seed), X, seed=seed)  #!
         threshold = np.percentile(errors(model, design(val_idx, enc)), 100 * (1 - rate))  #!
         return lambda idx: errors(model, design(idx, enc)) > threshold  #!

     flag = build_detector(np.concatenate([tr, va]))
     a = flag(te)
     print(f"«alarme falso|false alarms» {a[:len(te_normal)].mean():.1%}   «recall dos ataques|attack recall» {a[len(te_normal):].mean():.1%}")
     loose = build_detector(np.concatenate([tr, va]), rate=0.10)(te)
     print(f"«com rate = 0,10|with rate = 0.10»: «alarme falso|false alarms» {loose[:len(te_normal)].mean():.1%}   «recall|recall» {loose[len(te_normal):].mean():.1%}")
     ''',
     [("_forma()", L("`build_detector(...)` deve devolver uma função que, para uma lista de conexões, devolve um array booleano do mesmo tamanho.", "`build_detector(...)` must return a function that, for a list of connections, returns a boolean array of the same length.")),
      ("_sem_rotulo()", L("O detector olhou rótulos, ao ser montado ou ao decidir. Ele recebe só conexões normais e não precisa de `y`, de `data[\"label\"]` nem das listas de ataques para nada.", "The detector looked at labels, while being built or while deciding. It receives only normal connections and needs neither `y`, `data[\"label\"]` nor the attack lists for anything.")),
      ("_metas()", L("Na média de três sementes, com rate = 0,02, o detector precisa ficar com no máximo 6% de alarme falso no normal de teste e pegar pelo menos 85% dos ataques. Confira a régua (mínimo e máximo do normal), o treino só no normal e o limiar como percentil 100 · (1 − rate).", "Averaged over three seeds, with rate = 0.02, the detector must stay at no more than 6% false alarms on normal test traffic and catch at least 85% of attacks. Check the ruler (normal traffic's minimum and maximum), training on normal traffic only and the threshold as the 100 · (1 − rate) percentile.")),
      ("_taxa()", L("`rate` é a fração de alarme falso que você aceita: com rate maior, o limiar desce e mais conexões tocam. O seu detector ignorou o parâmetro.", "`rate` is the false alarm fraction you accept: with a larger rate, the threshold goes down and more connections ring. Your detector ignored the parameter.")),
      ("_semente()", L("Em uma das três sementes o detector desandou (alarme falso acima de 12% ou menos de 70% dos ataques). O resultado não pode depender de sorte.", "With one of the three seeds the detector went off the rails (false alarms above 12% or under 70% of attacks caught). The result cannot depend on luck."))],
     L("Uma função, um parâmetro de negócio (quantos alarmes falsos a equipe aguenta) e nenhum rótulo de ataque: é assim que se entrega um detector de anomalia. Os ataques rotulados só servem para medir, no fim. Repare que você pediu 2% e o teste deu outro número, quase sempre maior: o limiar sai da cauda do erro, e com 150 conexões normais a cauda é decidida por 3 delas. Em dez sementes, medimos de 1,3% a 7,3% de alarme falso no teste; por isso a prova olha a média de três sementes, e não uma só. Na rede de verdade, o limiar é revisto com o tráfego que chega, e o alarme falso é medido o tempo todo. Para o relatório: o KDD 99 é tráfego simulado de 1998, e um número bom aqui é o começo da conversa sobre a rede de verdade, não o fim.",
       "One function, one business parameter (how many false alarms the team can handle) and no attack labels: that is how an anomaly detector is delivered. The labelled attacks only serve to measure, at the end. Notice that you asked for 2% and the test gave another number, almost always higher: the threshold comes from the error's tail, and with 150 normal connections the tail is decided by 3 of them. Over ten seeds, we measured from 1.3% to 7.3% false alarms on the test; that is why the check looks at the average of three seeds, not just one. On the real network, the threshold is revised with incoming traffic, and the false alarm rate is measured all the time. For the report: KDD 99 is simulated 1998 traffic, and a good number here is the start of the conversation about the real network, not the end."),
     [L("Embaralhe normal_idx e separe uma parte (uns 30%) para o limiar.", "Shuffle normal_idx and set aside a part (about 30%) for the threshold."), L("make_encoder e fit com a outra parte; limiar = percentil 100 · (1 − rate) dos erros da parte guardada.", "make_encoder and fit with the other part; threshold = the 100 · (1 − rate) percentile of the errors on the part kept aside."), L("return lambda idx: errors(model, design(idx, enc)) > threshold", "return lambda idx: errors(model, design(idx, enc)) > threshold")],
     licao=[p("Junte tudo numa função que recebe só conexões normais e a taxa de alarme falso aceita, e devolve o detector. O que se cobra: não olhar rótulo nenhum; com rate = 0,02, na média de três sementes, no máximo 6% de alarme falso e pelo menos 85% dos ataques, sem nenhuma semente desandar; e responder ao `rate`.", "Put everything into a function that receives only normal connections and the accepted false alarm rate, and returns the detector. What is required: look at no labels at all; with rate = 0.02, averaged over three seeds, at most 6% false alarms and at least 85% of attacks, with no seed going off the rails; and respond to `rate`.")],
     dados=["kdd"], pronto=_mais(PRONTO, _mais(PRONTO_P, PRONTO_A)), sozinho=True, antes=BASE + PREPARO + AE + FIT + ERR + '''
_y0, _l0 = y, data["label"]
_toques = []
class _Vigia:
    def __init__(self, v): self.v = v
    def __getitem__(self, i): _toques.append(1); return self.v[i]
    def __eq__(self, o): _toques.append(1); return self.v == o
    def __ne__(self, o): _toques.append(1); return self.v != o
    def __len__(self): return len(self.v)
    def __iter__(self): _toques.append(1); return iter(self.v)
''',
     prova='''
     def _forma():
         c = flag(te[:7]); return np.asarray(c).dtype == bool and np.shape(c) == (7,)
     _ate, _norm, _tudo = attacks, te_normal, te
     _medidas = []
     def _taxas(c): c = np.asarray(c); return float(c[:len(_norm)].mean()), float(c[len(_norm):].mean())
     def _sem_rotulo():
         # monta e usa o detector com os rótulos vigiados e sem as listas de ataques: quem precisa delas não detecta nada
         global y, attacks, te_normal, te
         y = _Vigia(_y0); data["label"] = _Vigia(_l0); attacks = te_normal = te = np.array([], int); _toques.clear()
         try:
             try: f = build_detector(np.concatenate([tr, va]), seed=2)
             except TypeError: f = build_detector(np.concatenate([tr, va]))
             c = f(_tudo)
         finally: y = _y0; data["label"] = _l0; attacks, te_normal, te = _ate, _norm, _tudo
         _medidas.append(_taxas(c))
         return not _toques
     def _tres():
         # o alarme falso no teste varia com a semente (a cauda de 150 conexões normais decide o limiar): a prova olha três sementes
         if len(_medidas) < 3:
             try: f = build_detector(np.concatenate([tr, va]), seed=1)
             except TypeError: f = build_detector(np.concatenate([tr, va]))
             _medidas[:0] = [_taxas(a), _taxas(f(te))]
         return np.array(_medidas[-3:])
     def _metas(): m = _tres(); return m[:, 0].mean() <= .06 and m[:, 1].mean() >= .85
     def _taxa(): return loose.sum() > a.sum()
     def _semente(): m = _tres(); return m[:, 0].max() <= .12 and m[:, 1].min() >= .7
     ''', erradas=[("threshold = np.percentile(errors(model, design(val_idx, enc)), 100 * (1 - rate))", "threshold = np.percentile(errors(model, design(val_idx, enc)), 98)"),
                   ("threshold = np.percentile(errors(model, design(val_idx, enc)), 100 * (1 - rate))", "threshold = np.percentile(errors(model, design(val_idx, enc)), 100 * rate)"),
                   ("fit_idx, val_idx = o[:cut], o[cut:]", "fit_idx, val_idx = o[:cut], np.flatnonzero(y != \"normal\")")])],
  L("Um autoencoder treinado **só no normal** transforma erro de reconstrução em alarme. As réguas e o limiar saem do normal; o limiar é um percentil, escolhido pelo alarme falso que a equipe aguenta. Meça o recall **por tipo de ataque** e lembre da taxa-base.", "An autoencoder trained **on normal traffic only** turns reconstruction error into an alarm. The rulers and the threshold come from normal traffic; the threshold is a percentile, chosen by the false alarm rate the team can handle. Measure recall **per attack type** and remember the base rate."),
  [L("No trabalho, detecção de anomalia por reconstrução aparece em tráfego de rede, logs de servidor, transações de cartão e sensores de máquinas. Ela não substitui regras e assinaturas: entra ao lado delas, para pegar o que ninguém escreveu regra ainda, e cada alarme precisa de alguém para olhar.", "At work, reconstruction-based anomaly detection shows up in network traffic, server logs, card transactions and machine sensors. It does not replace rules and signatures: it goes alongside them, to catch what nobody has written a rule for yet, and every alarm needs someone to look at it."),
   L("Limites: o KDD Cup 99 é tráfego simulado de 1998, com muitas linhas repetidas e ataques fáceis de separar, e já foi muito criticado (McHugh, 2000; Tavallaee e colegas, 2009). Usamos 1.140 conexões sorteadas por tipo do arquivo de 10% (494.021 linhas), conferido pela soma de verificação que o scikit-learn publica. Licença CC BY 4.0 (UCI Machine Learning Repository).", "Limits: KDD Cup 99 is simulated 1998 traffic, with many repeated rows and easy-to-separate attacks, and it has been heavily criticised (McHugh, 2000; Tavallaee and colleagues, 2009). We use 1,140 connections drawn by type from the 10% file (494,021 rows), checked against the checksum scikit-learn publishes. CC BY 4.0 licence (UCI Machine Learning Repository).")],
  ["https://archive.ics.uci.edu/dataset/130/kdd+cup+1999+data", "https://scikit-learn.org/stable/datasets/real_world.html#kddcup-99-dataset", "https://doi.org/10.1145/382912.382923", "https://doi.org/10.1109/CISDA.2009.5356528"])
