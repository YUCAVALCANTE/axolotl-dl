// Nível avançado (a bancada do maçarico) no Chromium, com o Python de verdade (Pyodide + NumPy) rodando no navegador:
// 1) quem já concluiu o curso antes das oficinas não perde nada, e quem está no meio segue igual;
// 2) cada oficina é jogada do guia à regra com a solução oficial, e o tempo de cada etapa de código é medido;
// 3) lacuna, erro de escrita, resposta errada típica e laço infinito têm mensagem própria;
// 4) sem o Python (CDN fora do ar) dá para ler a solução e seguir; sem o índice, o curso abre do mesmo jeito.
// Uso: node testes/bancada.mjs http://localhost:8765/   (servidor na raiz do repositório)
//   OFICINAS=shape,gpt joga só essas · LINGUA=en joga em inglês · PYODIDE=/pasta usa uma cópia local · CPU=4 simula um aparelho 4 vezes mais lento
import { createRequire } from 'module';
import { C, OFICINAS, responder, botao, cdn } from './ajudante.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const LG = process.env.LINGUA === 'en' ? 'en' : 'pt', T = (pt, en) => (LG === 'en' ? en : pt);
const QUAIS = process.env.OFICINAS ? process.env.OFICINAS.split(',') : OFICINAS.map(o => o.id);
const LIMITE = 12; // num computador, para sobrar folga até os 40 s em que o jogo interrompe (js/jogo/python.js)
let falhas = 0, oks = 0;
const ok = (c, m) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', m); } };
const erros = [];
const b = await chromium.launch();
const DIA = 86400000;

// estados como os que já existem nos aparelhos: sem o campo "avancado"
const feita = () => ({ etapas: { 0: { pista: 0, demo: false } }, transf: { pista: 0, demo: false }, concluida: true, concluidaEm: Date.now() - 9 * DIA, passo: 0, previsoes: {}, erros: [] });
const antigo = (n, projeto) => ({ v: 1, ajustes: { textoMaior: false, contraste: false, animacoes: false, sons: false, metricas: false }, licoes: {}, dias: [], meta: { porSemana: 3 }, revisao: {}, revisoes: [], antesVisto: true, diagnostico: false, xp: 900,
  missoes: { ...Object.fromEntries(C.ordem.slice(0, n).map(id => [id, feita()])), ...(projeto ? { 'projeto-final': { concluida: true, nota: 95, concluidaEm: Date.now() - 8 * DIA } } : {}) } });

async function abrir(estado, { cair = false, celular = false, semIndice = false } = {}) {
  const ctx = await b.newContext({ viewport: celular ? { width: 390, height: 844 } : { width: 1280, height: 900 }, locale: LG === 'en' ? 'en-GB' : 'pt-BR' });
  await cdn(ctx, { cair });
  if (semIndice) await ctx.route('**/oficinas/indice.json*', r => r.abort());
  await ctx.addInitScript(([s, l]) => { if (s && !localStorage.getItem('axolotl-dl:v1')) localStorage.setItem('axolotl-dl:v1', s); localStorage.setItem('code-fauna-idioma', l); }, [estado && JSON.stringify(estado), LG]);
  const p = await ctx.newPage();
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|ERR_|goatcounter/.test(m.text())) erros.push(m.text()); });
  return p;
}
const ler = p => p.evaluate(() => JSON.parse(localStorage.getItem('axolotl-dl:v1')));
const ir = async (p, h) => { await p.goto(`${BASE}?lang=${LG}#/`); await p.goto(`${BASE}?lang=${LG}&t=${Math.random()}${h}`); await p.locator('main h1, .foco-corpo h1').first().waitFor(); };

