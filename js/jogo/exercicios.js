// Elephant.gov: os tipos de exercício. Cada um monta a sua área e sabe conferir a própria resposta.
//   escolha     uma ficha certa entre três ou quatro (rádio nativo, com o porquê de cada ficha)
//   multipla    marcar todas as fichas que valem (caixas de marcar)
//   classificar pôr cada item numa gaveta (um grupo de rádios por item)
//   ordenar     pôr em ordem com Subir e Descer (linhagem, etapas de um processo)
//   raci        matriz RACI: R, A, C ou I em cada célula
//   regras      laboratório de regras de qualidade: ligar regras e ver, ao vivo, que registros cada uma barra
//   numero      calcular um indicador (completude, duplicidade) a partir da tabela
// Contextos (antes das fichas): recibos, tabela, nota, ficha e fluxo.
import { t, tx, L } from './i18n.js';
import { h, rico, numeroBR } from './ui.js';

let serie = 0;
const novoId = p => `${p}-${++serie}`;

// ---------- contextos ----------
export function contexto(c) {
  if (c.tipo === 'recibos') return h('div', { class: 'recibos' }, c.itens.map(r => h('div', { class: 'recibo' }, h('b', {}, tx(r.rot)), h('span', {}, tx(r.val)))));
  if (c.tipo === 'tabela') return tabela(c.colunas, c.linhas, c.legenda);
  if (c.tipo === 'nota') return h('div', { class: 'nota-papel' }, c.titulo ? h('p', { class: 'nota-tit' }, tx(c.titulo)) : null, rico(c.texto));
  if (c.tipo === 'ficha') return h('dl', { class: 'ficha-cat' }, c.titulo ? h('p', { class: 'nota-tit' }, tx(c.titulo)) : null,
    c.linhas.map(([k, v]) => h('div', {}, h('dt', {}, tx(k)), h('dd', {}, tx(v)))));
  if (c.tipo === 'fluxo') return fluxo(c);
  return null;
}

function tabela(colunas, linhas, legenda, marcar) {
  return h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(legenda) || L('Tabela', 'Table') },
    h('table', { class: 'tab-papel' },
      legenda ? h('caption', {}, tx(legenda)) : null,
      h('thead', {}, h('tr', {}, colunas.map(c => h('th', { scope: 'col' }, tx(c))))),
      h('tbody', {}, linhas.map((l, i) => {
        const tr = h('tr', {}, l.map(v => v === '' || v == null
          ? h('td', { class: 'vazio' }, h('span', { 'aria-hidden': 'true' }, '—'), h('span', { class: 'visualmente-oculto' }, L('vazio', 'empty')))
          : h('td', { class: typeof v === 'number' ? 'num' : null }, typeof v === 'number' ? numeroBR(v) : tx(v))));
        if (marcar) marcar(tr, i);
        return tr;
      }))));
}

// Linhagem desenhada como papel preso: colunas de caixas ligadas da esquerda para a direita
function fluxo(c) {
  return h('figure', { class: 'fluxo' },
    h('ol', { class: 'fluxo-cols' }, c.colunas.map(col => h('li', {}, h('ul', {}, col.map(n => h('li', { class: `no${n.destaque ? ' destaque' : ''}` }, tx(n.t))))))),
    c.legenda ? h('figcaption', {}, tx(c.legenda)) : null);
}

// ---------- fichas (rádio e caixa) ----------
function fichas(tipo, opcoes, nome, rotulo) {
  const lista = h('div', { class: 'fichas', role: tipo === 'radio' ? 'radiogroup' : 'group', 'aria-label': rotulo });
  const inputs = opcoes.map((o, i) => {
    const id = novoId('op');
    const inp = h('input', { type: tipo, id, name: nome, value: String(i), class: 'visualmente-oculto' });
    lista.append(h('label', { class: `ficha ficha-${tipo}`, for: id }, inp, h('span', { class: 'l', 'aria-hidden': 'true' }, 'ABCDEFG'[i]), rico(o.texto, 'span', { class: 'ft' }), h('span', { class: 'marc', 'aria-hidden': 'true' })));
    return inp;
  });
  return { lista, inputs };
}

