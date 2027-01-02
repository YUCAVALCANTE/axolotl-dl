// Axolotl.dl: abertura do jogo, rotas e telas do laboratório (início, mapa da rede, mundo, diário, contas de vidro).
// Rotas: #/  #/mundo/N  #/missao/ID  #/revisao  #/diagnostico[/N]  #/projeto  #/oficina[/ID]  #/diario  #/conquistas  #/certificado
import { aindaFechada } from './cuidados.js';
import { nomeDoMundo } from './nomes.js';
import { t, tx, L, getLang, setLang, idiomaInicial } from './i18n.js';
import { h, s, rico, anunciar, limpar, retrato, cliqueSeparado } from './ui.js';
import * as E from './estado.js';
import { axolotlVivo } from './mascote.js';
import { icone } from './icones.js';
import { ligarSons, vozLigada, vozDoBicho } from './sons.js';
import { andarNoMapa } from './caminho.js';
import { telaMissao } from './missao.js';
import { telaRevisao, itensDevidos } from './revisao.js';
import { telaDiagnostico } from './diagnostico.js';
import { telaProjeto } from './projeto.js';
import { telaCertificado } from './certificado.js';
import { telaOficinas, telaOficina, aberta, prontas, situacaoPeca, imagemPeca } from './oficina.js';
import { calcularConquistas, contasAvancadas, selo } from './conquistas.js';
import { fecharFoco } from './foco.js';
import { situacao, mundoLiberado, feitasNoMundo, proximaMissao, totalFeitas, dominio } from './progresso.js';
import { iniciarMetricas } from './metricas.js';
import { iniciarConta, botaoConta, usuario, telaDeConsulta } from './conta.js';

const raiz = document.getElementById('app');
const topo = document.getElementById('topo');
let C = null;

// clicar no bicho, em qualquer tela: ele dá um pulinho e fala
document.addEventListener('click', e => {
  const b = e.target.closest?.('.axolotl-vivo');
  if (!b) return;
  if (!document.documentElement.classList.contains('sem-movimento')) b.animate?.([{ transform: 'translateY(0)' }, { transform: 'translateY(-7%)' }, { transform: 'translateY(0)' }], { duration: 420, easing: 'ease-out', composite: 'add' });
  vozDoBicho();
});

const viajante = () => h('span', { class: 'marco-anda', 'aria-hidden': 'true' }, h('img', { src: 'img/axolotl.webp', alt: '', width: 585, height: 297 })); // quem anda pelo mapa até o mundo da vez
const mundoDaVez = () => { const p = proximaMissao(C); return p ? C.missoes[p].mundo : 0; };
// ---------- ajustes visuais ----------
function aplicarAjustes() {
  const a = E.estado().ajustes;
  ligarSons(a.sons !== false, a.somBicho ?? a.sons !== false); // quem já jogava sem som continua sem som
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
    const c = h('input', { type: 'checkbox', id, role: 'switch', onchange: () => { if (chave === 'sons') E.ajustar('somBicho', vozLigada()); E.ajustar(chave, c.checked); aplicarAjustes(); if (chave === 'somBicho') vozDoBicho(); } });
    c.checked = chave === 'animacoes' ? !document.documentElement.classList.contains('sem-movimento') : chave === 'somBicho' ? vozLigada() : a[chave] !== false && !!a[chave];
    return h('div', { class: 'aj-linha' }, h('label', { for: id }, rot), c, desc ? h('p', { class: 'small' }, desc) : null);
  };
  let confirmar = false; const separado = cliqueSeparado();
  const apagar = h('button', { type: 'button', class: 'btn perigo', onclick: e => {
    if (!separado(e)) return;
    if (!confirmar) { confirmar = true; apagar.textContent = t('apagarQ'); return; }
    E.limparProgresso(usuario()?.id); anunciar(t('apagado')); fechar(); rota();
  } }, usuario() ? L('Apagar meu progresso neste aparelho e na conta', 'Delete my progress on this device and in the account') : t('apagar'));
  const dlg = h('dialog', { class: 'ajustes', 'aria-labelledby': 'aj-t' },
    h('div', { class: 'aj-cab' }, h('h2', { id: 'aj-t' }, t('ajustes')), h('button', { type: 'button', class: 'botao-icone', 'aria-label': t('fechar'), onclick: fechar }, '✕')),
    h('div', { class: 'aj-linha' }, h('span', { id: 'aj-idioma' }, t('idioma')),
      h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'aj-idioma' }, ['pt', 'en'].map(l => h('button', { type: 'button', 'aria-pressed': String(getLang() === l), onclick: () => { trocarIdioma(l); fechar(); } }, l === 'pt' ? 'Português' : 'English')))),
    alternar('textoMaior', t('textoMaior')), alternar('contraste', t('contraste')), alternar('animacoes', t('animacoes')), alternar('sons', L('Sons do jogo', 'Game sounds')), alternar('somBicho', L('Som do bicho', 'Animal sounds')),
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
    h('a', { class: 'marca', href: '#/' }, 'Axolotl', h('b', {}, '.dl')),
    h('nav', { class: 'topo-acoes', 'aria-label': L('Atalhos', 'Shortcuts') },
      h('button', { type: 'button', class: 'botao-icone idioma', 'aria-label': L('EN · mudar para inglês', 'PT · switch to Portuguese'), onclick: () => trocarIdioma(getLang() === 'pt' ? 'en' : 'pt') }, getLang() === 'pt' ? 'EN' : 'PT'),
      h('button', { type: 'button', class: 'botao-icone', 'aria-label': t('ajustes'), onclick: abrirAjustes }, icone('engrenagem')),
      botaoConta())));
}

