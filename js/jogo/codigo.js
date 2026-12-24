// Axolotl.dl: a etapa de código de uma oficina: editor, saída, visor e a conferência feita pelas provas escondidas.
// O código roda no Python de verdade (js/jogo/python.js). O rascunho fica só neste aparelho.
import { tx, L } from './i18n.js';
import { h, limpar, rico } from './ui.js';
import * as E from './estado.js';
import { criarEditor, trecho } from './editor.js';
import { criarVisor } from './visor.js';
import { rodar, parar, TEMPO } from './python.js';

// Os erros do Python em linguagem de gente. O texto original continua embaixo, porque também é para aprender a ler.
export function traduzErro(e) {
  const m = e.msg || '', nome = (m.match(/'([^']+)'/) || [])[1];
  if (e.tipo === 'NameError' && m.includes("'___'")) return L('Ainda há uma lacuna `___` no código. Preencha todas antes de rodar.', 'There is still a `___` blank in the code. Fill them all before running.');
  let q;
  if ((q = m.match(/operands could not be broadcast together with shapes? (\([^)]*\)) (\([^)]*\))/))) return L(`Os shapes ${q[1]} e ${q[2]} não combinam. Alinhe pela direita: cada par precisa ser igual ou ter um 1.`, `Shapes ${q[1]} and ${q[2]} do not match. Align them on the right: each pair must be equal or contain a 1.`);
  if (/matmul|not aligned/.test(m) && e.tipo === 'ValueError') { const f = m.match(/size (\d+) is different from (\d+)/); return f ? L(`O produto @ não fecha: um lado traz ${f[2]} e o outro espera ${f[1]}. As dimensões de dentro precisam ser iguais.`, `The @ product does not fit: one side brings ${f[2]} and the other expects ${f[1]}. The inner dimensions must be equal.`) : L('O produto @ não fecha: a última dimensão da esquerda precisa ser igual à penúltima da direita.', 'The @ product does not fit: the last dimension on the left must equal the second-to-last on the right.'); }
  if ((q = m.match(/cannot reshape array of size (\d+) into shape (\([^)]*\))/))) return L(`Não dá para dobrar ${q[1]} números no shape ${q[2]}: o produto das dimensões precisa ser o mesmo.`, `You cannot fold ${q[1]} numbers into shape ${q[2]}: the product of the dimensions must be the same.`);
  if (e.tipo === 'TypeError' && /NoneType/.test(m)) return L('Alguma coisa vale `None`. Quase sempre é uma função sem `return`, ou um `.grad` lido antes do `backward()`.', 'Something is `None`. It is usually a function without `return`, or a `.grad` read before `backward()`.');
  const T = {
    NameError: () => L(`O nome \`${nome}\` não existe até aqui. Confira a escrita, ou se ele foi criado numa linha mais acima.`, `The name \`${nome}\` does not exist yet. Check the spelling, or whether it was created on an earlier line.`),
    SyntaxError: () => L('O Python não entendeu a escrita dessa linha. Procure parêntese, aspas, vírgula ou dois-pontos faltando, nela ou na linha de cima.', 'Python could not read this line. Look for a missing bracket, quote, comma or colon, here or on the line above.'),
    IndentationError: () => L('O recuo dessa linha não combina com o bloco. Dentro de `for`, `if`, `def` e `class` use quatro espaços.', 'The indent of this line does not match its block. Inside `for`, `if`, `def` and `class` use four spaces.'),
    TabError: () => L('Há tabulação misturada com espaços. Use só espaços, de quatro em quatro.', 'Tabs are mixed with spaces. Use only spaces, four at a time.'),
    IndexError: () => L('Um índice passou do fim da lista ou do array. Confira o tamanho e lembre que a contagem começa em 0.', 'An index went past the end of the list or array. Check the size and remember that counting starts at 0.'),
    KeyError: () => L(`Não existe a chave ${m}. Confira o nome exato.`, `There is no key ${m}. Check the exact name.`),
    AttributeError: () => L('Esse objeto não tem o método ou atributo pedido. Confira a escrita e se ele é um array do NumPy ou um `Tensor` (os números ficam em `.data`).', 'This object does not have that method or attribute. Check the spelling and whether it is a NumPy array or a `Tensor` (its numbers live in `.data`).'),
    TypeError: () => L('Os tipos não combinam, ou a função recebeu argumentos a mais ou a menos.', 'The types do not match, or the function got too many or too few arguments.'),
    ValueError: () => L('O tipo está certo, mas o valor não serve. Quase sempre é um shape: imprima `x.shape` na linha de cima.', 'The type is right but the value does not fit. It is almost always a shape: print `x.shape` on the line above.'),
    ModuleNotFoundError: () => L(`A biblioteca \`${nome}\` não está disponível aqui. O NumPy já vem aberto como \`np\`.`, `The library \`${nome}\` is not available here. NumPy is already open as \`np\`.`),
    ImportError: () => L('Esse nome não existe no módulo pedido. Confira a escrita.', 'That name does not exist in the module. Check the spelling.'),
    ZeroDivisionError: () => L('Alguma conta dividiu por zero.', 'Something was divided by zero.'),
    RecursionError: () => L('Uma função chama a si mesma sem parar. Falta o caso em que ela devolve um valor direto.', 'A function calls itself without stopping. The case where it returns a value directly is missing.'),
    MemoryError: () => L('Faltou memória. Algum array ficou grande demais: confira os shapes.', 'Out of memory. Some array got too big: check the shapes.'),
    AssertionError: () => L('Uma conferência (`assert`) não passou.', 'A check (`assert`) did not pass.'),
    MuitaSaida: () => L('O código escreveu texto demais e foi interrompido. Procure um `print` dentro de um laço que não termina.', 'The code printed too much text and was stopped. Look for a `print` inside a loop that never ends.'),
    Parado: () => L('Você parou o código. Diminua os passos ou procure um laço que não termina, e rode de novo.', 'You stopped the code. Use fewer steps or look for a loop that never ends, and run it again.'),
    Tempo: () => L(`O código passou de ${TEMPO / 1000} segundos e foi interrompido. Há um laço que não termina, ou um laço de Python onde caberia uma conta de matriz?`, `The code ran for over ${TEMPO / 1000} seconds and was stopped. Is there a loop that never ends, or a Python loop where a matrix operation would fit?`),
  };
  return (T[e.tipo] || (() => L('O Python parou com um erro.', 'Python stopped with an error.')))();
}
const cru = e => (e.msg ? h('pre', { class: 'erro-cru' }, `${e.linha ? `${L('linha', 'line')} ${e.linha} · ` : ''}${e.tipo}: ${e.msg}`) : null);