// ---------- tipos ----------
const TIPOS = {
  escolha(ex) {
    const { lista, inputs } = fichas('radio', ex.opcoes, novoId('esc'), tx(ex.enunciado));
    return {
      el: lista, focar: () => inputs[0],
      conferir() {
        const i = inputs.findIndex(x => x.checked);
        if (i < 0) return { vazio: t('escolhaUma') };
        const o = ex.opcoes[i];
        return { ok: !!o.certa, porque: o.porque, detalhe: `opcao ${'ABCDEFG'[i]}` };
      },
      travar() { inputs.forEach(x => { x.disabled = true; }); },
    };
  },
  multipla(ex) {
    const { lista, inputs } = fichas('checkbox', ex.opcoes, novoId('mul'), tx(ex.enunciado));
    return {
      el: h('div', {}, h('p', { class: 'instrucao' }, L('Marque todas as que valem.', 'Mark every one that applies.')), lista), focar: () => inputs[0],
      conferir() {
        const marc = inputs.map(x => x.checked);
        if (!marc.some(Boolean)) return { vazio: t('escolhaAlgo') };
        const faltam = ex.opcoes.filter((o, i) => o.certa && !marc[i]).length;
        const sobram = ex.opcoes.filter((o, i) => !o.certa && marc[i]).length;
        if (!faltam && !sobram) return { ok: true };
        const msg = [faltam ? L(`Falta marcar ${faltam}.`, `${faltam} still unmarked.`) : '', sobram ? L(`${sobram} marcada${sobram > 1 ? 's' : ''} não vale${sobram > 1 ? 'm' : ''}.`, `${sobram} marked one${sobram > 1 ? 's don\'t' : ' doesn\'t'} apply.`) : ''].join(' ').trim();
        return { ok: false, quase: faltam + sobram === 1, msg, detalhe: `faltam ${faltam} sobram ${sobram}` };
      },
      travar() { inputs.forEach(x => { x.disabled = true; }); },
    };
  },
  classificar(ex) {
    const grupos = ex.itens.map((it, i) => {
      const nome = novoId('cl');
      const radios = ex.categorias.map(c => {
        const id = novoId('cat');
        const r = h('input', { type: 'radio', name: nome, id, value: c.id, class: 'visualmente-oculto' });
        return { r, lab: h('label', { class: 'gaveta-op', for: id }, r, h('span', {}, tx(c.nome))) };
      });
      const fs = h('fieldset', { class: 'item-cl' }, h('legend', {}, rico(it.texto, 'span')), h('div', { class: 'gavetas-op' }, radios.map(x => x.lab)));
      return { fs, radios, it };
    });
    return {
      el: h('div', { class: 'classificar' }, grupos.map(g => g.fs)), focar: () => grupos[0].radios[0].r,
      conferir() {
        const esc = grupos.map(g => g.radios.find(x => x.r.checked)?.r.value);
        if (esc.some(v => !v)) return { vazio: t('classifiqueTodos') };
        const erradas = grupos.filter((g, i) => esc[i] !== g.it.cat);
        grupos.forEach((g, i) => g.fs.classList.toggle('errado', esc[i] !== g.it.cat));
        if (!erradas.length) return { ok: true };
        return { ok: false, quase: erradas.length === 1, msg: L(`${erradas.length} ${erradas.length > 1 ? 'itens estão na gaveta errada' : 'item está na gaveta errada'} (marcados em vermelho).`, `${erradas.length} item${erradas.length > 1 ? 's are' : ' is'} in the wrong drawer (marked in red).`), detalhe: `erradas ${erradas.length}` };
      },
      travar() { grupos.forEach(g => { g.fs.classList.remove('errado'); g.radios.forEach(x => { x.r.disabled = true; }); }); },
    };
  },
  ordenar(ex) {
    // embaralha de um jeito fixo (sempre o mesmo para a mesma missão) e nunca deixa já na ordem certa
    const n = ex.itens.length;
    let semente = JSON.stringify(ex.itens).length + n * 7919;
    const sorte = () => { semente = (semente * 1103515245 + 12345) % 2147483648; return semente / 2147483648; };
    const ordem = ex.itens.map((_, i) => i);
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(sorte() * (i + 1)); [ordem[i], ordem[j]] = [ordem[j], ordem[i]]; }
    if (ordem.every((x, i) => x === i)) ordem.reverse();
    const lista = h('ol', { class: 'ordenar' });
    let travado = false;
    const pintar = (foco) => {
      lista.replaceChildren(...ordem.map((idx, pos) => {
        const cima = h('button', { type: 'button', class: 'ord-btn', disabled: pos === 0 || travado, 'aria-label': `${t('ordemCima')}: ${tx(ex.itens[idx])}`, onclick: () => mover(pos, -1) }, h('span', { 'aria-hidden': 'true' }, '▲'));
        const baixo = h('button', { type: 'button', class: 'ord-btn', disabled: pos === n - 1 || travado, 'aria-label': `${t('ordemBaixo')}: ${tx(ex.itens[idx])}`, onclick: () => mover(pos, 1) }, h('span', { 'aria-hidden': 'true' }, '▼'));
        return h('li', { class: 'ord-item' }, h('span', { class: 'ord-n', 'aria-hidden': 'true' }, String(pos + 1)), rico(ex.itens[idx], 'span', { class: 'ft' }), h('span', { class: 'ord-acoes' }, cima, baixo));
      }));
      if (foco) {
        const [pos, dir] = foco;
        const alvo = lista.children[pos]?.querySelectorAll('button')[dir < 0 ? 0 : 1];
        (alvo && !alvo.disabled ? alvo : lista.children[pos]?.querySelector('button:not([disabled])'))?.focus();
      }
    };
    const mover = (pos, d) => {
      const novo = pos + d;
      [ordem[pos], ordem[novo]] = [ordem[novo], ordem[pos]];
      pintar([novo, d]);
      const vivo = document.getElementById('anuncio');
      if (vivo) vivo.textContent = `${tx(ex.itens[ordem[novo]])}: ${t('posicao', { a: novo + 1, b: n })}`;
    };
    pintar();
    return {
      el: h('div', {}, h('p', { class: 'instrucao' }, L('Use Subir e Descer até a ordem fazer sentido.', 'Use Up and Down until the order makes sense.')), lista),
      focar: () => lista.querySelector('button:not([disabled])'),
      conferir() {
        const fora = ordem.filter((x, i) => x !== i).length;
        if (!fora) return { ok: true };
        return { ok: false, quase: fora === 2, msg: L(`${fora} etapas fora do lugar.`, `${fora} steps out of place.`), detalhe: `fora ${fora}` };
      },
      travar() { travado = true; pintar(); },
    };
  },
  raci(ex) {
    const sel = [];
    const tab = h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Matriz RACI', 'RACI matrix') },
      h('table', { class: 'tab-papel raci' },
        h('caption', { class: 'raci-leg' }, h('b', {}, 'R'), L(' executa · ', ' does it · '), h('b', {}, 'A'), L(' responde e aprova (só um por linha) · ', ' answers and approves (one per row) · '), h('b', {}, 'C'), L(' é consultado · ', ' is consulted · '), h('b', {}, 'I'), L(' é informado', ' is informed')),
        h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('Atividade', 'Activity')), ex.papeis.map(p => h('th', { scope: 'col' }, tx(p))))),
        h('tbody', {}, ex.atividades.map((a, i) => h('tr', {}, h('th', { scope: 'row' }, tx(a.texto)), ex.papeis.map((p, j) => {
          const s = h('select', { 'aria-label': `${tx(a.texto)} · ${tx(p)}` }, ['', 'R', 'A', 'C', 'I'].map(v => h('option', { value: v }, v || '—')));
          (sel[i] = sel[i] || [])[j] = s;
          return h('td', { 'data-papel': tx(p) }, s);
        }))))));
    return {
      el: tab, focar: () => sel[0][0],
      conferir() {
        let erradas = 0, semA = 0;
        ex.atividades.forEach((a, i) => {
          const linha = sel[i].map(s => s.value);
          if (linha.filter(v => v === 'A').length !== 1) semA++;
          a.resp.split('').forEach((esp, j) => {
            const v = linha[j];
            const ok = esp === '-' ? v === '' : v === esp;
            sel[i][j].classList.toggle('errado', !ok);
            if (!ok) erradas++;
          });
        });
        if (!erradas) return { ok: true };
        const msg = semA ? L(`${semA} linha${semA > 1 ? 's' : ''} sem exatamente um A. `, `${semA} row${semA > 1 ? 's' : ''} without exactly one A. `) : '';
        return { ok: false, quase: erradas <= 2, msg: msg + L(`${erradas} célula${erradas > 1 ? 's' : ''} para rever (marcadas em vermelho).`, `${erradas} cell${erradas > 1 ? 's' : ''} to review (marked in red).`), detalhe: `celulas ${erradas}` };
      },
      travar() { sel.flat().forEach(s => { s.disabled = true; s.classList.remove('errado'); }); },
    };
  },
  regras(ex) {
    const linhasTr = [];
    const marcas = [];
    const tab = tabela(ex.colunas, ex.linhas, ex.legenda, (tr, i) => {
      const m = h('span', { class: 'barra-marca' });
      marcas[i] = m;
      tr.lastChild.append(m);
      linhasTr[i] = tr;
    });
    const caixas = ex.regras.map(r => {
      const id = novoId('rg');
      const c = h('input', { type: 'checkbox', id, class: 'visualmente-oculto', onchange: atualizar });
      return { c, r, lab: h('label', { class: 'regra', for: id }, c, h('span', { class: 'chave', 'aria-hidden': 'true' }), rico(r.texto, 'span', { class: 'ft' })) };
    });
    const resumo = h('p', { class: 'regras-resumo', 'aria-live': 'polite' });
    function barrados() {
      const b = new Set();
      caixas.filter(x => x.c.checked).forEach(x => x.r.pega.forEach(i => b.add(i)));
      return b;
    }
    function atualizar() {
      const b = barrados();
      linhasTr.forEach((tr, i) => { tr.classList.toggle('barrado', b.has(i)); marcas[i].textContent = b.has(i) ? L(' · barrado', ' · blocked') : ''; });
      resumo.textContent = L(`${b.size} de ${ex.linhas.length} registros barrados.`, `${b.size} of ${ex.linhas.length} records blocked.`);
    }
    atualizar();
    return {
      el: h('div', { class: 'lab-regras' }, h('div', { class: 'regras', role: 'group', 'aria-label': L('Regras de qualidade', 'Quality rules') }, caixas.map(x => x.lab)), resumo, tab),
      focar: () => caixas[0].c,
      conferir() {
        if (!caixas.some(x => x.c.checked)) return { vazio: t('ativeRegra') };
        const b = barrados(), ruins = new Set(ex.ruins);
        const passaram = [...ruins].filter(i => !b.has(i)).length;
        const bonsBarrados = [...b].filter(i => !ruins.has(i)).length;
        if (!passaram && !bonsBarrados) return { ok: true };
        const msg = [passaram ? L(`${passaram} registro${passaram > 1 ? 's' : ''} com problema ainda passa${passaram > 1 ? 'm' : ''}.`, `${passaram} problem record${passaram > 1 ? 's still pass' : ' still passes'}.`) : '',
          bonsBarrados ? L(`${bonsBarrados} registro${bonsBarrados > 1 ? 's' : ''} correto${bonsBarrados > 1 ? 's foram barrados' : ' foi barrado'}: a regra está larga demais.`, `${bonsBarrados} correct record${bonsBarrados > 1 ? 's were' : ' was'} blocked: the rule is too broad.`) : ''].join(' ').trim();
        return { ok: false, quase: passaram + bonsBarrados === 1, msg, detalhe: `passaram ${passaram} bons ${bonsBarrados}` };
      },
      travar() { caixas.forEach(x => { x.c.disabled = true; }); },
    };
  },
  numero(ex) {
    const id = novoId('num');
    const inp = h('input', { id, type: 'text', inputmode: 'decimal', autocomplete: 'off', class: 'num-campo' });
    return {
      el: h('p', { class: 'num-linha' }, h('label', { for: id }, tx(ex.rotulo) || L('Sua resposta', 'Your answer')), h('span', { class: 'num-caixa' }, inp, ex.unidade ? h('span', { class: 'num-un' }, tx(ex.unidade)) : null)),
      focar: () => inp,
      conferir() {
        const v = parseFloat(inp.value.replace(/\s/g, '').replace('%', '').replace(',', '.'));
        if (!isFinite(v)) return { vazio: t('digiteNumero') };
        const ok = Math.abs(v - ex.resposta) <= (ex.tolerancia ?? 0.05);
        if (ok) return { ok: true };
        return { ok: false, porque: ex.dicaErro, detalhe: 'numero' };
      },
      travar() { inp.disabled = true; },
    };
  },
};

export function montarExercicio(ex) {
  const tipo = TIPOS[ex.tipo];
  if (!tipo) throw new Error(`tipo de exercício desconhecido: ${ex.tipo}`);
  return tipo(ex);
}
