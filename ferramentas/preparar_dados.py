"""Prepara as quatro bases das oficinas novas, em amostras pequenas e num texto compacto (como conteudo/oficinas/digitos.txt).
Baixa da fonte, confere o SHA-256, sorteia com semente fixa e grava em conteudo/oficinas/. Não roda no CI: os arquivos
gerados ficam no repositório e cada oficina baixa o seu só quando abre.

  python3 ferramentas/preparar_dados.py /pasta/com/os/arquivos/baixados

Fontes e licenças (também no README e na aba "Para ir além" de cada oficina):
  fashion.txt  Fashion-MNIST, Zalando Research, MIT. github.com/zalandoresearch/fashion-mnist (t10k, o conjunto de teste)
  mama.txt     Breast Cancer Wisconsin (Diagnostic), Wolberg, Street e Mangasarian, UCI, CC BY 4.0
               (cópia distribuída pelo scikit-learn: sklearn/datasets/data/breast_cancer.csv)
  churn.txt    Telco Customer Churn, dados de exemplo da IBM, Apache-2.0. github.com/IBM/telco-customer-churn-on-icp4d
  kdd.txt      KDD Cup 1999 Data (arquivo de 10%), Stolfo et al., UCI, CC BY 4.0. O arquivo baixado precisa ter o
               mesmo SHA-256 que o scikit-learn publica para a cópia do original da UCI (sklearn/datasets/_kddcup99.py).
"""
import csv, gzip, hashlib, json, sys
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "conteudo" / "oficinas"
SHA = {"kddcup.data_10_percent.gz": "8045aca0d84e70e622d1148d7df782496f6333bf6eb979a1b0837c42a9fd9561"}
FONTES = {
    "t10k-images-idx3-ubyte.gz": "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/t10k-images-idx3-ubyte.gz",
    "t10k-labels-idx1-ubyte.gz": "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/t10k-labels-idx1-ubyte.gz",
    "breast_cancer.csv": "https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/sklearn/datasets/data/breast_cancer.csv",
    "Telco-Customer-Churn.csv": "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv",
    "kddcup.data_10_percent.gz": "cópia do original da UCI (kddcup99-mld/kddcup.data_10_percent.gz), conferida pelo SHA-256",
}


def ler(pasta, nome):
    b = (pasta / nome).read_bytes()
    if nome in SHA and hashlib.sha256(b).hexdigest() != SHA[nome]:
        sys.exit(f"{nome}: o SHA-256 não bate com o do original")
    return b


def fashion(pasta, por_classe=50):
    im = np.frombuffer(gzip.decompress(ler(pasta, "t10k-images-idx3-ubyte.gz")), np.uint8, offset=16).reshape(-1, 28, 28)
    rot = np.frombuffer(gzip.decompress(ler(pasta, "t10k-labels-idx1-ubyte.gz")), np.uint8, offset=8)
    assert im.shape == (10000, 28, 28) and len(rot) == 10000
    r = np.random.default_rng(1999)
    quais = np.sort(np.concatenate([r.choice(np.flatnonzero(rot == c), por_classe, replace=False) for c in range(10)]))
    quais = quais[r.permutation(len(quais))]
    pequeno = im[quais].reshape(-1, 14, 2, 14, 2).mean(axis=(2, 4))          # 28 x 28 -> 14 x 14, média de 2 x 2
    nivel = np.rint(pequeno / 255 * 16).astype(int)                         # 17 tons, de 0 a 16, como os dígitos da UCI
    return "\n".join(chr(97 + rot[q]) + "".join(chr(97 + v) for v in n.ravel()) for q, n in zip(quais, nivel)) + "\n"


def mama(pasta):
    linhas = ler(pasta, "breast_cancer.csv").decode().strip().split("\n")
    assert linhas[0].startswith("569,30") and len(linhas) == 570
    # no arquivo do scikit-learn, 0 = maligno e 1 = benigno; aqui o rótulo vem primeiro, com 1 = maligno (a classe que se procura)
    return "".join(("1" if c[-1] == "0" else "0") + "," + ",".join(c[:30]) + "\n" for c in (l.split(",") for l in linhas[1:]))


