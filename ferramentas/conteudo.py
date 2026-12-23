"""Axolotl.dl: peças para escrever o conteúdo das missões em Python (PT e EN lado a lado).
Os arquivos ato1.py … ato4.py usam estas funções; gerar_conteudo.py junta tudo em conteudo/jogo.json."""

def L(pt, en):
    return {"pt": pt, "en": en}

# ---------- contextos ----------
def recibos(*itens):
    return {"tipo": "recibos", "itens": [{"rot": r, "val": v} for r, v in itens]}
def tabela(colunas, linhas, legenda=None):
    return {"tipo": "tabela", "colunas": colunas, "linhas": linhas, **({"legenda": legenda} if legenda else {})}
def nota(texto, titulo=None):
    return {"tipo": "nota", "texto": texto, **({"titulo": titulo} if titulo else {})}
def ficha(titulo, *linhas):
    return {"tipo": "ficha", "titulo": titulo, "linhas": [list(x) for x in linhas]}
def fluxo(colunas, legenda=None):
    """colunas = [[nó, nó], [nó], ...]; nó = L(...) ou (L(...), True) para destacar"""
    cols = [[{"t": n[0], "destaque": True} if isinstance(n, tuple) else {"t": n} for n in c] for c in colunas]
    return {"tipo": "fluxo", "colunas": cols, **({"legenda": legenda} if legenda else {})}

# ---------- exercícios ----------
def _base(tipo, enunciado, explica, pistas, contexto=None, **extra):
    assert len(pistas) == 2, enunciado
    d = {"tipo": tipo, "enunciado": enunciado, "explica": explica, "pistas": pistas}
    if contexto: d["contexto"] = contexto if isinstance(contexto, list) else [contexto]
    d.update({k: v for k, v in extra.items() if v is not None})
    return d

_giro = [0]

def _girar(opcoes):
    """Põe a certa numa posição que gira (A, B, C, A...), mantendo a ordem das erradas.
    Sem isso, quem escreve tende a pôr a certa sempre no começo."""
    certa = next(o for o in opcoes if o[1])
    erradas = [o for o in opcoes if not o[1]]
    alvo = _giro[0] % len(opcoes)
    _giro[0] += 1
    return erradas[:alvo] + [certa] + erradas[alvo:]

def escolha(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa, porque)]: exatamente uma certa; o porquê aparece quando a pessoa escolhe aquela ficha."""
    assert sum(1 for o in opcoes if o[1]) == 1, enunciado
    opcoes = _girar(opcoes)
    return _base("escolha", enunciado, explica, pistas, contexto, apoio=apoio,
                 opcoes=[{"texto": t, "certa": c, "porque": p} for t, c, p in opcoes])

def multipla(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa)]"""
    assert any(c for _, c in opcoes) and not all(c for _, c in opcoes), enunciado
    return _base("multipla", enunciado, explica, pistas, contexto, apoio=apoio, opcoes=[{"texto": t, "certa": c} for t, c in opcoes])

def classificar(enunciado, categorias, itens, explica, pistas, contexto=None, apoio=None):
    """categorias = [(id, nome)]; itens = [(texto, id)]"""
    ids = {c[0] for c in categorias}
    assert all(i[1] in ids for i in itens), enunciado
    return _base("classificar", enunciado, explica, pistas, contexto, apoio=apoio,
                 categorias=[{"id": i, "nome": n} for i, n in categorias], itens=[{"texto": t, "cat": c} for t, c in itens])

def ordenar(enunciado, itens, explica, pistas, contexto=None, apoio=None):
    """itens já na ordem certa; o jogo embaralha"""
    return _base("ordenar", enunciado, explica, pistas, contexto, apoio=apoio, itens=itens)

