"""synapse: um PyTorch de bolso em NumPy, do tamanho de uma leitura. / A pocket PyTorch in NumPy, short enough to read.

Os nomes e o comportamento seguem o PyTorch: Tensor guarda os números (data) e o gradiente (grad); cada operação anota
quem a gerou e como devolver a culpa; loss.backward() percorre o grafo de trás para a frente, SOMANDO em grad.
Names and behaviour follow PyTorch: a Tensor holds the numbers (data) and the gradient (grad); each operation records
its parents and how to pass the blame back; loss.backward() walks the graph backwards, ADDING into grad.
"""
import numpy as np

_GRAD = [True]


class no_grad:
    """with no_grad(): nada é anotado para o backward / nothing is recorded for backward."""
    def __enter__(self):
        self.old, _GRAD[0] = _GRAD[0], False

    def __exit__(self, *a):
        _GRAD[0] = self.old


def _unbroadcast(g, shape):
    while g.ndim > len(shape):
        g = g.sum(axis=0)
    for i, n in enumerate(shape):
        if n == 1 and g.shape[i] != 1:
            g = g.sum(axis=i, keepdims=True)
    return g


class Tensor:
    __array_priority__ = 100

    def __init__(self, data, requires_grad=False):
        self.data = np.asarray(data, dtype=np.float64)
        self.grad = None
        self.requires_grad = requires_grad
        self._parents, self._back = (), None

    def _make(self, data, parents, back):
        out = Tensor(data)
        if _GRAD[0] and any(p.requires_grad for p in parents):
            out.requires_grad, out._parents, out._back = True, parents, back
        return out

    def _add_grad(self, g):
        if self.requires_grad:
            g = _unbroadcast(g, self.data.shape)
            self.grad = g.copy() if self.grad is None else self.grad + g

    def backward(self):
        if self.data.size != 1:
            raise RuntimeError("backward() só funciona a partir de um número (a perda) / backward() must start from a single number (the loss)")
        order, seen, stack = [], set(), [(self, False)]
        while stack:
            t, done = stack.pop()
            if done:
                order.append(t)
            elif id(t) not in seen:
                seen.add(id(t))
                stack.append((t, True))
                stack.extend((p, False) for p in t._parents if p.requires_grad)
        self._add_grad(np.ones_like(self.data))
        for t in reversed(order):
            if t._back:
                t._back(t.grad)
                t._back, t._parents, t.grad = None, (), None if t is not self else t.grad

    # ---- contas / arithmetic
    def __add__(self, o):
        o = as_tensor(o)
        return self._make(self.data + o.data, (self, o), lambda g: (self._add_grad(g), o._add_grad(g)))

    def __mul__(self, o):
        o = as_tensor(o)
        return self._make(self.data * o.data, (self, o), lambda g: (self._add_grad(g * o.data), o._add_grad(g * self.data)))

    def __pow__(self, n):
        return self._make(self.data ** n, (self,), lambda g: self._add_grad(g * n * self.data ** (n - 1)))

    def __matmul__(self, o):
        o = as_tensor(o)
        return self._make(self.data @ o.data, (self, o), lambda g: (
            self._add_grad(g @ np.swapaxes(o.data, -1, -2)), o._add_grad(np.swapaxes(self.data, -1, -2) @ g)))

    __radd__ = __add__
    __rmul__ = __mul__
    def __neg__(self): return self * -1.0
    def __sub__(self, o): return self + (-as_tensor(o))
    def __rsub__(self, o): return as_tensor(o) - self
    def __truediv__(self, o): return self * as_tensor(o) ** -1.0
    def __rtruediv__(self, o): return as_tensor(o) * self ** -1.0

    # ---- funções / functions
    def exp(self):
        y = np.exp(self.data)
        return self._make(y, (self,), lambda g: self._add_grad(g * y))

    def log(self): return self._make(np.log(self.data), (self,), lambda g: self._add_grad(g / self.data))

    def tanh(self):
        y = np.tanh(self.data)
        return self._make(y, (self,), lambda g: self._add_grad(g * (1 - y * y)))

    def sigmoid(self):
        y = 1 / (1 + np.exp(-np.clip(self.data, -500, 500)))
        return self._make(y, (self,), lambda g: self._add_grad(g * y * (1 - y)))

    def relu(self):
        m = self.data > 0
        return self._make(self.data * m, (self,), lambda g: self._add_grad(g * m))

    def softmax(self, axis=-1):
        e = np.exp(self.data - self.data.max(axis=axis, keepdims=True))
        p = e / e.sum(axis=axis, keepdims=True)
        return self._make(p, (self,), lambda g: self._add_grad(p * (g - (g * p).sum(axis=axis, keepdims=True))))

    # ---- formas / shapes
    def sum(self, axis=None, keepdims=False):
        def back(g):
            if axis is not None and not keepdims:
                g = np.expand_dims(g, axis)
            self._add_grad(np.broadcast_to(g, self.data.shape))
        return self._make(self.data.sum(axis=axis, keepdims=keepdims), (self,), back)

    def mean(self, axis=None, keepdims=False):
        s = self.sum(axis, keepdims)
        return s * (s.data.size / self.data.size)

    def reshape(self, *shape):
        return self._make(self.data.reshape(*shape), (self,), lambda g: self._add_grad(g.reshape(self.data.shape)))

    def transpose(self, a=-1, b=-2):
        """troca dois eixos, como no PyTorch / swaps two axes, as in PyTorch"""
        return self._make(np.swapaxes(self.data, a, b), (self,), lambda g: self._add_grad(np.swapaxes(g, a, b)))

    def __getitem__(self, i):
        if isinstance(i, Tensor):
            i = i.data.astype(int)
        def back(g):
            full = np.zeros_like(self.data)
            np.add.at(full, i, g)
            self._add_grad(full)
        return self._make(self.data[i], (self,), back)

    def masked_fill(self, mask, value):
        mask = np.broadcast_to(np.asarray(mask), self.data.shape)
        return self._make(np.where(mask, value, self.data), (self,), lambda g: self._add_grad(np.where(mask, 0.0, g)))

    def numpy(self): return self.data
    def item(self): return float(self.data)
    def __len__(self): return len(self.data)
    def __repr__(self): return f"Tensor(shape={self.shape}, {np.array2string(self.data, precision=3, threshold=8)})"

    @property
    def shape(self): return self.data.shape


