// Axolotl.dl: tela focada das missões, da revisão e do teste "Já sei um pouco" (o mesmo jeito do Coral.py e do Silk.web):
// topo com "‹ Code Fauna", a marca, a barra de progresso e o ✕; conteúdo no centro; botões fixos na base do aquário.
import { oiDaTela } from './espera.js';
import { L } from './i18n.js';
import { h, limpar } from './ui.js';

export function abrirFoco(raiz, { fechar = '#/', rotuloFechar } = {}) {
  document.body.classList.add('em-foco');
  const barra = h('i');
  const caixa = h('div', { class: 'foco-barra', role: 'progressbar', 'aria-label': L('Progresso da missão', 'Mission progress'), 'aria-valuemin': '0', 'aria-valuemax': '100', 'aria-valuenow': '0' }, barra);
  const corpo = h('div', { class: 'foco-corpo' });
  const lado = h('aside', { class: 'foco-lado', 'aria-label': L('Axolotl e as palavras do caso', 'Axolotl and the words of the case') });
  const botoes = h('div', { class: 'piso-botoes' });
  const piso = h('div', { class: 'piso-dentro' }, botoes);
  limpar(raiz).append(h('div', { class: 'foco' },
    h('header', { class: 'foco-topo' },
      h('a', { class: 'voltar-cf', href: '/code-fauna/', 'aria-label': L('Voltar para a Code Fauna', 'Back to Code Fauna') }, h('span', { 'aria-hidden': 'true' }, '‹'), h('span', { class: 'vt', 'aria-hidden': 'true' }, ' Code Fauna')),
      h('span', { class: 'marca' }, 'Axolotl', h('b', {}, '.dl')),
      caixa,
      h('a', { class: 'foco-fechar', href: fechar, 'aria-label': rotuloFechar || L('Fechar e voltar à rede', 'Close and go back to the network') }, h('span', { 'aria-hidden': 'true' }, '✕'))),
    h('div', { class: 'palco' }, corpo, lado),
    h('div', { class: 'piso' }, piso)));
  // com a pessoa parada, o bicho à vista dá um oi (o gesto é a classe `acena`, que não mexe na expressão dele)
  const tela = raiz.querySelector('.foco');
  oiDaTela(tela, () => [...tela.querySelectorAll('.no-palco'), ...tela.querySelectorAll('.fala img, .fala-rosto, .retrato')], () => {});
  return {
    corpo, lado, botoes, piso,
    progresso(frac) {
      const p = Math.max(0.03, Math.min(1, frac)); // um fio de luz já no começo: a barra nunca parece um campo vazio
      barra.style.width = `${(p * 100).toFixed(1)}%`;
      caixa.setAttribute('aria-valuenow', String(Math.round(p * 100)));
    },
  };
}
export function fecharFoco() { document.body.classList.remove('em-foco'); }
