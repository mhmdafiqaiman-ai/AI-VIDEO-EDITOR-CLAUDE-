// Render poster 1080x1440 (3:4). Guna: node render-v2.js [scale] [nama-fail-tanpa-.html]  (lalai: poster-v2)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const scale = Number(process.argv[2] || 2);
  const base = process.argv[3] || 'poster-v2';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1440 }, deviceScaleFactor: scale });
  await p.goto('file://' + path.join(__dirname, base + '.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const over = await p.evaluate(() => [...document.querySelectorAll('.card')].map(c => {
    const uls=[...c.querySelectorAll('ul')].map(u=>u.getBoundingClientRect()), ul={bottom:Math.max(...uls.map(u=>u.bottom))}, r = c.getBoundingClientRect();
    return c.className + ' spare=' + Math.round(r.bottom - ul.bottom);
  }));
  console.log(over.join('\n'));
  const out = path.join(__dirname, scale === 1 ? `${base}-1080x1440.png` : `${base}-1080x1440@${scale}x.png`);
  await p.locator('.poster').screenshot({ path: out });
  console.log('saved', out);
  await b.close();
})();
