// HTML -> A4-PDF mit Chromium.  Aufruf: node drucken.js eingabe.html ausgabe.pdf
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [inp, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  // Breite = A4 (210 mm) minus 2 × 9 mm Rand = 192 mm ≈ 726 px, damit die Messung dem Druck entspricht
  const page = await browser.newPage({ viewport: { width: 726, height: 1054 } });
  await page.emulateMedia({ media: 'print' });
  await page.goto('file://' + path.resolve(inp));
  await page.evaluate(() => document.fonts.ready);
  // Prüfen, ob eine Spalte über die Seite hinausläuft
  const ueber = await page.evaluate(() => [...document.querySelectorAll('.page')].map((p, i) => {
    const pb = p.getBoundingClientRect();
    return [...p.querySelectorAll('.col')].map(c => Math.round(c.getBoundingClientRect().bottom - pb.bottom));
  }));
  console.log('Abstand Spaltenende zu Seitenende (px, muss <= -20 sein):', JSON.stringify(ueber));
  await page.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true });
  await browser.close();
})();
