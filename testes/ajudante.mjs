// Ajudante dos testes: responde cada tipo de exercício pela interface, usando a resposta certa do conteúdo.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
export const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
export const C = JSON.parse(fs.readFileSync(path.join(RAIZ, 'conteudo/jogo.json'), 'utf8'));
const tx = (o, l = 'pt') => typeof o === 'string' ? o : o[l];
const limpa = s => s.replace(/\*\*/g, '').replace(/\s+/g, ' ').trim();

function combinacaoDeRegras(ex) {
  const n = ex.regras.length, alvo = [...ex.ruins].sort().join();
  for (let m = 1; m < 1 << n; m++) {
    const u = new Set();
    ex.regras.forEach((r, i) => { if (m & (1 << i)) r.pega.forEach(x => u.add(x)); });
    if ([...u].sort().join() === alvo) return ex.regras.map((_, i) => i).filter(i => m & (1 << i));
  }
  throw new Error('regras sem solução');
}

export async function responder(p, ex, certo = true) {
  const corpo = p.locator('.foco-corpo');
  if (ex.tipo === 'escolha') {
    const i = ex.opcoes.findIndex(o => o.certa === certo);
    await corpo.locator('.fichas label').nth(i).click();
  } else if (ex.tipo === 'multipla') {
    for (const [i, o] of ex.opcoes.entries()) if (o.certa) await corpo.locator('.fichas label').nth(i).click();
  } else if (ex.tipo === 'classificar') {
    for (const [i, it] of ex.itens.entries()) {
      const k = ex.categorias.findIndex(c => c.id === it.cat);
      await corpo.locator('fieldset.item-cl').nth(i).locator('.gaveta-op').nth(k).click();
    }
  } else if (ex.tipo === 'ordenar') {
    const certos = ex.itens.map(o => limpa(tx(o)));
    for (let pos = 0; pos < certos.length; pos++) {
      for (let g = 0; g < 20; g++) {
        const atuais = (await corpo.locator('.ord-item .ft').allTextContents()).map(limpa);
        const onde = atuais.indexOf(certos[pos]);
        if (onde === pos) break;
        await corpo.locator('.ord-item').nth(onde).locator('.ord-btn').first().click();
      }
    }
  } else if (ex.tipo === 'raci') {
    const sel = corpo.locator('table.raci tbody select');
    let k = 0;
    for (const a of ex.atividades) for (const ch of a.resp) await sel.nth(k++).selectOption(ch === '-' ? '' : ch);
  } else if (ex.tipo === 'regras') {
    for (const i of combinacaoDeRegras(ex)) await corpo.locator('.regras label').nth(i).click();
  } else if (ex.tipo === 'numero') {
    await corpo.locator('input.num-campo').fill(String(ex.resposta).replace('.', ','));
  } else throw new Error('tipo ' + ex.tipo);
}

export const botao = (p, nome) => p.locator('.piso-botoes .btn', { hasText: nome });

// Joga uma missão inteira; devolve a página na tela de fim
export async function jogarMissao(p, base, id, { aoExercicio } = {}) {
  const mi = C.missoes[id];
  // começa do início da missão (sem retomar de onde parou) e recarrega a página
  await p.evaluate(m => { try { const e = JSON.parse(localStorage.getItem('elephant-gov:v1')); if (e?.missoes?.[m]) { e.missoes[m].passo = 0; localStorage.setItem('elephant-gov:v1', JSON.stringify(e)); } } catch { /* nada */ } }, id).catch(() => {});
  await p.goto(`${base}?m=${id}#/missao/${id}`);
  await botao(p, 'Começar a missão').click();
  for (const [k, ex] of [...mi.etapas, mi.transf].entries()) {
    await p.locator('.foco-corpo h1').waitFor();
    if (aoExercicio) await aoExercicio(ex, k);
    await responder(p, ex);
    await botao(p, 'Verificar').click();
    await p.locator('.retorno.ok').waitFor({ timeout: 3000 }).catch(async () => {
      throw new Error(`${id} exercício ${k + 1} (${ex.tipo}) não ficou certo: ${await p.locator('.retorno').textContent().catch(() => '')}`);
    });
    await botao(p, 'Seguir').click();
  }
  await botao(p, 'Anotar e concluir').click();
  await p.locator('.fim').waitFor();
}

export async function fazerProjeto(p, base) {
  await p.goto(`${base}#/projeto`);
  await botao(p, 'Começar o plano').click();
  for (const d of C.projeto.decisoes) {
    const melhor = d.opcoes.reduce((m, o, i) => o.pontos > d.opcoes[m].pontos ? i : m, 0);
    await p.locator('.foco-corpo .fichas label').nth(melhor).click();
    await botao(p, 'Registrar a decisão').click();
  }
  await p.locator('.parecer').waitFor();
}