const rodape = () => h('footer', { class: 'rodape' },
  h('p', {}, t('rodape')),
  h('p', { class: 'links' }, h('a', { href: 'ementa/' }, t('ementa')), h('a', { href: '/code-fauna/privacidade/' }, t('privacidade')), h('a', { href: '/code-fauna/termos/' }, t('termosUso')), h('a', { href: 'https://github.com/YUCAVALCANTE/axolotl-dl' }, t('codigo'))));

// ---------- início: o aquário vivo, a lâmina de entrada, o placar, a bancada e a rede de mundos ----------
function telaInicio() {
  const st = E.estado();
  const prox = proximaMissao(C);
  const nv = E.nivel();
  const novo = !Object.keys(st.missoes).length;
  const vivo = axolotlVivo({ classe: 'na-cena' });
  setTimeout(() => vivo.reagir('feliz'), 900);
  const cena = h('figure', { class: 'cena' }, h('div', { class: 'cena-in' },
    h('picture', { class: 'cena-quadro' }, h('source', { media: '(max-width: 760px)', srcset: 'img/cena-fundo-cel.webp', width: 860, height: 860 }), h('img', { class: 'cena-fundo', src: 'img/cena-fundo.webp', width: 1440, height: 860, alt: L('O laboratório Synapse: um aquário sob luz negra com uma rede neural de esferas de vidro penduradas por fios, uma delas rachada; o Téo, peixe-zebra de listras acesas, nada à direita; a Profa. Hana, uma água-viva de água doce, flutua no alto; e o Axolotl, de vidro com brânquias cor-de-rosa, sorri no fundo.', 'The Synapse lab: a tank under black light with a neural network of glass spheres hanging from threads, one of them cracked; Téo, a zebrafish with glowing stripes, swims on the right; Prof. Hana, a freshwater jellyfish, floats at the top; and Axolotl, made of glass with pink gills, smiles at the bottom.') })),
    vivo.el));
  const proxDef = prox && C.missoes[prox];
  const entrada = h('section', { class: 'entrada lamina', 'aria-labelledby': 'titulo' },
    h('p', { class: 'kicker' }, L('Deep learning, do neurônio ao transformer', 'Deep learning, from neuron to transformer')),
    h('h1', { id: 'titulo', tabindex: '-1' }, 'Axolotl', h('span', {}, '.dl')),
    h('p', { class: 'slogan' }, L('Monte redes. Entenda o aprendizado.', 'Build networks. Understand learning.')),
    h('p', { class: 'lead' }, t('lead')),
    proxDef && !novo ? h('p', { class: 'proxima-missao' }, h('span', {}, t('proximaMissao')), ' ', tx(proxDef.titulo)) : null,
    proxDef ? h('a', { class: 'btn ouro grande', href: `#/missao/${prox}` }, novo ? t('comecar') : t('continuar'))
      : C.projeto && !st.missoes[C.projeto.id]?.concluida ? h('a', { class: 'btn ouro grande', href: '#/projeto' }, t('projeto'))
        : h('a', { class: 'btn ouro grande', href: '#/certificado' }, t('certificado')),
    novo ? h('p', { class: 'small' }, t('primeiraVez'), ' ', h('a', { href: '#/diagnostico' }, t('jaSei'))) : null);
  const meta = st.meta?.porSemana || 0;
  const nivelFrac = nv.prox ? Math.max(0.06, Math.min(1, ((st.xp || 0) - nv.atual) / (nv.prox - nv.atual))) : 1;
  const nivelTubo = h('i');
  nivelTubo.style.height = `${(nivelFrac * 100).toFixed(0)}%`; // pelo CSSOM: a CSP não deixa atributo style
  const placar = h('section', { class: 'placar lamina', 'aria-label': L('Seu placar', 'Your score') },
    h('div', { class: 'termometro', 'aria-hidden': 'true' }, h('span', { class: 'termo-tubo' }, nivelTubo), h('span', { class: 'termo-bulbo' })),
    h('dl', {},
      h('div', {}, h('dt', {}, t('xp')), h('dd', {}, String(st.xp || 0))),
      h('div', {}, h('dt', {}, t('nivel')), h('dd', {}, `${nv.n}`, h('small', {}, t(`nivelNome${nv.n}`)))),
      h('div', {}, h('dt', {}, t('sequencia')), h('dd', {}, String(E.sequencia())))),
    h('div', { class: 'meta' }, h('span', { id: 'meta-rot' }, t('meta')),
      h('div', { class: 'seg', role: 'group', 'aria-labelledby': 'meta-rot' }, [2, 3, 5].map(n => h('button', { type: 'button', 'aria-pressed': String(meta === n), onclick: () => { E.definirMeta(meta === n ? 0 : n); rota(); } }, L(`${n} dias`, `${n} days`)))),
      meta ? h('p', { class: 'small' }, t('metaDias', { a: Math.min(E.diasNaSemana(), meta), b: meta })) : null));
  const dev = itensDevidos(C).length;
  const conq = calcularConquistas(C, st);
  // bancada: frascos de vidro pendurados na barra, cada um um atalho
  const frasco = (href, cor, ic, rot, sub) => h('li', {}, h('a', { class: `frasco cor-${cor}`, href }, h('span', { class: 'frasco-vidro', 'aria-hidden': 'true' }, h('img', { src: `img/frasco-${cor}.webp`, alt: '', width: 104, height: 124, loading: 'lazy' }), icone(ic)), h('span', { class: 'frasco-tx' }, h('b', {}, rot), h('small', {}, sub))));
  // a prateleira de vidro dentro do tanque, com os frascos do laboratório
  const bancada = h('nav', { class: 'bancada', 'aria-label': t('gavetas') }, h('ul', {},
    frasco('#/revisao', 'ciano', 'relogio', t('revisao'), dev ? t('revisaoTx', { n: dev }) : t('revisaoNada')),
    frasco('#/diario', 'ambar', 'pena', t('diario'), t('diarioTx', { n: totalFeitas(C) })),
    frasco('#/conquistas', 'rosa', 'bolha', t('conquistas'), t('conquistasTx', { a: conq.filter(c => c.ganha).length, b: conq.length })),
    frasco('#/diagnostico', 'uv', 'alvo', t('jaSei'), t('jaSeiTx')),
    frasco('#/certificado', 'ciano', 'frasco', t('certificado'), t('certificadoTx', { a: totalFeitas(C), b: C.ordem.length }))));
  limpar(raiz).append(h('div', { class: 'casa' }, cena, h('div', { class: 'casa-faixa' }, entrada, placar), bancada, mapaRede(), entradaOficina(), rodape()));
  requestAnimationFrame(ligarFios);
  const vez = proximaMissao(C);
  andarNoMapa(raiz.querySelector('.marco-anda'), [...raiz.querySelectorAll('[data-mundo]')].map(el => ({ id: el.dataset.mundo, el })), String(vez ? C.missoes[vez].mundo : ''));
}

