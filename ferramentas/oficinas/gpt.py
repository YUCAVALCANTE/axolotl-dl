"""Oficina 11 (mundo 14): tokenizador BPE, bloco Transformer, treino, amostragem e um mini-GPT inteiro."""
from oficinas.base import *  # noqa: F403

BLOCOS = '''
import synapse
from synapse import Tensor, param, AdamW, cross_entropy, no_grad
class Attention:
    def __init__(self, D, heads, rng):
        self.heads = heads; self.W, self.O = param((D, 3 * D), .7 / np.sqrt(D), rng), param((D, D), .05, rng); self.params = [self.W, self.O]
    def __call__(self, x):
        B, T, D = x.shape; d = D // self.heads; a = (x @ self.W).reshape(B, T, 3, self.heads, d); Q, K, V = (a[:, :, i].transpose(1, 2) for i in range(3))
        w = (Q @ K.transpose(-1, -2) * d ** -.5).masked_fill(~np.tril(np.ones((T, T), bool)), -1e9).softmax(axis=-1); self.weights = w.data
        return (w @ V).transpose(1, 2).reshape(B, T, D) @ self.O
class MLP:
    def __init__(self, D, rng): self.a, self.b, self.c = param((D, 2 * D), rng=rng), Tensor(np.zeros(2 * D), True), param((2 * D, D), .05, rng); self.params = [self.a, self.b, self.c]
    def __call__(self, x): return (x @ self.a + self.b).relu() @ self.c
'''
MODELO = BLOCOS + '''
class LayerNorm:
    def __init__(self, D): self.gain, self.bias = Tensor(np.ones(D), True), Tensor(np.zeros(D), True); self.params = [self.gain, self.bias]
    def __call__(self, x):
        m = x.mean(axis=-1, keepdims=True); v = ((x - m) ** 2).mean(axis=-1, keepdims=True); return (x - m) / (v + 1e-5) ** .5 * self.gain + self.bias
class Block:
    def __init__(self, D, heads, rng): self.n1, self.att, self.n2, self.mlp = LayerNorm(D), Attention(D, heads, rng), LayerNorm(D), MLP(D, rng); self.params = [w for m in (self.n1, self.att, self.n2, self.mlp) for w in m.params]
    def __call__(self, x): x = x + self.att(self.n1(x)); return x + self.mlp(self.n2(x))
class GPT:
    def __init__(self, vocab, length, D=32, heads=2, blocks=1, seed=0):
        if D % heads: raise ValueError(f"«D ({D}) precisa ser divisível por heads ({heads})|D ({D}) must be divisible by heads ({heads})»")
        r = np.random.default_rng(seed); self.length = length; self.tok, self.pos, self.out = param((vocab, D), .1, r), param((length, D), .1, r), param((D, vocab), .02, r)
        self.blocks = [Block(D, heads, r) for _ in range(blocks)]; self.norm = LayerNorm(D); self.params = [self.tok, self.pos, self.out] + self.norm.params + [w for b in self.blocks for w in b.params]
    def __call__(self, ids):
        ids = np.asarray(ids)
        if ids.ndim != 2: raise ValueError(f"«o modelo espera ids com shape (B, T); chegou {ids.shape}|the model expects ids with shape (B, T); got {ids.shape}»")
        if ids.shape[1] > self.length: raise ValueError(f"«o contexto máximo é {self.length} tokens; chegaram {ids.shape[1]}|the maximum context is {self.length} tokens; got {ids.shape[1]}»")
        x = self.tok[ids] + self.pos[np.arange(ids.shape[1])]
        for b in self.blocks: x = b(x)
        return self.norm(x) @ self.out
ANIMALS = "«o axolotl,a carpa,o siri,a lula,o polvo,a raia,o peixe,a truta,o camarão,a ostra,o sapo,a enguia|the axolotl,the carp,the crab,the squid,the octopus,the ray,the fish,the trout,the shrimp,the oyster,the frog,the eel»".split(",")
VERBS = "«viu,seguiu,ouviu,chamou,encontrou,imitou|saw,followed,heard,called,found,copied»".split(",")
tokens = ANIMALS + VERBS + ["«e|and»", "."]; V = len(tokens); DOT = V - 1
_all = np.array([[DOT, a, 12 + v, b, 18, b, 12 + v, a, DOT] for a in range(12) for b in range(12) if a != b for v in range(6)]); _all = _all[np.random.default_rng(0).permutation(len(_all))]
train_ids, val_ids, _sec = _all[:592], _all[592:692], _all[692:]
def text(ids): return " ".join(tokens[i] for i in ids)
def rate(k, steps, top): return top * min(1, (k + 1) / 20) * (1 - .9 * k / steps)
def sample(logits, temperature, top_k, rng):
    logits = np.asarray(logits, float)
    if temperature == 0: return int(logits.argmax())
    if top_k: logits = np.where(logits >= np.sort(logits)[-top_k], logits, -np.inf)
    z = logits / temperature; p = np.exp(z - z.max()); return int(rng.choice(len(p), p=p / p.sum()))
'''

