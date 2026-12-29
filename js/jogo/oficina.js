// Axolotl.dl: o nível avançado. Um lugar do laboratório: a bancada do maçarico. Em cima, o fogo e as ferramentas; atrás, as
// prateleiras de vidro com as 21 peças. Peça fria = ainda não começou; em brasa = pela metade; acesa = pronta.
// Rotas: #/oficina (a bancada) e #/oficina/ID (uma peça na mão). O progresso mora em estado.avancado, à parte do curso.
import { t, tx, L } from './i18n.js';
import { h, rico, fala, anunciar, limpar } from './ui.js';
import * as E from './estado.js';
import { abrirFoco } from './foco.js';
import { falaQueRecolhe } from './recolhe.js';
import { montarExercicio, tabela } from './exercicios.js';
import { etapaCodigo } from './codigo.js';
import { trecho } from './editor.js';
import { preparar } from './python.js';
import { axolotlVivo } from './mascote.js';
import { som } from './sons.js';
import { ev } from './metricas.js';
import { feita, mundoVisto } from './progresso.js';
import { contasAvancadas, selo } from './conquistas.js';

const XP_ETAPA = 15, XP_PECA = 40;
const COR_ATO = ['ciano', 'uv', 'rosa', 'ambar'];
const atoDe = (C, o) => (o.mundo > C.mundos.length ? C.atos.length : C.mundos[o.mundo - 1].ato);

// A peça abre quando o mundo dela foi concluído; a do projeto final, quando as missões acabam. Quem terminou o curso tem tudo aberto.
export function aberta(C, o) {
  if (C.ordem.every(feita)) return true;
  return o.mundo <= C.mundos.length && mundoVisto(C, C.mundos[o.mundo - 1]);
}
export const prontas = C => C.oficinas.filter(o => E.verOficina(o.id)?.concluida).length;
export function situacaoPeca(C, o) {
  const r = E.verOficina(o.id);
  if (r?.concluida) return 'pronta';
  if (r && (r.passo > 0 || Object.keys(r.etapas).length)) return 'brasa';
  return aberta(C, o) ? 'fria' : 'guardada';
}
const falta = (C, o) => (o.mundo > C.mundos.length ? L('Abre quando as missões acabarem', 'Opens when the missions are done') : L(`Abre com o mundo ${o.mundo}`, `Opens with world ${o.mundo}`));
const DIZ = { pronta: () => L('Pronta', 'Finished'), brasa: () => L('Em brasa: pela metade', 'Still hot: halfway'), fria: () => L('Pronta para o fogo', 'Ready for the torch') };
export const imagemPeca = (C, o, sit = situacaoPeca(C, o)) => `img/pecas/${o.peca}-${sit === 'pronta' ? 'acesa' : sit === 'brasa' ? 'brasa' : 'fria'}.webp`;

