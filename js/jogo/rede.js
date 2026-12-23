// Axolotl.dl: uma rede neural pequena (perceptron de várias camadas) treinada de verdade, em JavaScript puro.
// Sem biblioteca: tudo é determinístico (sementes fixas), então o mesmo ajuste sempre dá o mesmo resultado,
// no navegador e no teste do CI (testes/laboratorio.mjs), que confere se a solução de cada laboratório cumpre a meta.

export const OPCOES = {
  camadas: [0, 1, 2, 3],
  neuronios: [2, 3, 4, 8, 12, 16, 32],
  ativacao: ['linear', 'relu', 'tanh', 'sigmoide'],
  taxa: [0.001, 0.003, 0.01, 0.02, 0.03, 0.1, 0.3, 1, 3, 20],
  otimizador: ['sgd', 'momento', 'adam'],
  epocas: [50, 120, 150, 300, 400, 600, 800],
  dropout: [0, 0.2, 0.5],
  parada: [false, true],
};
export const PADRAO = { camadas: 1, neuronios: 8, ativacao: 'tanh', taxa: 0.1, otimizador: 'adam', epocas: 300, dropout: 0, parada: false };

// ---------- sorte com semente ----------
export function sorteador(semente) {
  let s = semente >>> 0 || 1;
  const u = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  u.normal = () => { const a = u() || 1e-9, b = u(); return Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * b); };
  return u;
}

// ---------- conjuntos de dados (pontos 2D com rótulo 0 ou 1, em [-1.5, 1.5]) ----------
function gerar(nome, n, sorte, ruido) {
  const pts = [];
  for (let i = 0; i < n; i++) {
    const y = i % 2;
    let a, b;
    if (nome === 'linha') {
      a = sorte() * 2.4 - 1.2; const lado = y ? 1 : -1;
      b = 0.5 * a + lado * (0.25 + sorte() * 0.8);
    } else if (nome === 'lua') {
      const t = sorte() * Math.PI;
      if (y) { a = 1 - Math.cos(t) - 0.5; b = 0.5 - Math.sin(t) - 0.25; } else { a = Math.cos(t) - 0.5; b = Math.sin(t) - 0.25; }
      a *= 0.9; b *= 0.9;
    } else if (nome === 'circulos') {
      const t = sorte() * 2 * Math.PI, r = y ? sorte() * 0.5 : 0.85 + sorte() * 0.45;
      a = r * Math.cos(t); b = r * Math.sin(t);
    } else if (nome === 'xor') {
      a = sorte() * 2.4 - 1.2; b = sorte() * 2.4 - 1.2;
      if (Math.abs(a) < 0.1) a += a < 0 ? -0.1 : 0.1;
      if (Math.abs(b) < 0.1) b += b < 0 ? -0.1 : 0.1;
      pts.push({ x: [a + sorte.normal() * ruido, b + sorte.normal() * ruido], y: a * b > 0 ? 1 : 0 });
      continue;
    } else if (nome === 'espiral') {
      const k = Math.floor(i / 2), m = n / 2, r = 0.1 + 1.2 * k / m, t = 1.75 * k / m * 2 * Math.PI + (y ? Math.PI : 0);
      a = r * Math.sin(t); b = r * Math.cos(t);
    }
    pts.push({ x: [a + sorte.normal() * ruido, b + sorte.normal() * ruido], y });
  }
  return pts;
}

export function dados(nome) {
  if (nome === 'poucos') {
    const treino = gerar('lua', 40, sorteador(77), 0.32);
    treino.forEach((p, i) => { if (i % 9 === 4) p.y = 1 - p.y; }); // um pouco de rótulo trocado: o “ruído” que a rede pode decorar
    return { treino, val: gerar('lua', 300, sorteador(78), 0.32) };
  }
  const ruido = { linha: 0.08, lua: 0.12, circulos: 0.08, xor: 0.08, espiral: 0.05 }[nome] ?? 0.1;
  const n = nome === 'espiral' ? 300 : 200;
  return { treino: gerar(nome, n, sorteador(11 + nome.length), ruido), val: gerar(nome, n, sorteador(101 + nome.length), ruido) };
}