// ---------- a entrada da bancada do maçarico: aparece para todo mundo, dizendo o que falta para abrir ----------
function entradaOficina() {
  if (!C.oficinas.length) return null;
  const n = prontas(C), abertas = C.oficinas.filter(o => aberta(C, o)), prox = abertas.find(o => situacaoPeca(C, o) === 'brasa') || abertas.find(o => situacaoPeca(C, o) !== 'pronta');
  const primeira = C.oficinas[0];
  return h('section', { class: 'porta-oficina', 'aria-labelledby': 'of-t' },
    h('picture', {}, h('source', { media: '(max-width: 760px)', srcset: 'img/macarico-cel.webp', width: 780, height: 1130 }), h('img', { src: 'img/macarico.webp', alt: '', width: 1240, height: 520, loading: 'lazy' })),
    h('div', { class: 'porta-tx' }, h('p', { class: 'kicker' }, L('Nível avançado', 'Advanced level')), h('h2', { id: 'of-t' }, L('A bancada do maçarico', 'The torch bench')),
      h('p', {}, L(`${C.oficinas.length} oficinas de código em Python, no navegador: você escreve o autograd, a CNN, a ResNet, autoencoders, a atenção, um mini-GPT, a difusão e a LoRA, treina cada um e resolve três casos com dados reais.`, `${C.oficinas.length} Python code workshops, in the browser: you write autograd, the CNN, ResNet, autoencoders, attention, a mini-GPT, diffusion and LoRA, train each one and solve three cases with real data.`)),
      h('p', { class: 'conta-pecas' }, h('b', {}, L(`${n} de ${C.oficinas.length} peças prontas`, `${n} of ${C.oficinas.length} pieces finished`)), abertas.length ? L(` · ${abertas.length} ${abertas.length === 1 ? 'aberta' : 'abertas'} para você`, ` · ${abertas.length} open for you`) : L(` · A primeira abre quando você concluir o mundo ${primeira.mundo}`, ` · The first opens when you finish world ${primeira.mundo}`)),
      h('div', { class: 'porta-acoes' }, prox && n + abertas.length ? h('a', { class: 'btn ouro', href: `#/oficina/${prox.id}` }, tx(prox.titulo)) : null, h('a', { class: 'btn couro', href: '#/oficina' }, L('Ver a bancada', 'See the bench')))));
}
// no mundo aberto: a peça daquele mundo, em cima do cascalho
function pecasDoMundo(m) {
  const ps = C.oficinas.filter(o => o.mundo === m.numero);
  if (!ps.length) return null;
  return h('section', { class: 'mundo-pecas', 'aria-labelledby': 'mp-t' }, h('h2', { id: 'mp-t' }, L('Na bancada do maçarico', 'At the torch bench')),
    h('ul', {}, ps.map(o => { const ab = aberta(C, o), sit = situacaoPeca(C, o);
      return h('li', { class: sit }, h('img', { src: imagemPeca(C, o, sit), alt: '', width: 150, height: 150, loading: 'lazy' }),
        h('div', {}, h('p', { class: 'cap-tit' }, tx(o.titulo)), h('p', { class: 'small' }, tx(o.resumo)),
          ab ? h('a', { class: `btn ${sit === 'pronta' ? 'couro' : 'ouro'} mini`, href: `#/oficina/${o.id}` }, sit === 'pronta' ? L('Refazer em código', 'Redo in code') : sit === 'brasa' ? t('retomar') : L('Construir em código', 'Build it in code'), h('span', { class: 'visualmente-oculto' }, `: ${tx(o.titulo)}`))
            : h('p', { class: 'small falta' }, L('Abre quando você concluir as missões deste mundo.', 'Opens when you finish the missions in this world.')))); })));
}