O = oficina("gpt", 14, "letras", L("Um mini-GPT inteiro", "A whole mini-GPT"),
  L("Do texto cru ao texto gerado: tokenizador BPE, bloco Transformer, treino, amostragem e a nota de perplexidade.", "From raw text to generated text: BPE tokeniser, Transformer block, training, sampling and the perplexity score."),
  "hana", 95,
  L("\"Você sabe o que um GPT faz. Sabe o que tem **dentro** do arquivo?\" A Profa. Hana quer um modelo de linguagem completo na bancada: pequeno o bastante para treinar em segundos, com as mesmas peças dos grandes. No fim ele terá de escrever frases **que nunca viu** sem errar a regra escondida nelas.",
    "\"You know what a GPT does. Do you know what is **inside** the file?\" Prof. Hana wants a complete language model on the bench: small enough to train in seconds, with the same parts as the large ones. In the end it must write sentences it has **never seen** without breaking the rule hidden in them."),
  [p("**O caminho inteiro.** Texto → **tokens** (números) → embeddings + posição → N blocos (atenção + MLP) → logits → softmax → próximo token. O treino mostra a frase e pede, em cada posição, o token seguinte.", "**The whole path.** Text → **tokens** (numbers) → embeddings + position → N blocks (attention + MLP) → logits → softmax → next token. Training shows the sentence and asks, at each position, for the next token."),
   ler('''
   # «frase|sentence»:   [.]  [«o polvo|the octopus»]  [«viu|saw»]  [«a carpa|the carp»]  ...
   # x = ids[:-1]        [.]  [«o polvo|the octopus»]  [«viu|saw»]
   # y = ids[1:]              [«o polvo|the octopus»]  [«viu|saw»]  [«a carpa|the carp»]
   # «cada posição de x prevê a posição seguinte: 3 exercícios numa frase só|each position in x predicts the next: 3 exercises in one sentence»
   ''', "O alvo é a própria frase deslocada uma casa.", "The target is the sentence itself, shifted by one."),
   p("**BPE com números.** Palavras e frequências: `low` 5, `lower` 2, `newest` 6, `widest` 3. O par **e s** aparece 6 + 3 = 9 vezes; **s t** também 9; **l o**, 7. Junta-se e+s → `es`. Agora `es t` aparece 9 vezes e vira `est`. Pedaços frequentes ficam inteiros; palavras raras viram vários pedaços, e nada fica de fora do vocabulário.",
     "**BPE with numbers.** Words and frequencies: `low` 5, `lower` 2, `newest` 6, `widest` 3. The pair **e s** appears 6 + 3 = 9 times; **s t** also 9; **l o**, 7. Merge e+s → `es`. Now `es t` appears 9 times and becomes `est`. Frequent pieces stay whole; rare words become several pieces, and nothing falls outside the vocabulary."),
   p("**O bloco pre-norm.** x = x + atenção(norma(x)); x = x + mlp(norma(x)). A atenção mistura as posições; a MLP pensa em cada uma. A **LayerNorm** padroniza os D números de cada token, sozinho, sem olhar para o lote.", "**The pre-norm block.** x = x + attention(norm(x)); x = x + mlp(norm(x)). Attention mixes positions; the MLP thinks about each one. **LayerNorm** standardises the D numbers of each token, on its own, without looking at the batch.")],
  [termo("BPE", L("Byte pair encoding: junta repetidamente o par de símbolos vizinhos mais frequente.", "Byte pair encoding: repeatedly merges the most frequent pair of neighbouring symbols.")),
   termo(L("Perplexidade", "Perplexity"), L("e elevado à entropia cruzada: entre quantas opções iguais o modelo parece hesitar.", "e to the power of the cross-entropy: how many equal options the model seems to hesitate between.")),
   termo(L("Temperatura", "Temperature"), L("Divide os logits antes do softmax. Menor que 1 concentra; maior que 1 espalha.", "Divides the logits before softmax. Below 1 it concentrates; above 1 it spreads."))],
  [codigo(L("O tokenizador BPE", "The BPE tokeniser"), '''
     def count_pairs(words):
         """words: {('l','o','w'): 5, ...} -> {('l','o'): 5, ('o','w'): 5, ...}"""
         pairs = {}
         for symbols, freq in words.items():
             for a, b in zip(symbols, symbols[1:]):
                 pairs[(a, b)] = pairs.get((a, b), 0) + «=freq=»
         return pairs

     def merge(symbols, pair):
         """('n','e','w','e','s','t'), ('e','s') -> ('n','e','w','es','t')"""
         out, i = [], 0
         while i < len(symbols):
             if «=tuple(symbols[i:i + 2]) == pair=»:
                 out.append(symbols[i] + symbols[i + 1])
                 i += «=2=»
             else:
                 out.append(symbols[i])
                 i += 1
         return tuple(out)

     def learn(words, n):
         words, rules = {tuple(w): f for w, f in words.items()}, []
         for _ in range(n):
             pairs = count_pairs(words)
             best = max(pairs, key=pairs.get)      # «empate: o que apareceu primeiro|tie: whichever came first»
             rules.append(best)
             words = {merge(s, best): f for s, f in words.items()}
         return rules

     def encode(word, rules):
         symbols = tuple(word)
         for pair in rules:                        # «na mesma ordem em que foram aprendidas|in the same order they were learned»
             symbols = merge(symbols, pair)
         return symbols

     rules = learn({"low": 5, "lower": 2, "newest": 6, "widest": 3}, 6)
     print(rules)
     for word in ("newest", "lowest", "slow"):
         print(word, "->", encode(word, rules))
     ''',
     [("count_pairs({('a', 'b', 'a', 'b'): 3, ('b', 'a'): 2}) == {('a', 'b'): 6, ('b', 'a'): 5}", L("A contagem de pares está errada. Cada ocorrência vale a **frequência da palavra**, e não 1.", "The pair count is wrong. Each occurrence is worth the **word's frequency**, not 1.")),
      ("merge(('n', 'e', 'w', 'e', 's', 't'), ('e', 's')) == ('n', 'e', 'w', 'es', 't')", L("`merge` precisa juntar e+s dentro de n e w e s t e deixar o outro 'e' em paz.", "`merge` must join e+s inside n e w e s t and leave the other 'e' alone.")),
      ("merge(('a', 'a', 'a'), ('a', 'a')) == ('aa', 'a') and merge(('x',), ('x', 'y')) == ('x',)", L("Depois de juntar um par, pule os **dois** símbolos: ('a','a','a') vira ('aa','a').", "After merging a pair, skip **both** symbols: ('a','a','a') becomes ('aa','a').")),
      ("learn({'low': 5, 'lower': 2, 'newest': 6, 'widest': 3}, 2) == [('e', 's'), ('es', 't')] and encode('lowest', rules) == ('low', 'est')", L("As peças funcionam sozinhas, mas o aprendizado não chega em ('e','s') e ('es','t') primeiro.", "The pieces work alone, but learning does not reach ('e','s') and ('es','t') first."))],
     L("`lowest` nunca apareceu no treino e mesmo assim virou dois pedaços com sentido: `low` + `est`. O tokenizador explica esquisitices famosas: o modelo não vê letras, e por isso erra ao contar quantas há numa palavra; e um idioma pouco presente no corpus gasta mais tokens para dizer o mesmo.",
       "`lowest` never appeared in training and still became two meaningful pieces: `low` + `est`. The tokeniser explains famous oddities: the model does not see letters, which is why it miscounts them in a word; and a language that is rare in the corpus needs more tokens to say the same thing."),
     [L("O par conta tantas vezes quanto a palavra aparece: + freq.", "The pair counts as many times as the word appears: + freq."), L("Compare a fatia de dois símbolos, em tupla, com pair.", "Compare the two-symbol slice, as a tuple, with pair."), L("tuple(symbols[i:i + 2]) == pair, e o passo é 2.", "tuple(symbols[i:i + 2]) == pair, and the step is 2.")],
     licao=[p("Complete as duas peças do BPE: contar pares vizinhos, com o peso da frequência da palavra, e juntar um par dentro de uma palavra. `learn` repete as duas; `encode` aplica as regras a uma palavra nova.", "Complete the two pieces of BPE: counting neighbouring pairs, weighted by the word's frequency, and merging a pair inside a word. `learn` repeats both; `encode` applies the rules to a new word.")],
     erradas=[("+ freq", "+ 1"), ("i += 2", "i += 1"), ("tuple(symbols[i:i + 2]) == pair", "symbols[i] == pair[0]")]),
   codigo(L("LayerNorm e o bloco", "LayerNorm and the block"), '''
     class LayerNorm:
         def __init__(self, D):
             self.gain, self.bias = Tensor(np.ones(D), True), Tensor(np.zeros(D), True)
             self.params = [self.gain, self.bias]

         def __call__(self, x):                    # x (B, T, D)
             mean = x.mean(axis=«=-1=», keepdims=True)
             var = ((x - mean) ** 2).mean(axis=«=-1=», keepdims=True)
             return (x - mean) / (var + 1e-5) ** 0.5 * self.gain + self.bias

     class Block:
         def __init__(self, D, heads, rng):
             self.norm1, self.attention = LayerNorm(D), Attention(D, heads, rng)
             self.norm2, self.mlp = LayerNorm(D), MLP(D, rng)
             self.params = [p for m in (self.norm1, self.attention, self.norm2, self.mlp) for p in m.params]

         def __call__(self, x):
             x = «=x + self.attention(self.norm1(x))=»
             x = «=x + self.mlp(self.norm2(x))=»
             return x

     rng = np.random.default_rng(0)
     x = Tensor(rng.normal(3, 10, (2, 5, 16)))
     n = LayerNorm(16)(x).data
     print("«média e desvio por token|mean and deviation per token»:", n.mean(-1).round(3)[0], n.std(-1).round(3)[0])
     block = Block(16, 4, rng)
     print(x.shape, "->", block(x).shape, " «parâmetros|parameters»:", sum(p.data.size for p in block.params))
     ''',
     [("_norma()", L("Cada token deveria sair com média 0 e desvio 1 nos seus D números. A conta é no **último** eixo; outro eixo misturaria palavras ou frases do lote.", "Each token should come out with mean 0 and deviation 1 over its D numbers. The computation is on the **last** axis; another axis would mix words or sentences in the batch.")),
      ("_atalho()", L("Com as saídas da atenção e da MLP zeradas, o bloco deveria devolver x intacto. Falta o atalho: x **+** parte(norma(x)).", "With the outputs of attention and MLP zeroed, the block should return x untouched. The shortcut is missing: x **+** part(norm(x)).")),
      ("_bloco()", L("A ordem não bate. Pre-norm: primeiro x + attention(norm1(x)); depois, com o x **novo**, x + mlp(norm2(x)).", "The order does not match. Pre-norm: first x + attention(norm1(x)); then, with the **new** x, x + mlp(norm2(x))."))],
     L("Esse bloco, repetido 12 vezes com D = 768, é o GPT-2 pequeno (com GELU no lugar da ReLU e uma MLP de largura 4 · D; aqui ela tem 2 · D). Os modelos recentes trocam detalhes: RMSNorm, que não subtrai a média, SwiGLU na MLP e posição por rotação. A estrutura é a mesma.",
       "This block, repeated 12 times with D = 768, is the small GPT-2 (with GELU instead of ReLU and an MLP of width 4 · D; here it is 2 · D). Recent models change details: RMSNorm, which does not subtract the mean, SwiGLU in the MLP and rotary positions. The structure is the same."),
     [L("O último eixo é −1.", "The last axis is −1."), L("Pre-norm: a norma entra na parte, e o x puro vai pelo atalho.", "Pre-norm: the norm goes into the part, and the raw x takes the shortcut."), L("x = x + self.attention(self.norm1(x))", "x = x + self.attention(self.norm1(x))")],
     licao=[p("Complete a LayerNorm, que padroniza os D números de **cada token**, e o bloco pre-norm do guia, com os dois atalhos.", "Complete LayerNorm, which standardises the D numbers of **each token**, and the guide's pre-norm block, with its two shortcuts.")],
     pronto=L("`Attention(D, heads, rng)`, causal e com várias cabeças, como a da oficina de atenção, e `MLP(D, rng)`, feitas com `Tensor`: o backward sai de graça.", "`Attention(D, heads, rng)`, causal and multi-head, like the one in the attention workshop, and `MLP(D, rng)`, built with `Tensor`: backward comes for free."),
     antes=BLOCOS, prova='''
     def _norma(): n = LayerNorm(8)(Tensor(np.random.default_rng(1).normal(2, 5, (3, 4, 8)))).data; return np.allclose(n.mean(-1), 0, atol=1e-6) and np.allclose(n.std(-1), 1, atol=1e-3)
     def _b(): b = Block(8, 2, np.random.default_rng(2)); return b, Tensor(np.random.default_rng(3).normal(size=(2, 4, 8)))
     def _atalho(): b, x = _b(); b.attention.O.data *= 0; b.mlp.c.data *= 0; return np.allclose(b(x).data, x.data)
     def _bloco(): b, x = _b(); y = x + b.attention(b.norm1(x)); return np.allclose(b(x).data, (y + b.mlp(b.norm2(y))).data)
     ''', erradas=[("mean = x.mean(axis=-1, keepdims=True)", "mean = x.mean(axis=0, keepdims=True)"), ("x + self.mlp(self.norm2(x))", "self.mlp(self.norm2(x))"), ("x + self.attention(self.norm1(x))", "self.norm1(x + self.attention(x))")]),
   com(numero(L("No teste, um modelo tem entropia cruzada média de 1,2 por token (log natural). Qual é a perplexidade?", "On the test set, a model has a mean cross-entropy of 1.2 per token (natural log). What is its perplexity?"), 3.32,
     L("e¹·² = **3,32**: em média, o modelo hesita como quem escolhe entre 3,3 opções iguais. Um modelo que chuta entre 50 mil tokens tem perplexidade 50 mil. Só compare perplexidades com o **mesmo tokenizador**: pedaços maiores mudam a conta.", "e¹·² = **3.32**: on average, the model hesitates like someone choosing between 3.3 equal options. A model guessing among 50 thousand tokens has perplexity 50 thousand. Only compare perplexities with the **same tokeniser**: larger pieces change the sums."),
     [L("Perplexidade é a exponencial da entropia cruzada.", "Perplexity is the exponential of the cross-entropy."), L("e¹ = 2,718 e e⁰·² = 1,221. Multiplique.", "e¹ = 2.718 and e⁰·² = 1.221. Multiply.")], tolerancia=0.03),
     p("A perda de um modelo de linguagem é difícil de sentir. Por isso ela costuma ser contada como **perplexidade = e^perda**.", "A language model's loss is hard to feel. That is why it is usually reported as **perplexity = e^loss**."),
     p("**Exemplo.** Um dado de 6 lados: a melhor previsão dá 1/6 a cada face, perda ln 6 = 1,79 e perplexidade e¹·⁷⁹ = **6**.", "**Example.** A 6-sided die: the best prediction gives 1/6 to each face, loss ln 6 = 1.79 and perplexity e¹·⁷⁹ = **6**.")),
   codigo(L("O treino: prever o próximo token", "Training: predict the next token"), '''
     def train(model, ids, steps=250, batch=32, lr=0.01, seed=0):
         rng = np.random.default_rng(seed)
         opt = AdamW(model.params, lr=lr)
         history = []
         for k in range(steps):
             chosen = ids[rng.integers(0, len(ids), batch)]      # (batch, 9)
             x = «=chosen[:, :-1]=»
             y = «=chosen[:, 1:]=»
             logits = model(x)                                   # (batch, 8, V)
             loss = cross_entropy(logits.reshape(-1, V), «=y.reshape(-1)=»)
             opt.zero_grad()
             loss.backward()
             opt.lr = rate(k, steps, lr)       # «sobe por 20 passos e depois desce|rises for 20 steps and then falls»
             opt.step()
             history.append(loss.item())
         return history

     print(text(train_ids[0]))
     model = GPT(V, length=8, D=32, heads=2, blocks=1)
     history = train(model, train_ids)
     print("«perda inicial|initial loss»:", round(history[0], 2), "  ln V =", round(np.log(V), 2))
     print("«perda final|final loss»:", round(np.mean(history[-20:]), 3))
     plotar(history, nome="«perda|loss»", tinta="rosa")
     ''',
     [("abs(history[0] - np.log(V)) < .3", L("A perda inicial deveria ficar perto de ln(V). Os alvos são ids inteiros, achatados para combinar com os logits?", "The initial loss should be close to ln(V). Are the targets integer ids, flattened to match the logits?")),
      ("np.mean(history[-20:]) > .5", L("Perda boa demais. O modelo está recebendo a resposta: y tem de ser x **deslocado** uma casa, e não o próprio x.", "The loss is too good. The model is being given the answer: y must be x **shifted** by one, not x itself.")),
      ("_proximo()", L("O modelo treinou, mas não para prever o token **seguinte**. x fica sem o último token e y sem o primeiro.", "The model trained, but not to predict the **next** token. x drops the last token and y drops the first."))],
     L("Repare onde a curva para: perto de 0,85, e não de 0. O primeiro animal, o verbo e o segundo animal são sorteados, e ninguém consegue prevê-los: o mínimo possível é ln(12 · 6 · 11) / 8 = **0,834**. Se a perda de **treino** passar abaixo disso, o modelo está decorando. Texto de verdade também tem um piso, só que ninguém sabe qual é.",
       "Notice where the curve stops: near 0.85, not 0. The first animal, the verb and the second animal are drawn at random, and nobody can predict them: the lowest possible value is ln(12 · 6 · 11) / 8 = **0.834**. If the **training** loss goes below that, the model is memorising. Real text has a floor too, except nobody knows what it is."),
     [L("São 9 tokens por frase e 8 previsões.", "There are 9 tokens per sentence and 8 predictions."), L("x = chosen[:, :-1] e y = chosen[:, 1:].", "x = chosen[:, :-1] and y = chosen[:, 1:]."), L("Para combinar com (B·T, V), y vira um vetor: y.reshape(-1).", "To match (B·T, V), y becomes a vector: y.reshape(-1).")],
     licao=[p("O corpus tem uma regra escondida: \"o polvo viu a carpa e a carpa viu o polvo\". A segunda metade repete a primeira com os papéis trocados. Para simplificar, cada animal com artigo é um token só, como um BPE faria com um pedaço muito frequente. Uma tabela de \"que palavra vem depois de qual\" nunca aprenderia isso: é preciso **olhar para trás**.",
               "The corpus has a hidden rule: \"the octopus saw the carp and the carp saw the octopus\". The second half repeats the first with the roles swapped. For simplicity, each animal with its article is a single token, as a BPE would do with a very frequent piece. A table of \"which word follows which\" would never learn this: it takes **looking back**.")],
     pronto=L("`GPT(vocab, length, D, heads, blocks, seed)` com o seu bloco; `train_ids` (592 frases de 9 tokens); `V` = 20; `text(ids)`; `rate`.", "`GPT(vocab, length, D, heads, blocks, seed)` with your block; `train_ids` (592 sentences of 9 tokens); `V` = 20; `text(ids)`; `rate`."),
     antes=MODELO, visor={"eixos": {"x": L("passo", "step"), "y": L("perda", "loss")}},
     prova='''
     def _proximo():
         with no_grad(): q = model(val_ids[:, :-1]).data.argmax(-1)
         return (q[:, 4:7] == val_ids[:, 5:8]).mean() > .8
     ''', erradas=[("y = chosen[:, 1:]", "y = chosen[:, :-1]"), ("x = chosen[:, :-1]", "x = chosen[:, 1:]"), ("y.reshape(-1)", "y.T.reshape(-1)")]),
   codigo(L("Escolher a próxima palavra", "Choosing the next word"), '''
     def sample(logits, temperature, top_k, rng):
         """logits (V,) -> «o id sorteado|the drawn id»
         temperature = 0: «sempre o mais provável|always the most likely»; top_k = None: «sem corte|no cut-off»"""
         if temperature == 0:
             return int(«=logits.argmax()=»)
         if top_k is not None:
             limit = np.sort(logits)[«=-top_k=»]
             logits = np.where(logits >= limit, logits, «=-np.inf=»)
         z = «=logits / temperature=»
         p = np.exp(z - z.max())
         return int(rng.choice(len(p), p=p / p.sum()))

     words = "«água lago rio pedra banana|water lake river stone banana»".split()
     logits = np.array([2.0, 1.5, 1.0, 0.0, -2.0])
     for temperature, top_k in ((0, None), (0.5, None), (1.0, None), (2.0, None), (1.0, 2)):
         rng = np.random.default_rng(0)
         ids = [sample(logits, temperature, top_k, rng) for _ in range(2000)]
         share = np.bincount(ids, minlength=5) / 2000
         print(f"T={temperature:<4} top_k={str(top_k):5s}", dict(zip(words, share.round(2).tolist())))
     ''',
     [("[sample(np.array([0., 3, 1]), 0, k, np.random.default_rng(s)) for s in range(5) for k in (None, 2)] == [1] * 10", L("Com temperatura 0 a escolha é sempre a do maior logit, sem sorteio e sem divisão por zero.", "At temperature 0 the choice is always the largest logit, with no draw and no division by zero.")),
      ("_dist(1., None) and _dist(.5, None) and _dist(2., None)", L("As frequências não batem com softmax(logits / T). Dividir por T: menor que 1 concentra, maior que 1 espalha.", "The frequencies do not match softmax(logits / T). Divide by T: below 1 it concentrates, above 1 it spreads.")),
      ("_dist(1., 2) and _dist(.7, 3) and _dist(1., 5)", L("O top-k está errado. Sobram os k maiores logits e os outros viram −∞ (logit 0 ainda teria chance: e⁰ = 1).", "The top-k is wrong. The k largest logits remain and the rest become −∞ (logit 0 would still have a chance: e⁰ = 1)."))],
     L("Com T = 2, \"banana\" sai em cerca de 5% das vezes; com T = 0,5, quase nunca. O top-k corta a cauda de vez: em 50 mil tokens, a soma de milhares de opções absurdas não é pequena, e uma escolha ruim contamina todo o resto do texto. O primo dele, top-p, corta pela soma de probabilidade, e não pelo número de opções.",
       "At T = 2, \"banana\" comes out about 5% of the time; at T = 0.5, almost never. Top-k cuts the tail altogether: among 50 thousand tokens, thousands of absurd options do not add up to little, and one bad choice contaminates the rest of the text. Its cousin, top-p, cuts by total probability rather than by number of options."),
     [L("np.sort ordena do menor para o maior: o k-ésimo maior fica em [-top_k].", "np.sort goes from smallest to largest: the k-th largest is at [-top_k]."), L("Para dar probabilidade zero, o logit vira −np.inf.", "To give zero probability, the logit becomes −np.inf."), L("z = logits / temperature", "z = logits / temperature")],
     licao=[p("O modelo devolve logits; alguém precisa escolher **uma** palavra. Dividir por T antes do softmax regula o risco: com logits 2 e 0, a segunda opção tem 12% com T = 1, 27% com T = 2 e 2% com T = 0,5. O top-k só deixa os k maiores no sorteio.", "The model returns logits; someone has to choose **one** word. Dividing by T before softmax sets the risk: with logits 2 and 0, the second option gets 12% at T = 1, 27% at T = 2 and 2% at T = 0.5. Top-k only leaves the k largest in the draw.")],
     prova='''
     def _dist(T, k):
         l = np.array([2., 1.5, 1., 0., -2.]); r = np.random.default_rng(9); f = np.bincount([sample(l.copy(), T, k, r) for _ in range(4000)], minlength=5) / 4000
         p = np.exp(l / T); p[k or 5:] = 0; p /= p.sum(); return np.abs(f - p).max() < .03 and np.all(f[p == 0] == 0)
     ''', erradas=[("logits / temperature", "logits * temperature"), ("-np.inf)", "0)"), ("[-top_k]", "[top_k - 1]"), ("logits.argmax()", "logits.argmin()")]),
   codigo(L("Sozinho: o seu modelo escreve", "On your own: your model writes"), '''
     def perplexity(model, ids):
         """«e elevado à entropia cruzada média de prever cada próximo token|e to the mean cross-entropy of predicting each next token»"""
         #+ return ___
         with no_grad():  #!
             loss = cross_entropy(model(ids[:, :-1]).reshape(-1, V), ids[:, 1:].reshape(-1))  #!
         return float(np.exp(loss.item()))  #!

     def generate(model, prompt, new_tokens, temperature=1.0, top_k=None, seed=0):
         """prompt: «lista de ids; devolve a lista com new_tokens ids a mais|list of ids; returns the list with new_tokens more ids»"""
         #+ return ___
         rng, ids = np.random.default_rng(seed), list(prompt)  #!
         for _ in range(new_tokens):  #!
             with no_grad():  #!
                 logits = model(np.array([ids[-model.length:]])).data[0, -1]  #!
             ids.append(sample(logits, temperature, top_k, rng))  #!
         return ids  #!

     # «escolha o tamanho (até 20 mil parâmetros), escreva o treino e deixe o modelo pronto em `model`|choose the size (up to 20,000 parameters), write the training, leave the result in `model`»
     #+ model = ___
     model = GPT(V, length=8, D=32, heads=2, blocks=1, seed=0)  #!
     rng, opt = np.random.default_rng(0), AdamW(model.params, lr=0.01)  #!
     for k in range(250):  #!
         batch = train_ids[rng.integers(0, len(train_ids), 32)]  #!
         loss = cross_entropy(model(batch[:, :-1]).reshape(-1, V), batch[:, 1:].reshape(-1))  #!
         opt.zero_grad()  #!
         loss.backward()  #!
         opt.lr = rate(k, 250, 0.01)  #!
         opt.step()  #!

     print("«parâmetros|parameters»:", sum(p.data.size for p in model.params))
     print("«perplexidade no treino|training perplexity»:", round(perplexity(model, train_ids), 3))
     print("«perplexidade na validação|validation perplexity»:", round(perplexity(model, val_ids), 3),
           "  («o mínimo possível é|the lowest possible is» 2.303)")
     for seed in range(4):
         print(text(generate(model, [DOT], 8, seed=seed)))
     ''',
     [("_ppl()", L("A perplexidade não bate num modelo de teste. É exp da perda **média**, com x = ids sem o último e y = ids sem o primeiro. Um modelo que não sabe nada deve dar V = 20.", "The perplexity does not match on a test model. It is exp of the **mean** loss, with x = ids without the last and y = ids without the first. A model that knows nothing must give V = 20.")),
      ("_gera()", L("`generate` precisa devolver o prompt mais new_tokens ids, usando só os logits da **última** posição, e o que ela gera entra na leitura seguinte.", "`generate` must return the prompt plus new_tokens ids, using only the logits at the **last** position, and what it generates goes into the next reading.")),
      ("_longo()", L("Com um texto maior que o contexto do modelo, `generate` quebrou. Passe só os últimos `model.length` tokens.", "With a text longer than the model's context, `generate` broke. Pass only the last `model.length` tokens.")),
      ("sum(q.data.size for q in model.params) <= 20000", L("O modelo passou de 20 mil parâmetros. Para esta regra, um bloco com D = 32 já sobra.", "The model exceeds 20 thousand parameters. For this rule, one block with D = 32 is plenty.")),
      ("perplexity(model, _sec) <= 2.6", L("A perplexidade nas frases secretas passou de 2,6. Use taxa perto de 0,01 que cai no fim (`rate`). Se o laço já é o da etapa 4, foi azar da semente (acontece em cerca de 1 a cada 6): treine 400 passos ou troque a semente.", "Perplexity on the secret sentences is above 2.6. Use a rate near 0.01 that falls at the end (`rate`). If your loop is already the one from stage 4, it was an unlucky seed (it happens about 1 time in 6): train for 400 steps or change the seed.")),
      ("_regra() >= .9", L("Dei só a primeira metade de 100 frases **que o modelo nunca viu**, e ele errou a segunda em mais de 10%. A perda está boa, mas a regra ainda não foi aprendida: mais passos ou outra semente.", "I gave only the first half of 100 sentences **the model has never seen**, and it got the second half wrong in more than 10%. The loss is good, but the rule has not been learned yet: more steps or another seed."))],
     L("Você tem um modelo de linguagem completo. Ele acerta a segunda metade de frases que nunca leu, e só consegue isso porque a atenção volta às posições certas. As peças são as mesmas de um modelo de bilhões de parâmetros; o que muda é a escala, os dados e, depois, o ajuste para seguir instruções.",
       "You have a complete language model. It gets the second half right for sentences it has never read, and it can only do so because attention goes back to the right positions. The parts are the same as in a model with billions of parameters; what changes is the scale, the data and, later, the tuning to follow instructions."),
     [L("perplexity: a mesma conta do treino, sem backward, dentro de no_grad(), e np.exp no fim.", "perplexity: the same computation as in training, without backward, inside no_grad(), and np.exp at the end."), L("generate: laço; model(np.array([ids])) tem shape (1, T, V); interessa .data[0, -1].", "generate: a loop; model(np.array([ids])) has shape (1, T, V); you want .data[0, -1]."), L("Contexto: ids[-model.length:].", "Context: ids[-model.length:]."), L("O treino é o da etapa 4, com 250 passos, lote de 32 e lr 0,01.", "Training is the one from stage 4, with 250 steps, batch of 32 and lr 0.01.")],
     licao=[p("Três entregas: `perplexity`, `generate` e um `model` treinado. O que se cobra: até **20 mil parâmetros**; perplexidade de no máximo **2,6** em 100 frases secretas; e, dada a primeira metade de cada uma, acertar a segunda em **90%** delas.", "Three deliverables: `perplexity`, `generate` and a trained `model`. What is required: up to **20 thousand parameters**; perplexity of at most **2.6** on 100 secret sentences; and, given the first half of each, getting the second half right in **90%** of them.")],
     pronto=L("`GPT`, `AdamW`, `cross_entropy`, `no_grad`, `rate(k, steps, top)`, `sample`, `text`; `train_ids` (592 frases), `val_ids` (100); `V` = 20; `DOT` = 19, o ponto, que também abre cada frase.", "`GPT`, `AdamW`, `cross_entropy`, `no_grad`, `rate(k, steps, top)`, `sample`, `text`; `train_ids` (592 sentences), `val_ids` (100); `V` = 20; `DOT` = 19, the full stop, which also opens each sentence."), sozinho=True, antes=MODELO,
     prova='''
     class _Fixo:
         length = 4; params = []
         def __call__(self, ids):
             ids = np.asarray(ids)
             if ids.shape[1] > 4: raise ValueError("longo")
             return Tensor(np.eye(V)[(ids + 1) % V] * 3)
     def _ppl():
         m = _Fixo(); a = np.array([[0, 1, 2, 9], [4, 5, 7, 8]]); s = np.exp(3) + V - 1; z = _Fixo(); f = -np.log(np.array([np.exp(3)] * 4 + [1.] * 2) / s).mean()
         class Z(_Fixo):
             def __call__(self, ids): return super().__call__(ids) * 0
         return np.isclose(perplexity(m, a), np.exp(f)) and np.isclose(perplexity(Z(), a), V)
     def _gera(): return [int(i) for i in generate(_Fixo(), [3, 7], 2, temperature=0)] == [3, 7, 8, 9]
     def _longo():
         try: return [int(i) for i in generate(_Fixo(), [1, 2, 3], 7, temperature=0)] == list(range(1, 11))
         except ValueError: return False
     def _regra(): return np.mean([list(map(int, generate(model, list(s[:5]), 3, temperature=0)))[5:] == list(s[5:8]) for s in _sec])
     ''', erradas=[(".data[0, -1]", ".data[0, 0]"), ("ids[-model.length:]", "ids"), ("np.exp(loss.item())", "loss.item()"), ("range(250)", "range(15)"), ("D=32, heads=2, blocks=1", "D=64, heads=2, blocks=2")])],
  L("GPT = tokens + posição + N × (x + atenção(norma), x + MLP(norma)) + logits. Perda inicial **ln V**; perplexidade **e^perda**; temperatura e top-k só mexem na **escolha**, e não no modelo.", "GPT = tokens + position + N × (x + attention(norm), x + MLP(norm)) + logits. Initial loss **ln V**; perplexity **e^loss**; temperature and top-k only change the **choice**, not the model."),
  [L("Quase ninguém treina um modelo grande do zero. O trabalho comum é avaliar, ajustar com LoRA (última parte do curso) e servir com cache e quantização. Para isso, saber ler perplexidade e temperatura já paga a oficina.", "Almost nobody trains a large model from scratch. The usual work is to evaluate, tune with LoRA (later in the course) and serve with cache and quantisation. For that, knowing how to read perplexity and temperature already pays for this workshop."),
   L("Limite: perplexidade baixa quer dizer \"prevê bem este tipo de texto\", e não \"diz a verdade\" nem \"é útil\". E seu modelo só conhece 20 tokens e uma regra.", "Limit: low perplexity means \"predicts this kind of text well\", not \"tells the truth\" or \"is useful\". And your model only knows 20 tokens and one rule.")],
  ["https://arxiv.org/abs/1508.07909", "https://github.com/karpathy/nanoGPT", "https://arxiv.org/abs/2002.04745"])
