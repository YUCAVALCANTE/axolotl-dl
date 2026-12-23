// Elephant.gov: abertura do jogo, rotas e telas da estante (início, volume, diário, selos).
// Rotas: #/  #/mundo/N  #/missao/ID  #/revisao  #/diagnostico[/N]  #/projeto  #/diario  #/conquistas  #/certificado
import { t, tx, L, getLang, setLang, idiomaInicial } from './i18n.js';
import { h, rico, anunciar, limpar, retrato } from './ui.js';
import * as E from './estado.js';
import { elefanteVivo } from './mascote.js';
import { icone } from './icones.js';
import { telaMissao } from './missao.js';
import { telaRevisao, itensDevidos } from './revisao.js';
import { telaDiagnostico } from './diagnostico.js';
import { telaProjeto } from './projeto.js';
import { telaCertificado } from './certificado.js';
import { calcularConquistas, selo } from './conquistas.js';
import { fecharFoco } from './foco.js';
import { situacao, mundoLiberado, feitasNoMundo, proximaMissao, totalFeitas, dominio } from './progresso.js';
import { iniciarMetricas } from './metricas.js';
import { iniciarConta, botaoConta } from './conta.js';

const raiz = document.getElementById('app');
const topo = document.getElementById('topo');
let C = null;

// ---------- ajustes visuais ----------
function aplicarAjustes() {
  const a = E.estado().ajustes;
  document.documentElement.classList.toggle('texto-maior', !!a.textoMaior);
  document.documentElement.classList.toggle('contraste', !!a.contraste);
  const reduz = a.animacoes === false || (a.animacoes == null && matchMedia('(prefers-reduced-motion: reduce)').matches);
  document.documentElement.classList.toggle('sem-movimento', reduz);
}

function abrirAjustes() {
  const voltar = document.activeElement;
  const a = E.estado().ajustes;
  const fechar = () => { dlg.close(); dlg.remove(); voltar?.focus?.(); };
  const alternar = (chave, rot, desc) => {
    const id = `aj-${chave}`;
    const c = h('input', { type: 'checkbox', id, role: 'switch', onchange: () => { E.ajustar(chave, c.checked); aplicarAjustes(); } });
    c.checked = chave === 'animacoes' ? !document.documentElement.classList.contains('sem-movimento') : a[chave] !== false && !!a[chave];
    return h('div', { class: 'aj-linha' }, h('label', { for: id }, rot), c, desc ? h('p', { class: 'small' }, desc) : null);
  };
  let confirmar = false;
  const apagar = h('button', { type: 'button', class: 'btn perigo', onclick: () => {
    if (!confirmar) { confirmar = true; apagar.textContent = t('apagarQ'); return; }
    E.limparProgresso(); anunciar(t('apagado')); fechar(); rota();
  } }, t('apagar'));
  const dlg = h('dialog', { class: 'ajustes', 'aria-labelledby': 'aj-t' },
    h('div', { class: 'aj-cab' }, h('h2', { id: 'aj-t' }, t('ajustes')), h('button', { type: 'button', class: 'botao-icone', 'aria-label': t('fechar'), onclick: fechar }, '✕')),
    h('div', { class: 'aj-linha' }, h('span', { id: 'aj-idioma' }, t('idioma')),
      h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'aj-idioma' }, ['pt', 'en'].map(l => h('button', { type: 'button', 'aria-pressed': String(getLang() === l), onclick: () => { trocarIdioma(l); fechar(); } }, l === 'pt' ? 'Português' : 'English')))),
    alternar('textoMaior', t('textoMaior')), alternar('contraste', t('contraste')), alternar('animacoes', t('animacoes')), alternar('sons', t('sons')),
    alternar('metricas', t('metricas'), t('metricasTx')), h('hr'), apagar);
  dlg.addEventListener('cancel', e => { e.preventDefault(); fechar(); });
  document.body.append(dlg);
  dlg.showModal();
}

function trocarIdioma(l) {
  setLang(l, true);
  document.title = t('titulo');
  const u = new URL(location.href); u.searchParams.delete('lang'); history.replaceState(null, '', u);
  rota();
}

// ---------- topo ----------
function montarTopo() {
  limpar(topo).append(h('div', { class: 'topo-in' },
    h('a', { class: 'voltar-cf', href: '/code-fauna/', 'aria-label': t('voltarCf') }, h('span', { 'aria-hidden': 'true' }, '‹'), h('span', { class: 'vt', 'aria-hidden': 'true' }, ' Code Fauna')),
    h('a', { class: 'marca', href: '#/' }, 'Elephant', h('b', {}, '.gov')),
    h('nav', { class: 'topo-acoes', 'aria-label': L('Atalhos', 'Shortcuts') },
      h('button', { type: 'button', class: 'botao-icone idioma', 'aria-label': L('EN · mudar para inglês', 'PT · switch to Portuguese'), onclick: () => trocarIdioma(getLang() === 'pt' ? 'en' : 'pt') }, getLang() === 'pt' ? 'EN' : 'PT'),
      h('button', { type: 'button', class: 'botao-icone', 'aria-label': t('ajustes'), onclick: abrirAjustes }, icone('engrenagem')),
      botaoConta())));
}