// ---------- 1) quem já tinha progresso ----------
{
  const p = await abrir(antigo(34, true));
  await ir(p, '#/');
  ok(await p.locator('.neuronio.completo[data-mundo]').count() === 17, 'concluído antes: os 17 neurônios continuam acesos');
  ok(await p.locator('.neuronio.travado').count() === 0, 'concluído antes: nada voltou a trancar');
  await ir(p, '#/certificado');
  ok((await p.locator('.cert-texto').textContent()).includes('34'), 'concluído antes: o certificado continua');
  await ir(p, '#/conquistas');
  ok(await p.locator('.selos').first().locator('li').count() === 10, 'as 10 contas de antes continuam no mesmo fio');
  ok(await p.locator('.selos').first().locator('li.ganho').count() >= 6, 'concluído antes: as contas ganhas continuam ganhas');
  await ir(p, '#/oficina');
  await p.locator('.peca a').nth(OFICINAS.length - 1).waitFor({ timeout: 5000 }).catch(() => {});
  ok(await p.locator('.peca a').count() === OFICINAS.length, `quem concluiu o curso tem as ${OFICINAS.length} peças abertas`);
  const st = await ler(p);
  ok(Object.keys(st.missoes).length === 35 && st.missoes['projeto-final'].nota === 95, 'abrir a bancada não mexe nas missões nem no projeto');
  await p.context().close();

  const m = await abrir(antigo(9));   // até a primeira missão do mundo 5
  await ir(m, '#/');
  ok(await m.locator('.neuronio.travado[data-mundo]').count() === 12, 'no meio: os mesmos mundos trancados de antes');
  ok(await m.locator('.porta-oficina').count() === 1, 'no meio: a entrada da bancada aparece no início');
  await ir(m, '#/oficina');
  const abertas = await m.locator('.peca:has(a)').evaluateAll(x => x.map(e => e.dataset.oficina));
  ok(abertas.join() === 'shape,entropia', `no meio: só abrem as peças dos mundos concluídos (${abertas})`);
  ok(/mundo 5|world 5/.test(await m.locator('[data-oficina="autograd"]').textContent()), 'a peça guardada diz o que falta');
  await m.goto(`${BASE}#/oficina/gpt`); await m.waitForFunction(() => location.hash === '#/oficina');
  ok(true, 'o endereço de uma peça guardada volta para a bancada');
  await ir(m, `#/missao/${C.ordem[9]}`);
  ok(await m.locator('.foco-corpo h1').count() === 1, 'no meio: a próxima missão abre normalmente');
  await m.context().close();

  const z = await abrir(null);
  await ir(z, '#/');
  ok(/mundo 1|world 1/.test(await z.locator('.porta-oficina').textContent()), 'no começo: a entrada diz quando a primeira peça abre');
  await z.context().close();

  const s = await abrir(antigo(34, true), { semIndice: true });
  await ir(s, '#/');
  ok(await s.locator('.neuronio.completo[data-mundo]').count() === 17, 'sem o índice das oficinas, o curso abre do mesmo jeito');
  await s.context().close();
}

// quem terminou as 14 peças da primeira fornada continua com a conta "Nível avançado" depois que as 7 novas chegaram
{
  const NOVAS = ['arquiteturas', 'transferencia', 'autoencoder', 'autoencoder2', 'mama', 'churn', 'intrusao'];
  const st = antigo(34, true);
  st.avancado = Object.fromEntries(OFICINAS.filter(o => !NOVAS.includes(o.id)).map(o => [o.id, { etapas: {}, passo: o.etapas.length, concluida: true }]));
  const q = await abrir(st);
  await ir(q, '#/conquistas');
  const fio = q.locator('.selos').nth(1).locator('li');
  ok(await fio.filter({ hasText: T('Nível avançado', 'Advanced level') }).first().getAttribute('class') === 'ganho', 'as 14 primeiras peças continuam valendo a conta "Nível avançado"');
  ok(await fio.filter({ hasText: T('Segunda fornada', 'Second batch') }).first().getAttribute('class') !== 'ganho', 'a conta das 7 peças novas só acende com elas');
  await q.context().close();
}

