// Axolotl.dl: os sons do jogo, calculados na hora com Web Audio, sem nenhum arquivo. Vidro de néon debaixo d’água.
// Dois controles nos ajustes: os sons do jogo e a voz do bicho. Nada toca antes do primeiro toque da pessoa.
let ligado = true, voz = true, a = null, ultimo = 0;
export const somLigado = () => ligado;
export const vozLigada = () => voz;
export function ligarSons(sons, bicho) { ligado = !!sons; voz = !!bicho; }

const mesa = (a, saida) => {
  const tom = (f, t, d, v, tipo = 'sine', { ate = f, ataque = 0.006, meio = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (meio) o.frequency.exponentialRampToValueAtTime(meio, t + d * 0.4);
    o.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g).connect(saida); o.start(t); o.stop(t + d + 0.03);
  };
  const sopro = (t, d, v, f, { ate = f, q = 1, ataque = 0.01, tipo = 'bandpass' } = {}) => {
    const n = Math.ceil(a.sampleRate * d), b = a.createBuffer(1, n, a.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
    const s = a.createBufferSource(), k = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; k.type = tipo; k.Q.value = q; k.frequency.setValueAtTime(f, t); k.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    s.connect(k).connect(g).connect(saida); s.start(t);
  };
  const batida = (f, t, d, v, tipo = 'triangle', cai = 0.55) => tom(f, t, d, v, tipo, { ate: f * cai, ataque: 0.003 });
  const gota = (f, t, v = 0.4, sobe = 2.2, d = 0.09) => tom(f, t, d, v, 'sine', { ate: f * sobe });
  const voz = (t, d, v, alt, formas, { tremor = 0, q = 5, ataque = 0.04, solta = 0.35, tipo = 'sawtooth', ar = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(), linha = (p, L) => L.forEach((x, i) => i ? p.linearRampToValueAtTime(x, t + d * i / (L.length - 1)) : p.setValueAtTime(x, t));
    o.type = tipo; linha(o.frequency, alt.length > 1 ? alt : [alt[0], alt[0]]);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.setValueAtTime(v, t + Math.max(ataque, d * (1 - solta))); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    let fim = g; if (tremor) { const m = a.createGain(), l = a.createOscillator(), p = a.createGain(); m.gain.value = 0.55; p.gain.value = 0.45; l.frequency.value = tremor; l.connect(p).connect(m.gain); g.connect(m); fim = m; l.start(t); l.stop(t + d); }
    formas.forEach(([L, w]) => { const k = a.createBiquadFilter(), z = a.createGain(); k.type = 'bandpass'; k.Q.value = q; linha(k.frequency, L.length > 1 ? L : [L[0], L[0]]); z.gain.value = w; o.connect(k).connect(z).connect(g); if (ar) sopro(t, d, v * w * ar, L[0], { ate: L.at(-1), q, ataque }); });
    fim.connect(saida); o.start(t); o.stop(t + d + 0.05);
  };
  return { tom, sopro, batida, gota, voz, a, saida };
};
const VOLUME = {certo: 0.29, erro: 0.49, pagina: 0.36, fim: 0.32, bicho: 0.5};
const SONS = {
  pagina: ({ gota }, t) => { gota(420, t, .35, 2.6, .12); gota(620, t + .08, .25, 2.4, .1); return .25; },
  certo: ({ tom, gota }, t) => { [[622, 0], [932, .12]].forEach(([f, d]) => { tom(f * .94, t + d, .9, .22, 'sine', { meio: f, ate: f, ataque: .06 }); tom(f * 2.01, t + d, .5, .07, 'triangle', { ataque: .05 }); tom(f * 1.008, t + d, .9, .16, 'sine', { ataque: .06 }); }); gota(900, t + .3, .2); return 1.1; },
  erro: ({ voz }, t) => { voz(t, .6, .8, [233, 155], [[[700, 300], 1], [[1600, 700], .4]], { tremor: 17, q: 2 }); return .7; },
  fim: ({ voz, tom, gota }, t) => { [311, 392, 466, 622].forEach(f => voz(t, 1.9, .2, [f, f * 1.004], [[[300, 2600], 1]], { q: 1, ataque: .6 })); [622, 784, 932, 1244].forEach((f, i) => { tom(f, t + .5 + i * .16, 1, .16, 'sine', { ataque: .03 }); gota(f, t + .56 + i * .16, .12); }); return 2.4; },
  bicho: ({ gota, batida, sopro }, t) => { sopro(t, .1, .5, 500, { ate: 1500 }); batida(500, t + .09, .06, .6, 'sine', .4); [0, .13, .2, .34, .4, .47, .6].forEach((d, i) => gota(330 + (i * 137) % 400, t + .3 + d, .35, 2.2, .1)); return 1.1; } 
};
function tocar(nome) {
  if (document.hidden || (navigator.userActivation && !navigator.userActivation.hasBeenActive)) return;
  try {
    a ||= new (window.AudioContext || window.webkitAudioContext)();
    if (a.state === 'suspended') a.resume();
    const g = a.createGain(); g.gain.value = VOLUME[nome]; g.connect(a.destination);
    SONS[nome](mesa(a, g), a.currentTime + 0.02);
  } catch { /* sem áudio, sem problema */ }
}
// dois sons no mesmo instante viram um só
function efeito(nome) {
  if (!ligado || performance.now() - ultimo < 250) return;
  ultimo = performance.now(); tocar(nome);
}
export const som = { certo: () => efeito('certo'), erro: () => efeito('erro'), pagina: () => efeito('pagina'), fim: () => efeito('fim') };
let falou = 0;
export function vozDoBicho() {
  if (!voz || performance.now() - falou < 900) return;
  falou = performance.now(); tocar('bicho');
}