// ---------- o mapa: cada mundo é um neurônio de vidro; cada ato, uma camada da rede ----------
const COR_ATO = ['ciano', 'uv', 'rosa', 'ambar'];
function mapaRede() {
  const projetoFeito = C.projeto && E.estado().missoes[C.projeto.id]?.concluida;
  const tudo = totalFeitas(C) >= C.ordem.length;
  return h('section', { class: 'rede', 'aria-labelledby': 'rede-t' },
    h('h2', { id: 'rede-t' }, t('estante')), h('p', { class: 'sub' }, t('estanteTx')),
    h('div', { class: 'rede-palco', role: 'region', tabindex: '0', 'aria-label': L('A rede de mundos (no celular, role para o lado)', 'The network of worlds (on a phone, scroll sideways)') }, h('div', { class: 'rede-trilho' },
      h('span', { class: 'rede-barra', 'aria-hidden': 'true' }),
      s('svg', { class: 'rede-fios', 'aria-hidden': 'true' }),
      h('div', { class: 'camadas' }, C.atos.map((a, ai) => h('section', { class: `camada ato-${ai + 1}${ladoInicial(ai) ? ' comeca-dir' : ''}`, 'aria-labelledby': `ato-${ai + 1}` },
        h('h3', { id: `ato-${ai + 1}`, class: 'placa-ato' }, h('span', {}, t('ato', { n: ai + 1 })), ' ', tx(a.nome)),
        h('ul', { class: 'neuronios' }, C.mundos.filter(m => m.ato === ai + 1).map(m => neuronio(m, COR_ATO[ai])),
          ai === C.atos.length - 1 && C.projeto ? h('li', { class: `neuronio saida${tudo ? '' : ' travado'}${projetoFeito ? ' completo' : ''}` },
            tudo ? h('a', { href: '#/projeto' }, conteudoNeuronio(18, 'Project', tx(C.projeto.titulo), projetoFeito ? 'ambar' : tudo ? 'ambar' : 'apagada', null, L('Projeto final', 'Final project')))
              : h('span', { class: 'neuronio-in', 'aria-disabled': 'true' }, conteudoNeuronio(18, 'Project', tx(C.projeto.titulo), 'apagada', null, L('Abre quando todas as missões estiverem concluídas', 'Opens when every mission is complete')))) : null)))))));
}