def lab(enunciado, dados, controles, inicial, meta, solucao, explica, pistas, apoio=None):
    """Laboratório: uma rede pequena treina de verdade no navegador.
    dados: 'linha', 'lua', 'circulos', 'xor', 'espiral' (com 'poucos' = treino pequeno e ruidoso)
    controles: quais ajustes a pessoa mexe: camadas, neuronios, ativacao, taxa, otimizador, epocas, dropout, parada
    inicial: valores de partida; solucao: um ajuste que cumpre a meta (o teste do CI confere)
    meta: {'tipo': 'acc_min', 'valor': .9} | {'tipo': 'val_max', 'valor': .3} | {'tipo': 'diverge'} | {'tipo': 'overfit', 'gap': .15}"""
    ok = {"camadas", "neuronios", "ativacao", "taxa", "otimizador", "epocas", "dropout", "parada"}
    assert set(controles) <= ok and set(inicial) <= ok and set(solucao) <= ok, enunciado
    assert meta["tipo"] in ("acc_min", "val_max", "diverge", "overfit"), meta
    return _base("lab", enunciado, explica, pistas, None, apoio=apoio, dados=dados, controles=controles, inicial=inicial, meta=meta, solucao=solucao)

def numero(enunciado, resposta, explica, pistas, contexto=None, unidade=None, tolerancia=0.05, rotulo=None, dica_erro=None, apoio=None):
    return _base("numero", enunciado, explica, pistas, contexto, apoio=apoio, resposta=resposta, unidade=unidade, tolerancia=tolerancia,
                 rotulo=rotulo, dicaErro=dica_erro)

def termo(t, d):
    return {"t": t, "d": d}

def missao(id, mundo, titulo, quem, abertura, ideia, termos, etapas, transf, regra, revisao, resumo=None, desafio=False):
    assert quem in ("axolotl", "teo", "hana")
    assert all(r["tipo"] == "escolha" for r in revisao) and revisao, id
    d = {"id": id, "mundo": mundo, "titulo": titulo, "quem": quem, "abertura": abertura, "ideia": ideia, "termos": termos,
         "etapas": etapas, "transf": transf, "regra": regra, "revisao": revisao}
    if resumo: d["resumo"] = resumo
    if desafio: d["desafio"] = True
    return d

# ---------- mundos e atos (a ordem e os atos vêm do GDD e de conteudo/site.json) ----------
ATOS = [
    {"nome": L("Descobrir", "Discover")},
    {"nome": L("Fundamentar", "Lay foundations")},
    {"nome": L("Investigar", "Investigate")},
    {"nome": L("Entregar", "Deliver")},
]
MUNDOS = [
    (1, "Tensors", "tensor", L("Tensores, formas e operações", "Tensors, shapes and operations")),
    (2, "Neuron", "neuronio", L("Perceptron e ativações", "Perceptron and activations")),
    (3, "Forward", "seta", L("Propagação e funções de perda", "Forward pass and loss functions")),
    (4, "Gradient", "ladeira", L("Derivadas e gradientes", "Derivatives and gradients")),
    (5, "Backprop", "volta", L("Regra da cadeia e backpropagation", "Chain rule and backpropagation")),
    (6, "Optimize", "curva", L("SGD, Adam e taxa de aprendizado", "SGD, Adam and learning rate")),
    (7, "Dense", "camadas", L("MLPs e aproximação", "MLPs and approximation")),
    (8, "Generalize", "escudo", L("Regularização, dropout e parada antecipada", "Regularisation, dropout and early stopping")),
    (9, "Convolution", "filtro", L("CNN e filtros", "CNNs and filters")),
    (10, "Vision", "olho", L("Classificação de imagens e transferência", "Image classification and transfer")),
    (11, "Sequence", "onda", L("RNN, LSTM e sequências", "RNNs, LSTMs and sequences")),
    (12, "Embeddings", "pontos", L("Representações vetoriais", "Vector representations")),
    (13, "Attention", "lupa", L("Atenção e máscaras", "Attention and masks")),
    (14, "Transformers", "blocos", L("Arquitetura e tokenização", "Architecture and tokenisation")),
    (15, "Generative", "pincel", L("Autoencoders e noções de difusão", "Autoencoders and the idea of diffusion")),
    (16, "Evaluate", "balanca", L("Avaliação, vieses e ablação", "Evaluation, bias and ablation")),
    (17, "Efficient", "chip", L("Quantização, inferência e orçamento", "Quantisation, inference and budget")),
]