const rodape = () => h('footer', { class: 'rodape' },
  h('p', {}, t('rodape')),
  h('p', { class: 'links' }, h('a', { href: 'ementa/' }, t('ementa')), h('a', { href: '/code-fauna/privacidade/' }, t('privacidade')), h('a', { href: '/code-fauna/termos/' }, t('termosUso')), h('a', { href: 'https://github.com/YUCAVALCANTE/elephant-gov' }, t('codigo'))));

// ---------- início: a cena viva, a ficha de entrada, o placar, as gavetas e a estante ----------
function telaInicio() {
  const st = E.estado();
  const prox = proximaMissao(C);
  const nv = E.nivel();
  const novo = !Object.keys(st.missoes).length;
  const vivo = elefanteVivo({ classe: 'na-cena' });
  setTimeout(() => vivo.reagir('feliz'), 900);
  const cena = h('figure', { class: 'cena' }, h('div', { class: 'cena-in' },
    h('img', { class: 'cena-fundo', src: 'img/cena-fundo.webp', width: 1440, height: 860, alt: L('O Arquivo Atlas, em couro verde e ouro: estantes, o mapa de Vendas e Financeiro até o número oficial, o cartão de um modelo de IA, o fichário, a Dra. Celeste no livro-razão, o Rafa no alto do fichário e a Elephant puxando uma ficha com a tromba.', 'The Atlas Archive, in green leather and gold: shelves, the map from Sales and Finance to the official number, an AI model card, the card cabinet, Dr Celeste at the ledger, Rafa on top of the cabinet and Elephant pulling a card with her trunk.') }),
    vivo.el));
  const proxDef = prox && C.missoes[prox];
  const entrada = h('section', { class: 'entrada', 'aria-labelledby': 'titulo' },
    h('p', { class: 'kicker' }, L('Governança de dados e IA', 'Data and AI governance')),
    h('h1', { id: 'titulo', tabindex: '-1' }, 'Elephant', h('span', {}, '.gov')),
    h('p', { class: 'slogan', lang: 'en' }, 'Different worlds. Different languages. One journey.'),
    h('p', { class: 'lead' }, t('lead')),
    proxDef ? h('a', { class: 'btn ouro grande', href: `#/missao/${prox}` }, novo ? t('comecar') : t('continuarMissao', { m: tx(proxDef.titulo) }))
      : C.projeto && !st.missoes[C.projeto.id]?.concluida ? h('a', { class: 'btn ouro grande', href: '#/projeto' }, t('projeto'))
        : h('a', { class: 'btn ouro grande', href: '#/certificado' }, t('certificado')),
    novo ? h('p', { class: 'small' }, t('primeiraVez'), ' ', h('a', { href: '#/diagnostico' }, t('jaSei'))) : null);
  const meta = st.meta?.porSemana || 0;
  const placar = h('section', { class: 'placar', 'aria-label': L('Seu placar', 'Your score') },
    h('dl', {},
      h('div', {}, h('dt', {}, t('xp')), h('dd', {}, String(st.xp || 0))),
      h('div', {}, h('dt', {}, t('nivel')), h('dd', {}, `${nv.n}`, h('small', {}, t(`nivelNome${nv.n}`)))),
      h('div', {}, h('dt', {}, t('sequencia')), h('dd', {}, String(E.sequencia())))),
    h('div', { class: 'meta' }, h('span', { id: 'meta-rot' }, t('meta')),
      h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'meta-rot' }, [2, 3, 5].map(n => h('button', { type: 'button', 'aria-pressed': String(meta === n), onclick: () => { E.definirMeta(meta === n ? 0 : n); rota(); } }, L(`${n} dias`, `${n} days`)))),
      meta ? h('p', { class: 'small' }, t('metaDias', { a: Math.min(E.diasNaSemana(), meta), b: meta })) : null));
  const dev = itensDevidos(C).length;
  const conq = calcularConquistas(C, st);
  const gaveta = (href, ic, rot, sub) => h('li', {}, h('a', { class: 'gaveta', href }, h('span', { class: 'etq' }, icone(ic), h('b', {}, rot), h('small', {}, sub)), h('span', { class: 'puxador', 'aria-hidden': 'true' })));
  const gavetas = h('nav', { class: 'gavetas', 'aria-label': t('gavetas') }, h('ul', {},
    gaveta('#/revisao', 'relogio', t('revisao'), dev ? t('revisaoTx', { n: dev }) : t('revisaoNada')),
    gaveta('#/diario', 'pena', t('diario'), t('diarioTx', { n: totalFeitas(C) })),
    gaveta('#/conquistas', 'estrela', t('conquistas'), t('conquistasTx', { a: conq.filter(c => c.ganha).length, b: conq.length })),
    gaveta('#/diagnostico', 'alvo', t('jaSei'), t('jaSeiTx')),
    gaveta('#/certificado', 'escudo', t('certificado'), t('certificadoTx', { a: totalFeitas(C), b: C.ordem.length }))));
  limpar(raiz).append(h('div', { class: 'casa' }, cena, h('div', { class: 'casa-faixa' }, entrada, placar), gavetas, estante(), rodape()));
}