// no celular cada ato desce em zigue-zague; o ato seguinte começa do lado em que o anterior terminou
function ladoInicial(ai) {
  let antes = 0;
  for (let k = 0; k < ai; k++) antes += C.mundos.filter(m => m.ato === k + 1).length + (k === C.atos.length - 1 && C.projeto ? 1 : 0);
  return (antes - ai) % 2;
}

function conteudoNeuronio(num, nome, tema, esfera, faixas, oculto) {
  return [
    h('span', { class: 'nr-esfera', 'aria-hidden': 'true' }, h('img', { src: `img/esfera-${esfera}.webp`, alt: '', width: 96, height: 96, loading: 'lazy' }), h('span', { class: 'nr-num' }, String(num).padStart(2, '0'))),
    h('span', { class: 'nr-tx' }, h('span', { class: 'nr-nome' }, nome), h('span', { class: 'nr-tema' }, tema),
      faixas ? h('span', { class: 'nr-faixas', 'aria-hidden': 'true' }, faixas) : null),
    oculto ? h('span', { class: 'visualmente-oculto' }, `. ${oculto}`) : null];
}

function neuronio(m, cor) {
  const lib = mundoLiberado(C, m);
  const f = feitasNoMundo(m), n = m.missoes.length;
  const esfera = lib ? cor : 'apagada';
  const faixas = m.missoes.map(id => h('i', { class: situacao(C, id) === 'concluida' ? 'cheia' : '' }));
  const conteudo = conteudoNeuronio(m.numero, nomeDoMundo(m.nome), tx(m.tema), esfera, faixas, lib ? t('missoesDe', { a: f, b: n }) : t('travado', { n: m.numero - 1 }));
  return h('li', { class: `neuronio cor-${cor}${lib ? '' : ' travado'}${f === n ? ' completo' : f ? ' meio' : ''}`, 'data-mundo': m.numero },
    lib ? h('a', { href: `#/mundo/${m.numero}` }, conteudo) : h('span', { class: 'neuronio-in', 'aria-disabled': 'true' }, conteudo), m.numero === mundoDaVez() ? viajante() : null);
}

// fios de vidro entre as camadas (só no computador): cada neurônio liga em todos os da camada seguinte; acende quando os dois estão concluídos
function ligarFios() {
  const svg = raiz.querySelector('.rede-fios'), palco = raiz.querySelector('.rede-trilho');
  if (!svg || !palco) return;
  const desenhar = () => {
    const base = palco.getBoundingClientRect();
    svg.setAttribute('viewBox', `0 0 ${base.width} ${base.height}`);
    svg.replaceChildren();
    if (getComputedStyle(svg).display === 'none') return;
    if (matchMedia('(max-width: 760px)').matches) { fiosCelular(svg, palco, base); return; }
    // o fio de nylon de cada esfera sobe até a barra de vidro do alto
    for (const e of palco.querySelectorAll('.neuronios > li:first-child .nr-esfera')) {
      const r = e.getBoundingClientRect();
      const x = r.left - base.left + r.width / 2;
      svg.append(s('path', { d: `M${x},8 V${r.top - base.top + 4}`, class: 'nylon' }));
    }
    const cams = [...palco.querySelectorAll('.camada')].map(c => [...c.querySelectorAll('.nr-esfera')].map(e => {
      const r = e.getBoundingClientRect(), li = e.closest('.neuronio');
      return { x: r.left - base.left + r.width / 2, y: r.top - base.top + r.height / 2, r: r.width / 2, aceso: li.classList.contains('completo') };
    }));
    for (let i = 0; i < cams.length - 1; i++) for (const a of cams[i]) for (const b of cams[i + 1]) {
      const dx = (b.x - a.x) / 2;
      const d = `M${a.x + a.r},${a.y} C${a.x + dx},${a.y} ${b.x - dx},${b.y} ${b.x - b.r},${b.y}`;
      svg.append(s('path', { d, class: a.aceso && b.aceso ? 'fio aceso' : 'fio' }));
    }
  };
  desenhar();
  if (!ligarFios.ouvindo) { ligarFios.ouvindo = true; addEventListener('resize', () => requestAnimationFrame(() => { if (raiz.querySelector('.rede-fios')) ligarFios(); })); }
  raiz.querySelectorAll('.nr-esfera img').forEach(img => { if (!img.complete) img.addEventListener('load', desenhar, { once: true }); });
}