// ---------- a bancada ----------
export function telaOficinas(C, raiz, rodape) {
  const n = prontas(C), abertas = C.oficinas.filter(o => aberta(C, o)).length;
  const vivo = axolotlVivo({ classe: 'na-bancada' });
  setTimeout(() => vivo.reagir(n ? 'feliz' : 'pensa'), 700);
  const peca = o => {
    const sit = situacaoPeca(C, o), r = E.verOficina(o.id), trav = sit === 'guardada';
    const dentro = [h('span', { class: 'peca-img', 'aria-hidden': 'true' }, h('img', { src: imagemPeca(C, o, sit), alt: '', width: 150, height: 150, loading: 'lazy' })),
      h('span', { class: 'peca-tx' }, h('b', {}, tx(o.titulo)), h('small', {}, trav ? falta(C, o) : sit === 'brasa' ? L(`${Object.keys(r.etapas).length} de ${o.etapas} etapas`, `${Object.keys(r.etapas).length} of ${o.etapas} stages`) : sit === 'pronta' ? DIZ.pronta() : L(`${o.etapas} etapas · ${o.minutos} min`, `${o.etapas} stages · ${o.minutos} min`)),
        h('span', { class: 'visualmente-oculto' }, `. ${tx(o.resumo)}${trav ? '' : ` ${DIZ[sit]()}.`}`))];
    return h('li', { class: `peca ${sit}`, 'data-oficina': o.id }, trav ? h('span', { class: 'peca-in', 'aria-disabled': 'true' }, dentro) : h('a', { class: 'peca-in', href: `#/oficina/${o.id}`, title: tx(o.resumo) }, dentro));
  };
  limpar(raiz).append(h('div', { class: 'volume tanque oficina' },
    h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')),
    h('header', { class: 'bancada-cena' },
      h('picture', {}, h('source', { media: '(max-width: 760px)', srcset: 'img/macarico-cel.webp', width: 780, height: 1130 }), h('img', { class: 'bancada-fundo', src: 'img/macarico.webp', width: 1240, height: 520, alt: L('A bancada do maçarico: uma chama violeta aquece a ponta de um bastão de vidro, ao lado de tubos, pinças e uma peça ainda em brasa.', 'The torch bench: a violet flame heats the tip of a glass rod, next to tubes, tweezers and a piece that is still glowing hot.') })),
      h('span', { class: 'chama', 'aria-hidden': 'true' }),
      h('div', { class: 'bancada-placa' },
        h('p', { class: 'kicker' }, L('Nível avançado', 'Advanced level')),
        h('h1', { tabindex: '-1' }, L('A bancada do maçarico', 'The torch bench')),
        h('p', {}, L(`Nas missões você entendeu a rede. Aqui você a constrói, em Python: ${C.oficinas.length} peças de vidro, do autograd ao mini-GPT, com a ResNet, os autoencoders e três casos reais no caminho.`, `In the missions you understood the network. Here you build it, in Python: ${C.oficinas.length} glass pieces, from autograd to a mini-GPT, with ResNet, autoencoders and three real cases along the way.`)),
        h('p', { class: 'conta-pecas' }, h('b', {}, L(`${n} de ${C.oficinas.length} peças prontas`, `${n} of ${C.oficinas.length} pieces finished`)), abertas < C.oficinas.length ? L(` · ${abertas} ${abertas === 1 ? 'aberta' : 'abertas'} para você`, ` · ${abertas} open for you`) : '')),
      vivo.el),
    h('div', { class: 'prateleiras' }, C.atos.map((a, i) => {
      const daqui = C.oficinas.filter(o => atoDe(C, o) === i + 1);
      return daqui.length ? h('section', { class: `prateleira cor-${COR_ATO[i]}`, 'aria-labelledby': `pr-${i}` }, h('h2', { id: `pr-${i}` }, h('span', {}, t('ato', { n: i + 1 })), ' ', tx(a.nome)), h('ul', {}, daqui.map(peca))) : null;
    })),
    h('aside', { class: 'bancada-avisos' },
      h('p', {}, L('A bancada é um extra: não muda o certificado, a ordem das missões nem nada do que você já fez. Cada peça começa com apoio e termina com uma função que você escreve sem ajuda. Faça na ordem que quiser.', 'The bench is an extra: it does not change the certificate, the order of the missions or anything you have already done. Each piece starts with support and ends with a function you write unaided. Do them in any order.')),
      h('p', { class: 'small' }, L('O Python roda dentro do seu navegador (Pyodide). Na primeira vez, ele baixa cerca de 10 MB do jsDelivr. O código que você escreve fica só neste aparelho.', 'Python runs inside your browser (Pyodide). The first time, it downloads about 10 MB from jsDelivr. The code you write stays on this device only.'))),
    rodape()));
  raiz.querySelector('h1').focus({ preventScroll: true }); scrollTo(0, 0);
}

