// Auditoria de acessibilidade do jogo: axe-core (WCAG 2.0, 2.1 e 2.2, A e AA, mais boas práticas) em todas as telas,
// no computador (1280 × 900), no iPhone 13 e em 320 px, em português e inglês; também confere rolagem lateral,
// alvos de toque de pelo menos 24 px, foco visível e o modo sem movimento. O jogo só entra com zero problemas.
// Uso: node testes/acessibilidade.mjs http://localhost:8765/
import fs from 'fs';
import { createRequire } from 'module';
import { C, OFICINAS, responder, botao, cdn } from './ajudante.mjs';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');

// progresso semeado: tudo concluído há dois dias (a revisão tem fichas e todas as telas abrem)
const dia = 86400000;
const SEMENTE = { v: 1, ajustes: { textoMaior: false, contraste: false, animacoes: null, sons: false, metricas: true }, licoes: {}, dias: [], meta: { porSemana: 3 },
  revisao: {}, revisoes: [], antesVisto: true, diagnostico: false, xp: 400,
  missoes: Object.fromEntries(C.ordem.map(id => [id, { etapas: { 0: { pista: 0, demo: false } }, transf: null, concluida: true, concluidaEm: Date.now() - 2 * dia, passo: 0, previsoes: {}, erros: [] }])) };

// uma missão por tipo de exercício, para auditar cada tela de pergunta
const alvos = [];
for (const tipo of ['escolha', 'multipla', 'classificar', 'ordenar', 'lab', 'numero']) {
  for (const id of C.ordem) {
    const k = C.missoes[id].etapas.findIndex(e => e.tipo === tipo);
    if (k >= 0) { alvos.push({ tipo, id, k }); break; }
  }
}

let problemas = 0;
async function auditar(p, nome) {
  await p.waitForTimeout(250);
  await p.addScriptTag({ content: AXE });
  const r = await p.evaluate(() => axe.run({ runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] }));
  const extra = await p.evaluate(() => {
    const out = [];
    if (document.documentElement.scrollWidth > innerWidth + 1) out.push(`rolagem lateral (${document.documentElement.scrollWidth}px)`);
    document.querySelectorAll('a, button, select, input:not(.visualmente-oculto), label.ficha, label.gaveta-op, label.regra, label.cz').forEach(el => {
      const q = el.getBoundingClientRect(), cs = getComputedStyle(el);
      if (!q.width || !q.height || cs.visibility === 'hidden' || el.closest('p, li.cap-tit, dd, .cert-verifique')) return;
      if (q.width < 24 || q.height < 24) out.push(`alvo pequeno (${Math.round(q.width)}×${Math.round(q.height)}): ${(el.textContent || el.getAttribute('aria-label') || el.className).trim().slice(0, 40)}`);
    });
    return out;
  });
  for (const v of r.violations) { problemas++; console.log(`✗ ${nome}: ${v.id} (${v.impact}) → ${v.nodes.slice(0, 3).map(n => n.target.join(' ')).join(' | ')}`); }
  for (const x of extra) { problemas++; console.log(`✗ ${nome}: ${x}`); }
  if (!r.violations.length && !extra.length) console.log(`✓ ${nome}`);
}

