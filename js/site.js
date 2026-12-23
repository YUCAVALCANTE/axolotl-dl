// Site da ementa · idioma PT/EN, pausa das animações, mapa dos mundos, painel animado e revelação ao rolar.
// Mesmo código em todos os sites de ementa da Code Fauna; a identidade de cada jogo fica em css/tema.css.
(function () {
  'use strict';
  var raiz = document.documentElement;
  var CHAVE_IDIOMA = 'code-fauna-idioma';            // mesma chave do hub: a escolha vale para a coleção
  var CHAVE_MOV = 'code-fauna-ementa-movimento';
  function ler(k, p) { try { return localStorage.getItem(k) || p; } catch (e) { return p; } }
  function gravar(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  var sistema = window.matchMedia('(prefers-reduced-motion: reduce)');
  function parado() { return sistema.matches || raiz.dataset.movimento === 'parado'; }

  /* ---------- Idioma ---------- */
  var idioma = 'pt';
  function definirIdioma(l) {
    idioma = l === 'en' ? 'en' : 'pt';
    raiz.lang = idioma === 'en' ? 'en' : 'pt-BR';
    document.querySelectorAll('[data-pt]').forEach(function (el) { el.textContent = el.getAttribute('data-' + idioma); });
    document.querySelectorAll('[data-aria-pt]').forEach(function (el) { el.setAttribute('aria-label', el.getAttribute('data-aria-' + idioma)); });
    document.querySelectorAll('[data-alternar-lang]').forEach(function (b) {
    b.addEventListener('click', function () { definirIdioma(idioma === 'pt' ? 'en' : 'pt'); });
  });
  document.querySelectorAll('[data-set-lang]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.setLang === idioma)); });
    // botão único, como no jogo: mostra a outra língua
    document.querySelectorAll('[data-alternar-lang]').forEach(function (b) {
      b.textContent = idioma === 'pt' ? 'EN' : 'PT';
      b.setAttribute('aria-label', idioma === 'pt' ? 'EN · mudar para inglês' : 'PT · switch to Portuguese');
    });
    var t = document.body.getAttribute('data-titulo-' + idioma); if (t) document.title = t;
    gravar(CHAVE_IDIOMA, idioma);
  }
  document.querySelectorAll('[data-set-lang]').forEach(function (b) {
    b.addEventListener('click', function () { definirIdioma(b.dataset.setLang); });
  });

  /* ---------- Pausar animações ---------- */
  var bMov = document.querySelector('[data-ajuste="movimento"]');
  function aplicarMov(v) {
    if (v === 'parado') raiz.dataset.movimento = 'parado'; else delete raiz.dataset.movimento;
    if (bMov) bMov.setAttribute('aria-pressed', String(v === 'parado'));
    painel();
  }
  if (bMov) bMov.addEventListener('click', function () {
    var v = raiz.dataset.movimento === 'parado' ? 'normal' : 'parado';
    gravar(CHAVE_MOV, v); aplicarMov(v);
  });

  /* ---------- Ajustes: o mesmo botão de engrenagem do jogo abre o painel ---------- */
  var dlgAj = document.querySelector('.ajustes-dlg');
  var bAj = document.querySelector('[data-abrir-ajustes]');
  if (dlgAj && bAj && dlgAj.showModal) {
    bAj.addEventListener('click', function () { dlgAj.showModal(); });
    dlgAj.querySelector('[data-fechar-ajustes]').addEventListener('click', function () { dlgAj.close(); bAj.focus(); });
    dlgAj.addEventListener('click', function (ev) { if (ev.target === dlgAj) dlgAj.close(); });
  }

  /* ---------- Mapa da jornada: um mundo aberto por vez, o guia pula a cada troca ---------- */
  raiz.classList.add('js');
  var placa = document.getElementById('placa');
  var mapa = document.querySelector('[data-mapa]');
  var botoes = Array.prototype.slice.call(document.querySelectorAll('.no'));
  var dets = Array.prototype.slice.call(document.querySelectorAll('.m-det'));
  var balao = document.querySelector('[data-balao]');
  var estreito = window.matchMedia('(max-width: 880px)');
  var atual = 1;
  function abrir(n, foco) {
    n = Math.max(1, Math.min(dets.length, n)); atual = n;
    botoes.forEach(function (b) { b.setAttribute('aria-pressed', String(+b.dataset.mundo === n)); });
    dets.forEach(function (d) {
      var ativo = +d.dataset.mundo === n;
      d.hidden = !ativo;
      if (ativo && !parado()) { d.classList.remove('entra'); void d.offsetWidth; d.classList.add('entra'); }
    });
    if (balao) balao.textContent = (n < 10 ? '0' : '') + n;
    if (placa && !parado()) { placa.classList.remove('troca'); void placa.offsetWidth; placa.classList.add('troca'); }
    posicionar();
    if (foco && estreito.matches && placa) placa.scrollIntoView({ block: 'nearest', behavior: parado() ? 'auto' : 'smooth' });
  }
  function posicionar() {
    if (!placa || !mapa) return;
    if (estreito.matches) {
      var li = botoes[atual - 1] && botoes[atual - 1].parentNode;
      if (li && placa.parentNode !== li) li.appendChild(placa);
    } else if (placa.parentNode !== mapa) mapa.appendChild(placa);
  }
  botoes.forEach(function (b) { b.addEventListener('click', function () { abrir(+b.dataset.mundo, true); }); });
  document.querySelectorAll('[data-passo]').forEach(function (b) {
    b.addEventListener('click', function () { abrir(atual + (+b.dataset.passo)); var bt = botoes[atual - 1]; if (bt) bt.focus({ preventScroll: estreito.matches }); });
  });
  if (estreito.addEventListener) estreito.addEventListener('change', posicionar);
  if (dets.length) abrir(1);

  /* ---------- Painel animado do topo: as linhas aparecem uma a uma ---------- */
  var linhas = Array.prototype.slice.call(document.querySelectorAll('.w-linhas li'));
  var timer = null, passo = 0, MAX = 4;
  function painel() {
    clearTimeout(timer);
    if (!linhas.length) return;
    if (parado()) { linhas.forEach(function (li, i) { li.hidden = i >= MAX; li.classList.remove('entrando'); }); return; }
    linhas.forEach(function (li) { li.hidden = true; });
    passo = 0;
    (function proximo() {
      var visiveis = linhas.filter(function (li) { return !li.hidden; });
      if (visiveis.length >= MAX) visiveis[0].hidden = true;
      var li = linhas[passo % linhas.length];
      li.hidden = false; li.classList.remove('entrando'); void li.offsetWidth; li.classList.add('entrando');
      li.parentNode.appendChild(li);
      passo++;
      timer = setTimeout(proximo, passo < 3 ? 450 : 2100);
    })();
  }
  document.addEventListener('visibilitychange', function () { if (document.hidden) clearTimeout(timer); else painel(); });

  /* ---------- Revelar ao rolar ---------- */
  var alvos = document.querySelectorAll('.revela');
  if ('IntersectionObserver' in window && !parado()) {
    raiz.classList.add('com-revela');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('visivel'); io.unobserve(x.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.1 });
    alvos.forEach(function (el, i) { el.style.setProperty('--d', (i % 4) * 90 + 'ms'); io.observe(el); });
  }


  /* ---------- Rede no celular: corrente de fios em S entre esferas seguidas e, entre atos, pela borda de fora ---------- */
  function fiosCelular() {
    var palco = document.querySelector('.rede-palco');
    if (!palco) return;
    var velho = palco.querySelector('.fios-cel');
    if (velho) velho.remove();
    if (!window.matchMedia('(max-width: 560px)').matches) return;
    var base = palco.getBoundingClientRect(), NS = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'fios-cel'); svg.setAttribute('aria-hidden', 'true'); svg.setAttribute('focusable', 'false');
    var cores = { ciano: '#38f0dc', uv: '#a58bff', rosa: '#ff5fb0', ambar: '#ffc861' };
    var esf = Array.prototype.map.call(palco.querySelectorAll('.no-li'), function (li) {
      var r = li.querySelector('.no-esfera').getBoundingClientRect(), m = /cor-(\w+)/.exec(li.className);
      return { x: r.left - base.left + r.width / 2, y: r.top - base.top + r.height / 2, r: r.width / 2, ato: li.className, cor: cores[m ? m[1] : 'uv'] };
    });
    function fio(d, cor) { var p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); p.setAttribute('stroke', cor); svg.appendChild(p); }
    for (var i = 0; i + 1 < esf.length; i++) {
      var a = esf[i], b = esf[i + 1];
      if (a.cor === b.cor) {
        var sg = b.x > a.x ? 1 : -1, dx = (b.x - a.x) / 2;
        fio('M' + (a.x + sg * a.r) + ',' + a.y + ' C' + (a.x + dx) + ',' + a.y + ' ' + (b.x - dx) + ',' + b.y + ' ' + (b.x - sg * b.r) + ',' + b.y, a.cor);
      } else {
        // entre atos: sai do alto da esfera pelo lado de fora, desce longe dos nomes e entra pela lateral da seguinte
        var f = a.x < base.width / 2 ? -1 : 1, sx = a.x + f * a.r * 0.87, sy = a.y - a.r * 0.5;
        var lx = Math.min(Math.max(a.x + f * (a.r + 26), 30), base.width - 30);
        fio('M' + sx + ',' + sy + ' C' + lx + ',' + (sy - 6) + ' ' + lx + ',' + (a.y + 40) + ' ' + lx + ',' + ((a.y + b.y) / 2) +
          ' S' + (b.x + f * (b.r + 30)) + ',' + b.y + ' ' + (b.x + f * b.r) + ',' + b.y, b.cor);
      }
    }
    palco.insertBefore(svg, palco.firstChild);
  }
  fiosCelular();
  window.addEventListener('resize', function () { requestAnimationFrame(fiosCelular); });
  window.addEventListener('load', fiosCelular);

  /* ---------- Início ---------- */
  var pedido = new URLSearchParams(location.search).get('lang');
  definirIdioma(pedido || ler(CHAVE_IDIOMA, null) || ((navigator.language || 'pt').toLowerCase().indexOf('pt') === 0 ? 'pt' : 'en'));
  aplicarMov(ler(CHAVE_MOV, 'normal'));
  if (sistema.addEventListener) sistema.addEventListener('change', painel);
})();
