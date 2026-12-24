// Axolotl.dl: o visor. O que o código desenha aparece dentro de um vidro escuro sob a luz negra: linhas são fios acesos,
// pontos são contas, regiões são manchas de luz e matrizes viram mosaicos de vidro. Camadas que o Python manda:
//   { tipo: 'pontos', x, y, c?, tinta, nome }   { tipo: 'linha', x, y, tinta, nome }   { tipo: 'barras', x: [nomes], y, tinta, nome }
//   { tipo: 'regiao', caixa: [x0, x1, y0, y1], grade: [[classe]] }                     { tipo: 'imagem', grade: [[valor]], nome }
// Todo visor tem os números numa tabela logo abaixo, para quem não vê o desenho.
import { tx, L } from './i18n.js';
import { h, s, limpar, numeroBR } from './ui.js';

const W = 560, H = 380, M = { e: 62, d: 18, c: 18, b: 48 };
const TINTA = { ciano: '#38f0dc', rosa: '#ff5fb0', ambar: '#ffc861', uv: '#a58bff', claro: '#eaf2ff' };
const CLASSES = ['#38f0dc', '#ff5fb0', '#ffc861', '#a58bff', '#eaf2ff', '#7be36f'];
const n = v => typeof v === 'number' && Number.isFinite(v);
const num = (v, casas) => numeroBR(Math.abs(v) >= 1e5 || (v !== 0 && Math.abs(v) < 1e-3 && casas > 3) ? v.toExponential(1) : v.toFixed(casas));
let serie = 0;

function marcas(a, b, quantas = 5) {
  if (a === b) { a -= 1; b += 1; }
  const p0 = (b - a) / quantas, mag = 10 ** Math.floor(Math.log10(p0)), r = p0 / mag;
  const passo = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * mag, ms = [];
  for (let v = Math.ceil(a / passo) * passo; v <= b + passo * 1e-6; v += passo) ms.push(+v.toFixed(10));
  return { ms, casas: Math.min(6, Math.max(0, -Math.floor(Math.log10(passo) + 1e-9))) };
}