// ---------- 2) cada oficina, com o Python de verdade ----------
const p = await abrir(antigo(34, true));
if (process.env.CPU) await (await p.context().newCDPSession(p)).send('Emulation.setCPUThrottlingRate', { rate: +process.env.CPU });
const rodarCodigo = async (pg, codigo, limite = 90000) => {
  if (codigo != null) await pg.locator('.ed-area').fill(codigo);
  await pg.evaluate(() => { const e = document.querySelector('.py-estado'); window.__t = 0; new MutationObserver(() => { if (/Rodando|Running/.test(e.textContent)) window.__t = performance.now(); else if (window.__t > 0 && !e.textContent) { window.__d = performance.now() - window.__t; window.__t = 0; } }).observe(e, { childList: true, characterData: true, subtree: true }); });
  await botao(pg, T('Rodar o código', 'Run the code')).click();
  await pg.locator('.retorno:not([hidden])').waitFor({ timeout: limite });
  return { ok: await pg.locator('.retorno.ok').count() === 1, txt: await pg.locator('.retorno').textContent(), seg: await pg.evaluate(() => (window.__d || 0) / 1000) };
};
const tempos = [];
for (const O of OFICINAS.filter(o => QUAIS.includes(o.id))) {
  await ir(p, `#/oficina/${O.id}`);
  await botao(p, T('Acender o maçarico', 'Light the torch')).click();
  for (const [i, ex] of O.etapas.entries()) {
    const nome = `${O.id}.${i + 1}`;
    await p.locator('.foco-corpo .kicker', { hasText: `${i + 1}` }).waitFor();
    if (ex.tipo === 'codigo') {
      const r = await rodarCodigo(p, ex.solucao[LG]);
      tempos.push([nome, r.seg]);
      ok(r.ok, `${nome}: a solução oficial não passa no navegador: ${r.txt}`);
      ok(process.env.CPU || r.seg < LIMITE, `${nome}: ${r.seg.toFixed(1)} s é demais (limite ${LIMITE} s num computador)`);
      if (!r.ok) break;
      if (ex.visor || /plotar|imagem|fronteira/.test(ex.solucao.pt)) ok(await p.locator('.visor svg, .visor canvas').count() > 0, `${nome}: o visor desenhou`);
    } else {
      await responder(p, ex, true, LG);
      await botao(p, T('Verificar', 'Check')).click();
      await p.locator('.retorno.ok').waitFor({ timeout: 5000 }).catch(async () => ok(false, `${nome} (${ex.tipo}): ${await p.locator('.retorno').textContent()}`));
    }
    await botao(p, T('Seguir', 'Continue')).click();
  }
  await p.locator('.lamina-regra').waitFor({ timeout: 5000 }).then(() => ok(true, ''), () => ok(false, `${O.id}: não chegou à regra`));
}
{
  const st = await ler(p);
  ok(QUAIS.every(id => st.avancado?.[id]?.concluida), 'as peças feitas ficam em "avancado"');
  ok(Object.keys(st.missoes).length === 35, 'as oficinas não entram em "missoes", que o certificado conta');
  await ir(p, '#/oficina');
  ok(await p.locator('.peca.pronta').count() === QUAIS.length, 'as peças prontas acendem na bancada');
  if (QUAIS.length === OFICINAS.length) { await ir(p, '#/conquistas'); ok(await p.locator('.selos').nth(1).locator('li.ganho').count() === 4, 'o fio do nível avançado acende inteiro (as 4 contas)'); }
}
await p.context().close();
if (tempos.length) {
  const ordem = [...tempos].sort((a, c) => c[1] - a[1]);
  console.log(`tempo no navegador (Pyodide): soma ${tempos.reduce((s, t) => s + t[1], 0).toFixed(0)} s em ${tempos.length} etapas; mais lentas: ${ordem.slice(0, 8).map(([n, s]) => `${n} ${s.toFixed(1)} s`).join(', ')}`);
}