// no celular cada ato é um andar com duas colunas: liga as esferas da mesma fileira e cada coluna ao andar de baixo,
// por fora dos nomes, com curvas; acende quando as duas pontas estão concluídas
function fiosCelular(svg, palco, base) {
  const pos = e => { const r = e.getBoundingClientRect(), li = e.closest('.neuronio');
    return { x: r.left - base.left + r.width / 2, y: r.top - base.top + r.height / 2, r: r.width / 2, aceso: li.classList.contains('completo') }; };
  const andares = [...palco.querySelectorAll('.camada')].map(c => [...c.querySelectorAll('.nr-esfera')].map(pos));
  const fio = (d, a, b) => svg.append(s('path', { d, class: a.aceso && b.aceso ? 'fio aceso' : 'fio' }));
  const lado = (a, b) => { const sg = b.x > a.x ? 1 : -1, dx = (b.x - a.x) / 2;
    fio(`M${a.x + sg * a.r},${a.y} C${a.x + dx},${a.y} ${b.x - dx},${b.y} ${b.x - sg * b.r},${b.y}`, a, b); };
  // entre atos: sai da parte de cima da esfera, pelo lado de fora (longe do selo de concluída e do nome),
  // desce por fora de tudo e entra pela lateral da primeira esfera do ato seguinte; passa por trás da barra
  const desce = (a, b, fora) => {
    const sx = a.x + fora * a.r * .87, sy = a.y - a.r * .5, lx = Math.min(Math.max(a.x + fora * (a.r + 26), 30), base.width - 30);
    fio(`M${sx},${sy} C${lx},${sy - 6} ${lx},${a.y + 40} ${lx},${(a.y + b.y) / 2} S${b.x + fora * (b.r + 30)},${b.y} ${b.x + fora * b.r},${b.y}`, a, b); };
  andares.forEach((esf, k) => {
    for (let i = 0; i + 1 < esf.length; i++) lado(esf[i], esf[i + 1]);
    const prox = andares[k + 1], fim = esf[esf.length - 1];
    if (!prox || !fim || !prox[0]) return;
    desce(fim, prox[0], fim.x < base.width / 2 ? -1 : 1);
  });
}

