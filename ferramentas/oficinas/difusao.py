"""Oficina 12 (mundo 15): difusão em 2D, do ruído ao amostrador."""
from oficinas.base import *  # noqa: F403

BASE = '''
import synapse
from synapse import Tensor, param, AdamW, no_grad
def moons(n, rng):
    y = np.arange(n) % 2; a = rng.random(n) * np.pi
    X = np.c_[np.where(y, 1 - np.cos(a), np.cos(a)), np.where(y, .5 - np.sin(a), np.sin(a))] + rng.normal(0, .05, (n, 2))
    return (X - [.5, .25]) / [.87, .5]
STEPS = 50
beta = np.linspace(1e-3, 0.2, STEPS)
alpha = 1 - beta
alpha_bar = np.cumprod(alpha)
class Net:
    def __init__(self, width=64, seed=0):
        r = np.random.default_rng(seed); W = width
        self.params = [param((10, W), rng=r), Tensor(np.zeros(W), True), param((W, W), rng=r), Tensor(np.zeros(W), True), param((W, 2), .05, r), Tensor(np.zeros(2), True)]
    def __call__(self, x, t):
        t = np.asarray(t)
        if np.ndim(x) != 2 or t.shape != (len(x),): raise ValueError(f"«a rede espera x (B, 2) e t (B,); chegaram {np.shape(x)} e {t.shape}|the network expects x (B, 2) and t (B,); got {np.shape(x)} and {t.shape}»")
        q = t[:, None] / STEPS * np.pi / 2 * 2.0 ** np.arange(4); a, b, c, d, e, f = self.params
        return ((Tensor(np.c_[x, np.sin(q), np.cos(q)]) @ a + b).relu() @ c + d).relu() @ e + f
'''

