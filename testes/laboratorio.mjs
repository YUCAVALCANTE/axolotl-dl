// Confere cada laboratório do jogo sem navegador: a rede na configuração inicial NÃO cumpre a meta
// (senão o exercício não ensina nada) e, com a solução, cumpre. A rede é sorteada com semente fixa,
// então o resultado é o mesmo em qualquer máquina.
// Uso: node testes/laboratorio.mjs
import fs from 'fs';
import { treinar, cumpre } from '../js/jogo/rede.js';
const J = JSON.parse(fs.readFileSync(new URL('../conteudo/jogo.json', import.meta.url)));
let n = 0, falhas = 0;
for (const m of Object.values(J.missoes)) for (const ex of [...m.etapas, m.transf]) {
  if (!ex || ex.tipo !== 'lab') continue;
  n++;
  const ini = treinar(ex.inicial, ex.dados), sol = treinar({ ...ex.inicial, ...ex.solucao }, ex.dados);
  if (cumpre(ex.meta, ini)) { falhas++; console.log(`FALHA ${m.id}: a configuração inicial já cumpre a meta`); }
  if (!cumpre(ex.meta, sol)) { falhas++; console.log(`FALHA ${m.id}: a solução não cumpre a meta`); }
}
console.log(`laboratório: ${n} exercícios, ${falhas} falhas`);
if (!n || falhas) process.exit(1);
