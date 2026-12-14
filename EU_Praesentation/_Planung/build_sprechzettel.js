// Baut den Sprechzettel (A4-PDF) aus inhalt.json
// Aufruf: node build_sprechzettel.js <ausgabe.pdf>
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const OUT = process.argv[2];
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "inhalt.json"), "utf8"));
const FOLIEN = ["Titel", "Was ist der AdR?", "Der AdR in Zahlen", "So arbeitet der AdR", "Österreich im AdR", "Aktuell und Kritik", "Fazit"];
const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const words = (t) => (t.match(/[A-Za-zÄÖÜäöüßő0-9]+(?:[-–][A-Za-zÄÖÜäöüß]+)*/g) || []).length;
const total = D.notizen.reduce((s, n) => s + words(n), 0);

const html = `<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Sprechzettel – ${esc(D.meta.titel)}</title>
<style>
  @page { size: A4; margin: 13mm 15mm 13mm 15mm; }
  body { font-family: Calibri, Carlito, Arial, sans-serif; color: #16204A; font-size: 11pt; line-height: 1.33; }
  h1 { font-size: 19pt; margin: 0 0 2pt; color: #0B1F5C; }
  .meta { color: #4A5578; margin-bottom: 10pt; }
  h2 { font-size: 13.5pt; color: #0B1F5C; margin: 11pt 0 5pt; }
  .folie { display: grid; grid-template-columns: 26pt 1fr; gap: 8pt; margin-bottom: 8pt; break-inside: avoid; }
  .nr { background: #FFCC00; color: #0B1F5C; font-weight: 700; border-radius: 50%; width: 22pt; height: 22pt; display: flex; align-items: center; justify-content: center; }
  .ft { font-weight: 700; color: #003399; }
  .q { break-inside: avoid; margin-bottom: 7pt; }
  .q b { color: #0B1F5C; }
  ul { margin: 0; padding-left: 16pt; }
  li { margin-bottom: 3pt; }
  .box { background: #EEF2FA; border-radius: 6pt; padding: 8pt 10pt; }
</style></head><body>
<h1>Sprechzettel: ${esc(D.meta.titel)}</h1>
<div class="meta">${esc(D.meta.name)} · ${esc(D.meta.klasse)} · ${esc(D.meta.datum)} · Sprechtext: ${total} Wörter ≈ ${(total / 130).toFixed(1).replace(".", ",")} Minuten bei ruhigem Tempo</div>
<div class="box"><ul>${D.hinweise.map((h) => `<li>${esc(h)}</li>`).join("")}</ul></div>
<h2>Sprechtext pro Folie</h2>
${D.notizen.map((n, i) => `<div class="folie"><div class="nr">${i + 1}</div><div><span class="ft">${esc(FOLIEN[i])}</span><br>${esc(n)}</div></div>`).join("\n")}
<h2>Mögliche Fragen – kurze Antworten</h2>
${D.fragen.map((q) => `<div class="q"><b>${esc(q.f)}</b><br>${esc(q.a)}</div>`).join("\n")}
<h2>Quellen</h2>
<ul>${D.quellen.map((q) => `<li>${esc(q)}</li>`).join("")}</ul>
</body></html>`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent(html, { waitUntil: "load" });
  await page.pdf({ path: OUT, format: "A4", printBackground: true });
  await browser.close();
  console.log("geschrieben:", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
