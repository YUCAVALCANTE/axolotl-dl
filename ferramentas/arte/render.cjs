// Renderiza um HTML local num PNG (fundo transparente quando omit=1). Uso: node render.cjs <html> <png> <w> <h> <escala> [omit]
const { chromium } = require('playwright');
(async () => {
  const [src, out, w, h, s, omit] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +s });
  await p.goto('file://' + src); await p.waitForTimeout(300);
  await p.screenshot({ path: out, omitBackground: omit === '1' });
  await b.close();
})();
