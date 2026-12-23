// Axolotl.dl: projeto final. Duas redes, uma comparação honesta, no laboratório Synapse (fictício),
// decisão por decisão; no fim, o comitê dá a nota (de 0 a 100) com o comentário de cada escolha.
// Aprovado com a nota mínima, entra em missoes['projeto-final'] = { concluida, nota } (o banco confere no certificado).
import { t, tx, L } from './i18n.js';
import { h, rico, fala, anunciar, limpar } from './ui.js';
import * as E from './estado.js';
import { abrirFoco } from './foco.js';
import { contexto, montarExercicio } from './exercicios.js';
import { axolotlVivo } from './mascote.js';
import { som } from './sons.js';
import { ev } from './metricas.js';
import { totalFeitas } from './progresso.js';
import { idsGanhas, novasDesde, avisoNovas } from './conquistas.js';

export function telaProjeto(C, raiz) {
  const P = C.projeto;
  if (totalFeitas(C) < C.ordem.length) { location.hash = '#/'; return; }
  const F = abrirFoco(raiz, { rotuloFechar: L('Fechar o projeto', 'Close the project') });
  const vivo = axolotlVivo({ classe: 'no-palco' });
  const balao = h('div', { class: 'balao', role: 'status' });
  F.lado.append(h('div', { class: 'lado-base' }, balao, vivo.el));
  const dizer = txt => limpar(balao).append(rico(txt));
  const escolhas = [];
  const antes = idsGanhas(C, E.estado());
  let i = -1;
  function abertura() {
    F.progresso(0);
    limpar(F.corpo).append(h('p', { class: 'kicker' }, t('projeto')), h('h1', { tabindex: '-1' }, tx(P.titulo)),
      fala('hana', rico(P.cenario)), h('section', { class: 'ideia' }, h('h2', {}, L('Como funciona', 'How it works')), rico(P.como)));
    dizer(L('Sete decisões. Nenhuma dica: aqui você é quem decide.', 'Seven decisions. No hints: here you are the one deciding.'));
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn ouro', onclick: () => { i = 0; decisao(); } }, L('Começar o relatório', 'Start the report')));
    F.corpo.querySelector('h1').focus();
  }
  function decisao() {
    F.progresso((i + 1) / (P.decisoes.length + 1));
    const d = P.decisoes[i];
    const x = montarExercicio({ tipo: 'escolha', enunciado: d.enunciado, opcoes: d.opcoes });
    const aviso = h('p', { class: 'retorno aviso', hidden: true, role: 'status' });
    limpar(F.corpo).append(h('p', { class: 'kicker' }, `${t('projeto')} · ${L('decisão', 'decision')} ${i + 1}/${P.decisoes.length} · ${tx(d.tema)}`),
      h('h1', { tabindex: '-1' }, tx(d.enunciado)), (d.contexto || []).map(contexto), x.el, aviso);
    dizer(d.fala || L('Pense no que o comitê vai perguntar.', 'Think about what the committee will ask.'));
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn ouro', onclick: () => {
      const marcada = [...F.corpo.querySelectorAll('input[type=radio]')].findIndex(r => r.checked);
      if (marcada < 0) { aviso.hidden = false; aviso.textContent = t('escolhaUma'); return; }
      escolhas[i] = marcada;
      i++; i < P.decisoes.length ? decisao() : parecer();
    } }, L('Registrar a decisão', 'Record the decision')));
    F.corpo.querySelector('h1').focus();
  }
  function parecer() {
    F.progresso(1);
    const nota = P.decisoes.reduce((s, d, k) => s + d.opcoes[escolhas[k]].pontos, 0);
    const aprovado = nota >= P.minimo;
    ev('resposta', { licao: 'projeto-final', acertou: aprovado, detalhe: `nota ${nota}` });
    if (aprovado) {
      const m = E.missao('projeto-final');
      m.nota = Math.max(m.nota || 0, nota);
      E.concluirMissao('projeto-final');
      E.registrarAtividade(); E.salvar();
      som.fim(); vivo.reagir('feliz');
    } else vivo.reagir('pensa');
    const novas = novasDesde(C, E.estado(), antes);
    limpar(F.corpo).append(h('p', { class: 'kicker' }, t('projeto')),
      h('h1', { tabindex: '-1' }, aprovado ? L('O comitê aprovou o relatório', 'The committee approved the report') : L('O comitê pediu ajustes', 'The committee asked for changes')),
      h('p', { class: 'fim-xp' }, L(`Nota: ${nota} de 100 (mínimo ${P.minimo})`, `Score: ${nota} out of 100 (minimum ${P.minimo})`)),
      avisoNovas(novas),
      h('ol', { class: 'parecer' }, P.decisoes.map((d, k) => { const o = d.opcoes[escolhas[k]]; return h('li', { class: o.pontos === Math.max(...d.opcoes.map(x => x.pontos)) ? 'cheio' : 'parcial' },
        h('p', { class: 'par-tit' }, `${tx(d.tema)} · ${o.pontos}/${Math.max(...d.opcoes.map(x => x.pontos))}`), rico(o.porque)); })));
    dizer(aprovado ? L('Comparação justa, sem vazamento, com variação entre sementes, custo e limites. É isso que o comitê queria ver.', 'A fair comparison, no leakage, with variation across seeds, cost and limits. That\'s what the committee wanted to see.')
      : L('Leia o parecer de cada decisão e tente de novo. A nota que vale é a melhor.', 'Read the feedback on each decision and try again. Your best score is the one that counts.'));
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn couro', onclick: () => { escolhas.length = 0; abertura(); } }, L('Refazer o relatório', 'Redo the report')),
      aprovado ? h('a', { class: 'btn ouro', href: '#/certificado' }, t('certificado')) : null);
    F.corpo.querySelector('h1').focus();
    anunciar(F.corpo.querySelector('h1').textContent);
  }
  abertura();
}
