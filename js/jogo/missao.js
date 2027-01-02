// Axolotl.dl: uma missão inteira em tela focada.
// Abertura (o caso e a ideia) → etapas → caso novo (transferência) → regra para o diário → resultado.
import { aindaFechada } from './cuidados.js';
import { nomeCurto } from './nomes.js';
import { t, tx, L } from './i18n.js';
import { h, rico, fala, anunciar, limpar } from './ui.js';
import * as E from './estado.js';
import { abrirFoco } from './foco.js';
import { montarExercicio, contexto } from './exercicios.js';
import { axolotlVivo } from './mascote.js';
import { som, vozDoBicho } from './sons.js';
import { ev } from './metricas.js';
import { dominio, liberada } from './progresso.js';
import { idsGanhas, novasDesde, avisoNovas } from './conquistas.js';

const XP_ETAPA = 10, XP_TRANSF = 20, XP_MISSAO = 25;

// Nas perguntas de resposta pronta, chutar até acertar não dá a marca máxima. Onde se monta, roda ou escreve, tentar faz parte e não conta.
const RESPOSTA = ['escolha', 'multipla', 'classificar', 'ordenar', 'numero'];

export function telaMissao(C, raiz, id) {
  const mi = C.missoes[id];
  if (!mi || !liberada(C, id)) { if (mi) aindaFechada(); location.replace('#/'); return; }
  const mundo = C.mundos[mi.mundo - 1];
  const posNoMundo = mundo.missoes.indexOf(id) + 1;
  const reg = E.missao(id);
  const passos = ['abertura', ...mi.etapas.map((_, i) => i), 'transf', 'regra'];
  const total = passos.length;
  let passo = Math.min(reg.passo || 0, total - 1);
  const retomou = passo > 0;
  const ganhasAntes = idsGanhas(C, E.estado());
  let xpGanho = 0;
  const F = abrirFoco(raiz, {});
  const vivo = axolotlVivo({ classe: 'no-palco' });
  const reagir = tipo => vivo.reagir(tipo);
  const balao = h('div', { class: 'balao', role: 'status' });
  // ao lado: quem apresenta o caso, de corpo inteiro, flutuando; nas perguntas, as palavras do caso em etiquetas de vidro
  const quem = mi.quem === 'hana' ? 'hana' : 'teo';
  const figura = h('div', { class: `figura figura-${quem}`, 'aria-hidden': 'true' },
    h('img', quem === 'hana' ? { src: 'img/hana-corpo.webp', alt: '', width: 164, height: 240 } : { src: 'img/teo-corpo.webp', alt: '', width: 250, height: 80 }));
  const etiquetas = h('div', { class: 'etiquetas', role: 'region', tabindex: '0', 'aria-label': L('Palavras do caso', 'Words in this case') });
  const notaTermos = mostrar => {
    limpar(etiquetas);
    if (!mostrar || !(mi.termos || []).length) return;
    etiquetas.append(h('p', { class: 'nota-tit' }, L('Palavras do caso', 'Words in this case')),
      h('dl', { class: 'nota-termos' }, mi.termos.map(tm => h('div', { class: 'etiqueta' }, h('dt', {}, tx(tm.t)), h('dd', {}, rico(tm.d, 'span'))))));
  };
  const base = h('div', { class: 'lado-base' }, balao, vivo.el);
  F.lado.append(figura, etiquetas, base);
  // o laboratório avisa quando a rede termina de treinar: o Axolotl comemora ou pensa junto
  F.corpo.addEventListener('lab-treinou', e => {
    if (e.detail.ok) { dizer(L('A rede separou! Meta cumprida: aperte Verificar.', 'The network got it! Goal met: press Check.')); reagir('feliz'); }
    else { dizer(L('Ainda não chegou na meta. Olhe as curvas: qual ajuste muda isso?', 'Not at the goal yet. Look at the curves: which setting changes that?')); reagir('pensa'); }
  });
  ev('licao_inicio', { licao: id });

  const kicker = extra => h('p', { class: 'kicker' }, `${t('mundo', { n: mundo.numero })} · `, nomeCurto(mundo.nome), ` · ${posNoMundo}/${mundo.missoes.length}${extra ? ` · ${extra}` : ''}`);
  const dizer = (txt) => { limpar(balao).append(typeof txt === 'string' ? h('p', {}, txt) : rico(txt)); mostrarBalao(); };
  // no celular o Axolotl fica preso embaixo; ao rolar a página o balão recolhe para não cobrir o texto,
  // e volta quando ele tem algo novo a dizer (ou quando você toca nele)
  let rolagem = scrollY, rolandoSozinho = 0;
  // no celular o balão fica por cima da página: fala o tempo de ler e recolhe sozinho (tocar no Axolotl mostra de novo)
  const celular = matchMedia('(max-width: 760px)');
  let recolher = null;
  function mostrarBalao() {
    base.classList.remove('recolhido'); rolagem = scrollY;
    clearTimeout(recolher);
    if (!celular.matches) return;
    const letras = balao.textContent.length;
    recolher = setTimeout(() => base.classList.add('recolhido'), Math.min(14000, Math.max(4500, 1500 + letras * 55)));
  }
  balao.addEventListener('pointerdown', () => clearTimeout(recolher));
  const aoRolar = () => {
    if (!base.isConnected) { removeEventListener('scroll', aoRolar); return; }
    if (Date.now() < rolandoSozinho) { rolagem = scrollY; return; }   // a rolagem foi do próprio jogo, não sua
    if (Math.abs(scrollY - rolagem) > 60) base.classList.add('recolhido');
  };
  addEventListener('scroll', aoRolar, { passive: true });
  vivo.el.addEventListener('click', mostrarBalao);
  const botao = (rot, cls, fn, attrs = {}) => h('button', { type: 'button', class: `btn ${cls || ''}`, onclick: fn, ...attrs }, rot);

  function ir(n) {
    passo = n;
    E.salvarPasso(id, Math.min(passo, total - 1));
    F.progresso(passo / total);
    som.pagina();
    const p = passos[passo];
    if (p === 'abertura') return abertura();
    if (p === 'transf') return exercicio(mi.transf, true);
    if (p === 'regra') return regra();
    return exercicio(mi.etapas[p], false, p);
  }
  function focarTitulo() { const t1 = F.corpo.querySelector('h1'); if (t1) { t1.focus({ preventScroll: true }); scrollTo({ top: 0 }); } }

  function abertura() {
    notaTermos(false);
    limpar(F.corpo).append(
      kicker(mi.desafio ? t('desafioAto') : ''),
      h('h1', { tabindex: '-1' }, tx(mi.titulo)),
      fala(mi.quem || 'axolotl', rico(mi.abertura)),
      h('section', { class: 'ideia' }, h('h2', {}, t('ideia')), rico(mi.ideia)),
      mi.termos?.length ? h('section', { class: 'termos' }, h('h2', {}, t('termos')),
        h('dl', {}, mi.termos.map(x => h('div', { class: 'termo' }, h('dt', {}, tx(x.t)), h('dd', {}, rico(x.d, 'span')))))) : null);
    dizer(retomou && passo === 0 ? t('retomando') : L('Leia o caso com calma. Depois é com você.', 'Read the case calmly. Then it\'s your turn.'));
    limpar(F.botoes).append(botao(t('comecarMissao'), 'ouro', () => ir(1)));
    focarTitulo();
  }

  function exercicio(ex, transf, indice) {
    notaTermos(true);
    reagir(null);
    const x = montarExercicio(ex);
    const retorno = h('div', { class: 'retorno', hidden: true });
    let chutes = 0, pista = 0, demo = false, resolvido = false, certeza = null;
    const npistas = (ex.pistas || []).length;
    const certezaEl = (!transf && indice === 0) ? h('fieldset', { class: 'certeza' }, h('legend', {}, t('certeza')),
      ...[1, 2, 3].map(n => { const idc = `cz-${n}`; const r = h('input', { type: 'radio', name: 'certeza', id: idc, value: String(n), class: 'visualmente-oculto', onchange: () => { certeza = n; } }); return h('label', { for: idc, class: 'cz' }, r, h('span', {}, t(`certeza${n}`))); })) : null;
    limpar(F.corpo).append(
      transf ? h('p', { class: 'kicker' }, t('casoNovo')) : kicker(L(`passo\u00a0${indice + 1}\u00a0de\u00a0${mi.etapas.length}`, `step\u00a0${indice + 1}\u00a0of\u00a0${mi.etapas.length}`)),
      h('h1', { tabindex: '-1' }, tx(ex.enunciado)),
      transf ? h('p', { class: 'sub' }, t('casoNovoTx')) : null,
      ex.apoio ? rico(ex.apoio, 'p', { class: 'apoio' }) : null,
      (ex.contexto || []).map(contexto),
      x.el, certezaEl, retorno);
    dizer(ex.fala || (transf ? L('Caso novo. Mesma ideia, outro lugar.', 'New case. Same idea, different place.') : ex.tipo === 'lab' ? L('Mexa nos ajustes e treine a rede. Dá para treinar quantas vezes quiser.', 'Change the settings and train the network. You can train as many times as you like.') : L('Escolha com calma; dá para tentar de novo.', 'Take your time; you can try again.')));

    const bDica = botao(t('pedirDica'), 'couro', () => {
      if (pista < npistas) {
        pista++;
        dizer(ex.pistas[pista - 1]);
        bDica.textContent = pista < npistas ? `${t('pedirDica')} (${pista + 1}/${npistas + 1})` : t('exemplo');
        reagir('pensa');
      } else {
        demo = true;
        limpar(balao).append(h('p', { class: 'balao-tit' }, t('exemplo')), rico(ex.explica)); mostrarBalao();
        bDica.disabled = true;
      }
      anunciar(balao.textContent);
    });
    const bVer = botao(t('verificar'), 'ouro', conferir);
    limpar(F.botoes).append(bDica, bVer);
    focarTitulo();

    function conferir() {
      if (resolvido) return;
      const r = x.conferir();
      retorno.hidden = false;
      if (r.vazio) { limpar(retorno).append(h('p', { class: 'retorno-tit' }, r.vazio)); retorno.className = 'retorno aviso'; retorno.setAttribute('role', 'status'); anunciar(r.vazio); return; }
      const chave = `${id}.${transf ? 'T' : indice + 1}`;
      ev('resposta', { licao: id, exercicio: chave, acertou: !!r.ok, detalhe: r.detalhe });
      if (!transf && indice === 0 && certeza) E.registrarPrevisao(id, 0, { certeza, acertou: !!r.ok });
      if (r.ok) {
        resolvido = true;
        x.travar();
        // depois de acertar, a certeza fica marcada e travada; se a pessoa não escolheu, o bloco sai
        if (certezaEl) { if (certeza) certezaEl.querySelectorAll('input').forEach(i => { i.disabled = true; }); else certezaEl.hidden = true; }
        const primeira = transf ? !reg.transf : !reg.etapas[indice];
        E.registrarEtapa(id, indice, { pista, demo, transf, erro: chutes });
        if (primeira) { const g = (transf ? XP_TRANSF : XP_ETAPA) / (demo ? 2 : 1); xpGanho += g; E.ganharXp(g); }
        retorno.className = 'retorno ok'; retorno.setAttribute('role', 'status');
        limpar(retorno).append(h('p', { class: 'retorno-tit' }, t('certo')),
          certeza === 3 && !transf && indice === 0 ? h('p', { class: 'calibra' }, t('calibrou')) : null,
          r.porque ? rico(r.porque) : null, rico(ex.explica));
        dizer(ex.falaOk || L('Isso! A esfera acendeu.', 'Yes! The sphere lit up.'));
        reagir('feliz'); som.certo();
        limpar(F.botoes).append(botao(t('seguir'), 'ouro', () => ir(passo + 1)));
        F.botoes.querySelector('button').focus();
        mostrarRetorno(retorno);
        anunciar(`${t('certo')} ${retorno.textContent}`);
      } else {
        if (RESPOSTA.includes(ex.tipo)) chutes++;
        if (r.porque || r.msg) E.registrarErro(id, r.detalhe || '');
        retorno.className = 'retorno nao'; retorno.setAttribute('role', 'alert');
        limpar(retorno).append(h('p', { class: 'retorno-tit' }, r.quase ? t('quase') : t('ainda')),
          certeza === 3 && !transf && indice === 0 ? h('p', { class: 'calibra' }, t('surpresa')) : null,
          r.porque ? rico(r.porque) : null, r.msg ? h('p', {}, r.msg) : null,
          h('p', { class: 'small' }, L('Ajuste e verifique de novo, ou peça uma dica.', 'Adjust and check again, or get a hint.')));
        reagir('murcha'); som.erro();
        mostrarRetorno(retorno);
        if (!(pista === 0 && npistas)) dizer(L('Murchei um pouco… Releia o retorno e tente de novo.', 'I wilted a little… Read the feedback and try again.'));
        if (pista === 0 && npistas) dizer(ex.pistas[0]), pista = 1, bDica.textContent = pista < npistas ? `${t('pedirDica')} (${pista + 1}/${npistas + 1})` : t('exemplo');
      }
    }
  }

  // no celular, o retorno e o Axolotl ficam abaixo da pergunta: rola até eles, acima do piso de botões
  function mostrarRetorno(el) {
    rolandoSozinho = Date.now() + 900;
    el.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  function regra() {
    limpar(F.corpo).append(kicker(), h('h1', { tabindex: '-1' }, t('regraDiario')),
      h('div', { class: 'lamina-regra' }, h('p', { class: 'lr-tit' }, tx(mi.titulo)), rico(mi.regra, 'p', { class: 'lr-regra' })));
    dizer(L('Essa vai para o diário. Você vai precisar dela.', 'This one goes in the journal. You\'ll need it.'));
    reagir('feliz');
    limpar(F.botoes).append(botao(L('Anotar e concluir', 'Write it down and finish'), 'ouro', concluir));
    focarTitulo();
  }

  function concluir() {
    const primeira = !E.estado().missoes[id]?.concluida;
    E.concluirMissao(id);
    if (primeira) { xpGanho += XP_MISSAO; E.ganharXp(XP_MISSAO); }
    ev('licao_fim', { licao: id });
    F.progresso(1);
    som.fim();
    setTimeout(() => { if (F.corpo.isConnected && F.corpo.querySelector('.fim')) vozDoBicho(); }, 2100); // depois da música, o bicho comemora
    const d = dominio(C, id);
    const novas = novasDesde(C, E.estado(), ganhasAntes);
    const idx = C.ordem.indexOf(id);
    const prox = C.ordem[idx + 1];
    const projetoAberto = !prox && C.projeto;
    limpar(F.corpo).append(h('div', { class: 'fim' },
      h('p', { class: 'kicker' }, tx(mi.titulo)),
      h('h1', { tabindex: '-1' }, t('fimTitulo')),
      h('div', { class: 'selo-fim', 'aria-hidden': 'true' }, h('span', {}, '✓')),
      h('p', { class: 'fim-xp' }, xpGanho ? t('fimXp', { n: xpGanho }) : L('Sem XP novo: esta você já tinha feito.', 'No new XP: you had done this one before.')),
      h('p', { class: 'fim-nivel' }, t('fimNivel', { n: t(`nivel${d}`) })),
      h('p', { class: 'small' }, t(`nivelExp${d}`)),
      avisoNovas(novas)));
    dizer(L('Mais um neurônio aceso na rede.', 'One more neuron lit in the network.'));
    reagir('feliz');
    limpar(F.botoes).append(
      botao(t('paraEstante'), 'couro', () => { location.hash = '#/'; }),
      prox ? botao(t('proxima'), 'ouro', () => { location.hash = `#/missao/${prox}`; }) : projetoAberto ? botao(t('projeto'), 'ouro', () => { location.hash = '#/projeto'; }) : null);
    focarTitulo();
    anunciar(`${t('fimTitulo')}. ${xpGanho ? t('fimXp', { n: xpGanho }) : ''}`);
  }

  ir(passo);
}
