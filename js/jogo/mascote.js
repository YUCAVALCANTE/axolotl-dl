// Axolotl.dl: o Axolotl vivo, em camadas de vidro (brânquias do lado de lá, corpo, brânquias do lado de cá, rostos e
// pálpebra) que o CSS anima: flutua devagar, as brânquias balançam e brilham, pisca.
// feliz: sorri, as brânquias se abrem e acendem forte, as listras pulsam. pensa: olha para cima e solta bolhas.
// murcha (erro): as brânquias caem para trás e apagam, a boca entorta. Com "reduzir movimento" só troca a pose.
import { h } from './ui.js';

const CAMADAS = ['longe', 'longe-murcha', 'corpo', 'branquias', 'branquias-murcha', 'rosto', 'rosto-alegre', 'rosto-pensa', 'rosto-murcha', 'piscar'];
const ESTADOS = ['feliz', 'pensa', 'murcha'];

export function axolotlVivo({ classe = '' } = {}) {
  const camada = n => h('img', { class: `ax-${n}`, src: `img/ax-${n}.webp`, alt: '', width: 585, height: 287, decoding: 'async' });
  const el = h('div', { class: `axolotl-vivo ${classe}`, 'aria-hidden': 'true' }, h('div', { class: 'ax-flutua' }, CAMADAS.map(camada)));
  let tempo = null;
  return {
    el,
    reagir(tipo) {
      el.classList.remove(...ESTADOS);
      void el.offsetWidth;
      if (!tipo) return;
      el.classList.add(tipo);
      clearTimeout(tempo);
      // a alegria e a tristeza ficam até a próxima resposta; o "pensando" passa sozinho
      if (tipo === 'pensa') tempo = setTimeout(() => el.classList.remove(tipo), 2200);
    },
  };
}