def as_tensor(x): return x if isinstance(x, Tensor) else Tensor(x)


def param(shape, std=None, rng=None):
    """Peso treinável; sem std, usa He pela primeira dimensão / Trainable weight; without std, He on the first dimension."""
    rng = np.random.default_rng(0) if rng is None else rng
    std = (2 / shape[0]) ** 0.5 if std is None else std
    return Tensor(rng.normal(0, 1, shape) * std, requires_grad=True)


def cross_entropy(logits, y):
    """Média de −log p[classe certa]; recebe LOGITS / Mean of −log p[right class]; takes LOGITS."""
    y = np.asarray(y).reshape(-1)
    z = logits.data.reshape(-1, logits.data.shape[-1])
    z = z - z.max(axis=1, keepdims=True)
    logp = z - np.log(np.exp(z).sum(axis=1, keepdims=True))
    r = np.arange(len(y))
    def back(g):
        d = np.exp(logp)
        d[r, y] -= 1
        logits._add_grad((g * d / len(y)).reshape(logits.data.shape))
    return logits._make(-logp[r, y].mean(), (logits,), back)


def conv2d(x, w, b=None):
    """x (B, C, H, W) * w (K, C, h, l) -> (B, K, H-h+1, W-l+1)"""
    B, C, H, W = x.data.shape
    K, _, h, l = w.data.shape
    oh, ow = H - h + 1, W - l + 1
    win = np.lib.stride_tricks.sliding_window_view(x.data, (h, l), axis=(2, 3))
    cols = win.transpose(0, 2, 3, 1, 4, 5).reshape(B * oh * ow, C * h * l)
    wf = w.data.reshape(K, -1)
    out = (cols @ wf.T).reshape(B, oh, ow, K).transpose(0, 3, 1, 2)
    def back(g):
        gf = g.transpose(0, 2, 3, 1).reshape(-1, K)
        w._add_grad((gf.T @ cols).reshape(w.data.shape))
        if x.requires_grad:
            gc = (gf @ wf).reshape(B, oh, ow, C, h, l)
            full = np.zeros_like(x.data)
            for i in range(h):
                for j in range(l):
                    full[:, :, i:i + oh, j:j + ow] += gc[:, :, :, :, i, j].transpose(0, 3, 1, 2)
            x._add_grad(full)
    y = x._make(out, (x, w), back)
    return y if b is None else y + b.reshape(1, K, 1, 1)


def max_pool2d(x, k=2):
    B, C, H, W = x.data.shape
    v = x.data[:, :, :H // k * k, :W // k * k].reshape(B, C, H // k, k, W // k, k)
    y = v.max(axis=(3, 5))
    def back(g):
        m = v == y[:, :, :, None, :, None]
        m = m / m.sum(axis=(3, 5), keepdims=True)
        full = np.zeros_like(x.data)
        full[:, :, :H // k * k, :W // k * k] = (m * g[:, :, :, None, :, None]).reshape(B, C, H // k * k, W // k * k)
        x._add_grad(full)
    return x._make(y, (x,), back)


class SGD:
    def __init__(self, params, lr=0.1, momentum=0.0):
        self.params, self.lr, self.momentum = list(params), lr, momentum
        self.v = [np.zeros_like(p.data) for p in self.params]

    def zero_grad(self):
        for p in self.params:
            p.grad = None

    def step(self):
        for i, p in enumerate(self.params):
            if p.grad is not None:
                self.v[i] = self.momentum * self.v[i] + p.grad
                p.data = p.data - self.lr * self.v[i]


class AdamW(SGD):
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        super().__init__(params, lr)
        self.betas, self.eps, self.wd, self.t = betas, eps, weight_decay, 0
        self.s = [np.zeros_like(p.data) for p in self.params]

    def step(self):
        self.t += 1
        b1, b2 = self.betas
        for i, p in enumerate(self.params):
            if p.grad is None:
                continue
            self.v[i] = b1 * self.v[i] + (1 - b1) * p.grad
            self.s[i] = b2 * self.s[i] + (1 - b2) * p.grad ** 2
            m, s = self.v[i] / (1 - b1 ** self.t), self.s[i] / (1 - b2 ** self.t)
            p.data = p.data - self.lr * self.wd * p.data - self.lr * m / (np.sqrt(s) + self.eps)
