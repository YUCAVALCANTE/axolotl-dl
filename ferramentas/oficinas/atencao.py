"""Oficina 10 (mundo 13): atenção, máscara causal, várias cabeças e cache KV."""
from oficinas.base import *  # noqa: F403

SOFT = '''
def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)
def attention(Q, K, V, mask=None):
    s = Q @ np.swapaxes(K, -1, -2) / np.sqrt(K.shape[-1])
    if mask is not None: s = np.where(mask, s, -1e9)
    w = softmax(s); return w @ V, w
'''

O = oficina("atencao", 13, "olhar", L("Atenção, da conta ao cache", "Attention, from the sums to the cache"),
  L("Q, K e V, a máscara que esconde o futuro, várias cabeças e o cache que faz um modelo grande responder rápido.", "Q, K and V, the mask that hides the future, several heads and the cache that makes a large model answer fast."),
  "axolotl", 80,
  L("A memória de tamanho fixo do Téo não aguenta frases longas. A saída da atenção é outra: **não resumir**. Guarda-se tudo e, a cada palavra, a rede pergunta \"o que aqui me interessa agora?\". O Axolotl quer que você escreva essa pergunta em quatro linhas e depois faça a mesma conta ficar barata.",
    "Téo's fixed-size memory cannot handle long sentences. Attention takes another way out: **do not summarise**. Everything is kept and, at each word, the network asks \"what here matters to me now?\". Axolotl wants you to write that question in four lines and then make the same computation cheap."),
  [p("**Attention(Q, K, V) = softmax(Q·Kᵀ / √d) · V.** Cada posição faz uma pergunta (Q), cada posição oferece uma etiqueta (K) e um conteúdo (V). A nota é o produto pergunta · etiqueta; o softmax transforma as notas em pesos; a resposta é a média ponderada dos conteúdos.",
     "**Attention(Q, K, V) = softmax(Q·Kᵀ / √d) · V.** Each position asks a question (Q), each position offers a label (K) and a content (V). The score is the product question · label; softmax turns scores into weights; the answer is the weighted average of the contents."),
   ler('''
   Q = [1, 0]                 # «a pergunta|the question»
   K = [[1, 0], [0, 1]]       # «duas etiquetas|two labels»
   V = [[10, 0], [0, 20]]     # «dois conteúdos|two contents»
   # «notas:|scores:»  [1, 0]        / √2 -> [0.707, 0]
   # softmax:  e^0.707 = 2.028 ;  2.028 / (2.028 + 1) = 0.670 -> [0.670, 0.330]
   # «saída:|output:» 0.670·[10, 0] + 0.330·[0, 20] = [6.70, 6.60]
   ''', "A pergunta parece mais com a primeira etiqueta, e a resposta puxa mais do primeiro conteúdo.", "The question looks more like the first label, and the answer draws more from the first content."),
   p("**Por que dividir por √d?** Se q e k têm d números de variância 1, o produto q·k tem variância d. Com d = 512, notas de ±22 são comuns, o softmax vira quase 0 ou 1 e o gradiente some. Dividir por √d devolve a variância para 1.",
     "**Why divide by √d?** If q and k have d numbers with variance 1, the product q·k has variance d. With d = 512, scores of ±22 are common, softmax becomes almost 0 or 1 and the gradient vanishes. Dividing by √d brings the variance back to 1."),
   tabela([L("Peça", "Piece"), "shape"], [["Q, K, V", "(B, T, D)"], [L("notas e pesos", "scores and weights"), "(B, T, T)"], [L("saída", "output"), "(B, T, D)"]], L("A tabela T × T é o preço: dobrar o texto quadruplica a conta", "The T × T table is the price: doubling the text quadruples the work"))],
  [termo("Q, K, V", L("Query, key e value: três projeções lineares da mesma entrada, com pesos aprendidos.", "Query, key and value: three linear projections of the same input, with learned weights.")),
   termo(L("Causal", "Causal"), L("Que só olha para o presente e o passado. Um gerador de texto precisa ser assim.", "Looking only at the present and the past. A text generator must be like this."))],
  [codigo(L("A atenção em quatro linhas", "Attention in four lines"), '''
     def softmax(z):
         e = np.exp(z - z.max(axis=-1, keepdims=True))
         return e / e.sum(axis=-1, keepdims=True)

     def attention(Q, K, V):
         """Q (..., T, d), K (..., S, d), V (..., S, m) -> «saída|output» (..., T, m), «pesos|weights» (..., T, S)"""
         d = K.shape[-1]
         scores = «=Q @ np.swapaxes(K, -1, -2) / np.sqrt(d)=»
         weights = softmax(scores)
         return «=weights @ V=», weights

     # «o exemplo do guia|the example from the guide»
     out, w = attention(np.array([[1.0, 0]]), np.eye(2), np.array([[10.0, 0], [0, 20]]))
     print("«pesos|weights»", w.round(3), "«saída|output»", out.round(2))

     words = "«o axolotl que mora no lago dorme|the axolotl that lives in the lake sleeps»".split()
     out, w = attention(E, E, E)
     imagem([w], ["«pesos de atenção|attention weights»"])
     print(words[-1], "->", {word: round(float(p), 2) for word, p in zip(words, w[-1])})
     ''',
     [("_forma()", L("Os shapes não fecham para T = 3 perguntas e S = 5 etiquetas: os pesos têm de sair (…, 3, 5). Troque só os dois últimos eixos de K, para funcionar também com lote.", "The shapes do not work for T = 3 questions and S = 5 labels: the weights must come out as (…, 3, 5). Swap only the last two axes of K, so it also works with a batch.")),
      ("np.allclose(attention(np.array([[1.0, 0]]), np.eye(2), np.eye(2))[1], [[.66976, .33024]], atol=1e-3)", L("No exemplo do guia os pesos deveriam ser 0,670 e 0,330. Você dividiu por √d, com d = 2? (Sem dividir dá 0,731.)", "In the guide's example the weights should be 0.670 and 0.330. Did you divide by √d, with d = 2? (Without dividing you get 0.731.)")),
      ("_media()", L("Os pesos estão certos; a saída é a média ponderada de V: pesos @ V.", "The weights are right; the output is the weighted average of V: weights @ V."))],
     L("Uma busca num dicionário devolve um único valor; a atenção devolve uma mistura, e por isso tem derivada e pode ser treinada. Nada aqui sabe a **ordem** das palavras: embaralhe as linhas de K e V juntas e a saída não muda. Por isso existem os embeddings de posição.",
       "A dictionary lookup returns a single value; attention returns a blend, and that is why it has a derivative and can be trained. Nothing here knows the **order** of the words: shuffle the rows of K and V together and the output does not change. That is why positional embeddings exist."),
     [L("Q @ Kᵀ, onde só os dois últimos eixos de K trocam: np.swapaxes(K, -1, -2).", "Q @ Kᵀ, where only the last two axes of K swap: np.swapaxes(K, -1, -2)."), L("Divida por np.sqrt(d).", "Divide by np.sqrt(d)."), L("Saída: weights @ V.", "Output: weights @ V.")],
     licao=[p("Escreva a fórmula do guia. Ela tem de funcionar para uma frase, `(T, d)`, e para um lote de frases, `(B, T, d)`: mexa só nos dois últimos eixos.", "Write the guide's formula. It must work for one sentence, `(T, d)`, and for a batch of sentences, `(B, T, d)`: only touch the last two axes.")],
     pronto=L("`E`: um vetor de 16 números para cada palavra da frase, montado à mão para \"dorme\" combinar com \"axolotl\" (numa rede, o treino faria isso).", "`E`: a 16-number vector for each word in the sentence, built by hand so that \"sleeps\" matches \"axolotl\" (in a network, training would do this)."),
     antes='''
     _r = np.random.default_rng(1); E = _r.normal(0, .55, («7|8», 16)); E[-1] = E[1] * .9 + E[-1] * .5
     ''',
     prova='''
     def _forma():
         r = np.random.default_rng(0); o, w = attention(r.normal(size=(2, 3, 4)), r.normal(size=(2, 5, 4)), r.normal(size=(2, 5, 6))); return o.shape == (2, 3, 6) and w.shape == (2, 3, 5)
     def _media():
         r = np.random.default_rng(1); Q, K, V = r.normal(size=(3, 4)), r.normal(size=(5, 4)), r.normal(size=(5, 6)); o, w = attention(Q, K, V)
         q = np.exp(Q @ K.T / 2); q /= q.sum(1, keepdims=True); return np.allclose(w, q) and np.allclose(o, q @ V)
     ''', erradas=[(" / np.sqrt(d)", ""), ("weights @ V", "scores @ V"), ("np.swapaxes(K, -1, -2)", "K.T")]),
   codigo(L("Esconda o futuro", "Hide the future"), '''
     def causal_mask(T):
         """(T, T) «de True e False: True onde a posição da linha pode olhar a da coluna|of True and False: True where the row's position may look at the column's»"""
         return «=np.tril(np.ones((T, T), bool))=»

     def causal_attention(Q, K, V):
         d, T = K.shape[-1], Q.shape[-2]
         scores = Q @ np.swapaxes(K, -1, -2) / np.sqrt(d)
         scores = np.where(causal_mask(T), scores, «=-1e9=»)
         weights = softmax(scores)
         return weights @ V, weights

     x = np.random.default_rng(0).normal(size=(6, 8))
     out, w = causal_attention(x, x, x)
     print(w.round(2))
     imagem([w], ["«com máscara|with mask»"])
     changed = x.copy()
     changed[4] += 100          # «mexe só na 5ª palavra|changes only the 5th word»
     out2, _ = causal_attention(changed, changed, changed)
     print("«linhas que mudaram|rows that changed»:", np.where(np.abs(out2 - out).max(axis=1) > 1e-9)[0])
     ''',
     [("causal_mask(4).shape == (4, 4) and np.all(np.diag(causal_mask(4)))", L("Cada palavra precisa poder olhar para **si mesma**: a diagonal é True. Sem ela, a primeira palavra não teria para onde olhar.", "Each word must be able to look at **itself**: the diagonal is True. Without it, the first word would have nowhere to look.")),
      ("_futuro()", L("Mudei uma palavra e a saída de uma palavra **anterior** mudou: o futuro vazou. Triângulo de baixo é o passado, de cima é o futuro.", "I changed a word and the output of an **earlier** word changed: the future leaked. The lower triangle is the past, the upper one the future.")),
      ("np.allclose(causal_attention(_q * 3, _q, _q)[1].sum(-1), 1) and np.abs(np.triu(causal_attention(_q * 3, _q, _q)[1], 1)).max() < 1e-12", L("O futuro ainda recebe um pouco de peso. Zero **antes** do softmax não é zero depois: e⁰ = 1. Use um número muito negativo, como −1e9.", "The future still gets some weight. Zero **before** softmax is not zero after: e⁰ = 1. Use a very negative number, such as −1e9.")),
      ("_passado()", L("O futuro está escondido, mas o passado também foi cortado. Cada linha olha **todas** as colunas até ela.", "The future is hidden, but so is the past. Each row looks at **all** columns up to itself."))],
     L("Com a máscara, uma única passada treina T previsões ao mesmo tempo: cada linha prevê a próxima palavra sem espiar. É esse paralelismo, impossível na RNN, que tornou os modelos grandes viáveis.",
       "With the mask, a single pass trains T predictions at once: each row predicts the next word without peeking. That parallelism, impossible in an RNN, is what made large models feasible."),
     [L("np.tril guarda o triângulo de baixo, com a diagonal.", "np.tril keeps the lower triangle, with the diagonal."), L("np.tril(np.ones((T, T), bool))", "np.tril(np.ones((T, T), bool))"), L("O valor proibido precisa virar e^(muito negativo) ≈ 0.", "The forbidden value must become e^(very negative) ≈ 0.")],
     licao=[p("Um gerador de texto não pode espiar a palavra que vai prever. Monte a máscara e use-a **antes** do softmax: a nota proibida vira um número tão negativo que o peso dela some. O programa mexe na 5ª palavra (linha 4, contando do 0) e mostra que linhas mudaram: só podem ser da 4 em diante.", "A text generator must not peek at the word it will predict. Build the mask and use it **before** softmax: a forbidden score becomes so negative that its weight vanishes. The program changes the 5th word (row 4, counting from 0) and shows which rows changed: only row 4 onwards may.")],
     pronto=L("`softmax`, da etapa anterior.", "`softmax`, from the previous stage."), antes=SOFT,
     prova='''
     _q = np.random.default_rng(5).normal(size=(7, 4))
     def _futuro():
         a = causal_attention(_q, _q, _q)[0]; b = _q.copy(); b[5] = b[5] * 9; c = causal_attention(b, b, b)[0]; return np.allclose(a[:5], c[:5]) and not np.allclose(a[5], c[5])
     def _passado(): w = causal_attention(_q, _q, _q)[1]; return all(np.all(w[i, :i + 1] > 1e-9) for i in range(7))
     ''', erradas=[("np.tril(", "np.triu("), ("-1e9", "0"), ("np.tril(np.ones((T, T), bool))", "np.tril(np.ones((T, T), bool), -1)"), ("np.tril(np.ones((T, T), bool))", "np.eye(T, dtype=bool)")]),
   escolha(L("Um colega faz diferente: calcula o softmax sem máscara e depois **zera** os pesos do futuro. O que acontece?", "A colleague does it differently: computes softmax without a mask and then **zeroes** the future's weights. What happens?"),
     [(L("O futuro não entra na média, mas ainda influencia: as linhas somam menos de 1, e o quanto falta depende dele", "The future is left out of the average but still has influence: the rows add to less than 1, and the shortfall depends on it"), True, L("O denominador do softmax já somou as notas do futuro. O tamanho da saída conta algo sobre palavras que ninguém devia ter visto.", "Softmax's denominator has already added up the future's scores. The size of the output says something about words nobody should have seen.")),
      (L("Dá exatamente no mesmo: um peso zerado depois do softmax equivale a uma nota de menos infinito antes dele", "It is exactly the same: a weight zeroed after softmax is equivalent to a score of minus infinity before it"), False, L("Com −∞ antes, o denominador soma só o permitido e a linha soma 1. Zerando depois, o denominador ainda inclui o futuro.", "With −∞ before, the denominator adds only what is allowed and the row adds to 1. Zeroing afterwards, the denominator still includes the future.")),
      (L("O treino funciona igual, e só a geração fica mais lenta: o softmax passa a calcular posições que serão descartadas", "Training works the same and only generation gets slower: softmax now computes positions that will be thrown away"), False, L("O custo é parecido nos dois casos. O defeito é de vazamento, e aparece como perda de treino boa demais.", "The cost is similar in both cases. The flaw is leakage, and it shows up as a training loss that is too good."))],
     L("É um vazamento sutil: a perda de treino fica um pouco melhor do que devia e a geração, sem futuro para espiar, sai pior. O teste da etapa 2 (mexer no futuro e olhar o passado) pega os dois casos.", "It is a subtle leak: training loss gets a little better than it should, and generation, with no future to peek at, comes out worse. The test from stage 2 (change the future, look at the past) catches both cases."),
     [L("Escreva o denominador do softmax nos dois casos.", "Write softmax's denominator in both cases."), L("Quanto somam os pesos de uma linha depois de zerar alguns?", "What do a row's weights add up to after zeroing some?")]),
   codigo(L("Várias cabeças", "Several heads"), '''
     def split_heads(x, heads):
         """(B, T, D) -> (B, heads, T, D / heads)"""
         B, T, D = x.shape
         return «=x.reshape(B, T, heads, D // heads).transpose(0, 2, 1, 3)=»

     def join_heads(x):
         """(B, heads, T, d) -> (B, T, heads · d)"""
         B, heads, T, d = x.shape
         return «=x.transpose(0, 2, 1, 3).reshape(B, T, heads * d)=»

     def multi_head(x, Wq, Wk, Wv, Wo, heads):
         Q, K, V = (split_heads(x @ W, heads) for W in (Wq, Wk, Wv))
         mask = np.tril(np.ones((x.shape[1], x.shape[1]), bool))
         out, weights = attention(Q, K, V, mask)
         return «=join_heads(out) @ Wo=», weights

     rng = np.random.default_rng(0)
     x = rng.normal(size=(2, 6, 16))
     Ws = [rng.normal(0, 0.3, (16, 16)) for _ in range(4)]
     out, w = multi_head(x, *Ws, heads=4)
     print(x.shape, "->", split_heads(x, 4).shape, "->", out.shape)
     imagem(list(w[0]), [f"«cabeça|head» {i}" for i in range(4)])
     ''',
     [("split_heads(np.zeros((2, 6, 16)), 4).shape == (2, 4, 6, 4)", L("split_heads precisa levar (2, 6, 16) a (2, 4, 6, 4): as cabeças passam para a frente do tempo.", "split_heads must take (2, 6, 16) to (2, 4, 6, 4): the heads move in front of time.")),
      ("_cabecas()", L("O shape está certo, mas os números foram misturados. A cabeça 0 deve receber os primeiros D/heads números de **cada palavra**. Primeiro reshape para (B, T, heads, d), depois transpose; um reshape direto embaralha tempo e cabeça.", "The shape is right but the numbers got mixed. Head 0 must receive the first D/heads numbers of **each word**. First reshape to (B, T, heads, d), then transpose; a direct reshape scrambles time and head.")),
      ("np.array_equal(join_heads(split_heads(_x, 3)), _x)", L("Juntar depois de separar deveria devolver o original. Desfaça na ordem contrária: transpose e depois reshape.", "Joining after splitting should return the original. Undo it in reverse order: transpose, then reshape.")),
      ("_tudo()", L("Separar e juntar funcionam, mas a saída não bate. Depois de juntar as cabeças, falta a projeção final Wo.", "Splitting and joining work, but the output does not match. After joining the heads, the final projection Wo is missing."))],
     L("Quatro cabeças de tamanho 4 custam o mesmo que uma de 16, mas cada uma pode olhar para um lugar diferente. O erro do reshape direto é traiçoeiro: o shape bate, a rede treina, e a qualidade fica misteriosamente pior.",
       "Four heads of size 4 cost the same as one of 16, but each can look at a different place. The direct-reshape bug is treacherous: the shape matches, the network trains, and quality is mysteriously worse."),
     [L("Só o último eixo se divide: D vira (heads, D // heads).", "Only the last axis splits: D becomes (heads, D // heads)."), L("transpose(0, 2, 1, 3) troca tempo e cabeças, na ida e na volta.", "transpose(0, 2, 1, 3) swaps time and heads, both ways."), L("Saída: join_heads(out) @ Wo.", "Output: join_heads(out) @ Wo.")],
     licao=[p("Uma cabeça só produz uma média por palavra. Com várias, cada uma olha para um lugar: os D números de cada palavra são repartidos entre as cabeças, cada cabeça faz a sua atenção, e no fim tudo é juntado e misturado por Wo. Escreva o separar e o juntar.", "A single head produces one average per word. With several, each looks at a different place: each word's D numbers are shared among the heads, each head does its own attention, and at the end everything is joined and mixed by Wo. Write the splitting and the joining.")],
     pronto=L("`attention(Q, K, V, mask)`, que aceita eixos extras na frente.", "`attention(Q, K, V, mask)`, which accepts extra leading axes."), antes=SOFT,
     prova='''
     _x = np.arange(2 * 5 * 12.).reshape(2, 5, 12)
     def _cabecas(): s = split_heads(_x, 3); return all(np.array_equal(s[:, h], _x[:, :, 4 * h:4 * h + 4]) for h in range(3))
     def _tudo():
         r = np.random.default_rng(2); x = r.normal(size=(1, 4, 6)); W = [r.normal(size=(6, 6)) for _ in range(4)]; m = np.tril(np.ones((4, 4), bool)); o = []
         for h in range(2):
             c = slice(3 * h, 3 * h + 3); o.append(attention(x[0] @ W[0][:, c], x[0] @ W[1][:, c], x[0] @ W[2][:, c], m)[0])
         return np.allclose(multi_head(x, *W, heads=2)[0][0], np.concatenate(o, 1) @ W[3])
     ''', erradas=[("x.reshape(B, T, heads, D // heads).transpose(0, 2, 1, 3)", "x.reshape(B, heads, T, D // heads)"), ("x.transpose(0, 2, 1, 3).reshape(B, T, heads * d)", "x.reshape(B, T, heads * d)"), ("join_heads(out) @ Wo", "join_heads(out)")]),
   codigo(L("Sozinho: o cache KV", "On your own: the KV cache"), '''
     class CachedAttention:
         """«Atenção causal que recebe UMA palavra por vez e lembra o que já calculou.|Causal attention that receives ONE word at a time and remembers past results.»"""
         def __init__(self, Wq, Wk, Wv, Wo, heads):
             self.Wq, self.Wk, self.Wv, self.Wo, self.heads = Wq, Wk, Wv, Wo, heads
             #+ ___
             self.K = self.V = None  #!

         def step(self, x_new):
             """x_new (B, 1, D) -> «saída só da palavra nova|output of the new word only» (B, 1, D)"""
             #+ return ___
             q, k, v = (split_heads(x_new @ W, self.heads) for W in (self.Wq, self.Wk, self.Wv))  #!
             self.K = k if self.K is None else np.concatenate([self.K, k], axis=2)  #!
             self.V = v if self.V is None else np.concatenate([self.V, v], axis=2)  #!
             out, _ = attention(q, self.K, self.V)  #!
             return join_heads(out) @ self.Wo  #!

     x = np.random.default_rng(1).normal(size=(1, 200, 32))

     COUNTER[0] = 0
     slow = np.concatenate([multi_head(x[:, :t + 1], *weights, 4)[:, -1:] for t in range(200)], axis=1)
     ops_slow = COUNTER[0]

     COUNTER[0] = 0
     cache = CachedAttention(*weights, 4)
     fast = np.concatenate([cache.step(x[:, t:t + 1]) for t in range(200)], axis=1)
     ops_fast = COUNTER[0]
     print("«maior diferença|largest difference»:", np.abs(slow - fast).max())
     print(f"«notas calculadas|scores computed»: {ops_slow:,} x {ops_fast:,}  ({ops_slow / ops_fast:.0f}x)")
     ''',
     [("_roda()", L("Uma palavra (B, 1, D) precisa devolver (B, 1, D), e a segunda chamada tem de funcionar depois da primeira.", "One word (B, 1, D) must return (B, 1, D), and the second call must work after the first.")),
      ("_igual()", L("As saídas não são iguais às da passada completa. A palavra nova pergunta (q) a **todas** as etiquetas guardadas, e inclui a sua própria: guarde K e V **antes** de calcular a atenção, no eixo do tempo.", "The outputs do not match the full pass. The new word asks (q) **all** the stored labels, including its own: store K and V **before** computing attention, along the time axis.")),
      ("_barato()", L("O resultado está certo, mas a conta não ficou barata: no passo t deveriam ser t notas por cabeça, e não t². Projete e pergunte só pela palavra nova.", "The result is right, but it did not get cheap: step t should take t scores per head, not t². Project and ask only for the new word.")),
      ("_separados()", L("Dois caches não podem dividir a memória: K e V pertencem a cada objeto.", "Two caches cannot share memory: K and V belong to each object."))],
     L("O passado não muda, então K e V antigos podem ser guardados. Gerar T palavras cai de ~T³/3 para ~T²/2 notas por cabeça. O preço é memória: num modelo com 32 camadas, 32 cabeças de K e V, tamanho 128 e 8.000 palavras em 16 bits, o cache ocupa 2 · 32 · 32 · 128 · 8.000 · 2 bytes ≈ **4,2 GB por conversa**.",
       "The past does not change, so old K and V can be stored. Generating T words drops from ~T³/3 to ~T²/2 scores per head. The price is memory: in a model with 32 layers, 32 K and V heads, size 128 and 8,000 words in 16 bits, the cache takes 2 · 32 · 32 · 128 · 8,000 · 2 bytes ≈ **4.2 GB per conversation**."),
     [L("O que não muda quando chega uma palavra nova? K e V das antigas.", "What does not change when a new word arrives? K and V of the old ones."), L("Projete só x_new e separe em cabeças: q, k, v têm shape (B, heads, 1, d).", "Project only x_new and split into heads: q, k, v have shape (B, heads, 1, d)."), L("O tempo é o eixo 2 depois de split_heads: np.concatenate([self.K, k], axis=2).", "Time is axis 2 after split_heads: np.concatenate([self.K, k], axis=2)."), L("Não precisa de máscara: o futuro ainda não existe no cache.", "No mask is needed: the future is not in the cache yet.")],
     licao=[p("Gerar texto é repetir: lê tudo, escolhe uma palavra, lê tudo de novo com ela. Do jeito ingênuo, a palavra 200 recalcula as notas das 199 anteriores. Quase todo esse trabalho já foi feito.", "Generating text is repetition: read everything, pick a word, read everything again with it. Done naively, word 200 recomputes the scores of the previous 199. Almost all of that work has already been done.")],
     pronto=L("`split_heads`, `join_heads`, `attention(Q, K, V, mask)`, `multi_head(x, Wq, Wk, Wv, Wo, heads)`, `weights` (as quatro matrizes) e `COUNTER`, que conta as notas calculadas.", "`split_heads`, `join_heads`, `attention(Q, K, V, mask)`, `multi_head(x, Wq, Wk, Wv, Wo, heads)`, `weights` (the four matrices) and `COUNTER`, which counts the scores computed."), sozinho=True,
     antes='''
     COUNTER = [0]
     def softmax(z): e = np.exp(z - z.max(axis=-1, keepdims=True)); return e / e.sum(axis=-1, keepdims=True)
     def attention(Q, K, V, mask=None):
         s = Q @ np.swapaxes(K, -1, -2) / np.sqrt(K.shape[-1]); COUNTER[0] += s.size
         if mask is not None: s = np.where(mask, s, -1e9)
         w = softmax(s); return w @ V, w
     def split_heads(x, heads): B, T, D = x.shape; return x.reshape(B, T, heads, D // heads).transpose(0, 2, 1, 3)
     def join_heads(x): B, h, T, d = x.shape; return x.transpose(0, 2, 1, 3).reshape(B, T, h * d)
     def multi_head(x, Wq, Wk, Wv, Wo, heads):
         T = x.shape[1]; return join_heads(attention(*(split_heads(x @ W, heads) for W in (Wq, Wk, Wv)), np.tril(np.ones((T, T), bool)))[0]) @ Wo
     _r = np.random.default_rng(0); weights = [_r.normal(0, .3, (32, 32)) for _ in range(4)]
     ''',
     prova='''
     _r = np.random.default_rng(7); _W = [_r.normal(size=(12, 12)) for _ in range(4)]; _x = _r.normal(size=(2, 9, 12))
     def _passos(c, x): return np.concatenate([c.step(x[:, t:t + 1]) for t in range(x.shape[1])], axis=1)
     def _roda(): return _passos(CachedAttention(*_W, 3), _x[:, :2]).shape == (2, 2, 12)
     def _igual(): return np.allclose(_passos(CachedAttention(*_W, 3), _x), multi_head(_x, *_W, 3))
     def _barato(): COUNTER[0] = 0; _passos(CachedAttention(*_W, 3), _x); return COUNTER[0] <= 2 * 3 * 45
     def _separados(): a, b = CachedAttention(*_W, 3), CachedAttention(*_W, 3); _passos(a, _x * 2); return np.allclose(_passos(b, _x), multi_head(_x, *_W, 3))
     ''', erradas=[("np.concatenate([self.V, v], axis=2)", "v"), ("attention(q, self.K, self.V)", "attention(split_heads(np.repeat(x_new, self.K.shape[2], 1) @ self.Wq, self.heads), self.K, self.V)"), ("join_heads(out) @ self.Wo", "join_heads(out)")])],
  L("Atenção é uma **média ponderada pela semelhança**. A máscara age **antes** do softmax; as cabeças separam o último eixo; o cache guarda K e V porque o passado não muda.", "Attention is an **average weighted by similarity**. The mask acts **before** softmax; heads split the last axis; the cache stores K and V because the past does not change."),
  [L("No PyTorch isso é `F.scaled_dot_product_attention(q, k, v, is_causal=True)`, que por baixo usa versões como a FlashAttention: a mesma conta, sem guardar a tabela T × T inteira. Lá a máscara usa −∞, e True quer dizer \"pode olhar\", como aqui; já no `nn.MultiheadAttention`, True quer dizer \"esconda\".", "In PyTorch this is `F.scaled_dot_product_attention(q, k, v, is_causal=True)`, which underneath uses versions such as FlashAttention: the same computation, without storing the whole T × T table. There the mask uses −∞, and True means \"may look\", as here; in `nn.MultiheadAttention`, however, True means \"hide\"."),
   L("O cache é o que mais ocupa memória ao servir um modelo. Daí nasceram truques como dividir K e V entre cabeças (GQA) e guardar o cache em 8 bits.", "The cache is what takes most memory when serving many conversations. That is where tricks such as sharing K and V between heads (GQA) and keeping the cache in 8 bits come from."),
   L("Limite: peso de atenção alto não prova que a palavra **causou** a resposta. É uma pista, não uma explicação.", "Limit: a high attention weight does not prove that the word **caused** the answer. It is a clue, not an explanation.")],
  ["https://arxiv.org/abs/1706.03762", "https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html"])