// ---------- 3) os erros de quem está aprendendo, no celular ----------
{
  const q = await abrir(antigo(34, true), { celular: true });
  const O = OFICINAS.find(o => o.id === 'shape'), i = O.etapas.findIndex(e => e.tipo === 'codigo'), ex = O.etapas[i], sol = ex.solucao[LG];
  await ir(q, '#/oficina/shape');
  await botao(q, T('Acender o maçarico', 'Light the torch')).click();
  for (let k = 0; k < i; k++) { await responder(q, O.etapas[k], true, LG); await botao(q, T('Verificar', 'Check')).click(); await botao(q, T('Seguir', 'Continue')).click(); }
  await q.locator('.ed-area').waitFor();
  let r = await rodarCodigo(q, null);
  ok(!r.ok && r.txt.includes(T('lacuna', 'blank')), `lacuna vazia tem mensagem própria: ${r.txt}`);
  r = await rodarCodigo(q, sol.replace('def standardize(X):', 'def standardize(X)'));
  ok(!r.ok && /linha 1|line 1/.test(r.txt), `erro de escrita aponta a linha: ${r.txt}`);
  r = await rodarCodigo(q, sol.replace('X.mean(axis=0)', 'X.mean(axis=1, keepdims=True)'));
  ok(!r.ok && r.txt.includes(T('por sensor', 'per sensor')), `eixo trocado recebe o retorno daquele engano: ${r.txt}`);
  r = await rodarCodigo(q, 'while True:\n    pass\n');
  ok(!r.ok && r.txt.includes('40'), `laço infinito é interrompido: ${r.txt}`);
  await q.locator('.ed-area').fill('while True:\n    pass\n'); await botao(q, T('Rodar o código', 'Run the code')).click();
  await q.locator('.py-espera button').click({ timeout: 60000 });
  await q.locator('.retorno:not([hidden])', { hasText: T('Você parou', 'You stopped') }).waitFor({ timeout: 5000 }).then(() => ok(true, ''), () => ok(false, 'o botão de parar interrompe o código'));
  ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'editor no celular sem rolagem lateral');
  r = await rodarCodigo(q, 'while True:\n    print("oi")\n');
  ok(!r.ok && r.txt.includes('print') && r.seg < 20, `print sem fim é interrompido logo, com mensagem própria (${r.seg.toFixed(1)} s): ${r.txt}`);
  await q.locator('.ed-area').click();
  ok(!(await q.locator('.lado-base').isVisible()), 'no celular, a fala do Axolotl sai da frente enquanto se escreve');
  await botao(q, T('Pedir dica', 'Get a hint')).click();
  ok(await q.locator('.lado-base .balao').isVisible(), 'pedir dica traz a fala de volta');
  ok(await q.evaluate(() => { const y = s => document.querySelector(s).getBoundingClientRect(); return y('.editor').bottom <= y('.saida').top && y('.saida').bottom <= y('.retorno').top; }), 'no celular, a ordem é editor, saída e retorno');
  r = await rodarCodigo(q, sol);
  ok(r.ok, `depois do laço infinito o Python abre de novo e a solução passa: ${r.txt}`);
  // sair no meio e voltar: a etapa e o rascunho continuam
  await botao(q, T('Seguir', 'Continue')).click();
  await ir(q, '#/oficina/shape');
  ok((await q.locator('.foco-corpo .kicker').textContent()).includes(`${i + 2}`), 'voltar à peça retoma a etapa em que parou');
  ok((await ler(q)).avancado.shape.concluida === false, 'peça pela metade não conta como pronta');
  await q.context().close();
}

// ---------- no computador: a saída fica ao lado do editor, à vista, e o código cabe na largura ----------
for (const [w, alt] of [[1440, 900], [1280, 720]]) {
  const O = OFICINAS.find(o => o.id === 'gpt'), st = antigo(34, true);
  st.avancado = { gpt: { etapas: { 0: { pista: 0, demo: false }, 1: { pista: 0, demo: false }, 2: { pista: 0, demo: false } }, passo: 4, concluida: false } };
  const q = await abrir(st);
  await q.setViewportSize({ width: w, height: alt });
  await ir(q, '#/oficina/gpt');
  if (w === 1440) ok(!(await q.locator('.ed-pilha').evaluate(e => e.classList.contains('tem-mais'))), 'computador: o código cabe na largura do editor');
  const r = await rodarCodigo(q, O.etapas[3].solucao[LG]);
  await q.waitForTimeout(900);
  const m = await q.evaluate(() => { const c = s => { const { left, right, top, bottom } = document.querySelector(s).getBoundingClientRect(); return { left, right, top, bottom }; }; return { ed: c('.editor'), sd: c('.saida'), alto: innerHeight, piso: c('.piso-botoes').top }; });
  ok(r.ok && m.sd.left >= m.ed.right && m.sd.top >= 0 && m.sd.top < m.alto / 2, `computador ${w}: depois de rodar, a saída está à vista ao lado do editor (${JSON.stringify(m)})`);
  await q.context().close();
}

// ---------- 4) sem o Python ----------
{
  const q = await abrir(antigo(34, true), { cair: true });
  await ir(q, '#/oficina/autograd');
  await botao(q, T('Acender o maçarico', 'Light the torch')).click();
  await responder(q, OFICINAS.find(o => o.id === 'autograd').etapas[0], true, LG); await botao(q, T('Verificar', 'Check')).click(); await botao(q, T('Seguir', 'Continue')).click();
  await q.locator('.ed-area').waitFor();
  await botao(q, T('Rodar o código', 'Run the code')).click();
  await q.getByRole('button', { name: T('Ver a solução e seguir', 'See the solution and go on') }).click({ timeout: 30000 });
  ok(await q.locator('.solucao').count() === 1, 'sem o Python, a solução comentada aparece');
  await botao(q, T('Seguir', 'Continue')).click();
  ok((await ler(q)).avancado.autograd.etapas[1].demo === true, 'a etapa vista sem o Python fica marcada para refazer');
  await q.context().close();
}

ok(!erros.length, 'sem erros de JavaScript: ' + erros.join(' | '));
await b.close();
console.log(`bancada: ${oks} verificações certas, ${falhas} falhas`);
process.exit(falhas ? 1 : 0);
