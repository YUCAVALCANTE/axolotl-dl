// Axolotl.dl: os tipos de exercício. Cada um monta a sua área e sabe conferir a própria resposta.
//   escolha     uma opção certa entre três ou quatro (rádio nativo, com o porquê de cada opção)
//   multipla    marcar todas as opções que valem (caixas de marcar)
//   classificar pôr cada item num grupo (um grupo de rádios por item)
//   ordenar     pôr em ordem com Subir e Descer (etapas de um processo)
//   lab         laboratório: uma rede pequena treina de verdade (js/jogo/rede.js); a pessoa mexe nos ajustes até cumprir a meta
//   numero      calcular um valor (forma de tensor, derivada, perda, parâmetros)
// Contextos (antes das opções): recibos, tabela, nota, ficha e fluxo.
import { t, tx, L } from './i18n.js';
import { h, s, rico, numeroBR } from './ui.js';
import { treinar, cumpre, dados as conjunto, prever, OPCOES, PADRAO } from './rede.js';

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

export function tabela(colunas, linhas, legenda, marcar) {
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
        const cima = h('button', { type: 'button', class: 'ord-btn', disabled: pos === 0 || travado, 'aria-label': `${t('ordemCima')}: ${tx(ex.itens[idx]).replace(/[`*]/g, '')}`, onclick: () => mover(pos, -1) }, h('span', { 'aria-hidden': 'true' }, '▲'));
        const baixo = h('button', { type: 'button', class: 'ord-btn', disabled: pos === n - 1 || travado, 'aria-label': `${t('ordemBaixo')}: ${tx(ex.itens[idx]).replace(/[`*]/g, '')}`, onclick: () => mover(pos, 1) }, h('span', { 'aria-hidden': 'true' }, '▼'));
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
  lab(ex) { return laboratorio(ex); },
  numero(ex) {
    const id = novoId('num');
    const inp = h('input', { id, type: 'text', inputmode: 'decimal', autocomplete: 'off', class: 'num-campo' });
    return {
      el: h('p', { class: 'num-linha' }, h('label', { for: id }, tx(ex.rotulo) || L('Sua resposta', 'Your answer')), h('span', { class: 'num-caixa' }, inp, ex.unidade ? h('span', { class: 'num-un' }, tx(ex.unidade)) : null)),
      focar: () => inp,
      conferir() {
        let bruto = inp.value.replace(/\s/g, '').replace('%', '');
        if (/^-?\d{1,3}([.,]\d{3})+$/.test(bruto) && Math.abs(ex.resposta) >= 1000) bruto = bruto.replace(/[.,]/g, ''); // 25.088 ou 25,088 = vinte e cinco mil
        const v = parseFloat(bruto.replace(',', '.'));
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

// ---------- laboratório de rede neural ----------
const NOMES = {
  camadas: () => L('Camadas escondidas', 'Hidden layers'), neuronios: () => L('Neurônios por camada', 'Neurons per layer'),
  ativacao: () => L('Ativação', 'Activation'), taxa: () => L('Taxa de aprendizado', 'Learning rate'), otimizador: () => L('Otimizador', 'Optimiser'),
  epocas: () => L('Épocas', 'Epochs'), dropout: () => L('Dropout', 'Dropout'), parada: () => L('Parada antecipada', 'Early stopping'),
};
const VALOR = {
  ativacao: v => ({ linear: L('linear (sem curva)', 'linear (no bend)'), relu: 'ReLU', tanh: 'tanh', sigmoide: L('sigmoide', 'sigmoid') })[v],
  otimizador: v => ({ sgd: 'SGD', momento: L('SGD com momento', 'SGD with momentum'), adam: 'Adam' })[v],
  dropout: v => (v ? numeroBR(v) : L('0 (desligado)', '0 (off)')),
  parada: v => (v ? L('ligada', 'on') : L('desligada', 'off')),
};
const mostra = (k, v) => (VALOR[k] ? VALOR[k](v) : numeroBR(v));
const pct = x => `${Math.round(x * 100)}%`;
const n2 = x => (isFinite(x) ? numeroBR(x < 10 ? x.toFixed(2) : x.toFixed(1)) : '∞');

function textoMeta(m) {
  if (m.tipo === 'acc_min') return L(`acerto na validação de pelo menos ${pct(m.valor)}`, `validation accuracy of at least ${pct(m.valor)}`);
  if (m.tipo === 'val_max') return L(`perda de validação até ${numeroBR(m.valor)}`, `validation loss up to ${numeroBR(m.valor)}`);
  if (m.tipo === 'overfit') return L(`validação pelo menos ${numeroBR(m.gap)} acima do treino`, `validation at least ${numeroBR(m.gap)} above training`);
  return L('fazer a perda explodir', 'make the loss blow up');
}

function laboratorio(ex) {
  const cfg = { ...PADRAO, ...ex.inicial };
  const { treino } = conjunto(ex.dados);
  let resultado = null, cfgTreinada = null, ocupado = false, travado = false;
  // controles que a pessoa mexe
  const campos = ex.controles.map(k => {
    const id = novoId('lab');
    let inp;
    if (k === 'parada') {
      inp = h('input', { type: 'checkbox', id, role: 'switch', onchange: () => { cfg.parada = inp.checked; resumoFixo(); } });
      inp.checked = !!cfg.parada;
      return { k, inp, el: h('div', { class: 'lab-campo lab-chave' }, inp, h('label', { for: id }, NOMES[k](), h('small', {}, L(' guarda a melhor época de validação', ' keeps the best validation epoch')))) };
    }
    inp = h('select', { id, onchange: () => { const v = OPCOES[k][+inp.value]; cfg[k] = v; resumoFixo(); } },
      OPCOES[k].map((v, i) => h('option', { value: String(i), selected: v === cfg[k] }, mostra(k, v))));
    return { k, inp, el: h('div', { class: 'lab-campo' }, h('label', { for: id }, NOMES[k]()), inp) };
  });
  const fixo = h('p', { class: 'lab-fixo' });
  function resumoFixo() {
    const camadas = [2, ...Array(cfg.camadas).fill(cfg.neuronios), 1].join(' → ');
    limpar(fixo, L('Rede: ', 'Network: '), h('b', {}, camadas), ` · ${mostra('ativacao', cfg.ativacao)} · ${mostra('otimizador', cfg.otimizador)} · ${L('taxa', 'rate')} ${numeroBR(cfg.taxa)} · ${cfg.epocas} ${L('épocas', 'epochs')}`,
      cfg.dropout ? ` · dropout ${numeroBR(cfg.dropout)}` : '', cfg.parada ? ` · ${L('parada antecipada', 'early stopping')}` : '');
  }
  resumoFixo();
  // fronteira de decisão (canvas) e curvas de perda (SVG)
  const tela = h('canvas', { class: 'lab-mapa', width: 240, height: 240, role: 'img', 'aria-label': L('Fronteira de decisão: a rede ainda não treinou.', 'Decision boundary: the network has not trained yet.') });
  const linhaT = s('polyline', { class: 'curva-treino', points: '' }), linhaV = s('polyline', { class: 'curva-val', points: '' });
  const metaLinha = s('line', { class: 'curva-meta', x1: 0, x2: 300, y1: -10, y2: -10 });
  const grafico = s('svg', { class: 'lab-curvas', viewBox: '0 0 300 150', 'aria-hidden': 'true', preserveAspectRatio: 'none' },
    s('rect', { class: 'curva-fundo', x: 0, y: 0, width: 300, height: 150 }), s('path', { class: 'curva-eixo', d: 'M1,0 V149 H300' }), metaLinha, linhaT, linhaV);
  const topoY = h('span', { class: 'eixo-y' }, L('eixo da perda', 'loss axis')), eixoX = h('span', { class: 'eixo-x' }, L('épocas →', 'epochs →'));
  const status = h('p', { class: 'lab-status', 'aria-live': 'polite' }, L('Ajuste a rede e aperte Treinar.', 'Adjust the network and press Train.'));
  const botao = h('button', { type: 'button', class: 'btn couro lab-treinar', onclick: rodar }, L('Treinar a rede', 'Train the network'));
  const legenda = h('p', { class: 'lab-legenda' }, h('span', { class: 'lg lg-t' }, L('perda de treino', 'training loss')), h('span', { class: 'lg lg-v' }, L('perda de validação', 'validation loss')),
    ex.meta.tipo === 'val_max' ? h('span', { class: 'lg lg-m' }, L('meta', 'goal')) : null);

  desenharMapa(tela, null, treino);

  function rodar() {
    if (ocupado || travado) return;
    ocupado = true; botao.disabled = true;
    status.textContent = L('Treinando…', 'Training…');
    setTimeout(() => {
      const r = treinar(cfg, ex.dados);
      resultado = r; cfgTreinada = JSON.stringify(cfg);
      const reduz = document.documentElement.classList.contains('sem-movimento');
      const passos = reduz ? 1 : 24;
      let k = 0;
      const quadro = () => {
        k++;
        desenharCurvas(r.hist.slice(0, Math.max(2, Math.round(r.hist.length * k / passos))));
        if (k < passos) requestAnimationFrame(quadro);
        else {
          desenharMapa(tela, r.rede, treino);
          const f = r.final;
          const fala = [L(`Treinou ${r.parouEm} de ${cfg.epocas} épocas`, `Trained ${r.parouEm} of ${cfg.epocas} epochs`),
            cfg.parada ? L(`(ficou com a época ${r.melhorEpoca})`, `(kept epoch ${r.melhorEpoca})`) : '',
            `· ${L('perda de treino', 'training loss')} ${n2(f.treino)} · ${L('validação', 'validation')} ${n2(f.val)} · ${L('acerto na validação', 'validation accuracy')} ${pct(f.acerto)}.`,
            cumpre(ex.meta, r) ? L('Meta cumprida: aperte Verificar.', 'Goal met: press Check.') : L('Meta ainda não cumprida.', 'Goal not met yet.')].filter(Boolean).join(' ');
          status.textContent = fala;
          area.dispatchEvent(new CustomEvent('lab-treinou', { bubbles: true, detail: { ok: cumpre(ex.meta, r) } }));
          tela.setAttribute('aria-label', L(`Fronteira de decisão depois do treino: ${pct(f.acerto)} dos pontos de validação do lado certo.`, `Decision boundary after training: ${pct(f.acerto)} of validation points on the right side.`));
          ocupado = false; botao.disabled = travado;
        }
      };
      quadro();
    }, 40);
  }

  function desenharCurvas(hist) {
    const todos = hist.flatMap(x => [x.treino, x.val]).filter(isFinite);
    const topo = Math.max(0.8, Math.min(6, Math.max(...todos, ex.meta.valor || 0) * 1.1));
    const total = resultado ? cfg.epocas : hist.length;
    const pts = key => hist.map((x, i) => `${(i / Math.max(1, total - 1) * 300).toFixed(1)},${(150 - Math.min(topo, isFinite(x[key]) ? x[key] : topo) / topo * 146).toFixed(1)}`).join(' ');
    topoY.textContent = L(`eixo da perda: 0 a ${n2(topo)}`, `loss axis: 0 to ${n2(topo)}`);
    linhaT.setAttribute('points', pts('treino')); linhaV.setAttribute('points', pts('val'));
    if (ex.meta.tipo === 'val_max') { const y = (150 - ex.meta.valor / topo * 146).toFixed(1); metaLinha.setAttribute('y1', y); metaLinha.setAttribute('y2', y); }
  }

  const area = h('div', { class: 'lab' },
    h('p', { class: 'lab-meta' }, h('b', {}, L('Meta: ', 'Goal: ')), textoMeta(ex.meta)),
    h('div', { class: 'lab-grade' },
      h('div', { class: 'lab-ajustes' }, h('fieldset', {}, h('legend', {}, L('Ajustes que você pode mexer', 'Settings you can change')), campos.map(c => c.el)), fixo, botao),
      h('figure', { class: 'lab-vidro' }, tela, h('figcaption', {}, L('Pontos de treino e a fronteira que a rede aprendeu', 'Training points and the boundary the network learned'))),
      h('figure', { class: 'lab-vidro lab-graf' }, h('div', { class: 'graf-caixa' }, topoY, grafico, eixoX), h('figcaption', {}, legenda))),
    status);
  return {
    el: area, focar: () => campos[0]?.inp,
    conferir() {
      if (!resultado) return { vazio: t('treineAntes') };
      if (cfgTreinada !== JSON.stringify(cfg)) return { vazio: t('treineDeNovo') };
      const ok = cumpre(ex.meta, resultado);
      if (ok) return { ok: true, detalhe: `lab ${JSON.stringify(cfg)}` };
      return { ok: false, msg: L(`A meta era ${textoMeta(ex.meta)}. Olhe as curvas e mude um ajuste.`, `The goal was ${textoMeta(ex.meta)}. Look at the curves and change a setting.`), detalhe: `lab ${JSON.stringify(cfg)}` };
    },
    travar() { travado = true; botao.disabled = true; campos.forEach(c => { c.inp.disabled = true; }); },
  };
}

function limpar(el, ...k) { el.replaceChildren(...k.flat().filter(x => x != null && x !== '').map(x => (x instanceof Node ? x : document.createTextNode(String(x))))); }

// fundo: a chance de cada classe (ciano = 0, rosa = 1), em quadradinhos; por cima, os pontos de treino
function desenharMapa(tela, rede, pontos) {
  const c = tela.getContext && tela.getContext('2d');
  if (!c) return;
  const W = tela.width, N = 48, lado = W / N, ext = 1.7;
  c.fillStyle = '#100c22'; c.fillRect(0, 0, W, W);
  const paraTela = v => (v + ext) / (2 * ext) * W;
  if (rede) {
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      const x = -ext + (i + 0.5) / N * 2 * ext, y = ext - (j + 0.5) / N * 2 * ext;
      const p = prever(rede, [x, y]);
      const forca = Math.abs(p - 0.5) * 2;
      c.fillStyle = p > 0.5 ? `rgba(255,95,176,${0.08 + 0.26 * forca})` : `rgba(56,240,220,${0.07 + 0.22 * forca})`;
      c.fillRect(i * lado, j * lado, lado + 0.5, lado + 0.5);
    }
    // a fronteira: um filete de vidro claro onde a rede fica em dúvida
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      const x = -ext + (i + 0.5) / N * 2 * ext, y = ext - (j + 0.5) / N * 2 * ext;
      if (Math.abs(prever(rede, [x, y]) - 0.5) < 0.07) { c.fillStyle = 'rgba(234,242,255,.5)'; c.fillRect(i * lado + lado * .25, j * lado + lado * .25, lado * .5, lado * .5); }
    }
  }
  // reflexo duro do vidro, em diagonal
  const g = c.createLinearGradient(0, 0, W, W);
  g.addColorStop(0.18, 'rgba(255,255,255,0)'); g.addColorStop(0.2, 'rgba(255,255,255,.08)'); g.addColorStop(0.27, 'rgba(255,255,255,.08)'); g.addColorStop(0.29, 'rgba(255,255,255,0)');
  c.fillStyle = g; c.fillRect(0, 0, W, W);
  for (const q of pontos) {
    c.beginPath(); c.arc(paraTela(q.x[0]), W - paraTela(q.x[1]), 3.4, 0, 2 * Math.PI);
    c.fillStyle = q.y ? '#ff5fb0' : '#38f0dc'; c.fill();
    c.lineWidth = 1.2; c.strokeStyle = '#07060b'; c.stroke();
    c.beginPath(); c.arc(paraTela(q.x[0]) - 1.1, W - paraTela(q.x[1]) - 1.2, 1, 0, 2 * Math.PI); c.fillStyle = 'rgba(255,255,255,.85)'; c.fill();
  }
}