const baixados = {};
const arquivo = nome => (baixados[nome] = baixados[nome] || fetch(`conteudo/oficinas/${nome}.txt`).then(r => { if (!r.ok) throw new Error(nome); return r.text(); }).catch(e => { delete baixados[nome]; throw e; }));

export function etapaCodigo(ex, chave) {
  const base = tx(ex.base);
  let pronto = false, guardar = null;
  const refazer = h('button', { class: 'simb', type: 'button', onclick: () => { ed.valor = base; E.guardarRascunho(chave, null); ed.area.focus(); } }, L('recomeçar', 'reset'));
  const ed = criarEditor({ codigo: E.rascunho(chave) ?? base, extra: refazer, comLacuna: base.includes('___'), aoMudar: v => { clearTimeout(guardar); guardar = setTimeout(() => E.guardarRascunho(chave, v === base ? null : v), 400); } });
  const estado = h('p', { class: 'py-estado', role: 'status' });
  // o relógio e o botão de parar só aparecem quando a conta demora; o relógio fica fora do aviso falado
  const relogio = h('span', { class: 'py-relogio', 'aria-hidden': 'true' });
  const bParar = h('button', { class: 'simb', type: 'button', onclick: () => parar() }, L('parar', 'stop'));
  const espera = h('div', { class: 'py-espera' }, estado, relogio, bParar);
  relogio.hidden = bParar.hidden = true;
  let tique = null;
  const cronometrar = () => { const ini = Date.now(); clearInterval(tique); tique = setInterval(() => { const s = Math.round((Date.now() - ini) / 1000); relogio.textContent = `${s} s`; relogio.hidden = s < 1; bParar.hidden = s < 2; }, 500); };
  const pararRelogio = () => { clearInterval(tique); relogio.hidden = bParar.hidden = true; };
  const saida = h('div', { class: 'saida', role: 'region', 'aria-label': L('Saída do código', 'Code output'), tabindex: '0' }, h('p', { class: 'saida-vazia' }, L('Rode o código e a saída aparece aqui.', 'Run the code and its output appears here.')));
  const visor = criarVisor({ ...ex.visor });
  const lado = h('div', { class: 'forno' }, h('p', { class: 'forno-rot' }, L('Saída', 'Output')), saida, visor.el);
  const el = h('div', { class: 'cod' },
    ex.pronto ? h('div', { class: 'ja-pronto' }, h('p', { class: 'nota-tit' }, L('Já está na bancada', 'Already on the bench')), rico(ex.pronto)) : null,
    ed.el, espera);

  // devolve { ok } | { ok: false, titulo, fb, detalhe, extra } | { semPython: true }
  async function conferir() {
    estado.textContent = L('Acendendo o Python… na primeira vez ele baixa uns 10 MB e demora um pouco.', 'Lighting Python up… the first time it downloads about 10 MB and takes a moment.');
    let r;
    try {
      const arquivos = {};
      for (const d of ex.dados || []) arquivos[`${d}.txt`] = await arquivo(d);
      r = await rodar({ codigo: ed.valor, antes: tx(ex.antes) || '', prova: tx(ex.prova) || '', verifica: ex.verifica.map(v => v.teste), arquivos }, () => { estado.textContent = L('Rodando…', 'Running…'); cronometrar(); });
    } catch { r = { semPython: 'rede' }; }
    pararRelogio(); estado.textContent = '';
    if (r.semPython) return { semPython: true };
    // texto corrido quebra a linha; matriz e tabela mantêm as colunas e rolam para o lado
    limpar(saida).append(r.saida ? h('pre', { class: /\]\s*$|^ *\[| {4}/m.test(r.saida) ? '' : 'texto' }, r.saida.replace(/\n$/, '')) : r.erro ? null : h('p', { class: 'saida-vazia' }, L('O código rodou e não escreveu nada.', 'The code ran and printed nothing.')),
      r.erro ? h('div', { class: 'saida-erro' }, cru(r.erro) || h('p', {}, r.erro.tipo === 'Parado' ? L('Interrompido por você.', 'Stopped by you.') : L(`Interrompido aos ${TEMPO / 1000} s.`, `Stopped at ${TEMPO / 1000} s.`))) : null);
    visor.desenhar(r.camadas || []);
    if (!r.ok) return { ok: false, detalhe: r.erro.tipo, titulo: r.erro.linha ? L(`Parou na linha ${r.erro.linha}`, `Stopped at line ${r.erro.linha}`) : L('O código parou', 'The code stopped'), fb: traduzErro(r.erro) };
    if (r.verifica === -1) { pronto = true; return { ok: true }; }
    return { ok: false, detalhe: `prova${r.verifica + 1}`, titulo: L('Rodou, mas ainda não passa nas provas', 'It ran, but does not pass the checks yet'), fb: ex.verifica[r.verifica].fb,
      extra: r.falha ? h('div', { class: 'na-prova' }, h('p', { class: 'small' }, L('Testei a sua função com outros valores e o Python parou:', 'I tested your function with other values and Python stopped:')), cru(r.falha)) : null };
  }
  const solucao = () => h('div', { class: 'solucao' }, h('p', { class: 'nota-tit' }, L('Solução comentada', 'Explained solution')), trecho(tx(ex.solucao), L('Solução comentada', 'Explained solution')));
  return { el, lado, lacunas: base.includes('___'), conferir, solucao, focar: () => ed.area, area: ed.area, get pronto() { return pronto; }, get codigo() { return ed.valor; }, travar() { clearTimeout(guardar); E.guardarRascunho(chave, ed.valor); ed.travar(); } };
}
