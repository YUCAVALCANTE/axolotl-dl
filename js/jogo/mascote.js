// Axolotl.dl: o Axolotl vivo, em camadas de vidro (corpo, brânquias, rosto e pálpebra) que o CSS anima:
// flutua devagar, as brânquias balançam e brilham, pisca. No acerto o rosto sorri e as brânquias se abrem;
// no erro ele olha para cima, pensando, e solta bolhas. Com "reduzir movimento" fica parado (só troca o rosto).
import { h } from './ui.js';

export function axolotlVivo({ classe = '' } = {}) {
  const camada = n => h('img', { class: `ax-${n}`, src: `img/ax-${n}.webp`, alt: '', width: 585, height: 275, decoding: 'async' });
  const el = h('div', { class: `axolotl-vivo ${classe}`, 'aria-hidden': 'true' },
    h('div', { class: 'ax-flutua' }, camada('corpo'), camada('branquias'), camada('rosto'), camada('rosto-alegre'), camada('rosto-pensa'), camada('piscar')));
  let tempo = null;
  return {
    el,
    reagir(tipo) {
      el.classList.remove('feliz', 'pensa');
      void el.offsetWidth;
      el.classList.add(tipo);
      clearTimeout(tempo);
      // a alegria fica até a próxima tela; o "pensando" passa sozinho
      if (tipo !== 'feliz') tempo = setTimeout(() => el.classList.remove(tipo), 2200);
    },
  };
}
