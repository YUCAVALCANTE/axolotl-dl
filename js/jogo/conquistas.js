// Elephant.gov: selos dourados. Celebram o que o próprio jogo consegue observar (fechar um ato, resolver casos novos
// sem ajuda, revisar, ter certeza e acertar). Não liberam nada: XP não substitui domínio (GDD).
import { L } from './i18n.js';
import { h } from './ui.js';
import { icone } from './icones.js';

const feitas = (st, ids) => ids.filter(id => st.missoes[id]?.concluida).length;
const doAto = (n, nome, icon) => ({
  id: `ato-${n}`, icone: icon, nome,
  desc: { pt: `Concluir as nove missões do ato ${n}.`, en: `Complete the nine missions of act ${n}.` },
  medir: (C, st) => { const ids = C.mundos.filter(m => m.ato === n).flatMap(m => m.missoes); return [feitas(st, ids), ids.length]; },
});
export const CONQUISTAS = [
  { id: 'primeira', icone: 'folha', nome: { pt: 'Primeira ficha', en: 'First card' }, desc: { pt: 'Concluir a primeira missão.', en: 'Complete the first mission.' },
    medir: (C, st) => [Math.min(1, feitas(st, C.ordem)), 1] },
  doAto(1, { pt: 'Descobrir', en: 'Discover' }, 'lista'),
  doAto(2, { pt: 'Fundamentar', en: 'Lay foundations' }, 'coroa'),
  doAto(3, { pt: 'Investigar', en: 'Investigate' }, 'cascata'),
  doAto(4, { pt: 'Entregar', en: 'Deliver' }, 'colunas'),
  { id: 'transferir', icone: 'pena', nome: { pt: 'Caso novo, sem ajuda', en: 'New case, no help' }, desc: { pt: 'Resolver 6 casos novos sem pedir dica.', en: 'Solve 6 new cases without a hint.' },
    medir: (C, st) => [Math.min(6, Object.values(st.missoes).filter(m => m.transf && !m.transf.demo && !m.transf.pista).length), 6] },
  { id: 'calibrado', icone: 'alvo', nome: { pt: 'Certeza calibrada', en: 'Calibrated confidence' }, desc: { pt: 'Dizer "tenho certeza" e acertar 5 vezes.', en: 'Say "I\'m sure" and be right 5 times.' },
    medir: (C, st) => [Math.min(5, Object.values(st.missoes).filter(m => m.previsoes?.[0]?.certeza === 3 && m.previsoes[0].acertou).length), 5] },
  { id: 'revisao', icone: 'relogio', nome: { pt: 'Memória de elefante', en: 'Elephant memory' }, desc: { pt: 'Revisar as fichas em 5 dias diferentes.', en: 'Review the cards on 5 different days.' },
    medir: (C, st) => [Math.min(5, (st.revisoes || []).length), 5] },
  { id: 'sequencia', icone: 'fogo', nome: { pt: 'Três dias seguidos', en: 'Three days in a row' }, desc: { pt: 'Jogar em 3 dias seguidos.', en: 'Play on 3 days in a row.' },
    medir: (C, st) => { let m = 0, run = 0, ant = null; for (const d of st.dias) { run = ant === d - 1 ? run + 1 : 1; ant = d; m = Math.max(m, run); } return [Math.min(3, m), 3]; } },
  { id: 'projeto', icone: 'escudo', nome: { pt: 'Plano aprovado', en: 'Plan approved' }, desc: { pt: 'Ter o plano de governança aprovado pelo comitê.', en: 'Get the governance plan approved by the council.' },
    medir: (C, st) => [st.missoes['projeto-final']?.concluida ? 1 : 0, 1] },
];

export function calcularConquistas(C, st) {
  return CONQUISTAS.map(c => { const [a, b] = c.medir(C, st); return { ...c, a, b, ganha: b > 0 && a >= b }; });
}
export const idsGanhas = (C, st) => new Set(calcularConquistas(C, st).filter(c => c.ganha).map(c => c.id));
export const novasDesde = (C, st, antes) => calcularConquistas(C, st).filter(c => c.ganha && !antes.has(c.id));

export function selo(c, ganha = true) {
  return h('span', { class: `selo${ganha ? ' ganho' : ''}`, 'aria-hidden': 'true' }, icone(c.icone));
}
export function avisoNovas(novas) {
  if (!novas.length) return null;
  return h('div', { class: 'novas' }, h('p', { class: 'retorno-tit' }, L('Selo novo!', 'New seal!')),
    h('ul', {}, novas.map(c => h('li', {}, selo(c), h('span', {}, L(c.nome.pt, c.nome.en))))));
}
