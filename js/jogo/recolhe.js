// Axolotl.dl: a fala do Axolotl nas oficinas. No celular ela flutua por cima da página: fica o tempo de ler e recolhe sozinha,
// ou quando você rola. Tocar no Axolotl traz a última fala de volta. Enquanto você escreve no editor, ela sai da frente.
const celular = matchMedia('(max-width: 760px)');

export function falaQueRecolhe(base, balao, bicho) {
  let rolagem = scrollY, tempo = null;
  const recolher = () => base.classList.add('recolhido');
  const mostrar = () => {
    base.classList.remove('recolhido', 'calado'); rolagem = scrollY;
    clearTimeout(tempo);
    if (celular.matches) tempo = setTimeout(recolher, Math.min(14000, Math.max(4500, 1500 + balao.textContent.length * 55)));
  };
  const aoRolar = () => {
    if (!base.isConnected) { removeEventListener('scroll', aoRolar); clearTimeout(tempo); return; }
    if (Math.abs(scrollY - rolagem) > 60) recolher();
  };
  addEventListener('scroll', aoRolar, { passive: true });
  balao.addEventListener('pointerdown', () => clearTimeout(tempo));
  bicho.addEventListener('click', mostrar);
  return { mostrar, calar: () => base.classList.add('recolhido', 'calado'), voltar: () => base.classList.remove('calado') };
}
