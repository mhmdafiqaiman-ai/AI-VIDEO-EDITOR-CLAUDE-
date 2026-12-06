// Render poster.html kepada PNG. Guna: node render.js [scale]
// scale 1 = 1080x1350, scale 2 = 2160x2700 (lalai)
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const scale = Number(process.argv[2] || 2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
  await page.goto('file://' + path.join(__dirname, 'poster.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(200);
  const m = await page.evaluate(() => {
    const g = document.querySelector('.grid').getBoundingClientRect();
    const f = document.querySelector('.footer').getBoundingClientRect();
    const cols = [...document.querySelectorAll('.col')].map(c => Math.round(c.getBoundingClientRect().bottom));
    return { gridTop: Math.round(g.top), colsBottom: cols, footerTop: Math.round(f.top),
             fonts: [...document.fonts].filter(x => x.status === 'loaded').map(x => x.family + ' ' + x.style) };
  });
  console.log(JSON.stringify(m));
  const out = path.join(__dirname, scale === 1 ? 'poster-1080x1350.png' : `poster-1080x1350@${scale}x.png`);
  await page.locator('.poster').screenshot({ path: out });
  console.log('saved', out);
  await browser.close();
})();