// ---------- um mundo: a esfera aberta, pendurada no alto, com as missões penduradas nela como contas ----------
function telaMundo(n) {
  const m = C.mundos[n - 1];
  if (!m || !mundoLiberado(C, m)) { if (m) aindaFechada(); location.replace('#/'); return; }
  const ato = C.atos[m.ato - 1];
  const cor = COR_ATO[m.ato - 1];
  const vivo = axolotlVivo({ classe: 'no-mundo' });
  const tudo = m.missoes.every(id => situacao(C, id) === 'concluida');
  if (tudo) setTimeout(() => vivo.reagir('feliz'), 700);
  limpar(raiz).append(h('div', { class: 'volume tanque' },
    h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')),
    h('div', { class: `mundo-aberto cor-${cor}` },
      h('section', { class: 'mundo-cab' },
        h('span', { class: 'mundo-esfera', 'aria-hidden': 'true' }, h('img', { src: `img/esfera-${cor}.webp`, alt: '', width: 96, height: 96 }), icone(m.icone)),
        h('div', { class: 'mundo-tit' },
          h('p', { class: 'kicker' }, `${t('ato', { n: m.ato })} · ${tx(ato.nome)} · ${t('mundo', { n: m.numero })}`),
          h('h1', { tabindex: '-1' }, nomeDoMundo(m.nome), h('small', {}, tx(m.tema))),
          rico(m.missao, 'p', { class: 'lead' }))),
      h('section', { class: 'mundo-missoes', 'aria-labelledby': 'sum-t' },
        h('h2', { id: 'sum-t', class: 'visualmente-oculto' }, t('sumario')),
        h('ol', { class: 'sumario' }, m.missoes.map((id, i) => {
          const mi = C.missoes[id], sit = situacao(C, id);
          const d = dominio(C, id);
          const conta = sit === 'concluida' ? ({ ciano: 'ciano', uv: 'uv', rosa: 'rosa', ambar: 'rosa' })[cor] : 'apagada';
          return h('li', { class: `cap ${sit}` },
            h('span', { class: 'cap-conta', 'aria-hidden': 'true' }, h('img', { src: `img/conta-${conta}.webp`, alt: '', width: 80, height: 72 }), h('b', {}, String(i + 1))),
            h('div', { class: 'cap-tx' },
              h('p', { class: 'cap-tit' }, tx(mi.titulo), mi.desafio ? h('span', { class: 'tag' }, t('desafioAto')) : null),
              h('p', { class: 'cap-sit' }, t(sit === 'travada' ? 'nova' : sit), d ? ` · ${t(`nivel${d}`)}` : '')),
            sit === 'travada' ? h('span', { class: 'cap-trava' }, L('Depois da anterior', 'After the previous one'))
              : h('a', { class: `btn ${sit === 'concluida' ? 'couro' : 'ouro'} mini`, href: `#/missao/${id}`, 'aria-label': `${t(sit === 'concluida' ? 'jogarDeNovo' : sit === 'emAndamento' ? 'retomar' : 'jogar')}: ${tx(mi.titulo)}` },
                t(sit === 'concluida' ? 'jogarDeNovo' : sit === 'emAndamento' ? 'retomar' : 'jogar')));
        }))),
      pecasDoMundo(m),
      h('div', { class: 'mundo-chao' },
        h('section', { class: 'mundo-sabe placa' }, h('h2', {}, t('vaiSaber')), rico(m.sabe)),
        vivo.el)),
    rodape()));
  raiz.querySelector('h1').focus();
}

// ---------- diário: as regras das missões concluídas, gravadas em placas de vidro penduradas ----------
function telaDiario() {
  const feitas = C.ordem.filter(id => E.estado().missoes[id]?.concluida);
  limpar(raiz).append(h('div', { class: 'volume tanque' },
    h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')),
    h('article', { class: 'diario' }, h('h1', { tabindex: '-1' }, t('diario')),
      h('p', { class: 'sub' }, L('Cada missão concluída grava a sua regra numa placa de vidro, pendurada na esfera do mundo.', 'Each mission you complete engraves its rule on a glass plate, hanging from the world\'s sphere.')),
      feitas.length ? h('div', { class: 'placas' }, C.mundos.filter(m => m.missoes.some(id => feitas.includes(id))).map(m => h('section', { class: `placa cor-${COR_ATO[m.ato - 1]}` },
        h('span', { class: 'placa-esfera', 'aria-hidden': 'true' }, h('img', { src: `img/esfera-${COR_ATO[m.ato - 1]}.webp`, alt: '', width: 96, height: 96, loading: 'lazy' })),
        h('h2', {}, h('span', { class: 'placa-n' }, String(m.numero).padStart(2, '0')), ' ', nomeDoMundo(m.nome), h('small', {}, tx(m.tema))),
        h('ul', {}, m.missoes.filter(id => feitas.includes(id)).map(id => h('li', {}, h('b', {}, tx(C.missoes[id].titulo)), rico(C.missoes[id].regra, 'span')))))))
        : h('div', { class: 'vazio placa' }, h('img', { src: 'img/retrato-axolotl.webp', alt: '', width: 72, height: 72 }),
          h('p', {}, L('O diário ainda está vazio. Cada missão concluída deixa aqui a sua regra.', 'The journal is still empty. Each mission you complete leaves its rule here.')))),
    chaoComAxolote(feitas.length ? 'feliz' : 'pensa'),
    rodape()));
  requestAnimationFrame(ajustarFioDiario);
  raiz.querySelector('h1').focus();
}

// o Axolotl no cascalho do fim da página (diário e conquistas); reage ao que você já fez ali
// o fio do diário termina na esfera da última placa, não no ar
function ajustarFioDiario() {
  const pl = document.querySelector('.placas');
  const ult = pl && pl.querySelector('.placa:last-of-type');
  if (!pl || !ult) return;
  const esfera = ult.querySelector('.placa-esfera');
  const alvo = ult.offsetTop + (esfera ? esfera.offsetTop + esfera.offsetHeight / 2 : 46);
  pl.style.setProperty('--fim', Math.max(0, pl.offsetHeight - alvo) + 'px');
}
addEventListener('resize', ajustarFioDiario);