// ---------- a bancada do maçarico (nível avançado) ----------
// sem = o Python fora do ar; as outras telas de código usam o Python de verdade, só em português
async function bancada(b, disp, lang, n) {
  const T = (pt, en) => (lang === 'en' ? en : pt), tx = o => (typeof o === 'string' ? o : o[lang]);
  const abrir = async (missoes, avancado, { cair = false } = {}) => {
    const ctx = await b.newContext({ ...disp, bypassCSP: true, locale: lang === 'pt' ? 'pt-BR' : 'en-GB', reducedMotion: lang === 'pt' ? 'reduce' : 'no-preference' });
    await cdn(ctx, { cair });
    await ctx.addInitScript(([s, l]) => { localStorage.setItem('axolotl-dl:v1', s); localStorage.setItem('code-fauna-idioma', l); }, [JSON.stringify({ ...SEMENTE, missoes: Object.fromEntries(Object.entries(SEMENTE.missoes).slice(0, missoes)), avancado }), lang]);
    const p = await ctx.newPage(); let vez = 0;
    return { ctx, p, ir: async h => { await p.goto(`${BASE}?b=${++vez}${h}`); await p.locator('main h1, .foco-corpo h1').first().waitFor(); } };
  };
  const pronta = { etapas: { 0: { pista: 0, demo: false } }, passo: 0, concluida: true, concluidaEm: 1 };
  const parada = passo => ({ etapas: {}, passo, concluida: false });
  const shape = OFICINAS.find(o => o.id === 'shape'), cod = shape.etapas.findIndex(e => e.tipo === 'codigo'), ex = shape.etapas[cod];
  // as etapas sem código que as oficinas usam, uma de cada tipo
  const tipos = [...new Set(OFICINAS.flatMap(o => o.etapas.map(e => e.tipo)))].filter(t => t !== 'codigo').map(t => { const o = OFICINAS.find(x => x.etapas.some(e => e.tipo === t)); return [t, o, o.etapas.findIndex(e => e.tipo === t)]; });
  const visor = OFICINAS.find(o => o.id === 'mlp'), vk = visor.etapas.length - 1;

  let t = await abrir(0, {});
  await t.ir('#/'); await auditar(t.p, n('início sem progresso, com a entrada da bancada'));
  await t.ctx.close();
  t = await abrir(9, { shape: pronta });
  await t.ir('#/oficina'); await auditar(t.p, n('bancada com peças guardadas'));
  await t.ctx.close();
  t = await abrir(34, { shape: pronta, autograd: pronta, gpt: parada(3) });
  await t.ir('#/oficina'); await auditar(t.p, n('bancada'));
  await t.ir('#/mundo/14'); await auditar(t.p, n('mundo com peça da bancada'));
  await t.ir('#/conquistas'); await auditar(t.p, n('contas do maçarico'));
  for (const id of ['shape', 'gpt', 'projeto']) { await t.ir(`#/oficina/${id}`); await auditar(t.p, n(`peça na mão (${id})`)); }
  await t.ctx.close();
  for (const [tipo, o, k] of tipos) {
    t = await abrir(34, { [o.id]: parada(k + 1) });
    await t.ir(`#/oficina/${o.id}`); await auditar(t.p, n(`oficina, pergunta (${tipo})`));
    await responder(t.p, o.etapas[k], true, lang); await botao(t.p, T('Verificar', 'Check')).click(); await t.p.locator('.retorno.ok').waitFor(); await auditar(t.p, n(`oficina, acerto (${tipo})`));
    await t.ctx.close();
  }
  t = await abrir(34, { shape: parada(cod + 1) }, { cair: true });
  await t.ir('#/oficina/shape'); await t.p.locator('.ed-area').waitFor(); await auditar(t.p, n('oficina, código'));
  await botao(t.p, T('Rodar o código', 'Run the code')).click();
  const ver = t.p.getByRole('button', { name: T('Ver a solução e seguir', 'See the solution and go on') });
  await ver.waitFor({ timeout: 30000 }); await auditar(t.p, n('oficina, sem o Python'));
  await ver.click(); await t.p.locator('.solucao').waitFor(); await auditar(t.p, n('oficina, solução comentada'));
  await t.ctx.close();
  if (lang !== 'pt') return;
  const rodar = async codigo => { if (codigo != null) await t.p.locator('.ed-area').fill(codigo); await botao(t.p, 'Rodar o código').click(); await t.p.locator('.retorno:not([hidden])').waitFor({ timeout: 90000 }); };
  t = await abrir(34, { shape: parada(cod + 1) });
  await t.ir('#/oficina/shape'); await t.p.locator('.ed-area').waitFor();
  await rodar('print("a" * 400)\n1 / 0\n'); await auditar(t.p, n('oficina, erro do Python'));
  await rodar(tx(ex.solucao)); await auditar(t.p, n('oficina, código certo'));
  await t.ctx.close();
  t = await abrir(34, { mlp: parada(vk + 1) });
  await t.ir('#/oficina/mlp'); await t.p.locator('.ed-area').waitFor();
  await rodar(tx(visor.etapas[vk].solucao)); await t.p.locator('.visor-numeros summary').first().click(); await auditar(t.p, n('oficina, gráfico e números'));
  await botao(t.p, 'Seguir').click(); await t.p.locator('.lamina-regra').waitFor(); await auditar(t.p, n('oficina, peça pronta'));
  await t.ctx.close();
}

