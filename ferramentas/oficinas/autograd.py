"""Oficina 3 (mundo 5): um autograd de verdade, do valor escalar à matriz."""
from oficinas.base import *  # noqa: F403

VALUE = '''
class Value:
    def __init__(self, data, parents=()):
        self.data = data
        self.grad = 0.0
        self.parents = parents
        self._backward = lambda: None
    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other))
        def _backward():
            self.grad += out.grad
            other.grad += out.grad
        out._backward = _backward
        return out
    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other))
        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        return out
    __radd__ = __add__
    __rmul__ = __mul__
'''

O = oficina("autograd", 5, "corrente", L("Seu próprio autograd", "Your own autograd"),
  L("A classe que anota cada conta e devolve a culpa sozinha, e a passagem dela para matrizes.", "The class that records every operation and passes the blame back by itself, and its step up to matrices."),
  "hana", 60,
  L("Até aqui você calculou gradientes à mão, um elo por vez. A rede nova do laboratório tem 40 mil contas entre a entrada e a perda. A Profa. Hana propõe outra coisa: **cada conta anota como se desfaz**. Aí a máquina anda para trás sozinha. É assim que PyTorch, TensorFlow e JAX funcionam.",
    "So far you have computed gradients by hand, one link at a time. The lab's new network has 40 thousand operations between input and loss. Prof. Hana proposes something else: **each operation writes down how to undo itself**. Then the machine walks backwards on its own. That is how PyTorch, TensorFlow and JAX work."),
  [p("**O grafo.** Cada resultado guarda três coisas: o número, quem o gerou (os pais) e uma pequena função que diz como repartir a culpa entre os pais. Quem usa o objeto só escreve `a * b + c`; o grafo nasce sozinho.",
     "**The graph.** Each result keeps three things: the number, who produced it (the parents) and a small function that says how to share the blame among the parents. The user just writes `a * b + c`; the graph builds itself."),
   tabela([L("Conta", "Operation"), L("Culpa que vai para a", "Blame that goes to a"), L("Culpa que vai para b", "Blame that goes to b"), L("Por quê", "Why")],
     [["c = a + b", "1 · c.grad", "1 · c.grad", L("mexer em a mexe em c o mesmo tanto", "nudging a nudges c by the same amount")], ["c = a · b", "b · c.grad", "a · c.grad", L("a derivada do produto é o outro fator", "the derivative of a product is the other factor")],
      ["c = tanh(a)", "(1 − c²) · c.grad", "", L("derivada da tanh, escrita com a própria saída", "the derivative of tanh, written using its own output")]], L("Regras locais: cada conta só conhece os próprios pais", "Local rules: each operation only knows its own parents")),
   p("**Por que `+=`.** Um valor pode ser usado em dois lugares. A culpa total é a **soma** do que volta por cada caminho. Trocar `+=` por `=` é o erro clássico: o último caminho apaga os outros, e só redes com ramificações mostram o defeito.",
     "**Why `+=`.** A value can be used in two places. Its total blame is the **sum** of what comes back along each path. Replacing `+=` with `=` is the classic mistake: the last path erases the others, and only networks with branches reveal the bug."),
   p("**Por que a ordem importa.** Um nó só pode repassar a culpa depois de receber tudo o que vem de cima. A ordem que garante isso é a **topológica**: cada nó aparece depois dos pais; andando ao contrário, cada um já está completo na sua vez.",
     "**Why order matters.** A node can only pass the blame on after receiving everything from above. The order that guarantees this is **topological**: each node appears after its parents; walking in reverse, each one is complete when its turn comes.")],
  [termo(L("Grafo de cálculo", "Computation graph"), L("O registro de quem gerou quem, da entrada até a perda.", "The record of who produced whom, from input to loss.")),
   termo(L("Ordem topológica", "Topological order"), L("Uma fila em que todo nó vem depois dos seus pais.", "A sequence in which every node comes after its parents."))],
  [numero(L("a = 2, b = −3 e c = a·b + a. Quanto vale dc/da?", "a = 2, b = −3 and c = a·b + a. What is dc/da?"),
     -2, L("São dois caminhos até c. Pelo produto volta b = −3; pela soma volta 1. A culpa total é −3 + 1 = **−2**. Quem guarda só o último caminho responde 1 ou −3.", "There are two paths to c. The product returns b = −3; the sum returns 1. The total blame is −3 + 1 = **−2**. If you keep only the last path you answer 1 or −3."),
     [L("Quantas vezes a aparece na conta?", "How many times does a appear?"), L("Some o que volta pelos dois caminhos: b e 1.", "Add what comes back along the two paths: b and 1.")], tolerancia=0.01,
     dica_erro=L("a aparece duas vezes: as culpas dos dois caminhos se somam.", "a appears twice: the blame from both paths adds up.")),
   codigo(L("A soma e o produto que sabem voltar", "Addition and multiplication that know the way back"), '''
     class Value:
         def __init__(self, data, parents=()):
             self.data = data
             self.grad = 0.0
             self.parents = parents
             self._backward = lambda: None      # «quem não tem pais não repassa nada|no parents, nothing to pass on»

         def __add__(self, other):
             other = other if isinstance(other, Value) else Value(other)
             out = Value(self.data + other.data, (self, other))
             def _backward():
                 self.grad += out.grad
                 other.grad += «=out.grad=»
             out._backward = _backward
             return out

         def __mul__(self, other):
             other = other if isinstance(other, Value) else Value(other)
             out = Value(self.data * other.data, (self, other))
             def _backward():
                 #+ self.grad ___
                 #+ other.grad ___
                 self.grad += other.data * out.grad  #!
                 other.grad += self.data * out.grad  #!
             out._backward = _backward
             return out

     a, b = Value(2.0), Value(-3.0)
     m = a * b
     c = m + a
     c.grad = 1.0           # «a culpa começa na saída|the blame starts at the output»
     c._backward()
     m._backward()
     print("dc/da =", a.grad, "  dc/db =", b.grad)
     ''',
     [("_g(lambda a, b: a + b, 2, 5) == (1, 1)", L("Na soma, a culpa passa inteira para os dois lados.", "In addition, the blame goes in full to both sides.")),
      ("_g(lambda a, b: a * b, 2, 5) == (5, 2)", L("No produto, cada lado recebe o valor do **outro** vezes a culpa da saída.", "In a product, each side receives the **other** one's value times the output's blame.")),
      ("_dobro() == 6", L("Em `a * a`, com a = 3, a culpa é 3 + 3 = 6. Se deu 3, um caminho apagou o outro: use `+=`.", "In `a * a`, with a = 3, the blame is 3 + 3 = 6. If you got 3, one path erased the other: use `+=`.")),
      ("_escala()", L("A regra local tem de ser multiplicada pela culpa que chegou em `out.grad`. Sem isso ela só funciona na última conta.", "The local rule must be multiplied by the blame that arrived in `out.grad`. Without it, it only works for the last operation."))],
     L("Repare que `_backward` é uma **clausura**: ela lembra de `self`, `other` e `out` mesmo depois que `__mul__` terminou. É essa memória que forma o grafo.", "Notice that `_backward` is a **closure**: it remembers `self`, `other` and `out` even after `__mul__` has finished. That memory is what forms the graph."),
     [L("Use a tabela de regras locais da abertura.", "Use the local-rules table from the introduction."), L("No produto: o dado do outro lado, vezes out.grad.", "For the product: the other side's data, times out.grad."), L("self.grad += other.data * out.grad", "self.grad += other.data * out.grad")],
     licao=[p("A ida já está pronta. Escreva a volta: cada `_backward` soma, no `grad` dos dois lados, a regra local vezes a culpa que chegou em `out.grad`.", "The forward pass is ready. Write the way back: each `_backward` adds, to the `grad` of both sides, the local rule times the blame that arrived in `out.grad`.")],
     prova='''
     def _g(f, x, y, s=1.0): a, b = Value(x), Value(y); c = f(a, b); c.grad = s; c._backward(); return (a.grad, b.grad)
     def _dobro():
         v = []
         for f in (lambda a, b: a * b, lambda a, b: b * a, lambda a, b: a + b * 2, lambda a, b: b + a * 2):
             a = Value(3.0); a.grad = 100.0; c = f(a, Value(1.0)); c.grad = 1.0; c._backward(); v.append(a.grad >= 101)
         a = Value(3.0); c = a * a; c.grad = 1.0; c._backward(); return a.grad if all(v[:3]) else 0
     def _escala(): return _g(lambda a, b: a * b, 2, 5, 10) == (50, 20) and _g(lambda a, b: a + b, 2, 5, 7) == (7, 7)
     ''', erradas=[("self.grad += other.data * out.grad", "self.grad = other.data * out.grad"), ("other.grad += self.data * out.grad", "other.grad += self.data"), ("self.grad += other.data * out.grad", "self.grad += self.data * out.grad")]),
   codigo(L("backward(): a ordem em que a culpa anda", "backward(): the order the blame travels"), '''
     def tanh(v):
         out = Value(math.tanh(v.data), (v,))
         def _backward():
             v.grad += «=(1 - out.data ** 2) * out.grad=»
         out._backward = _backward
         return out

     def backward(loss):
         order, seen = [], set()
         def visit(node):
             if node in seen:
                 return
             seen.add(node)
             #+ ___
             for parent in node.parents:  #!
                 visit(parent)  #!
             order.append(node)  #!
         visit(loss)
         loss.grad = «=1.0=»
         for node in «=reversed(order)=»:
             node._backward()

     # «um neurônio: tanh(w1*x1 + w2*x2 + b), usado duas vezes na perda|one neuron: tanh(w1*x1 + w2*x2 + b), used twice in the loss»
     w1, w2, b = Value(0.5), Value(-0.8), Value(0.1)
     y = tanh(w1 * 2.0 + w2 * 1.0 + b)
     loss = y * y + y
     backward(loss)
     print("«perda|loss»", round(loss.data, 4), " dL/dw1", round(w1.grad, 4),
           " dL/dw2", round(w2.grad, 4), " dL/db", round(b.grad, 4))
     ''',
     [("_confere(lambda a, b: tanh(a * b + a))", L("A derivada da tanh não bate com a diferença finita. Ela é (1 − saída²), vezes a culpa que chega.", "The derivative of tanh does not match the finite difference. It is (1 − output²), times the incoming blame.")),
      ("_confere(lambda a, b: (lambda m: m * m + m * a)(a * b))", L("Num grafo com ramificação os gradientes não batem. Um nó repassou a culpa antes de receber tudo: visite **todos** os pais antes de pôr o nó na lista e ande na ordem inversa.", "In a branching graph the gradients do not match. A node passed on the blame before receiving all of it: visit **all** the parents before adding the node to the list, and walk in reverse order.")),
      ("_confere(_losango)", L("O grafo em losango (um valor usado por dois caminhos de tamanhos diferentes) ainda falha. A ordem precisa ser topológica, e não a ordem de visita.", "The diamond graph (one value used along two paths of different lengths) still fails. The order must be topological, not the visiting order.")),
      ("_cadeia()", L("Numa cadeia de 200 contas o resultado se perdeu. Cada nó deve entrar na lista uma vez só.", "In a chain of 200 operations the result got lost. Each node must enter the list only once."))],
     L("O nó entra na lista **depois** dos pais; por isso, ao contrário, a perda vem primeiro e cada nó só age quando já recebeu tudo. Você acabou de escrever o coração do `loss.backward()`. O resto do PyTorch é velocidade, placa de vídeo e mais algumas centenas de regras locais.",
       "A node enters the list **after** its parents; so, in reverse, the loss comes first and each node acts only once it has received everything. You have just written the heart of `loss.backward()`. The rest of PyTorch is speed, GPUs and a few hundred more local rules."),
     [L("`visit` precisa chamar a si mesma para cada pai.", "`visit` must call itself for every parent."), L("Só depois do laço dos pais o nó vai para `order`.", "Only after the loop over the parents does the node go into `order`."), L("A culpa da perda sobre ela mesma é 1. Depois, percorra `reversed(order)`.", "The loss's blame on itself is 1. Then walk `reversed(order)`.")],
     licao=[p("Na etapa anterior você chamou `_backward()` na ordem certa, à mão. Faça a máquina achar essa ordem: `visit` percorre o grafo e põe cada nó em `order` **depois** dos pais.", "In the previous stage you called `_backward()` in the right order by hand. Make the machine find that order: `visit` walks the graph and puts each node into `order` **after** its parents.")],
     pronto=L("A sua classe `Value`, com soma e produto, e o módulo `math`.", "Your `Value` class, with addition and multiplication, and the `math` module."), antes="import math" + VALUE,
     prova='''
     def _confere(f, pts=((0.7, -0.4), (1.3, 0.6))):
         for x, y in pts:
             a, b = Value(x), Value(y); backward(f(a, b)); h = 1e-6; v = lambda p, q: f(Value(p), Value(q)).data
             if abs(a.grad - (v(x + h, y) - v(x - h, y)) / (2 * h)) > 1e-5 or abs(b.grad - (v(x, y + h) - v(x, y - h)) / (2 * h)) > 1e-5: return False
         return True
     def _losango(a, b):
         m = a * b; n = tanh(m); q = n * n; s = q + m; return s * n + m * a
     def _cadeia():
         a = Value(1.0); x = a
         for _ in range(200): x = x * 1.01
         backward(x); return abs(a.grad - 1.01 ** 200) < 1e-6
     ''', erradas=[("(1 - out.data ** 2) * out.grad", "(1 - out.data ** 2)"), ("reversed(order)", "order"),
       ("        for parent in node.parents:\n            visit(parent)\n        order.append(node)", "        order.append(node)\n        for parent in node.parents:\n            visit(parent)")]),
   codigo(L("O detector de gradiente errado", "The wrong-gradient detector"), '''
     def relative_error(f, grad_f, x, h=1e-5):
         """«compara grad_f(x) com a diferença finita; devolve um número: perto de 0 é bom|compares grad_f(x) with the finite difference; returns one number: near 0 is good»"""
         analytic = grad_f(x)
         numeric = np.zeros_like(x)
         #+ ___
         for i in np.ndindex(x.shape):  #!
             a, b = x.copy(), x.copy()  #!
             a[i] += h  #!
             b[i] -= h  #!
             numeric[i] = (f(a) - f(b)) / (2 * h)  #!
         return np.linalg.norm(analytic - numeric) / (np.linalg.norm(analytic) +
                                                      np.linalg.norm(numeric) + 1e-12)

     x = np.random.default_rng(0).normal(size=(3, 4))
     for name, (f, g) in layers.items():
         print(name, relative_error(f, g, x))

     culprit = «="gelu"=»     # «o nome da camada com o gradiente errado|the name of the layer with the wrong gradient»
     ''',
     [("relative_error(lambda x: (x ** 2).sum(), lambda x: 2 * x, _x) < 1e-7", L("Para f = soma de x², com gradiente 2x, o erro relativo tem de ser quase 0. Confira os dois lados e o 2h.", "For f = sum of x², with gradient 2x, the relative error must be almost 0. Check both sides and the 2h.")),
      ("relative_error(lambda x: (x ** 2).sum(), lambda x: 2.02 * x, _x) > 1e-3", L("Seu detector aprovou um gradiente 1% errado. Ele precisa medir cada posição de x.", "Your detector approved a gradient that is 1% wrong. It must measure every position of x.")),
      ("(lambda c: relative_error(lambda x: (x ** 2).sum(), lambda x: 2 * x, c) is not None and np.array_equal(c, _x))(_x.copy())", L("Seu detector mudou o x recebido. Trabalhe numa cópia, ou devolva o valor antigo.", "Your detector changed the x it received. Work on a copy, or restore the old value.")),
      ("culprit == 'gelu'", L("O detector funciona, mas o nome em `culprit` não é o da camada com erro grande. Leia a saída: até 1e-6 é ruído de arredondamento; 1e-2 é defeito.", "The detector works, but the name in `culprit` is not the layer with the large error. Read the output: up to 1e-6 is rounding noise; 1e-2 is a bug."))],
     L("O gradiente da GELU usava a aproximação da sigmoide, z·σ(1,702z), com a derivada de outra fórmula: um erro de quase 1%, que não impede o treino e por isso ninguém vê. Erro relativo menor que 1e-6 é bom; maior que 1e-3 é defeito. No meio, desconfie de pontos com quina, como a ReLU em 0.",
       "The GELU gradient used the sigmoid approximation, z·σ(1.702z), with the derivative of another formula: an error of almost 1%, which does not stop training and so nobody notices. A relative error below 1e-6 is good; above 1e-3 is a bug. In between, be wary of kinks, such as ReLU at 0."),
     [L("Percorra cada posição com `np.ndindex(x.shape)`.", "Go through every position with `np.ndindex(x.shape)`."), L("Mexa só naquela posição, para cima e para baixo, numa cópia.", "Nudge only that position, up and down, on a copy."), L("numeric[i] = (f(a) - f(b)) / (2 * h). Depois rode e leia os números.", "numeric[i] = (f(a) - f(b)) / (2 * h). Then run and read the numbers.")],
     licao=[p("Um colega escreveu quatro camadas com gradiente à mão. **Uma está sutilmente errada** e o treino funciona, só que pior. Complete o detector, rode e escreva o nome da culpada.", "A colleague wrote four layers with hand-made gradients. **One is subtly wrong** and training works, only worse. Finish the detector, run it and write down the culprit's name."),
            p("O erro **relativo** divide pelo tamanho dos gradientes: assim 0,001 de diferença pesa muito num gradiente de 0,01 e nada num de 1.000.", "The **relative** error divides by the size of the gradients: that way a 0.001 gap matters a lot in a gradient of 0.01 and not at all in one of 1,000.")],
     pronto=L("O dicionário `layers`: nome → (função, gradiente escrito à mão).", "The `layers` dictionary: name → (function, hand-written gradient)."),
     antes='''
     def _s(z): return 1 / (1 + np.exp(-z))
     layers = {
         "tanh": (lambda x: np.tanh(x).sum(), lambda x: 1 - np.tanh(x) ** 2),
         "softplus": (lambda x: np.log1p(np.exp(x)).sum(), lambda x: _s(x)),
         "gelu": (lambda x: (x * _s(1.702 * x)).sum(), lambda x: _s(1.702 * x) + x * np.exp(-x * x / 2) / np.sqrt(2 * np.pi)),
         "square": (lambda x: (x ** 2).mean(), lambda x: 2 * x / x.size),
     }
     ''',
     prova="_x = np.random.default_rng(3).normal(size=(2, 5))",
     erradas=[('"gelu"', '"tanh"'), ("(f(a) - f(b)) / (2 * h)", "(f(a) - f(b)) / h"), ("a, b = x.copy(), x.copy()", "a, b = x, x.copy()")]),
   codigo(L("Sozinho: a culpa em matrizes", "On your own: blame in matrices"), '''
     def matmul_backward(A, B, G):
         """C = A @ B; G «é a culpa que chegou em C. Devolve (culpa de A, culpa de B)|is the blame that reached C. Returns (blame of A, blame of B)»"""
         #+ ___
         return G @ B.T, A.T @ G  #!

     def unbroadcast(G, shape):
         """«G tem o shape do resultado; devolva a culpa com o shape de quem foi esticado|G has the result's shape; return the blame with the shape of the one that was stretched»"""
         #+ ___
         while G.ndim > len(shape):  #!
             G = G.sum(axis=0)  #!
         for i, n in enumerate(shape):  #!
             if n == 1:  #!
                 G = G.sum(axis=i, keepdims=True)  #!
         return G  #!

     rng = np.random.default_rng(0)
     X, W, b = rng.normal(size=(5, 3)), rng.normal(size=(3, 2)), np.zeros(2)
     G = np.ones((5, 2))                    # «culpa de uma perda que é a soma de tudo|blame from a loss that sums everything»
     dX, dW = matmul_backward(X, W, G)
     db = unbroadcast(G, b.shape)
     print(dX.shape, dW.shape, db)
     ''',
     [("matmul_backward(_A, _B, _G)[0].shape == _A.shape and matmul_backward(_A, _B, _G)[1].shape == _B.shape", L("A culpa de uma matriz tem sempre o shape dela. A `(4, 3)`, B `(3, 2)`, G `(4, 2)`: só há uma ordem e uma transposta que encaixam em cada caso.", "A matrix's blame always has that matrix's shape. A `(4, 3)`, B `(3, 2)`, G `(4, 2)`: only one order and one transpose fit in each case.")),
      ("_mm(4, 3, 2) and _mm(3, 3, 3)", L("Os shapes encaixam, mas os valores não batem com a diferença finita. Com matrizes quadradas todas as ordens encaixam: deduza pela regra, e não pelo shape.", "The shapes fit, but the values do not match the finite difference. With square matrices every order fits: derive it from the rule, not from the shape.")),
      ("_ub((5, 2), (2,)) and _ub((5, 2), (5, 1)) and _ub((4, 5, 2), (5, 2))", L("Quem foi esticado recebe a **soma** das culpas das cópias. Some os eixos que faltavam à esquerda e os que tinham tamanho 1.", "Whoever was stretched receives the **sum** of the copies' blame. Sum over the axes missing on the left and those of size 1.")),
      ("_ub((4, 5, 2), (1, 5, 1)) and _ub((3, 4), (3, 4)) and _ub((6, 3), (1,))", L("Falta um caso: vários eixos de tamanho 1 ao mesmo tempo, ou nenhum. O resultado precisa ter exatamente o shape pedido.", "One case is missing: several size-1 axes at once, or none at all. The result must have exactly the requested shape."))],
     L("dC[i,j]/dA[i,k] = B[k,j]; somando sobre j com a culpa G, sai **G @ Bᵀ**. O mesmo raciocínio dá **Aᵀ @ G** para B. E o broadcasting, que na ida **copia**, na volta **soma**: é a mesma regra do valor usado duas vezes. Com essas duas funções, o seu autograd de números vira um autograd de matrizes. O módulo `synapse`, que você vai usar nas próximas oficinas, é isso em cerca de 250 linhas.",
       "dC[i,j]/dA[i,k] = B[k,j]; summing over j with the blame G gives **G @ Bᵀ**. The same reasoning gives **Aᵀ @ G** for B. And broadcasting, which **copies** on the way forward, **adds** on the way back: the same rule as a value used twice. With these two functions, your autograd for numbers becomes an autograd for matrices. The `synapse` module, which you will use in the next workshops, is just that in about 250 lines."),
     [L("Escreva C[i,j] = soma em k de A[i,k]·B[k,j] e derive em A[i,k].", "Write C[i,j] = sum over k of A[i,k]·B[k,j] and differentiate with respect to A[i,k]."), L("A: G @ B.T. B: A.T @ G.", "A: G @ B.T. B: A.T @ G."), L("unbroadcast: primeiro some eixos do começo até a quantidade bater; depois, onde o shape pedido é 1, some com keepdims=True.", "unbroadcast: first sum leading axes until the count matches; then, where the requested shape is 1, sum with keepdims=True.")],
     licao=[p("Uma rede de verdade não anda número por número: ela anda por matrizes. Faltam duas regras para o seu autograd subir de nível: a do produto de matrizes e a do broadcasting. Ambas saem do que você já sabe.",
              "A real network does not move number by number: it moves by matrices. Two rules are missing for your autograd to level up: the matrix product and broadcasting. Both follow from what you already know.")], sozinho=True,
     prova='''
     _r = np.random.default_rng(8); _A, _B, _G = _r.normal(size=(4, 3)), _r.normal(size=(3, 2)), _r.normal(size=(4, 2))
     def _num(f, x, h=1e-5):
         g = np.zeros_like(x)
         for i in np.ndindex(x.shape): a, b = x.copy(), x.copy(); a[i] += h; b[i] -= h; g[i] = (f(a) - f(b)) / (2 * h)
         return g
     def _mm(n, k, m):
         A, B, G = _r.normal(size=(n, k)), _r.normal(size=(k, m)), _r.normal(size=(n, m)); a, b = matmul_backward(A, B, G)
         return np.allclose(a, _num(lambda q: ((q @ B) * G).sum(), A), atol=1e-6) and np.allclose(b, _num(lambda q: ((A @ q) * G).sum(), B), atol=1e-6)
     def _ub(big, small):
         G = _r.normal(size=big); x = _r.normal(size=small); u = np.asarray(unbroadcast(G.copy(), small)); return u.shape == small and np.allclose(u, _num(lambda q: ((np.zeros(big) + q) * G).sum(), x), atol=1e-6)
     ''', erradas=[("G @ B.T, A.T @ G", "G @ B.T, (G.T @ A).T * 0.5"), ("G.sum(axis=0)", "G.mean(axis=0)"), ("            G = G.sum(axis=i, keepdims=True)", "            G = G.sum(axis=i, keepdims=True); break")])],
  L("Autograd = cada conta sabe a sua **regra local** + soma nos encontros + **ordem topológica** ao contrário. Broadcasting copia na ida e **soma** na volta.", "Autograd = every operation knows its **local rule** + addition where paths meet + **topological order** in reverse. Broadcasting copies forwards and **adds** backwards."),
  [L("No trabalho, você quase nunca escreve backward. Mas escreve quando cria uma operação nova (`torch.autograd.Function`), e aí a conferência por diferença finita é obrigatória (`torch.autograd.gradcheck`).", "At work you almost never write backward. But you do when creating a new operation (`torch.autograd.Function`), and then the finite-difference check is mandatory (`torch.autograd.gradcheck`)."),
   L("O limite: guardar o grafo gasta memória proporcional ao número de contas. É por isso que existem `no_grad()` na avaliação e o gradient checkpointing no treino de modelos grandes.", "The limit: keeping the graph costs memory proportional to the number of operations. That is why `no_grad()` exists for evaluation and gradient checkpointing for training large models.")],
  ["https://docs.pytorch.org/docs/stable/notes/autograd.html", "https://github.com/karpathy/micrograd"])