def churn(pasta, n=2000):
    rows = list(csv.DictReader(ler(pasta, "Telco-Customer-Churn.csv").decode().splitlines()))
    assert len(rows) == 7043
    cols = [c for c in rows[0] if c != "customerID"]
    num = ["tenure", "MonthlyCharges", "TotalCharges"]
    cats = {c: sorted({x[c] for x in rows}) for c in cols if c not in num}
    r = np.random.default_rng(2024)
    vazios = [i for i, x in enumerate(rows) if not x["TotalCharges"].strip()]          # os 11 clientes recém-chegados
    resto = r.choice([i for i in range(len(rows)) if i not in set(vazios)], n - len(vazios), replace=False)
    quais = np.concatenate([vazios, resto])[r.permutation(n)]
    cab = json.dumps({"colunas": cols, "categorias": cats}, ensure_ascii=False, separators=(",", ":"))
    corpo = []
    for i in quais:
        x = rows[i]
        corpo.append("".join(chr(97 + cats[c].index(x[c])) for c in cats) + "," + ",".join(x[c].strip() for c in num))
    return cab + "\n" + "\n".join(corpo) + "\n"


KDD_NOMES = ("duration protocol_type service flag src_bytes dst_bytes land wrong_fragment urgent hot num_failed_logins logged_in "
             "num_compromised root_shell su_attempted num_root num_file_creations num_shells num_access_files num_outbound_cmds "
             "is_host_login is_guest_login count srv_count serror_rate srv_serror_rate rerror_rate srv_rerror_rate same_srv_rate "
             "diff_srv_rate srv_diff_host_rate dst_host_count dst_host_srv_count dst_host_same_srv_rate dst_host_diff_srv_rate "
             "dst_host_same_src_port_rate dst_host_srv_diff_host_rate dst_host_serror_rate dst_host_srv_serror_rate "
             "dst_host_rerror_rate dst_host_srv_rerror_rate label").split()
KDD_QUANTOS = {"normal": 650, "smurf": 100, "neptune": 100, "back": 40, "satan": 40, "ipsweep": 40, "portsweep": 40, "warezclient": 30,
               "teardrop": 30, "pod": 25, "nmap": 25, "guess_passwd": 20}


def kdd(pasta):
    linhas = gzip.decompress(ler(pasta, "kddcup.data_10_percent.gz")).decode().splitlines()
    assert len(linhas) == 494021 and all(len(l.split(",")) == 42 for l in linhas[:1000]), "não é o arquivo de 10% original"
    r = np.random.default_rng(1999)
    por = {}
    for i, l in enumerate(linhas):
        por.setdefault(l.rsplit(",", 1)[1].rstrip("."), []).append(i)
    quais = np.concatenate([r.choice(por[k], q, replace=False) for k, q in KDD_QUANTOS.items()])   # sorteio simples: as repetições do original ficam
    taxa = [i for i, n in enumerate(KDD_NOMES) if n.endswith("_rate")]
    corpo = []
    for i in quais[r.permutation(len(quais))]:
        c = linhas[i].split(",")
        c[-1] = c[-1].rstrip(".")
        for j in taxa:
            c[j] = str(round(float(c[j]) * 100))          # taxas de 0,00 a 1,00 viram inteiros de 0 a 100
        corpo.append(",".join(c))
    return ",".join(KDD_NOMES) + "\n" + "\n".join(corpo) + "\n"


if __name__ == "__main__":
    pasta = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    for nome, f in (("fashion", fashion), ("mama", mama), ("churn", churn), ("kdd", kdd)):
        txt = f(pasta)
        (SAIDA / f"{nome}.txt").write_text(txt, encoding="utf-8")
        print(f"{nome}.txt: {txt.count(chr(10))} linhas, {len(txt.encode()) // 1024} KB")
