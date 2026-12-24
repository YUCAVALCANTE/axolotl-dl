// Axolotl.dl: o editor de Python. Um <textarea> comum (teclado, leitor de tela e celular funcionam como em qualquer campo),
// com as cores por baixo e números de linha. A tecla Tab continua saindo do campo; o recuo tem botão próprio e o Enter o mantém.
import { L } from './i18n.js';
import { h, limpar } from './ui.js';

const PALAVRAS = new Set('and as assert break class continue def del elif else except False finally for from if import in is lambda None not or pass raise return True try while with yield'.split(' '));
const RE = /(#.*)|("""[\s\S]*?"""|f?"(?:[^"\\\n]|\\.)*"|f?'(?:[^'\\\n]|\\.)*')|(___)|(\b\d+(?:\.\d+)?(?:e-?\d+)?\b)|([A-Za-zÀ-ÿ_]\w*)(?=(\s*\()?)/g;
export function colorir(cod) {
  const fr = document.createDocumentFragment(); let u = 0;
  for (const m of cod.matchAll(RE)) {
    if (m.index > u) fr.append(cod.slice(u, m.index));
    const c = m[1] ? 'com' : m[2] ? 'txt' : m[3] ? 'lac' : m[4] ? 'num' : PALAVRAS.has(m[5]) ? 'pal' : m[6] ? 'fun' : '';
    fr.append(c ? h('span', { class: `py-${c}` }, m[0]) : m[0]); u = m.index + m[0].length;
  }
  fr.append(cod.slice(u)); return fr;
}
// Trecho de código só para ler
export const trecho = (cod, rotulo) => h('pre', { class: 'trecho', tabindex: '0', role: 'region', 'aria-label': rotulo || L('Trecho de código Python', 'Python code snippet') }, h('code', {}, colorir(cod.replace(/\n$/, ''))));

export function criarEditor({ codigo, rotulo, aoMudar, extra, comLacuna }) {
  const area = h('textarea', { class: 'ed-area', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', autocorrect: 'off', wrap: 'off', 'aria-label': rotulo || L('Código Python', 'Python code') });
  const cores = h('pre', { class: 'ed-cores', 'aria-hidden': 'true' }), linhas = h('div', { class: 'ed-linhas', 'aria-hidden': 'true' });
  const pilha = h('div', { class: 'ed-pilha' }, cores, area);
  const sobra = () => { pilha.classList.toggle('tem-mais', area.scrollLeft + area.clientWidth < area.scrollWidth - 4); };
  const pintar = () => {
    limpar(cores).append(colorir(area.value + '\n'));
    const n = area.value.split('\n').length;
    linhas.textContent = Array.from({ length: n }, (_, i) => i + 1).join('\n');
    area.rows = Math.max(4, n); sobra();
  };
  const mudou = () => { pintar(); aoMudar?.(area.value); };
  area.value = codigo;
  area.addEventListener('input', mudou);
  area.addEventListener('scroll', () => { cores.scrollLeft = area.scrollLeft; sobra(); });
  new ResizeObserver(sobra).observe(area);
  area.addEventListener('keydown', e => {
    if (area.readOnly) return;
    if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey && !e.shiftKey) { // mantém o recuo da linha de cima
      const l = area.value.slice(0, area.selectionStart).split('\n').pop(), r = (l.match(/^ */) || [''])[0] + (/:\s*(#.*)?$/.test(l) ? '    ' : '');
      if (r) { e.preventDefault(); area.setRangeText('\n' + r, area.selectionStart, area.selectionEnd, 'end'); mudou(); }
    }
    if (e.key === 'Backspace' && area.selectionStart === area.selectionEnd) { // apaga o recuo de quatro em quatro
      const i = area.selectionStart, l = area.value.slice(0, i).split('\n').pop();
      if (l.length && /^ +$/.test(l) && l.length % 4 === 0) { e.preventDefault(); area.setRangeText('', i - 4, i, 'end'); mudou(); }
    }
  });
  // vai para a próxima lacuna ___ e deixa selecionada, pronta para digitar por cima
  const lacuna = () => {
    const de = area.value.indexOf('___', area.selectionEnd), i = de >= 0 ? de : area.value.indexOf('___');
    area.focus();
    if (i >= 0) area.setSelectionRange(i, i + 3);
  };
  const barra = h('div', { class: 'ed-simbolos', role: 'group', 'aria-label': L('Atalhos do editor', 'Editor shortcuts') },
    !comLacuna ? null : h('button', { type: 'button', class: 'simb', onclick: lacuna }, L('próxima ', 'next '), h('span', { 'aria-hidden': 'true' }, '___'), h('span', { class: 'visualmente-oculto' }, L('lacuna', 'blank'))),
    [['    ', L('recuo', 'indent')], ['()', '( )'], ['[]', '[ ]'], ['**', '**'], ['@', '@'], [':', ':']].map(([v, r]) => h('button', { type: 'button', class: 'simb', onclick: () => {
      if (area.readOnly) return;
      area.setRangeText(v, area.selectionStart, area.selectionEnd, 'end'); if (/^(\(\)|\[\])$/.test(v)) area.selectionStart = area.selectionEnd = area.selectionEnd - 1; mudou(); area.focus(); } }, r)), extra);
  const el = h('div', { class: 'editor' }, h('div', { class: 'ed-folha' }, linhas, pilha), barra);
  pintar();
  return { el, area, get valor() { return area.value; }, set valor(v) { area.value = v; mudou(); },
    travar() { area.readOnly = true; el.classList.add('travado'); barra.querySelectorAll('button').forEach(b => { b.disabled = true; }); } };
}