// ---------- uma peça ----------
// blocos de leitura do guia e das lições
function bloco(b) {
  if (b.tipo === 'texto') return rico(b.texto);
  if (b.tipo === 'trecho') return h('figure', { class: 'exemplo' }, trecho(tx(b.codigo)), b.legenda ? h('figcaption', {}, rico(b.legenda, 'span')) : null);
  if (b.tipo === 'tabela') return tabela(b.colunas, b.linhas, b.legenda);
  if (b.tipo === 'nota') return h('div', { class: 'nota-papel' }, b.titulo ? h('p', { class: 'nota-tit' }, tx(b.titulo)) : null, rico(b.texto));
  return null;
}

export async function telaOficina(C, raiz, id) {
  const item = C.oficinas.find(o => o.id === id);
  if (!item || !aberta(C, item)) { location.hash = '#/oficina'; return; }
  const F = abrirFoco(raiz, { fechar: '#/oficina', rotuloFechar: L('Fechar e voltar à bancada', 'Close and go back to the bench') });
  limpar(F.corpo).append(h('p', { role: 'status' }, L('Pegando a peça na prateleira…', 'Taking the piece from the shelf…')));
  let O;
  try {
    const r = await fetch(`conteudo/oficinas/${id}.json?v=${item.v}`);
    if (!r.ok) throw new Error(String(r.status));
    O = await r.json();
  } catch {
    if (!F.corpo.isConnected) return;
    limpar(F.corpo).append(h('h1', { tabindex: '-1' }, L('Não deu para abrir esta peça', 'Could not open this piece')), h('p', {}, L('Confira a conexão e tente de novo. O seu progresso está guardado.', 'Check your connection and try again. Your progress is saved.')));
    limpar(F.botoes).append(h('button', { type: 'button', class: 'btn ouro', onclick: () => telaOficina(C, raiz, id) }, L('Tentar de novo', 'Try again')));
    return;
  }
  if (!F.corpo.isConnected) return; // a pessoa saiu antes de carregar

  const passos = ['guia', ...O.etapas.map((_, i) => i), 'regra'], total = passos.length;
  const contasAntes = new Set(contasAvancadas(C, E.estado()).filter(c => c.ganha).map(c => c.id));
  let passo = Math.min(E.verOficina(id)?.passo || 0, total - 1), xpGanho = 0;
  const palco = F.corpo.parentElement;
  palco.classList.add('palco-oficina');
  const vivo = axolotlVivo({ classe: 'no-palco' });
  const peca = h('img', { class: 'peca-na-mao', alt: '', width: 150, height: 150 });
  const balao = h('div', { class: 'balao', role: 'status' });
  const mesa = h('div', { class: 'mesa' });
  const base = h('div', { class: 'lado-base' }, balao, vivo.el);
  F.lado.append(mesa, base);
  const conversa = falaQueRecolhe(base, balao, vivo.el);
  const dizer = txt => { limpar(balao).append(rico(txt)); conversa.mostrar(); };
  // tela larga: a saída fica ao lado do editor. Tela estreita: logo abaixo dele, antes do retorno.
  const estreita = matchMedia('(max-width: 1040px)');
  let porForno = null;
  estreita.addEventListener('change', () => porForno?.());
  const pintarPeca = () => { peca.src = imagemPeca(C, item); };
  const botao = (rot, cls, fn, attrs = {}) => h('button', { type: 'button', class: `btn ${cls || ''}`, onclick: fn, ...attrs }, rot);
  const kicker = extra => h('p', { class: 'kicker' }, L('Bancada do maçarico', 'Torch bench'), ' · ', tx(O.titulo), extra ? ` · ${extra}` : '');
  const focarTitulo = () => { F.corpo.querySelector('h1')?.focus({ preventScroll: true }); scrollTo(0, 0); };
  const suave = () => (document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth');
  ev('licao_inicio', { licao: `of-${id}` });

  function ir(n) {
    passo = n;
    E.passoOficina(id, Math.min(passo, total - 1));
    F.progresso(passo / total);
    som.pagina();
    pintarPeca();
    const p = passos[passo];
    porForno = null;
    palco.classList.toggle('com-forno', typeof p === 'number' && O.etapas[p].tipo === 'codigo');
    if (p === 'guia') guia(); else if (p === 'regra') regra(); else etapa(O.etapas[p], p);
  }

  function guia() {
    limpar(mesa).append(peca, h('ol', { class: 'roteiro', 'aria-label': L('Etapas desta peça', 'Stages of this piece') }, O.etapas.map((ex, i) => h('li', { class: E.verOficina(id)?.etapas[i] ? 'feita' : '' }, tx(ex.tipo === 'codigo' ? ex.enunciado : curto(ex))))));
    limpar(F.corpo).append(kicker(L(`${O.etapas.length} etapas, cerca de ${O.minutos} min`, `${O.etapas.length} stages, about ${O.minutos} min`)), h('h1', { tabindex: '-1' }, tx(O.titulo)),
      fala(O.quem, rico(O.abertura)),
      h('section', { class: 'guia' }, h('h2', {}, L('Antes do fogo', 'Before the fire')), O.guia.map(bloco)),
      O.termos.length ? h('section', { class: 'termos' }, h('h2', {}, t('termos')), h('dl', {}, O.termos.map(x => h('div', { class: 'termo' }, h('dt', {}, tx(x.t)), h('dd', {}, rico(x.d, 'span')))))) : null);
    dizer(L('Leia com calma: cada etapa usa uma conta daqui.', 'Read this calmly: each stage uses a computation from here.'));
    vivo.reagir(null);
    limpar(F.botoes).append(botao(L('Acender o maçarico', 'Light the torch'), 'ouro', () => ir(1)));
    focarTitulo();
    if (O.etapas.some(e => e.tipo === 'codigo')) preparar(); // adianta o download enquanto a pessoa lê
  }
  const NOMES = { escolha: () => L('Uma decisão', 'A decision'), numero: () => L('Uma conta', 'A sum'), classificar: () => L('Separar os casos', 'Sort the cases'), ordenar: () => L('Pôr em ordem', 'Put in order'), multipla: () => L('Marcar o que vale', 'Mark what applies') };
  const curto = ex => (NOMES[ex.tipo] || (() => ''))();

  function etapa(ex, i) {
    const cod = ex.tipo === 'codigo', x = cod ? etapaCodigo(ex, `${id}.${i}`) : montarExercicio(ex);
    const retorno = h('div', { class: 'retorno', hidden: true });
    const pistas = ex.pistas || [];
    let pista = 0, demo = false, resolvido = false, ocupado = false, erros = 0;
    limpar(mesa).append(cod ? '' : peca);
    limpar(F.corpo).append(kicker(L(`etapa\u00a0${i + 1}\u00a0de\u00a0${O.etapas.length}`, `stage\u00a0${i + 1}\u00a0of\u00a0${O.etapas.length}`)),
      h('h1', { tabindex: '-1', class: tx(ex.enunciado).length > 70 ? 'longo' : '' }, tx(ex.enunciado)),
      ex.sozinho ? h('p', { class: 'sozinho' }, L('Aqui quase não há apoio: escreva do seu jeito. As provas olham o que a função faz, e não como ela foi escrita.', 'There is almost no support here: write it your way. The checks look at what the function does, not at how it is written.')) : null,
      (ex.licao || []).map(bloco), x.el, retorno);
    if (cod) {
      porForno = () => { if (estreita.matches) x.el.after(x.lado); else mesa.append(x.lado); };
      porForno();
      x.area.addEventListener('focus', conversa.calar);
      x.area.addEventListener('blur', conversa.voltar);
      x.area.addEventListener('input', conversa.calar);
    }
    dizer(cod ? (ex.sozinho ? L('Esta é sua. Se travar, volte às etapas anteriores: as peças estão lá.', 'This one is yours. If you get stuck, go back to the earlier stages: the parts are there.') : !x.lacunas ? L('Este programa está completo, mas tem defeito. Rode, leia o que ele mostra e conserte.', 'This program is complete, but it has faults. Run it, read what it shows and fix it.') : L('Preencha as lacunas `___` e rode. Errar aqui não quebra nada.', 'Fill in the `___` blanks and run. Nothing breaks if you get it wrong.')) : L('Pense na conta antes de responder.', 'Think about the sum before answering.'));
    vivo.reagir(null);
    const rotDica = () => (pista < pistas.length ? `${t('pedirDica')} (${pista + 1}/${pistas.length})` : cod ? L('Ver a solução', 'See the solution') : t('exemplo'));
    const bDica = botao(rotDica(), 'couro', () => {
      if (pista < pistas.length) { dizer(pistas[pista++]); vivo.reagir('pensa'); bDica.textContent = rotDica(); }
      else { mostrarSolucao(); bDica.disabled = true; }
      anunciar(balao.textContent);
    });
    const bVer = botao(cod ? L('Rodar o código', 'Run the code') : t('verificar'), 'ouro', conferir, cod ? { title: L('Ctrl + Enter também roda', 'Ctrl + Enter also runs') } : {});
    limpar(F.botoes).append(bDica, bVer);
    if (cod) x.area.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); if (!bVer.disabled) conferir(); } });
    focarTitulo();

    function mostrarSolucao() {
      demo = true;
      if (!cod) { limpar(balao).append(h('p', { class: 'balao-tit' }, t('exemplo')), rico(ex.explica)); return; }
      if (!F.corpo.querySelector('.solucao')) x.el.after(x.solucao());
      dizer(L('A solução está embaixo do editor. Leia, feche os olhos e escreva a sua: é assim que ela fica na memória.', 'The solution is below the editor. Read it, look away and write your own: that is how it sticks.'));
      F.corpo.querySelector('.solucao').scrollIntoView({ block: 'nearest', behavior: suave() });
    }
    function mostrarRetorno(classe, papel, ...dentro) {
      retorno.hidden = false; retorno.className = `retorno ${classe}`; retorno.setAttribute('role', papel);
      limpar(retorno).append(...dentro);
      retorno.scrollIntoView({ block: 'nearest', behavior: suave() });
    }
    async function conferir() {
      if (resolvido || ocupado) return;
      ocupado = true; bVer.disabled = true;
      if (cod) retorno.hidden = true;
      const r = await x.conferir();
      ocupado = false; bVer.disabled = false;
      if (!retorno.isConnected) return;
      if (r.semPython) {
        mostrarRetorno('aviso', 'alert', h('p', { class: 'retorno-tit' }, L('O Python não abriu aqui', 'Python did not open here')),
          h('p', {}, L('Pode ser a conexão, ou uma rede que bloqueia o jsDelivr. Tente de novo. Se não der, leia a solução comentada e siga: a etapa fica marcada para você refazer depois.', 'It may be your connection, or a network that blocks jsDelivr. Try again. If it still fails, read the explained solution and go on: the stage stays marked so you can redo it later.')),
          h('div', { class: 'acoes esq' }, botao(L('Ver a solução e seguir', 'See the solution and go on'), 'couro mini', () => { mostrarSolucao(); acertou(null); })));
        return;
      }
      if (r.vazio) { mostrarRetorno('aviso', 'status', h('p', { class: 'retorno-tit' }, r.vazio)); return; }
      ev('resposta', { licao: `of-${id}`, exercicio: `of-${id}.${i + 1}`, acertou: !!r.ok, detalhe: r.detalhe });
      if (r.ok) { acertou(r); return; }
      erros++;
      mostrarRetorno('nao', 'alert', h('p', { class: 'retorno-tit' }, r.titulo || (r.quase ? t('quase') : t('ainda'))),
        r.fb ? rico(r.fb) : null, r.extra, r.porque ? rico(r.porque) : null, r.msg ? h('p', {}, r.msg) : null,
        cod && erros >= 3 && !demo ? h('p', { class: 'small' }, L('Travou? As dicas vão ficando mais diretas, e a última mostra a solução.', 'Stuck? The hints get more direct, and the last one shows the solution.')) : null);
      vivo.reagir('murcha'); som.erro();
      dizer(L('Leia o aviso com calma: ele aponta onde olhar.', 'Read the message calmly: it points to where you should look.'));
    }
    function acertou(r) {
      resolvido = true; x.travar();
      if (E.registrarOficina(id, i, { pista, demo })) { const g = Math.round(XP_ETAPA / (demo ? 2 : 1)); xpGanho += g; E.ganharXp(g); }
      mostrarRetorno('ok', 'status', h('p', { class: 'retorno-tit' }, r ? t('certo') : L('O raciocínio', 'The reasoning')), r?.porque ? rico(r.porque) : null, rico(ex.explica));
      if (r && cod && estreita.matches) x.lado.scrollIntoView({ block: 'start', behavior: suave() }); // primeiro o que o seu código fez; o comentário vem logo abaixo
      dizer(r ? L('O vidro aceitou a forma. Pode seguir.', 'The glass took the shape. You can go on.') : L('Volte aqui com uma conexão melhor e escreva a sua.', 'Come back with a better connection and write your own.'));
      vivo.reagir('feliz'); som.certo(); pintarPeca();
      limpar(F.botoes).append(botao(t('seguir'), 'ouro', () => ir(passo + 1)));
      F.botoes.querySelector('button').focus({ preventScroll: true });
      anunciar(retorno.textContent);
    }
  }

  function regra() {
    const primeira = E.concluirOficina(id);
    if (primeira) { xpGanho += XP_PECA; E.ganharXp(XP_PECA); }
    ev('licao_fim', { licao: `of-${id}` });
    F.progresso(1); som.fim(); pintarPeca();
    limpar(mesa).append(peca);
    const novas = contasAvancadas(C, E.estado()).filter(c => c.ganha && !contasAntes.has(c.id));
    const vistas = O.etapas.filter((_, i) => E.verOficina(id).etapas[i]?.demo).length;
    limpar(F.corpo).append(kicker(), h('h1', { tabindex: '-1' }, L('Peça pronta', 'Piece finished')),
      h('div', { class: 'lamina-regra' }, h('p', { class: 'lr-tit' }, tx(O.titulo)), rico(O.regra, 'p', { class: 'lr-regra' })),
      xpGanho ? h('p', { class: 'fim-xp' }, t('fimXp', { n: xpGanho })) : null,
      vistas ? h('p', { class: 'small' }, L(`Em ${vistas} ${vistas === 1 ? 'etapa' : 'etapas'} você viu a solução. Refaça quando quiser, sem olhar.`, `You saw the solution in ${vistas} ${vistas === 1 ? 'stage' : 'stages'}. Redo it whenever you like, without looking.`)) : null,
      novas.length ? h('div', { class: 'novas' }, h('p', { class: 'retorno-tit' }, L('Conta de vidro nova!', 'New glass bead!')), h('ul', {}, novas.map(c => h('li', {}, selo(c), h('span', {}, L(c.nome.pt, c.nome.en)))))) : null,
      h('section', { class: 'guia' }, h('h2', {}, L('No trabalho', 'At work')), O.trabalho.map(x => rico(x))),
      O.fontes.length ? h('section', { class: 'fontes' }, h('h2', {}, L('Para ir além', 'To go further')), h('ul', {}, O.fontes.map(u => h('li', {}, h('a', { href: u, target: '_blank', rel: 'noopener' }, u.replace(/^https:\/\//, '')))))) : null);
    dizer(L('Olhe contra a luz: essa saiu da sua mão.', 'Hold it up to the light: you made that one.'));
    vivo.reagir('feliz');
    const prox = C.oficinas.find(o => aberta(C, o) && !E.verOficina(o.id)?.concluida);
    limpar(F.botoes).append(botao(L('Voltar à bancada', 'Back to the bench'), 'couro', () => { location.hash = '#/oficina'; }),
      prox ? botao(L('Próxima peça', 'Next piece'), 'ouro', () => { location.hash = `#/oficina/${prox.id}`; }) : null);
    focarTitulo();
  }
  ir(passo);
}