function estante() {
  return h('section', { class: 'estante', 'aria-labelledby': 'est-t' },
    h('h2', { id: 'est-t' }, t('estante')), h('p', { class: 'sub' }, t('estanteTx')),
    C.atos.map((a, ai) => h('section', { class: 'prateleira', 'aria-labelledby': `ato-${ai + 1}` },
      h('h3', { id: `ato-${ai + 1}`, class: 'placa-ato' }, h('span', {}, t('ato', { n: ai + 1 })), ' ', tx(a.nome)),
      h('ul', { class: 'livros' }, C.mundos.filter(m => m.ato === ai + 1).map(lombada)),
      h('div', { class: 'tabua', 'aria-hidden': 'true' }))));
}

function lombada(m) {
  const lib = mundoLiberado(C, m);
  const f = feitasNoMundo(m);
  const conteudo = [
    h('span', { class: 'lb-num' }, String(m.numero).padStart(2, '0')),
    h('span', { class: 'lb-ico' }, icone(m.icone)),
    h('span', { class: 'lb-nome', lang: 'en' }, m.nome),
    h('span', { class: 'lb-tema' }, tx(m.tema)),
    h('span', { class: 'lb-faixas', 'aria-hidden': 'true' }, m.missoes.map(id => h('i', { class: situacao(C, id) === 'concluida' ? 'cheia' : '' }))),
    h('span', { class: 'visualmente-oculto' }, `. ${lib ? t('missoesDe', { a: f, b: 3 }) : t('travado', { n: m.numero - 1 })}`)];
  return h('li', { class: `livro cor-${(m.numero - 1) % 6}${lib ? '' : ' travado'}${f === 3 ? ' completo' : ''}` },
    lib ? h('a', { href: `#/mundo/${m.numero}`, 'aria-label': null }, conteudo) : h('span', { class: 'livro-in', 'aria-disabled': 'true' }, conteudo));
}

// ---------- volume aberto: sumário do mundo ----------
function telaMundo(n) {
  const m = C.mundos[n - 1];
  if (!m || !mundoLiberado(C, m)) { location.hash = '#/'; return; }
  const ato = C.atos[m.ato - 1];
  limpar(raiz).append(h('div', { class: 'volume' },
    h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')),
    h('div', { class: `livro-aberto cor-${(m.numero - 1) % 6}` },
      h('section', { class: 'pagina esq' },
        h('p', { class: 'kicker' }, `${t('ato', { n: m.ato })} · ${tx(ato.nome)} · ${t('mundo', { n: m.numero })}`),
        h('h1', { tabindex: '-1' }, h('span', { lang: 'en' }, m.nome), h('small', {}, tx(m.tema))),
        rico(m.missao, 'p', { class: 'lead' }),
        h('h2', {}, t('vaiSaber')), rico(m.sabe),
        h('p', { class: 'ex-libris' }, h('img', { src: 'img/retrato-elephant.webp', alt: '', width: 56, height: 56 }),
          h('span', {}, L('Ex libris · Arquivo Atlas', 'Ex libris · Atlas Archive'), h('br'), `${L('Volume', 'Volume')} ${String(m.numero).padStart(2, '0')}`))),
      h('section', { class: 'pagina dir', 'aria-labelledby': 'sum-t' },
        h('h2', { id: 'sum-t' }, t('sumario')),
        h('ol', { class: 'sumario' }, m.missoes.map((id, i) => {
          const mi = C.missoes[id], sit = situacao(C, id);
          const d = dominio(C, id);
          return h('li', { class: `cap ${sit}` },
            retrato(mi.quem || 'elephant', 'mini'),
            h('div', { class: 'cap-tx' },
              h('p', { class: 'cap-tit' }, h('span', { class: 'cap-n' }, `${i + 1}. `), tx(mi.titulo), mi.desafio ? h('span', { class: 'tag' }, t('desafioAto')) : null),
              h('p', { class: 'cap-sit' }, t(sit === 'travada' ? 'nova' : sit), d ? ` · ${t(`nivel${d}`)}` : '')),
            sit === 'travada' ? h('span', { class: 'cap-trava' }, L('Depois da anterior', 'After the previous one'))
              : h('a', { class: `btn ${sit === 'concluida' ? 'couro' : 'ouro'} mini`, href: `#/missao/${id}`, 'aria-label': `${t(sit === 'concluida' ? 'jogarDeNovo' : sit === 'emAndamento' ? 'retomar' : 'jogar')}: ${tx(mi.titulo)}` },
                t(sit === 'concluida' ? 'jogarDeNovo' : sit === 'emAndamento' ? 'retomar' : 'jogar')));
        })))),
    rodape()));
  raiz.querySelector('h1').focus();
}