O = oficina("difusao", 15, "nevoa", L("Do ruído à forma", "From noise to shape"),
  L("Um modelo de difusão inteiro em duas dimensões, onde dá para ver cada ponto sair do ruído e achar o lugar.", "A whole diffusion model in two dimensions, where you can watch each point leave the noise and find its place."),
  "axolotl", 80,
  L("O Axolotl derrama tinta no aquário. Em segundos, o desenho vira névoa. \"E se alguém soubesse desfazer **um pouquinho** dessa névoa por vez?\" Um gerador de imagens faz isso com milhões de números. Aqui serão dois por exemplo, para que você veja tudo: o desenho são duas meias-luas.",
    "Axolotl spills ink into the aquarium. Within seconds, the drawing becomes mist. \"What if someone knew how to undo **a little bit** of that mist at a time?\" An image generator does this with millions of numbers. Here it will be two per example, so you can see everything: the drawing is two half-moons."),
  [p("**A ida não se treina.** A cada passo, encolhe-se um pouco o dado e soma-se um pouco de ruído. Como somar gaussianas dá gaussiana, dá para pular direto ao passo t: **xₜ = √ᾱₜ · x₀ + √(1 − ᾱₜ) · ε**, com ε ~ N(0, 1) e ᾱₜ = α₁·α₂·…·αₜ, α = 1 − β.",
     "**The forward process is not trained.** At each step, the data shrinks a little and gets a little noise. Since adding Gaussians gives a Gaussian, you can jump straight to step t: **xₜ = √ᾱₜ · x₀ + √(1 − ᾱₜ) · ε**, with ε ~ N(0, 1) and ᾱₜ = α₁·α₂·…·αₜ, α = 1 − β."),
   tabela([L("ᾱₜ", "ᾱₜ"), L("quanto resta do dado: √ᾱ", "how much data remains: √ᾱ"), L("quanto há de ruído: √(1 − ᾱ)", "how much noise there is: √(1 − ᾱ)")],
     [[L("0,99", "0.99"), L("0,995", "0.995"), L("0,1", "0.1")], [L("0,5", "0.5"), L("0,707", "0.707"), L("0,707", "0.707")], [L("0,0045", "0.0045"), L("0,067", "0.067"), L("0,998", "0.998")]], L("Os quadrados somam 1: a variância não cresce nem some", "The squares add to 1: the variance neither grows nor vanishes")),
   p("**O que a rede aprende.** Ela recebe xₜ e t e tenta dizer **qual ruído ε foi somado**. A perda é o erro quadrático médio. Simples assim: um problema de regressão com respostas que nós mesmos fabricamos.", "**What the network learns.** It receives xₜ and t and tries to say **which noise ε was added**. The loss is the mean squared error. That simple: a regression problem whose answers we make ourselves."),
   p("**Exemplo.** x₀ = 2, ᾱ = 0,64, ε = −1: xₜ = 0,8 · 2 + 0,6 · (−1) = **1,0**. Quem conhece ε volta atrás: x₀ = (1,0 − 0,6 · (−1)) / 0,8 = **2**. A rede nunca acerta ε em cheio, e por isso se volta em passos pequenos.", "**Example.** x₀ = 2, ᾱ = 0.64, ε = −1: xₜ = 0.8 · 2 + 0.6 · (−1) = **1.0**. Whoever knows ε can go back: x₀ = (1.0 − 0.6 · (−1)) / 0.8 = **2**. The network never gets ε exactly right, which is why we go back in small steps.")],
  [termo("β, α, ᾱ", L("Quanto ruído entra no passo, quanto do sinal fica no passo e quanto fica desde o começo.", "How much noise enters at the step, how much signal stays at the step and how much stays since the start.")),
   termo("DDPM, DDIM", L("Duas formas de voltar: com ruído novo a cada passo, ou determinística e com saltos maiores.", "Two ways of going back: with fresh noise at each step, or deterministic and with larger jumps."))],
  [codigo(L("Sujar em um salto", "Making it noisy in one jump"), '''
     STEPS = 50
     beta = np.linspace(1e-3, 0.2, STEPS)
     alpha = 1 - beta
     alpha_bar = «=np.cumprod(alpha)=»

     def add_noise(x0, t, noise):
         """x0 (B, 2), t (B,) «inteiros de 0 a STEPS − 1|integers from 0 to STEPS − 1», noise (B, 2) -> x_t"""
         ab = alpha_bar[t][:, None]
         return «=np.sqrt(ab) * x0 + np.sqrt(1 - ab) * noise=»

     rng = np.random.default_rng(0)
     x0 = moons(300, rng)
     noise = rng.normal(size=x0.shape)
     for t, ink in ((49, "uv"), (15, "ambar"), (0, "ciano")):
         xt = add_noise(x0, np.full(300, t), noise)
         print(f"t={t:2d}  alpha_bar={alpha_bar[t]:.4f}  «desvio|deviation»={xt.std(axis=0).round(2)}")
         plotar(xt[:, 0], xt[:, 1], tipo="pontos", tinta=ink, nome=f"t = {t}")
     ''',
     [("np.shape(alpha_bar) == (50,) and np.isclose(alpha_bar[2], (1 - beta[0]) * (1 - beta[1]) * (1 - beta[2]))", L("ᾱₜ é o **produto acumulado** de α até t: um vetor de 50 números.", "ᾱₜ is the **cumulative product** of α up to t: a vector of 50 numbers.")),
      ("_salto()", L("O salto não bate. São as **raízes**: √ᾱ no dado e √(1 − ᾱ) no ruído.", "The jump does not match. They are **square roots**: √ᾱ on the data and √(1 − ᾱ) on the noise.")),
      ("_passo_a_passo()", L("Dar o salto deveria ter a mesma média e o mesmo desvio que sujar passo a passo. Confira os índices de alpha_bar.", "The jump should have the same mean and deviation as adding noise step by step. Check the alpha_bar indices."))],
     L("O desvio fica perto de 1 em qualquer t, e é de propósito: a rede sempre recebe números do mesmo tamanho. No último passo resta 6,7% do dado, quase puro ruído. É dali que a geração vai partir.",
       "The deviation stays near 1 at any t, and that is on purpose: the network always receives numbers of the same size. At the last step 6.7% of the data remains, almost pure noise. That is where generation will start."),
     [L("O NumPy tem uma função para produto acumulado.", "NumPy has a function for cumulative products."), L("np.cumprod(alpha)", "np.cumprod(alpha)"), L("np.sqrt(ab) * x0 + np.sqrt(1 - ab) * noise", "np.sqrt(ab) * x0 + np.sqrt(1 - ab) * noise")],
     licao=[p("Calcule ᾱ para os 50 passos e escreva o salto do guia para um lote: cada ponto tem o seu próprio t. No gráfico, as luas somem à medida que t cresce.", "Compute ᾱ for the 50 steps and write the guide's jump for a batch: each point has its own t. In the chart, the moons fade as t grows.")],
     pronto=L("`moons(n, rng)`: n pontos em duas meias-luas, com média 0 e desvio 1.", "`moons(n, rng)`: n points on two half-moons, with mean 0 and deviation 1."),
     antes=BASE, prova='''
     def _salto(): t = np.array([0, 10, 49]); x, e = np.ones((3, 2)), np.full((3, 2), -2.); a = np.cumprod(1 - np.linspace(1e-3, .2, 50))[t][:, None]; return np.allclose(add_noise(x, t, e), a ** .5 - 2 * (1 - a) ** .5)
     def _passo_a_passo():
         r = np.random.default_rng(4); x = np.full((20000, 2), 1.5)
         for t in range(12): x = np.sqrt(alpha[t]) * x + np.sqrt(beta[t]) * r.normal(size=x.shape)
         y = add_noise(np.full((20000, 2), 1.5), np.full(20000, 11), r.normal(size=x.shape)); return abs(x.mean() - y.mean()) < .02 and abs(x.std() - y.std()) < .02
     ''', erradas=[("np.cumprod(alpha)", "alpha"), ("np.sqrt(ab) * x0 + np.sqrt(1 - ab) * noise", "ab * x0 + (1 - ab) * noise"), ("np.cumprod(alpha)", "np.cumsum(alpha)")]),
   numero(L("Num certo passo, ᾱ = 0,36. Por qual número o ruído é multiplicado em xₜ?", "At a certain step, ᾱ = 0.36. By what number is the noise multiplied in xₜ?"), 0.8,
     L("√(1 − 0,36) = √0,64 = **0,8**, contra √0,36 = 0,6 do dado. O ruído já domina, mas ainda há sinal suficiente para distinguir de que lua o ponto veio.", "√(1 − 0.36) = √0.64 = **0.8**, against √0.36 = 0.6 for the data. Noise already dominates, but there is still enough signal to tell which moon the point came from."),
     [L("O fator do ruído é √(1 − ᾱ).", "The noise factor is √(1 − ᾱ)."), L("1 − 0,36 = 0,64. Falta a raiz.", "1 − 0.36 = 0.64. The square root is missing.")], tolerancia=0.005),
   codigo(L("Treine a rede que enxerga o ruído", "Train the network that sees the noise"), '''
     def training_step(net, x0, rng):
         """«sorteia t e ruído, suja x0 e devolve a perda (um Tensor)|draws t and noise, makes x0 noisy and returns the loss (a Tensor)»"""
         B = len(x0)
         t = rng.integers(0, STEPS, «=B=»)
         noise = rng.normal(size=x0.shape)
         ab = alpha_bar[t][:, None]
         xt = np.sqrt(ab) * x0 + np.sqrt(1 - ab) * noise
         predicted = net(«=xt=», t)
         return ((predicted - Tensor(«=noise=»)) ** 2).mean()

     net, rng = Net(), np.random.default_rng(0)
     opt, history = AdamW(net.params, lr=0.01), []
     for k in range(600):
         loss = training_step(net, moons(192, rng), rng)
         opt.zero_grad()
         loss.backward()
         opt.lr = 0.01 * (1 - 0.9 * k / 600)
         opt.step()
         history.append(loss.item())
     print("«perda: começo|loss: start»", round(np.mean(history[:5]), 3), " «fim|end»", round(np.mean(history[-100:]), 3))
     plotar(np.arange(0, 600, 10), np.array(history).reshape(-1, 10).mean(axis=1),
            nome="«perda|loss»", tinta="rosa")
     ''',
     [("_entradas()", L("A rede precisa receber os pontos **sujos** xₜ e um t diferente por ponto. Com x₀ limpo ela não teria como adivinhar o ruído.", "The network must receive the **noisy** points xₜ and a different t for each point. With clean x₀ it could not guess the noise.")),
      ("_alvo()", L("Uma rede que devolve exatamente o ruído somado deveria ter perda 0. O alvo é `noise`.", "A network that returns exactly the added noise should have loss 0. The target is `noise`.")),
      ("np.mean(history[:3]) > .8 and np.mean(history[-100:]) < .42", L("A perda final deveria ficar perto de 0,33.", "The final loss should be near 0.33."))],
     L("A perda para perto de **0,33 e nunca chega a zero**, e isso está certo: com pouco ruído, é impossível saber se aquele desvio pequeno veio do ruído ou do próprio dado. Em difusão, a curva de perda informa pouco sobre a qualidade. Mede-se olhando as amostras, com métricas como o FID.",
       "The loss stops near **0.33 and never reaches zero**, and that is right: with little noise, it is impossible to know whether a small deviation came from the noise or from the data itself. In diffusion, the loss curve says little about quality. You measure it by looking at samples, with metrics such as FID."),
     [L("Um t por ponto do lote: B sorteios.", "One t per point in the batch: B draws."), L("A rede vê o ponto sujo e t.", "The network sees the noisy point and t."), L("A resposta certa é o próprio ruído sorteado.", "The right answer is the very noise that was drawn.")],
     licao=[p("Monte um passo de treino: sorteie um t **por ponto**, suje os dados e peça à rede o ruído que você somou. O laço de 600 passos já está pronto.", "Assemble one training step: draw one t **per point**, make the data noisy and ask the network for the noise you added. The 600-step loop is ready.")],
     pronto=L("`moons`, `STEPS`, `alpha_bar`, `Net()` (recebe x (B, 2) e t (B,), devolve (B, 2); por dentro, t vira senos e cossenos), `AdamW`, `Tensor`.", "`moons`, `STEPS`, `alpha_bar`, `Net()` (takes x (B, 2) and t (B,), returns (B, 2); inside, t becomes sines and cosines), `AdamW`, `Tensor`."),
     antes=BASE, visor={"eixos": {"x": L("passo", "step"), "y": L("perda", "loss")}},
     prova='''
     def _espia(resposta):
         visto = {}
         x0 = np.full((4000, 2), 3.0)
         def net(x, t):
             x = np.asarray(getattr(x, "data", x)); t = np.asarray(t); visto["x"], visto["t"] = x, t; a = alpha_bar[t][:, None] if t.ndim else alpha_bar[t]
             return Tensor((x - np.sqrt(a) * x0) / np.sqrt(1 - a)) if resposta else Tensor(np.zeros((4000, 2)))
         return training_step(net, x0, np.random.default_rng(1)).item(), visto
     def _entradas(): _, v = _espia(False); return v["t"].shape == (4000,) and len(set(v["t"].tolist())) == 50 and v["x"].std() > .5
     def _alvo(): return _espia(True)[0] < 1e-12
     ''', erradas=[("net(xt, t)", "net(x0, t)"), ("Tensor(noise)", "Tensor(x0)"), ("rng.integers(0, STEPS, B)", "np.full(B, rng.integers(0, STEPS))")]),
   com(classificar(L("De qual família é cada comportamento?", "Which family does each behaviour belong to?"),
     [("vae", "VAE"), ("gan", "GAN"), ("dif", L("Difusão", "Diffusion"))],
     [(L("Gera numa passada só, mas o treino é uma disputa entre duas redes e pode travar", "Generates in a single pass, but training is a contest between two networks and can stall"), "gan"),
      (L("Aprende um espaço comprimido e suave; a reconstrução tende a sair borrada", "Learns a compressed, smooth space; reconstruction tends to come out blurry"), "vae"),
      (L("Treina com um erro quadrático estável, e gerar custa dezenas de passadas pela rede", "Trains with a stable squared error, and generating costs dozens of passes through the network"), "dif"),
      (L("Pode produzir ótimas imagens de só três rostos diferentes (colapso de modos)", "May produce great images of only three different faces (mode collapse)"), "gan"),
      (L("A perda soma reconstrução e uma penalidade KL sobre o código", "The loss adds reconstruction and a KL penalty on the code"), "vae")],
     L("Os geradores de imagem atuais misturam famílias: um **VAE** comprime a imagem para um espaço pequeno, e a **difusão** (ou um parente, o flow matching) trabalha lá dentro. Sai muito mais barato que gerar pixel a pixel.", "Current image generators mix families: a **VAE** compresses the image into a small space, and **diffusion** (or a relative, flow matching) works in there. It is much cheaper than generating pixel by pixel."),
     [L("Disputa entre duas redes: só uma das três famílias tem isso.", "A contest between two networks: only one of the three families has it."), L("KL e código comprimido andam juntos.", "KL and a compressed code go together.")]),
     p("Difusão não é a única forma de gerar. Antes de escrever o amostrador, situe o que ela troca: **treino estável e boa cobertura**, em troca de **geração lenta**.", "Diffusion is not the only way to generate. Before writing the sampler, place what it trades: **stable training and good coverage** in exchange for **slow generation**.")),
   codigo(L("Sozinho: a volta do ruído", "On your own: back from the noise"), '''
     def sample(predict, n, rng):
         """«DDPM: começa em ruído puro e volta passo a passo, de STEPS − 1 até 0|DDPM: starts from pure noise and goes back step by step, from STEPS − 1 to 0»"""
         #+ return ___
         x = rng.normal(size=(n, 2))  #!
         for t in range(STEPS - 1, -1, -1):  #!
             noise = predict(x, np.full(n, t))  #!
             x = (x - beta[t] / np.sqrt(1 - alpha_bar[t]) * noise) / np.sqrt(alpha[t])  #!
             if t > 0:  #!
                 x = x + np.sqrt(beta[t]) * rng.normal(size=x.shape)  #!
         return x  #!

     def sample_fast(predict, n, jumps, rng):
         """«DDIM: a mesma rede, sem ruído novo, em só `jumps` passos|DDIM: the same network, no fresh noise, in only `jumps` steps»"""
         #+ return ___
         x = rng.normal(size=(n, 2))  #!
         times = np.linspace(STEPS - 1, 0, jumps).round().astype(int)  #!
         for i, t in enumerate(times):  #!
             noise = predict(x, np.full(n, t))  #!
             x0 = (x - np.sqrt(1 - alpha_bar[t]) * noise) / np.sqrt(alpha_bar[t])  #!
             ab = alpha_bar[times[i + 1]] if i + 1 < jumps else 1.0  #!
             x = np.sqrt(ab) * x0 + np.sqrt(1 - ab) * noise  #!
         return x  #!

     slow = sample(predict, 400, np.random.default_rng(5))
     fast = sample_fast(predict, 400, 10, np.random.default_rng(5))
     print("«longe das luas: ruído puro|far from the moons: pure noise»", far(np.random.default_rng(1).normal(size=(400, 2))))
     print("DDPM, 50 «passos|steps»:", far(slow), "   DDIM, 10 «passos|steps»:", far(fast))
     plotar(slow[:, 0], slow[:, 1], tipo="pontos", tinta="ciano", nome="DDPM")
     plotar(fast[:, 0], fast[:, 1], tipo="pontos", tinta="rosa", nome="DDIM")
     ''',
     [("_ordem()", L("`sample` precisa chamar a rede uma vez por passo, com t indo de 49 **até 0**, e com um t por ponto: `np.full(n, t)`.", "`sample` must call the network once per step, with t going from 49 **down to 0**, and one t per point: `np.full(n, t)`.")),
      ("_ponto(lambda f: sample(f, 300, np.random.default_rng(2)))", L("Dei uma rede perfeita, treinada num mundo em que todo dado é o ponto (2, −1), e `sample` não chegou lá. A média do passo é (x − β/√(1 − ᾱ) · ε) / √α, e no último passo (t = 0) não se soma ruído.", "I gave you a perfect network, trained in a world where every data point is (2, −1), and `sample` did not get there. The step's mean is (x − β/√(1 − ᾱ) · ε) / √α, and at the last step (t = 0) no noise is added.")),
      ("_nuvem()", L("No mundo de um ponto só, funciona. Num mundo em que os dados têm desvio 0,5, suas amostras saem com o desvio errado. Falta somar √β · ruído novo a cada passo, menos no último.", "In the single-point world it works. In a world where the data has deviation 0.5, your samples come out with the wrong deviation. You need to add √β · fresh noise at each step except the last.")),
      ("_ponto(lambda f: sample_fast(f, 300, 7, np.random.default_rng(2))) and _saltos()", L("`sample_fast` não chega ao ponto certo, ou não usa exatamente `jumps` chamadas da rede. Em cada salto: estime x₀, depois suje-o de novo até o **próximo** t da lista; no fim, ᾱ = 1.", "`sample_fast` does not reach the right point, or does not use exactly `jumps` network calls. At each jump: estimate x₀, then make it noisy again up to the **next** t in the list; at the end, ᾱ = 1.")),
      ("far(sample(predict, 400, np.random.default_rng(7))) < .25 and far(sample_fast(predict, 400, 10, np.random.default_rng(7))) < .25", L("Com a rede treinada, amostras demais caíram longe das luas.", "With the trained network, too many samples landed far from the moons."))],
     L("O DDPM soma ruído novo e corrige; o DDIM segue um caminho determinístico e pula: 10 chamadas em vez de 50, com qualidade parecida aqui. Repare que ainda há pontos entre as luas: a rede é pequena e a fronteira é dura. Num gerador de imagens, esses são os dedos a mais.",
       "DDPM adds fresh noise and corrects; DDIM follows a deterministic path and jumps: 10 calls instead of 50, with similar quality here. Notice there are still points between the moons: the network is small and the boundary is hard. In an image generator, those are the extra fingers."),
     [L("DDPM, em cada t: prever ε, calcular a média, somar √β · ruído se t > 0.", "DDPM, at each t: predict ε, compute the mean, add √β · noise if t > 0."), L("for t in range(STEPS − 1, −1, −1)", "for t in range(STEPS − 1, −1, −1)"), L("DDIM: x0 = (x − √(1 − ᾱₜ) · ε) / √ᾱₜ, e depois √ᾱₛ · x0 + √(1 − ᾱₛ) · ε, onde s é o próximo tempo.", "DDIM: x0 = (x − √(1 − ᾱₜ) · ε) / √ᾱₜ, then √ᾱₛ · x0 + √(1 − ᾱₛ) · ε, where s is the next time."), L("Os tempos: np.linspace(STEPS − 1, 0, jumps).round().astype(int).", "The times: np.linspace(STEPS − 1, 0, jumps).round().astype(int).")],
     licao=[p("**DDPM.** Conhecendo ε, a média do passo anterior é **(xₜ − β/√(1 − ᾱₜ) · ε) / √αₜ**, mais √βₜ de ruído novo, exceto no último passo.", "**DDPM.** Knowing ε, the mean of the previous step is **(xₜ − β/√(1 − ᾱₜ) · ε) / √αₜ**, plus √βₜ of fresh noise, except at the last step."),
            p("**DDIM.** Com o mesmo ε, calcula-se quanto valeria x₀ e suja-se **esse x₀** de novo, até um t menor, usando o mesmo ε. Sem sorteio, dá para pular tempos: escolha `jumps` valores de t espalhados de 49 a 0. As provas usam redes perfeitas, de resposta conhecida, e pedem que menos de 25% das amostras caiam longe das luas.", "**DDIM.** With the same ε, compute what x₀ would be and make **that x₀** noisy again, up to a smaller t, using the same ε. With no randomness, times can be skipped: pick `jumps` values of t spread from 49 to 0. The checks use perfect networks with a known answer, and ask for under 25% of samples landing far from the moons.")],
     pronto=L("`predict(x, t)`: a rede da etapa anterior já treinada, com x (n, 2) e t (n,), devolvendo arrays do NumPy; `STEPS`, `beta`, `alpha`, `alpha_bar`; `far(x)`: a fração de amostras longe das luas.", "`predict(x, t)`: the network from the previous stage, already trained, with x (n, 2) and t (n,), returning NumPy arrays; `STEPS`, `beta`, `alpha`, `alpha_bar`; `far(x)`: the fraction of samples far from the moons."),
     sozinho=True, antes=BASE + '''
_net, _r = Net(), np.random.default_rng(0); _opt = AdamW(_net.params, lr=.01)
for _k in range(600):
    _x = moons(192, _r); _t = _r.integers(0, STEPS, 192); _e = _r.normal(size=_x.shape); _a = alpha_bar[_t][:, None]
    _l = ((_net(np.sqrt(_a) * _x + np.sqrt(1 - _a) * _e, _t) - Tensor(_e)) ** 2).mean(); _opt.zero_grad(); _l.backward(); _opt.lr = .01 * (1 - .9 * _k / 600); _opt.step()
def predict(x, t):
    with no_grad(): return _net(x, t).data
_ref = moons(1500, np.random.default_rng(3))
def far(x): return round(float((np.sqrt(((np.asarray(x)[:, None] - _ref[None]) ** 2).sum(-1)).min(1) > .25).mean()), 3)
''',
     prova='''
     _c = np.array([2., -1.])
     def _perfeita(s, visto=None):
         def f(x, t):
             a = alpha_bar[np.asarray(t)][:, None]
             if visto is not None: visto.append(int(t[0]))
             return np.sqrt(1 - a) * (x - np.sqrt(a) * _c) / (a * s * s + 1 - a)
         return f
     def _ordem(): v = []; sample(_perfeita(.5, v), 5, np.random.default_rng(0)); return v == list(range(49, -1, -1))
     def _ponto(gera): x = gera(_perfeita(0)); return np.shape(x) == (300, 2) and np.abs(x - _c).max() < 1e-6
     def _nuvem(): x = sample(_perfeita(.5), 6000, np.random.default_rng(3)); return abs(x.std(0).mean() - .5) < .05 and np.abs(x.mean(0) - _c).max() < .05
     def _saltos(): v = []; sample_fast(_perfeita(.5, v), 5, 7, np.random.default_rng(0)); return len(v) == 7 and v == sorted(v, reverse=True) and v[0] == 49
     ''', erradas=[("range(STEPS - 1, -1, -1)", "range(STEPS)"), ("            x = x + np.sqrt(beta[t]) * rng.normal(size=x.shape)\n", "            pass\n"), ("if t > 0:", "if True:"), ("ab = alpha_bar[times[i + 1]] if i + 1 < jumps else 1.0", "ab = alpha_bar[t]"), ("/ np.sqrt(alpha[t])", "/ alpha[t]")])],
  L("Treino: sujar com **√ᾱ · x₀ + √(1 − ᾱ) · ε** e prever **ε**. Geração: partir do ruído e desfazer um pouco por vez, de t alto a t baixo.", "Training: add noise with **√ᾱ · x₀ + √(1 − ᾱ) · ε** and predict **ε**. Generation: start from noise and undo a little at a time, from high t to low t."),
  [L("Em imagens, a rede é uma U-Net ou um Transformer (DiT) e recebe também o texto. Com **classifier-free guidance** ela prevê ε com e sem o texto, e exagera a diferença: é o botão \"quão literal\" dos geradores.", "For images, the network is a U-Net or a Transformer (DiT) and also receives the text. With **classifier-free guidance** it predicts ε with and without the text, and exaggerates the difference: that is the \"how literal\" knob in generators."),
   L("Limite: o modelo aprende o que há nos dados, com viés, autoria e tudo. Saber como ele funciona não resolve de quem é a imagem usada no treino.", "Limit: the model learns what is in the data, biases, authorship and all. Knowing how it works does not settle who owns the images used for training.")],
  ["https://arxiv.org/abs/2006.11239", "https://arxiv.org/abs/2010.02502"])