// ---------- ativações ----------
const ATIV = {
  linear: { f: z => z, d: () => 1 },
  relu: { f: z => (z > 0 ? z : 0), d: (z) => (z > 0 ? 1 : 0) },
  tanh: { f: z => Math.tanh(z), d: (z, a) => 1 - a * a },
  sigmoide: { f: z => 1 / (1 + Math.exp(-z)), d: (z, a) => a * (1 - a) },
};
const sig = z => 1 / (1 + Math.exp(-Math.max(-40, Math.min(40, z))));

// ---------- a rede ----------
export function criarRede(cfg, semente = 7) {
  const sorte = sorteador(semente);
  const tam = [2, ...Array(cfg.camadas).fill(cfg.neuronios), 1];
  const camadas = [];
  for (let l = 1; l < tam.length; l++) {
    const ent = tam[l - 1], sai = tam[l], esc = Math.sqrt((cfg.ativacao === 'relu' ? 2 : 1) / ent);
    camadas.push({ ent, sai, W: Float64Array.from({ length: ent * sai }, () => sorte.normal() * esc), b: new Float64Array(sai) });
  }
  return { cfg, tam, camadas };
}

// Buffers reaproveitados: criar arrays a cada ponto deixava o treino 20 vezes mais lento.
function buffers(rede) {
  if (!rede.buf) rede.buf = { z: rede.camadas.map(c => new Float64Array(c.sai)), a: [new Float64Array(2), ...rede.camadas.map(c => new Float64Array(c.sai))], m: rede.camadas.map(c => new Float64Array(c.sai).fill(1)) };
  return rede.buf;
}

function passar(rede, x, treino, sorte) {
  const { camadas, cfg } = rede, f = ATIV[cfg.ativacao].f, B = buffers(rede);
  B.a[0][0] = x[0]; B.a[0][1] = x[1];
  const drop = treino && cfg.dropout > 0, fator = 1 / (1 - cfg.dropout);
  for (let l = 0; l < camadas.length; l++) {
    const c = camadas[l], a = B.a[l], z = B.z[l], sa = B.a[l + 1], m = B.m[l], W = c.W, ent = c.ent;
    const ultima = l === camadas.length - 1;
    for (let j = 0; j < c.sai; j++) {
      let s = c.b[j]; const o = j * ent;
      for (let i = 0; i < ent; i++) s += W[o + i] * a[i];
      z[j] = s;
      let v = ultima ? sig(s) : f(s);
      if (!ultima) { if (drop) { m[j] = sorte() < cfg.dropout ? 0 : fator; v *= m[j]; } else m[j] = 1; }
      sa[j] = v;
    }
  }
  return B.a[camadas.length][0];
}

export function prever(rede, x) { return passar(rede, x, false); }

function perdaDe(rede, pts) {
  let s = 0, certos = 0;
  for (const q of pts) {
    const p = Math.min(1 - 1e-7, Math.max(1e-7, prever(rede, q.x)));
    s += -(q.y * Math.log(p) + (1 - q.y) * Math.log(1 - p));
    if ((p > 0.5 ? 1 : 0) === q.y) certos++;
  }
  return { perda: s / pts.length, acerto: certos / pts.length };
}

function copiar(rede) { return rede.camadas.map(c => ({ W: Float64Array.from(c.W), b: Float64Array.from(c.b) })); }
function restaurar(rede, pesos) { rede.camadas.forEach((c, l) => { c.W.set(pesos[l].W); c.b.set(pesos[l].b); }); }

