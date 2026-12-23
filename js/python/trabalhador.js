// Axolotl.dl: roda o Python (Pyodide) fora da página. Um laço infinito não trava a tela: o jogo encerra este worker e abre outro.
// O Pyodide e o NumPy vêm do jsDelivr, só quando a pessoa abre uma oficina de código.
// O código da pessoa não alcança a rede nem a página: o módulo "js" do Python recebe um objeto quase vazio.
const BASE = 'https://cdn.jsdelivr.net/pyodide/v0.27.2/full/';
importScripts(BASE + 'pyodide.js');
let pronto = null, rodar = null;

async function iniciar() {
  const py = await loadPyodide({ indexURL: BASE, jsglobals: { setTimeout: (...a) => setTimeout(...a), clearTimeout: n => clearTimeout(n), Object } });
  const ler = async nome => { const r = await fetch(new URL(nome, self.location.href)); if (!r.ok) throw new Error(`${nome}: ${r.status}`); return r.text(); };
  const [preludio, synapse] = await Promise.all([ler('preludio.py'), ler('synapse.py'), py.loadPackage(['numpy'], { messageCallback: () => {} })]);
  py.FS.mkdirTree('/synapse');
  py.FS.writeFile('/synapse/synapse.py', synapse);
  py.runPython("import sys; sys.path.insert(0, '/synapse'); sys.setrecursionlimit(1000)");
  const ns = py.globals.get('dict')();
  ns.set('__name__', 'preludio');
  py.runPython(preludio, { globals: ns });
  rodar = ns.get('_rodar');
}

self.onmessage = async e => {
  const { id, tipo, pedido } = e.data;
  try {
    await (pronto = pronto || iniciar());
    if (tipo === 'preparar') { self.postMessage({ id, fim: true }); return; }
    self.postMessage({ id, fase: 'rodando' });
    self.postMessage({ id, fim: true, r: JSON.parse(rodar(JSON.stringify(pedido))) });
  } catch (err) {
    self.postMessage({ id, fim: true, falha: String(err?.message || err).slice(0, 300) });
  }
};
