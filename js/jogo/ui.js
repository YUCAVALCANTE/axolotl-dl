// Axolotl.dl: peças de tela (HTML e SVG sem innerHTML; o texto do conteúdo nunca vira HTML).
import { t, tx, L } from './i18n.js';

export function h(tag, attrs = {}, ...filhos) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const f of filhos.flat(Infinity)) if (f != null && f !== false) el.append(f instanceof Node ? f : document.createTextNode(String(f)));
  return el;
}
const NS = 'http://www.w3.org/2000/svg';
export function s(tag, attrs = {}, ...filhos) {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v != null && v !== false) el.setAttribute(k, v === true ? '' : v);
  for (const f of filhos.flat(Infinity)) if (f != null && f !== false) el.append(f instanceof Node ? f : document.createTextNode(String(f)));
  return el;
}

let vivo;
export function anunciar(msg) {
  vivo = vivo || document.getElementById('anuncio');
  if (!vivo) return;
  vivo.textContent = '';
  setTimeout(() => { vivo.textContent = msg; }, 50);
}

export const limpar = el => {
  el.replaceChildren();
  return { append: (...k) => { el.append(...k.flat(Infinity).filter(x => x != null && x !== false)); return el; } };
};

// Texto do conteúdo com **destaque** (só negrito; nada de HTML vindo do JSON)
export function rico(o, tag = 'p', attrs = {}) {
  const el = h(tag, attrs);
  String(tx(o)).split(/(\*\*[^*]+\*\*)/).forEach(p => {
    if (/^\*\*[^*]+\*\*$/.test(p)) el.append(h('strong', {}, p.slice(2, -2)));
    else if (p) el.append(p);
  });
  return el;
}

const QUEM = { axolotl: 'quemAxolotl', teo: 'quemTeo', hana: 'quemHana' };
export const nomeQuem = q => t(QUEM[q] || 'quemAxolotl');
export const retrato = (quem, classe = '') => h('img', { class: `retrato ${classe}`, src: `img/retrato-${quem}.webp`, alt: '', width: 72, height: 72 });

// Fala de um personagem: medalhão de vidro com o retrato e uma lâmina de vidro ao lado
export function fala(quem, ...conteudo) {
  return h('div', { class: `fala fala-${quem}` }, retrato(quem), h('div', { class: 'fala-lamina' }, h('p', { class: 'fala-quem' }, nomeQuem(quem)), ...conteudo));
}

export const numeroBR = n => String(n).replace('.', L(',', '.'));
