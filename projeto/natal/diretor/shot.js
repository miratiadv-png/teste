// uso: node shot.js post.html saida.png  (renderiza o canvas 1080x1350 do post)
const { chromium } = require('playwright');
const path = require('path');
const [, , html, out] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(html));
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(async () => { await window.setup(); window.render(0); await window.ready(); });
  await (await p.$('#cv')).screenshot({ path: out });
  await b.close();
})();
