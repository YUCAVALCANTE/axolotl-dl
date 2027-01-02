// Cuidados que o teste de quem só acerta não pega: duplo clique, progresso que não está sendo guardado, missão ainda fechada, laço infinito no Python e marca máxima sem chute.
// Uso: node testes/cuidados.mjs http://localhost:8765/   (servidor na raiz do repositório)
import { createRequire } from 'module';
import { C, responder } from './ajudante.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const CHAVE = 'axolotl-dl:v1'; // js/jogo/estado.js
let falhas = 0, oks = 0, n = 0;
const ok = (c, m) => { if (c) oks++; else { falhas++; console.log('  FALHOU:', m); } };
const b = await chromium.launch();
const feita = passo => ({ etapas: {}, transf: null, concluida: true, concluidaEm: Date.now(), passo, previsoes: {}, erros: [] });
async function pagina(h = '', antes, missoes, ate) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR', reducedMotion: 'reduce', serviceWorkers: 'block' });
  if (missoes) { const todas = {}; for (const i of C.ordem) { if (i === ate) break; todas[i] = feita(0); } await ctx.addInitScript(([c, m]) => { if (!localStorage.getItem(c)) localStorage.setItem(c, JSON.stringify({ v: 1, xp: 9, missoes: m })); }, [CHAVE, { ...todas, ...missoes }]); }
  const p = await ctx.newPage(); p.setDefaultTimeout(10000); p.on('pageerror', e => ok(false, `erro na página: ${e.message}`));
  if (antes) await p.addInitScript(antes);
  await p.goto(`${BASE}?n=${n++}${h}`); await p.waitForFunction(() => document.body.innerText.length > 80 && performance.getEntriesByType('resource').some(e => e.name.includes('js/jogo/cuidados.js') && e.responseEnd)); await p.waitForLoadState('networkidle').catch(() => {}); await p.waitForTimeout(400);
  return p;
}
const meio = async (p, s) => { const q = await p.locator(s).first().boundingBox(); return [q.x + q.width / 2, q.y + q.height / 2]; };
// há na tela, à vista, um texto que casa com o padrão?
const ve = (p, re) => p.waitForFunction(s => [...document.querySelectorAll('[role=region] p, [role=alert], [role=status], p')].some(e => { const q = e.getBoundingClientRect(); return q.width > 60 && q.height > 10 && new RegExp(s).test(e.textContent); }), re.source, { timeout: 4000 }).then(() => true, () => false);
const casos = {
  // o botão que nasce no lugar do outro não recebe o segundo clique; no mesmo botão, dois cliques continuam valendo dois
  async duploClique() {
    const p = await pagina();
    await p.evaluate(() => {
      window.passos = []; window.somas = 0;
      const a = document.createElement('button'), m = document.createElement('button');
      a.id = 'cd-a'; a.textContent = 'Verificar'; m.id = 'cd-m'; m.textContent = '+';
      a.onclick = () => { passos.push(a.textContent); const s = document.createElement('button'); s.id = 'cd-s'; s.textContent = 'Seguir'; s.style.cssText = a.style.cssText; s.onclick = () => passos.push('Seguir'); a.replaceWith(s); s.focus(); };
      m.onclick = () => { somas++; };
      a.style.cssText = 'position:fixed;left:40%;top:40%;width:200px;height:60px;z-index:99999'; m.style.cssText = 'position:fixed;left:40%;top:60%;width:200px;height:60px;z-index:99999';
      document.body.append(a, m);
    });
    const passos = () => p.evaluate(() => passos.join('>'));
    await p.mouse.dblclick(...await meio(p, '#cd-a'));
    ok(await passos() === 'Verificar', `duplo clique em Verificar não aciona o Seguir (${await passos()})`);
    await p.waitForTimeout(600); await p.locator('#cd-s').focus();
    for (let i = 0; i < 4; i++) await p.keyboard.down('Enter');
    await p.keyboard.up('Enter');
    ok(await passos() === 'Verificar>Seguir', `Enter segurado vale uma vez só (${await passos()})`);
    await p.mouse.dblclick(...await meio(p, '#cd-m'));
    ok(await p.evaluate(() => somas) === 2, 'dois cliques rápidos no mesmo botão continuam valendo dois');
  },
  async semGuardar() {
    const p = await pagina();
    await p.evaluate(async () => { const E = await import('./js/jogo/estado.js'); Storage.prototype.setItem = () => { throw new DOMException('cheio', 'QuotaExceededError'); }; E.ajustar('provaDeEspaco', 1); });
    ok(await ve(p, /não (está|deixa) guard/), 'navegador cheio no meio do jogo: o aviso aparece na hora');
  },
  async aindaFechada() {
    for (const h of ["#/missao/m17b", "#/mundo/5"]) { const p = await pagina(h); ok(await ve(p, /abre quando|ainda está (fechada|bloqueada)|conclua a anterior|[Cc]onclu/), `${h} fechado: a pessoa volta ao mapa sabendo por quê`); }
  },
  // o Python de mentira trava em "laco" como o de verdade trava em "while True" (e o tempo máximo corre depressa)
  async laco() {
    const p = await pagina('', () => {
      const st = window.setTimeout; window.setTimeout = (f, t, ...a) => st(f, t >= 8000 ? 400 : t, ...a);
      window.Worker = class {
        fila = []; preso = false;
        postMessage(m) { this.fila.push(m); st(() => this.anda(), 10); }
        anda() {
          if (this.preso || this.morto) return;
          const m = this.fila.shift(); if (!m) return;
          if (m.tipo === 'rodar') this.onmessage({ data: { id: m.id, fase: 'rodando' } });
          if (m.pedido?.codigo === 'laco') { this.preso = true; return; }
          this.onmessage({ data: { id: m.id, r: { ok: true, codigo: m.pedido?.codigo } } });
        }
        terminate() { this.morto = true; }
      };
    });
    const r = await p.evaluate(async () => {
      const P = await import('./js/jogo/python.js'), ate = (x, n) => Promise.race([x, new Promise(f => setTimeout(() => f(n), 1500))]);
      const preso = P.rodar({ codigo: 'laco' }), fila = P.rodar({ codigo: 'bom' });
      const tempo = (await ate(preso, {})).erro?.tipo, atras = (await ate(fila, {})).ok;
      const outro = P.rodar({ codigo: 'laco' }); await new Promise(f => setTimeout(f, 100));
      location.hash = '#/certificado'; await new Promise(f => setTimeout(f, 50));
      return { tempo, atras, saiu: (await ate(outro, {})).erro?.tipo, depois: (await ate(P.rodar({ codigo: 'bom' }), {})).ok };
    });
    ok(r.tempo === 'Tempo' && r.atras === true, `o laço é parado e quem estava na fila roda (${JSON.stringify(r)})`);
    ok(r.saiu === 'Parado' && r.depois === true, `sair da missão solta o Python para o próximo exercício (${JSON.stringify(r)})`);
  },
  async chute() {
    const id = C.ordem.find(i => C.missoes[i].etapas.some(e => e.tipo === 'escolha')), k = C.missoes[id].etapas.findIndex(e => e.tipo === 'escolha'), ex = C.missoes[id].etapas[k];
    const p = await pagina(`#/missao/${id}`, null, { [id]: { ...feita(k + 1), concluida: false } }, id), verifica = async () => { await p.locator('.piso-botoes .btn, .foco-rodape .btn').last().click(); await p.waitForTimeout(700); };
    await responder(p, ex, false); await verifica();
    if (/de novo|again/i.test(await p.locator('.piso-botoes .btn').last().textContent())) await verifica();
    await responder(p, ex, true); await p.mouse.dblclick(...await meio(p, '.piso-botoes .btn >> nth=-1')); await p.waitForTimeout(500);
    ok(await p.locator('.retorno.ok, .retorno-ok').first().isVisible(), 'duplo clique em Verificar deixa a explicação na tela');
    const erro = await p.evaluate(([c, id, k]) => JSON.parse(localStorage.getItem(c)).missoes[id].etapas[k]?.erro, [CHAVE, id, k]);
    ok(erro === 1, `o erro na pergunta fica registrado (${erro})`);
    const d = await p.evaluate(async ([C, id]) => {
      const E = await import('./js/jogo/estado.js'), { dominio } = await import('./js/jogo/progresso.js'), n = C.missoes[id].etapas.length, r = [];
      const passa = erro => { for (let i = 0; i < n; i++) E.registrarEtapa(id, i, { erro }); E.registrarEtapa(id, null, { transf: true }); E.concluirMissao(id); r.push(dominio(C, id)); };
      E.estado().missoes[id].etapas = {}; E.estado().missoes[id].transf = null;
      passa(2); passa(0); return r;
    }, [C, id]);
    ok(d[0] === 2 && d[1] === 3, `chutar até acertar não dá a marca máxima, e jogar de novo sobe a marca (${d})`);
  },
};
const so = process.argv[3];
await Promise.all(Object.entries(casos).filter(([nome]) => !so || nome === so).map(([nome, f]) => f().catch(e => ok(false, `${nome}: ${e.message.slice(0, 300)}`))));
await b.close();
console.log(`cuidados: ${oks} verificações certas, ${falhas} falhas`);
process.exit(falhas ? 1 : 0);