// Treina com o lote inteiro (os conjuntos são pequenos). Chama aCada(época, registro) para desenhar a curva.
export function treinar(cfg0, nome, { semente = 7, aCada } = {}) {
  const cfg = { ...PADRAO, ...cfg0 };
  const { treino, val } = dados(nome);
  const rede = criarRede(cfg, semente);
  const sorte = sorteador(semente * 31 + 5);
  const at = ATIV[cfg.ativacao];
  const mom = rede.camadas.map(c => ({ W: new Float64Array(c.W.length), b: new Float64Array(c.b.length) }));
  const seg = rede.camadas.map(c => ({ W: new Float64Array(c.W.length), b: new Float64Array(c.b.length) }));
  const hist = [];
  let melhor = { perda: Infinity, epoca: 0, pesos: null }, divergiu = false;
  const paciencia = 40;
  for (let ep = 1; ep <= cfg.epocas; ep++) {
    const gW = rede.camadas.map(c => new Float64Array(c.W.length)), gb = rede.camadas.map(c => new Float64Array(c.b.length));
    const B = buffers(rede), L = rede.camadas.length, d = at.d;
    const deltas = rede.camadas.map(c => new Float64Array(c.sai));
    for (const q of treino) {
      const p = passar(rede, q.x, true, sorte);
      deltas[L - 1][0] = p - q.y; // derivada da entropia cruzada com sigmoide na saída
      for (let l = L - 1; l >= 0; l--) {
        const c = rede.camadas[l], a = B.a[l], delta = deltas[l], ent = c.ent, GW = gW[l], GB = gb[l], W = c.W;
        for (let j = 0; j < c.sai; j++) { const dj = delta[j]; GB[j] += dj; const o = j * ent; for (let i = 0; i < ent; i++) GW[o + i] += dj * a[i]; }
        if (l > 0) {
          const nd = deltas[l - 1], m = B.m[l - 1], z = B.z[l - 1];
          for (let i = 0; i < ent; i++) {
            if (!m[i]) { nd[i] = 0; continue; }
            let s = 0; for (let j = 0; j < c.sai; j++) s += W[j * ent + i] * delta[j];
            nd[i] = s * m[i] * d(z[i], a[i] / m[i]);
          }
        }
      }
    }
    const n = treino.length, b1 = 0.9, b2 = 0.999;
    rede.camadas.forEach((c, l) => {
      for (const [P, G, M, S] of [[c.W, gW[l], mom[l].W, seg[l].W], [c.b, gb[l], mom[l].b, seg[l].b]]) {
        for (let k = 0; k < P.length; k++) {
          const g = G[k] / n;
          if (cfg.otimizador === 'sgd') P[k] -= cfg.taxa * g;
          else if (cfg.otimizador === 'momento') { M[k] = 0.9 * M[k] + g; P[k] -= cfg.taxa * M[k]; }
          else {
            M[k] = b1 * M[k] + (1 - b1) * g; S[k] = b2 * S[k] + (1 - b2) * g * g;
            const mh = M[k] / (1 - b1 ** ep), sh = S[k] / (1 - b2 ** ep);
            P[k] -= cfg.taxa * mh / (Math.sqrt(sh) + 1e-8);
          }
        }
      }
    });
    const tr = perdaDe(rede, treino), va = perdaDe(rede, val);
    if (!isFinite(tr.perda) || !isFinite(va.perda)) { divergiu = true; }
    const reg = { epoca: ep, treino: tr.perda, val: va.perda, acertoTreino: tr.acerto, acerto: va.acerto };
    hist.push(reg);
    if (aCada) aCada(ep, reg);
    if (va.perda < melhor.perda) melhor = { perda: va.perda, epoca: ep, pesos: copiar(rede) };
    if (divergiu) break;
    if (cfg.parada && ep - melhor.epoca >= paciencia) break;
  }
  if (cfg.parada && melhor.pesos) restaurar(rede, melhor.pesos);
  const fimT = perdaDe(rede, treino), fimV = perdaDe(rede, val);
  return { rede, hist, treino, val, divergiu, parouEm: hist.length, melhorEpoca: melhor.epoca,
    final: { treino: fimT.perda, val: fimV.perda, acertoTreino: fimT.acerto, acerto: fimV.acerto } };
}

// A meta do laboratório foi cumprida?
export function cumpre(meta, r) {
  const f = r.final;
  if (meta.tipo === 'acc_min') return f.acerto >= meta.valor;
  if (meta.tipo === 'val_max') return isFinite(f.val) && f.val <= meta.valor;
  if (meta.tipo === 'overfit') return f.val - f.treino >= meta.gap;
  if (meta.tipo === 'diverge') return r.divergiu || f.treino > 0.69;
  return false;
}
