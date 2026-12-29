// Axolotl.dl: contas de vidro. Celebram o que o próprio jogo consegue observar (fechar um ato, resolver casos novos
// sem ajuda, revisar, ter certeza e acertar). Não liberam nada: XP não substitui domínio (GDD).
import { L } from './i18n.js';
import { h } from './ui.js';
import { icone } from './icones.js';

const feitas = (st, ids) => ids.filter(id => st.missoes[id]?.concluida).length;
const doAto = (n, nome, icon) => ({
  id: `ato-${n}`, icone: icon, nome,
  desc: { pt: `Concluir todas as missões do ato ${n}.`, en: `Complete every mission in act ${n}.` },
  medir: (C, st) => { const ids = C.mundos.filter(m => m.ato === n).flatMap(m => m.missoes); return [feitas(st, ids), ids.length]; },
});
export const CONQUISTAS = [
  { id: 'primeira', icone: 'neuronio', nome: { pt: 'Primeira faísca', en: 'First spark' }, desc: { pt: 'Concluir a primeira missão.', en: 'Complete the first mission.' },
    medir: (C, st) => [Math.min(1, feitas(st, C.ordem)), 1] },
  doAto(1, { pt: 'Descobrir', en: 'Discover' }, 'tensor'),
  doAto(2, { pt: 'Fundamentar', en: 'Lay foundations' }, 'camadas'),
  doAto(3, { pt: 'Investigar', en: 'Investigate' }, 'olho'),
  doAto(4, { pt: 'Entregar', en: 'Deliver' }, 'chip'),
  { id: 'transferir', icone: 'pena', nome: { pt: 'Caso novo, sem ajuda', en: 'New case, no help' }, desc: { pt: 'Resolver 6 casos novos sem pedir dica.', en: 'Solve 6 new cases without a hint.' },
    medir: (C, st) => [Math.min(6, Object.values(st.missoes).filter(m => m.transf && !m.transf.demo && !m.transf.pista).length), 6] },
  { id: 'calibrado', icone: 'alvo', nome: { pt: 'Certeza calibrada', en: 'Calibrated confidence' }, desc: { pt: 'Dizer "tenho certeza" e acertar 5 vezes.', en: 'Say "I\'m sure" and be right 5 times.' },
    medir: (C, st) => [Math.min(5, Object.values(st.missoes).filter(m => m.previsoes?.[0]?.certeza === 3 && m.previsoes[0].acertou).length), 5] },
  { id: 'revisao', icone: 'relogio', nome: { pt: 'Regeneração', en: 'Regeneration' }, desc: { pt: 'Revisar os cartões em 5 dias diferentes.', en: 'Review the cards on 5 different days.' },
    medir: (C, st) => [Math.min(5, (st.revisoes || []).length), 5] },
  { id: 'sequencia', icone: 'fogo', nome: { pt: 'Três dias seguidos', en: 'Three days in a row' }, desc: { pt: 'Jogar em 3 dias seguidos.', en: 'Play on 3 days in a row.' },
    medir: (C, st) => { let m = 0, run = 0, ant = null; for (const d of st.dias) { run = ant === d - 1 ? run + 1 : 1; ant = d; m = Math.max(m, run); } return [Math.min(3, m), 3]; } },
  { id: 'projeto', icone: 'balanca', nome: { pt: 'Comparação aprovada', en: 'Comparison approved' }, desc: { pt: 'Ter o relatório final aprovado pelo comitê.', en: 'Get the final report approved by the committee.' },
    medir: (C, st) => [st.missoes['projeto-final']?.concluida ? 1 : 0, 1] },
];

// Contas do nível avançado: num fio à parte, para não mexer na conta das que já existiam.
export const AVANCADAS = [
  { id: 'primeira-peca', icone: 'fogo', nome: { pt: 'Primeira peça', en: 'First piece' }, desc: { pt: 'Terminar uma peça na bancada do maçarico.', en: 'Finish a piece at the torch bench.' },
    medir: (C, st) => [Math.min(1, pecas(C, st).length), 1] },
  { id: 'mao-livre', icone: 'pena', nome: { pt: 'Mão livre', en: 'Freehand' }, desc: { pt: 'Escrever 5 funções finais sem ver a solução.', en: 'Write 5 final functions without seeing the solution.' },
    medir: (C, st) => [Math.min(5, C.oficinas.filter(o => { const u = st.avancado?.[o.id]?.etapas?.[o.etapas - 1]; return u && !u.demo; }).length), 5] },
  { id: 'avancado', icone: 'coroa', nome: { pt: 'Nível avançado', en: 'Advanced level' }, desc: { pt: 'Terminar as 14 peças da primeira fornada da bancada.', en: 'Finish the 14 pieces of the bench\'s first batch.' },
    medir: (C, st) => [pecas(C, st, o => !SEGUNDA.has(o.id)).length, C.oficinas.filter(o => !SEGUNDA.has(o.id)).length] },
  { id: 'segunda-fornada', icone: 'escudo', nome: { pt: 'Segunda fornada', en: 'Second batch' }, desc: { pt: 'Terminar as 7 peças novas: arquiteturas, transfer learning, autoencoders e os três casos reais.', en: 'Finish the 7 new pieces: architectures, transfer learning, autoencoders and the three real cases.' },
    medir: (C, st) => [pecas(C, st, o => SEGUNDA.has(o.id)).length, C.oficinas.filter(o => SEGUNDA.has(o.id)).length] },
];
// as peças que chegaram depois: a conta "Nível avançado" continua medindo as 14 primeiras, para ninguém perder o que já ganhou
const SEGUNDA = new Set(['arquiteturas', 'transferencia', 'autoencoder', 'autoencoder2', 'mama', 'churn', 'intrusao']);
const pecas = (C, st, filtro = () => true) => C.oficinas.filter(o => filtro(o) && st.avancado?.[o.id]?.concluida);
export const contasAvancadas = (C, st) => AVANCADAS.map(c => { const [a, b] = c.medir(C, st); return { ...c, a, b, ganha: b > 0 && a >= b }; });

export function calcularConquistas(C, st) {
  return CONQUISTAS.map(c => { const [a, b] = c.medir(C, st); return { ...c, a, b, ganha: b > 0 && a >= b }; });
}
export const idsGanhas = (C, st) => new Set(calcularConquistas(C, st).filter(c => c.ganha).map(c => c.id));
export const novasDesde = (C, st, antes) => calcularConquistas(C, st).filter(c => c.ganha && !antes.has(c.id));

export function selo(c, ganha = true) {
  return h('span', { class: `selo${ganha ? ' ganho' : ''}`, 'aria-hidden': 'true' }, h('img', { src: `img/conta-${ganha ? 'rosa' : 'apagada'}.webp`, alt: '', width: 80, height: 72 }), icone(c.icone));
}
export function avisoNovas(novas) {
  if (!novas.length) return null;
  return h('div', { class: 'novas' }, h('p', { class: 'retorno-tit' }, L('Conta de vidro nova!', 'New glass bead!')),
    h('ul', {}, novas.map(c => h('li', {}, selo(c), h('span', {}, L(c.nome.pt, c.nome.en))))));
}
