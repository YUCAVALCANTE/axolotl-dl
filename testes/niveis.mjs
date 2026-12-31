// Os níveis acompanham a campanha até perto do fim: o último não pode chegar cedo demais nem ficar fora de alcance,
// e todo nível tem nome nos dois idiomas. Quem já joga não perde nível: os sete primeiros limiares não mudam.
// Uso: node testes/niveis.mjs
import fs from 'fs';

const le = c => fs.readFileSync(new URL(`../${c}`, import.meta.url), 'utf8');
const C = JSON.parse(le('conteudo/jogo.json')), estado = le('js/jogo/estado.js'), regras = fs.readdirSync(new URL('../js/jogo/', import.meta.url)).map(a => le(`js/jogo/${a}`)).join('\n'), textos = le('js/jogo/i18n.js');
const LIMIARES = JSON.parse(estado.match(/export const LIMIARES = (\[[^\]]+\])/)[1]);
const xp = (n, chave) => +regras.match(new RegExp(`\\b${n} = (\\d+)|const XP = \\{[^}]*\\b${chave}: (\\d+)`)).slice(1).find(Boolean);
const total = C.ordem.reduce((s, id) => s + C.missoes[id].etapas.length * xp('XP_ETAPA', 'etapa') + (C.missoes[id].transf ? xp('XP_TRANSF', 'transf') : 0) + xp('XP_MISSAO', 'missao'), 0);
let falhas = 0;
const ok = (c, m) => { if (!c) falhas++; console.log(c ? '  ok ' : '  FALHOU', m); };
const parte = LIMIARES.at(-1) / total;
ok(parte >= 0.85 && parte <= 0.97, `o último nível chega com ${Math.round(parte * 100)}% da campanha (${LIMIARES.at(-1)} de ${total} XP)`);
ok(LIMIARES.every((l, i) => !i || l > LIMIARES[i - 1]), 'os limiares só crescem');
ok(LIMIARES.slice(0, 7).join() === '0,60,160,320,560,900,1360', 'os sete primeiros níveis não mudaram');
LIMIARES.forEach((_, i) => ok((textos.match(new RegExp(`nivelNome${i + 1}:`, 'g')) || []).length === 2, `o nível ${i + 1} tem nome em português e em inglês`));
process.exit(falhas ? 1 : 0);
