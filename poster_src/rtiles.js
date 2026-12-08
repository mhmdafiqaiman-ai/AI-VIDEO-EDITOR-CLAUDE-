const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 400, height: 504 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + __dirname + '/tiles.html');
  const ids = await p.evaluate(() => IDS);
  for (const id of ids) { await p.evaluate(id => draw(id), id); await p.screenshot({ path: `tile_${id}.png` }); }
  console.log(errs.length?errs.join('\n'):'ok', ids.length); await b.close();
})();
