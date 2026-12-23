// Elephant.gov: a Elephant viva, em camadas de couro (corpo, cabeça, olho e orelha) que o CSS anima:
// respira, pisca, abana a orelha; no acerto ergue a tromba (pose alegre) e abana mais; no erro inclina a cabeça, pensando.
// Com "reduzir movimento" fica parada (as reações viram só uma troca de pose).
import { h } from './ui.js';

export function elefanteVivo({ classe = '' } = {}) {
  const camada = n => h('img', { class: `el-${n}`, src: `img/elefante-${n}.webp`, alt: '', width: 572, height: 382, decoding: 'async' });
  const el = h('div', { class: `elefante-vivo ${classe}`, 'aria-hidden': 'true' },
    camada('corpo'), h('div', { class: 'el-cabeca-g' }, camada('cabeca'), camada('cabeca-alegre'), camada('olho'), camada('orelha')));
  let tempo = null;
  return {
    el,
    reagir(tipo) {
      el.classList.remove('feliz', 'pensa');
      void el.offsetWidth;
      el.classList.add(tipo);
      clearTimeout(tempo);
      // a alegria (tromba erguida) fica até a próxima tela; o "pensando" passa sozinho
      if (tipo !== 'feliz') tempo = setTimeout(() => el.classList.remove(tipo), 1800);
    },
  };
}