export function criarVisor(o = {}) {
  const el = h('figure', { class: 'visor', hidden: true });
  function desenhar(camadas) {
    const imagens = camadas.filter(c => c.tipo === 'imagem'), resto = camadas.filter(c => c.tipo !== 'imagem');
    el.hidden = !camadas.length;
    if (!camadas.length) return;
    limpar(el).append(resto.length ? grafico(resto) : null, imagens.length ? mosaicos(imagens) : null);
  }

  function grafico(camadas) {
    const id = `vz-${++serie}`;
    const barras = camadas.some(c => c.tipo === 'barras'), xs = [], ys = [];
    for (const c of camadas) {
      if (c.tipo === 'regiao') { xs.push(c.caixa[0], c.caixa[1]); ys.push(c.caixa[2], c.caixa[3]); }
      else if (c.tipo === 'barras') ys.push(0, ...c.y.filter(n));
      else { xs.push(...c.x.filter(n)); ys.push(...c.y.filter(n)); }
    }
    const [x0, x1] = xs.length ? [Math.min(...xs), Math.max(...xs)] : [0, 1], [y0, y1] = ys.length ? [Math.min(...ys), Math.max(...ys)] : [0, 1];
    const fx = (x1 - x0) * .04 || 1, fy = (y1 - y0) * .07 || 1;
    const ex = [x0 - fx, x1 + fx], ey = [barras && y0 >= 0 ? 0 : y0 - fy, y1 + fy];
    const px = x => M.e + ((x - ex[0]) / (ex[1] - ex[0])) * (W - M.e - M.d), py = y => H - M.b - ((y - ey[0]) / (ey[1] - ey[0])) * (H - M.c - M.b);
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'visor-svg', role: 'img', 'aria-labelledby': id });
    svg.append(s('title', { id }, resumo(camadas)), s('rect', { class: 'vz-fundo', x: 0, y: 0, width: W, height: H, rx: 14 }));
    const grade = s('g', { class: 'vz-grade' }), mx = barras ? { ms: [] } : marcas(...ex), my = marcas(...ey, 4);
    mx.ms.forEach(v => grade.append(s('line', { x1: px(v), x2: px(v), y1: M.c, y2: H - M.b }), s('text', { x: px(v), y: H - M.b + 18, 'text-anchor': 'middle' }, num(v, mx.casas))));
    my.ms.forEach(v => grade.append(s('line', { x1: M.e, x2: W - M.d, y1: py(v), y2: py(v) }), s('text', { x: M.e - 8, y: py(v) + 4, 'text-anchor': 'end' }, num(v, my.casas))));
    const rx = o.eixos?.x && tx(o.eixos.x), ry = o.eixos?.y && tx(o.eixos.y);
    if (rx) grade.append(s('text', { class: 'vz-rot', x: (M.e + W - M.d) / 2, y: H - 8, 'text-anchor': 'middle' }, rx));
    if (ry) grade.append(s('text', { class: 'vz-rot', x: 14, y: (M.c + H - M.b) / 2, 'text-anchor': 'middle', transform: `rotate(-90 14 ${(M.c + H - M.b) / 2})` }, ry));
    svg.append(grade);
    const todas = [...new Set(camadas.flatMap(c => c.tipo === 'pontos' && c.c ? c.c : c.tipo === 'regiao' ? c.grade.flat() : []))].sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
    const cor = Object.fromEntries(todas.map((c, i) => [c, CLASSES[i % CLASSES.length]])), leg = [];
    for (const c of camadas) {
      const t = TINTA[c.tinta] || TINTA.ciano;
      if (c.tipo === 'regiao') {
        const [a, b, d, e] = c.caixa, lin = c.grade.length, col = c.grade[0]?.length || 1, w = (px(b) - px(a)) / col, hh = (py(d) - py(e)) / lin;
        const g = s('g', { class: 'vz-regiao' });
        c.grade.forEach((l, i) => l.forEach((v, j) => g.append(s('rect', { x: (px(a) + j * w - .3).toFixed(1), y: (py(d) - (i + 1) * hh - .3).toFixed(1), width: (w + .6).toFixed(1), height: (hh + .6).toFixed(1), fill: cor[v] }))));
        svg.append(g);
      } else if (c.tipo === 'linha') {
        let ligado = false;
        const d = c.x.map((x, i) => { const bom = n(x) && n(c.y[i]); const p = bom ? `${ligado ? 'L' : 'M'}${px(x).toFixed(1)} ${py(c.y[i]).toFixed(1)}` : ''; ligado = bom; return p; }).join('');
        svg.append(s('path', { class: 'vz-halo', d, stroke: t }), s('path', { class: 'vz-linha', d, stroke: t }));
        if (c.nome) leg.push([c.nome, t]);
      } else if (c.tipo === 'barras') {
        const larg = (W - M.e - M.d) / c.x.length;
        c.x.forEach((nome, i) => {
          const y1b = py(c.y[i] || 0), yb = py(0), x = M.e + i * larg + larg * .2;
          svg.append(s('rect', { class: 'vz-barra', x, y: Math.min(yb, y1b), width: larg * .6, height: Math.abs(yb - y1b), rx: 4, fill: t, stroke: t }), s('text', { class: 'vz-num', x: x + larg * .3, y: H - M.b + 18, 'text-anchor': 'middle' }, String(nome).slice(0, 10)));
        });
        if (c.nome) leg.push([c.nome, t]);
      } else if (c.tipo === 'pontos') {
        const g = s('g', { class: 'vz-pontos' }), r = c.x.length > 250 ? 3 : 4.4;
        c.x.forEach((x, i) => { if (n(x) && n(c.y[i])) g.append(s('circle', { cx: px(x).toFixed(1), cy: py(c.y[i]).toFixed(1), r, fill: c.c ? cor[c.c[i]] : t })); });
        svg.append(g);
        if (c.nome) leg.push([c.nome, t]);
      }
    }
    todas.forEach(c => leg.push([L(`classe ${c}`, `class ${c}`), cor[c]]));
    const legenda = h('ul', { class: 'visor-legenda' }, leg.map(([nome, c]) => { const li = h('li', {}, nome); li.style.setProperty('--c', c); return li; }));
    return [svg, leg.length ? legenda : null, numeros(camadas, rx || 'x', ry || 'y')];
  }

  const resumo = cs => `${L('Visor', 'Viewer')}: ${cs.map(c => c.tipo === 'regiao' ? L('regiões de cada classe', 'regions of each class') : c.tipo === 'barras' ? L(`${c.x.length} barras`, `${c.x.length} bars`) : c.tipo === 'pontos' ? L(`${c.x.length} pontos`, `${c.x.length} points`) : L('uma linha', 'a line')).map((q, i) => q + (cs[i].nome ? ` (${cs[i].nome})` : '')).join('; ')}.`;

  // linhas compridas entram resumidas: até 24 valores por camada, espalhados do começo ao fim
  function numeros(cs, rx, ry) {
    const lin = [];
    for (const c of cs) {
      if (c.tipo === 'regiao') continue;
      const passo = Math.max(1, Math.ceil(c.x.length / 24));
      c.x.forEach((x, i) => { if (i % passo === 0 || i === c.x.length - 1) lin.push([c.nome || '', n(x) ? num(x, Number.isInteger(x) ? 0 : 3) : String(x), n(c.y[i]) ? num(c.y[i], 4) : '·', c.c ? c.c[i] : null]); });
    }
    if (!lin.length) return null;
    const temClasse = lin.some(l => l[3] != null), cols = [L('camada', 'layer'), rx, ry, ...(temClasse ? [L('classe', 'class')] : [])];
    return h('details', { class: 'visor-numeros' }, h('summary', {}, L('Ver os números', 'See the numbers')),
      h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Números do visor', 'Viewer numbers') },
        h('table', { class: 'tab-papel' }, h('thead', {}, h('tr', {}, cols.map(c => h('th', { scope: 'col' }, c)))), h('tbody', {}, lin.map(l => h('tr', {}, l.slice(0, cols.length).map(v => h('td', {}, v ?? ''))))))));
  }

  // cada matriz vira um mosaico: vidro apagado = valor baixo, vidro aceso = valor alto (a escala é de cada imagem)
  function mosaicos(ims) {
    return h('div', { class: 'mosaicos' }, ims.map((im, k) => {
      const lin = im.grade.length, col = im.grade[0]?.length || 1, vs = im.grade.flat().filter(n), a = Math.min(...vs), b = Math.max(...vs);
      const nome = im.nome || L(`imagem ${k + 1}`, `image ${k + 1}`);
      const svg = s('svg', { viewBox: `0 0 ${col} ${lin}`, role: 'img', 'aria-label': L(`${nome}: ${lin} por ${col}, de ${num(a, 2)} a ${num(b, 2)}`, `${nome}: ${lin} by ${col}, from ${num(a, 2)} to ${num(b, 2)}`) }, s('rect', { width: col, height: lin, fill: '#0b0818' }));
      im.grade.forEach((l, i) => l.forEach((v, j) => { if (n(v)) svg.append(s('rect', { x: j + .04, y: i + .04, width: .92, height: .92, rx: .12, fill: '#38f0dc', 'fill-opacity': (b > a ? (v - a) / (b - a) : .5).toFixed(3) })); }));
      return h('figure', { class: 'mosaico' }, svg, h('figcaption', {}, nome));
    }));
  }
  return { el, desenhar };
}
