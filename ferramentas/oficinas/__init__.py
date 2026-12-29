"""As oficinas de código, na ordem dos mundos. Geradas depois das missões, num contador de posições próprio."""
from importlib import import_module

NOMES = ["shape", "entropia", "autograd", "otimizadores", "mlp", "pytorch", "quebrado", "cnn", "rnn", "atencao", "gpt", "difusao", "quantizar", "projeto",
         "arquiteturas", "transferencia", "autoencoder", "autoencoder2", "mama", "churn", "intrusao"]


def todas():
    return [import_module(f"oficinas.{n}").O for n in NOMES]