function chaoComAxolote(estado) {
  const vivo = axolotlVivo({ classe: 'no-chao' });
  // reage quando você chega até ele, não antes (senão a festa acontece fora da tela)
  if (estado && 'IntersectionObserver' in window) {
    const ob = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { ob.disconnect(); setTimeout(() => vivo.reagir(estado), 300); } }, { threshold: .6 });
    ob.observe(vivo.el);
  }
  return h('div', { class: 'chao-axolote' }, vivo.el);
}

// ---------- conquistas: contas de vidro enfiadas num fio; acendem quando você ganha ----------
function telaConquistas() {
  const lista = calcularConquistas(C, E.estado());
  const n = lista.filter(c => c.ganha).length;
  limpar(raiz).append(h('div', { class: 'volume tanque' },
    h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')),
    h('article', { class: 'selos-pag' }, h('h1', { tabindex: '-1' }, t('conquistas')),
      h('p', { class: 'sub' }, L(`Contas de vidro por coisas que o jogo consegue ver você fazer. Não liberam nada: só acendem no fio. ${n} de ${lista.length} acesas.`, `Glass beads for things the game can see you do. They unlock nothing: they just light up on the thread. ${n} of ${lista.length} lit.`)),
      h('ul', { class: 'selos' }, lista.map(c => h('li', { class: c.ganha ? 'ganho' : '' }, selo(c, c.ganha),
        h('p', { class: 'selo-nome' }, L(c.nome.pt, c.nome.en)), h('p', { class: 'small' }, L(c.desc.pt, c.desc.en)),
        h('p', { class: 'selo-prog' }, c.ganha ? L('Acesa', 'Lit') : `${c.a}/${c.b}`)))),
      C.oficinas.length ? [h('h2', { class: 'selos-tit' }, L('Do maçarico: nível avançado', 'From the torch: advanced level')), h('p', { class: 'sub' }, L('Um fio à parte. Não entra na conta de cima nem no certificado.', 'A separate thread. It does not count above or towards the certificate.')),
        h('ul', { class: 'selos' }, contasAvancadas(C, E.estado()).map(c => h('li', { class: c.ganha ? 'ganho' : '' }, selo(c, c.ganha),
          h('p', { class: 'selo-nome' }, L(c.nome.pt, c.nome.en)), h('p', { class: 'small' }, L(c.desc.pt, c.desc.en)), h('p', { class: 'selo-prog' }, c.ganha ? L('Acesa', 'Lit') : `${c.a}/${c.b}`))))] : null),
    chaoComAxolote(n ? 'feliz' : null),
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
  else if (tela === 'oficina' && C.oficinas.length) arg ? telaOficina(C, raiz, arg) : telaOficinas(C, raiz, rodape);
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
    const oficinas = fetch('conteudo/oficinas/indice.json?v=2').then(x => (x.ok ? x.json() : []));
    oficinas.catch(() => {});
    const r = await fetch('conteudo/jogo.json?v=2');
    C = await r.json();
    // a bancada do maçarico é um extra: se o índice não vier, o curso abre do mesmo jeito
    C.oficinas = await oficinas.catch(() => []);
  } catch {
    limpar(raiz).append(h('p', { class: 'erro-carga' }, t('erroCarregar')));
    return;
  }
  addEventListener('hashchange', rota);
  iniciarMetricas();
  rota();
  if (!E.armazenamentoOk()) anunciar(t('semArmazenamento'));
  const aoMudarConta = () => { if (!document.body.classList.contains('em-foco')) rota(); else montarTopo(); };
  // Chegou progresso da conta ou de outra aba: a tela não é refeita por baixo de quem está respondendo, escrevendo ou navegando nela.
  let quem = usuario()?.id;
  const semAtrapalhar = () => {
    const trocou = quem !== usuario()?.id, foco = document.activeElement, campos = 'input, textarea, select, [contenteditable="true"]';
    quem = usuario()?.id;
    const ocupada = raiz.contains(foco) && (trocou ? foco.matches(campos) : foco !== raiz && !foco.matches('h1'));
    if (ocupada || (!trocou && (!telaDeConsulta() || raiz.querySelector('input[type="text"], textarea, [contenteditable="true"]')))) { montarTopo(); return; }
    const y = scrollY; aoMudarConta(); if (!trocou) scrollTo(0, y);
  };
  E.quandoVierDeFora(() => { aplicarAjustes(); semAtrapalhar(); });
  iniciarConta(semAtrapalhar);
}
iniciar();