const b = await chromium.launch();
const telas = [['computador', { viewport: { width: 1280, height: 900 } }], ['iPhone 13', devices['iPhone 13']], ['320 px', { viewport: { width: 320, height: 640 } }]];
for (const [rot, disp] of telas) {
  for (const lang of ['pt', 'en']) {
    const ctx = await b.newContext({ ...disp, bypassCSP: true, locale: lang === 'pt' ? 'pt-BR' : 'en-GB', reducedMotion: lang === 'pt' ? 'reduce' : 'no-preference' });
    // a 404 usa caminhos absolutos (/axolotl-dl/...), como no GitHub Pages; aqui o servidor serve o repositório na raiz
    await ctx.route(/\/axolotl-dl\//, r => r.continue({ url: r.request().url().replace('/axolotl-dl/', '/') }));
    const p = await ctx.newPage();
    await p.addInitScript(([s, l]) => { if (!localStorage.getItem('axolotl-dl:v1')) { localStorage.setItem('axolotl-dl:v1', s); localStorage.setItem('code-fauna-idioma', l); } }, [JSON.stringify(SEMENTE), lang]);
    const n = t => `${rot} ${lang} · ${t}`;
    let vez = 0;
    const ir = async hash => { const m = hash.match(/missao\/(\w+)/); if (m) await p.evaluate(id => { const e = JSON.parse(localStorage.getItem('axolotl-dl:v1')); if (e?.missoes?.[id]) { e.missoes[id].passo = 0; localStorage.setItem('axolotl-dl:v1', JSON.stringify(e)); } }, m[1]).catch(() => {}); await p.goto(`${BASE}?a=${++vez}${hash}`); await p.locator('main h1, .foco-corpo h1').first().waitFor(); };
    await ir('#/'); await auditar(p, n('início'));
    await p.locator('.topo-acoes .botao-icone').nth(1).click(); await p.locator('dialog.ajustes').waitFor(); await auditar(p, n('ajustes')); await p.keyboard.press('Escape');
    await ir('#/mundo/7'); await auditar(p, n('volume aberto'));
    await ir('#/diario'); await auditar(p, n('diário'));
    await ir('#/conquistas'); await auditar(p, n('selos'));
    await ir('#/certificado'); await auditar(p, n('certificado'));
    await ir('#/revisao'); await auditar(p, n('revisão'));
    await ir('#/diagnostico'); await auditar(p, n('já sei um pouco'));
    await ir('#/projeto'); await auditar(p, n('projeto final'));
    if (lang === 'pt') {
      // páginas estáticas: ementa, aulas e 404 (leitura sem JavaScript, SEO)
      for (const [cam, nome] of [['ementa/', 'ementa'], ['aulas/', 'índice das aulas'], ['aulas/01/', 'aula do mundo 1'], ['aulas/10/', 'aula do mundo 10'], ['404.html', 'página 404']]) {
        await p.goto(BASE + cam); await p.locator('h1').first().waitFor(); await auditar(p, n(nome));
      }
      await ir('#/missao/m01a'); await auditar(p, n('abertura da missão'));
      for (const a of alvos) {
        const mi = C.missoes[a.id];
        await ir(`#/missao/${a.id}`);
        await p.locator('.piso-botoes .btn').last().click();
        for (let k = 0; k < a.k; k++) { await responder(p, mi.etapas[k]); await botao(p, 'Verificar').click(); await p.locator('.retorno.ok').waitFor({ timeout: 4000 }).catch(() => { throw new Error(`${a.id} etapa ${k + 1}`); }); await botao(p, 'Seguir').click(); }
        await auditar(p, n(`pergunta (${a.tipo})`));
        await botao(p, 'Verificar').click(); await auditar(p, n(`aviso (${a.tipo})`));
        await botao(p, 'Pedir dica').click();
        await responder(p, mi.etapas[a.k]); await botao(p, 'Verificar').click(); await p.locator('.retorno.ok').waitFor();
        await auditar(p, n(`acerto (${a.tipo})`));
      }
      // erro, regra para o diário e fim
      await ir('#/missao/m01a'); await p.locator('.piso-botoes .btn').last().click();
      await responder(p, C.missoes.m01a.etapas[0], false); await botao(p, 'Verificar').click(); await auditar(p, n('erro'));
    }
    await ctx.close();
    await bancada(b, disp, lang, n);
  }
}
await b.close();
console.log(problemas ? `\n${problemas} problema(s).` : '\nNenhum problema encontrado.');
process.exit(problemas ? 1 : 0);
