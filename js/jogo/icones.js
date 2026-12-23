// Elephant.gov: ícones de ferro de dourar (traço simples, 24 × 24), usados nas lombadas, nos selos e nas gavetas.
import { s } from './ui.js';
export const ICONES = {
  balanca: 'M12 4v16M7 20h10M5 7h14M5 7l-3 6h6zM19 7l-3 6h6zM12 4l-1-1h2z',
  lista: 'M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01',
  etiqueta: 'M3 12l9-9h8v8l-9 9zM15.5 8.5h.01',
  cracha: 'M6 3h12v18H6zM9 3v3h6V3M12 10a2 2 0 1 0 0 4 2 2 0 0 0 0-4M9 18c.6-1.8 1.7-2.5 3-2.5s2.4.7 3 2.5',
  alvo: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10M12 11a1 1 0 1 0 0 2 1 1 0 0 0 0-2',
  coroa: 'M4 18h16M5 18l-1-10 5 4 3-6 3 6 5-4-1 10',
  cascata: 'M4 5h5v4H4zM4 15h5v4H4zM15 10h5v4h-5zM9 7c3 0 3 5 6 5M9 17c3 0 3-5 6-5',
  cadeado: 'M6 11h12v9H6zM8 11V8a4 4 0 0 1 8 0v3M12 14v3',
  chave: 'M14 4a5 5 0 1 0 0 10 5 5 0 0 0 0-10M10.5 12.5L4 19M7 16l2 2M5 18l2 2',
  engrenagem: 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2',
  escudo: 'M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.5 12l2.5 2.5 4.5-5',
  colunas: 'M3 9l9-5 9 5M5 9v9M9.5 9v9M14.5 9v9M19 9v9M3 20h18',
  estrela: 'M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.4 6.7 19.4l1.2-6L3.4 9.3l6-.7z',
  folha: 'M6 3h9l4 4v14H6zM15 3v4h4M9 12h7M9 16h7',
  relogio: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M12 7v5l3 2',
  fogo: 'M12 3c1 3 5 5 5 10a5 5 0 0 1-10 0c0-3 2-4 2-6 1.5 1 2 2 2 3 1-2 1-4 1-7z',
  olho: 'M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6S2 12 2 12zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6',
  pena: 'M20 4C12 4 6 9 5 19M5 19l3-3M9 15c4 0 8-3 9-8',
};
export function icone(nome, classe = '') {
  return s('svg', { viewBox: '0 0 24 24', class: `ico ${classe}`, 'aria-hidden': 'true', focusable: 'false' },
    s('path', { d: ICONES[nome] || ICONES.estrela, fill: 'none', stroke: 'currentColor', 'stroke-width': '1.8', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
}
