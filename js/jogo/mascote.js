// Axolotl.dl: o Axolotl vivo, em camadas de vidro (brânquias do lado de lá, corpo, brânquias do lado de cá, rostos e
// pálpebra) que o CSS anima: flutua devagar, as brânquias balançam e brilham, pisca.
// feliz: sorri, as brânquias se abrem e acendem forte, as listras pulsam. pensa: olha para cima e solta bolhas.
// murcha (erro): as brânquias caem para trás e apagam, a boca entorta. Com "reduzir movimento" só troca a pose.
import { h } from './ui.js';

const CAMADAS = ['longe', 'longe-murcha', 'corpo', 'branquias', 'branquias-murcha', 'rosto', 'rosto-alegre', 'rosto-pensa', 'rosto-murcha', 'piscar'];
const ESTADOS = ['feliz', 'pensa', 'murcha'];
const ROSTO = { feliz: 'alegre', pensa: 'pensa', murcha: 'murcha' };

export function axolotlVivo({ classe = '' } = {}) {
  const camada = n => h('img', { class: `ax-${n}`, src: `img/ax-${n}.webp`, alt: '', width: 585, height: 297, decoding: 'async' });
  const el = h('div', { class: `axolotl-vivo ${classe}`, 'aria-hidden': 'true' }, h('div', { class: 'ax-flutua' }, CAMADAS.map(camada)));
  let tempo = null, vez = 0;
  // o Axolotl só aparece quando todas as camadas carregaram: nunca uma boca sem corpo
  el.classList.add('ax-esperando');
  const imgs = [...el.querySelectorAll('img')];
  Promise.all(imgs.map(i => (i.decode ? i.decode() : Promise.resolve()).catch(() => {}))).then(() => el.classList.remove('ax-esperando'));
  return {
    el,
    reagir(tipo) {
      el.classList.remove(...ESTADOS);
      void el.offsetWidth;
      const minha = ++vez;
      if (!tipo) return;
      // só troca de rosto depois que a nova camada estiver decodificada; senão o Axolotl ficaria um instante sem rosto
      const nova = el.querySelector(`.ax-rosto-${ROSTO[tipo]}`);
      const pronto = nova && nova.decode ? nova.decode().catch(() => {}) : Promise.resolve();
      pronto.then(() => { if (minha === vez) aplicar(tipo); });
    },
  };
  function aplicar(tipo) {
    el.classList.remove(...ESTADOS);
    el.classList.add(tipo);
    clearTimeout(tempo);
    // a alegria e a tristeza ficam até a próxima resposta; o "pensando" passa sozinho
    if (tipo === 'pensa') tempo = setTimeout(() => el.classList.remove(tipo), 2200);
  }
}
