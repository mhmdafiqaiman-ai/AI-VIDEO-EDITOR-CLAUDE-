const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const svg = fs.readFileSync(process.argv[2], 'utf8');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 1400 }, deviceScaleFactor: 1 });
  await p.setContent(`<html><body style="margin:0;background:transparent"><div id="w" style="width:1400px;height:1400px;display:flex;align-items:center;justify-content:center">${svg.replace(/<\?xml[^>]*>/,'')}</div><style>svg{width:1300px;height:1300px}</style></body></html>`);
  await p.locator('#w').screenshot({ path: process.argv[3], omitBackground: true });
  await b.close();
})();