// ---------- diário: as regras das missões concluídas, num livro-razão ----------
function telaDiario() {
  const feitas = C.ordem.filter(id => E.estado().missoes[id]?.concluida);
  limpar(raiz).append(h('div', { class: 'volume' },
    h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')),
    h('article', { class: 'razao' }, h('h1', { tabindex: '-1' }, t('diario')),
      feitas.length ? C.mundos.filter(m => m.missoes.some(id => feitas.includes(id))).map(m => h('section', {},
        h('h2', {}, `${String(m.numero).padStart(2, '0')} · `, h('span', { lang: 'en' }, m.nome), ` · ${tx(m.tema)}`),
        h('ul', {}, m.missoes.filter(id => feitas.includes(id)).map(id => h('li', {}, h('b', {}, tx(C.missoes[id].titulo)), rico(C.missoes[id].regra, 'span'))))))
        : h('p', {}, L('O diário está em branco. Cada missão concluída deixa aqui a sua regra.', 'The journal is blank. Each mission you complete leaves its rule here.'))),
    rodape()));
  raiz.querySelector('h1').focus();
}

function telaConquistas() {
  const lista = calcularConquistas(C, E.estado());
  limpar(raiz).append(h('div', { class: 'volume' },
    h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')),
    h('article', { class: 'selos-pag' }, h('h1', { tabindex: '-1' }, t('conquistas')),
      h('p', { class: 'sub' }, L('Selos dourados por coisas que o jogo consegue ver você fazer. Não liberam nada: só celebram.', 'Gold seals for things the game can see you do. They unlock nothing: they just celebrate.')),
      h('ul', { class: 'selos' }, lista.map(c => h('li', { class: c.ganha ? 'ganho' : '' }, selo(c, c.ganha),
        h('p', { class: 'selo-nome' }, L(c.nome.pt, c.nome.en)), h('p', { class: 'small' }, L(c.desc.pt, c.desc.en)),
        h('p', { class: 'selo-prog' }, c.ganha ? L('Ganho', 'Earned') : `${c.a}/${c.b}`))))),
    rodape()));
  raiz.querySelector('h1').focus();
}

// ---------- roteador ----------
function rota() {
  if (!C) return;
  document.querySelectorAll('dialog[open]').forEach(d => { if (!d.classList.contains('ajustes')) return; });
  const [, tela, arg] = (location.hash || '#/').replace(/^#/, '').split('/');
  fecharFoco();
  montarTopo();
  document.title = t('titulo');
  if (tela === 'missao') telaMissao(C, raiz, arg);
  else if (tela === 'mundo') telaMundo(+arg);
  else if (tela === 'revisao') telaRevisao(C, raiz);
  else if (tela === 'diagnostico') telaDiagnostico(C, raiz, arg ? +arg : null);
  else if (tela === 'projeto') telaProjeto(C, raiz);
  else if (tela === 'diario') telaDiario();
  else if (tela === 'conquistas') telaConquistas();
  else if (tela === 'certificado') { limpar(raiz); telaCertificado(C, raiz); raiz.querySelector('h1')?.focus(); }
  else { telaInicio(); if (rota.vezes++) raiz.querySelector('h1')?.focus(); else scrollTo(0, 0); }
}
rota.vezes = 0;

async function iniciar() {
  E.carregar();
  setLang(idiomaInicial());
  aplicarAjustes();
  matchMedia('(prefers-reduced-motion: reduce)').addEventListener?.('change', aplicarAjustes);
  try {
    const r = await fetch('conteudo/jogo.json?v=1');
    C = await r.json();
  } catch {
    limpar(raiz).append(h('p', { class: 'erro-carga' }, t('erroCarregar')));
    return;
  }
  addEventListener('hashchange', rota);
  iniciarMetricas();
  rota();
  if (!E.armazenamentoOk()) anunciar(t('semArmazenamento'));
  iniciarConta(() => { if (!document.body.classList.contains('em-foco')) rota(); else montarTopo(); });
}
iniciar();
