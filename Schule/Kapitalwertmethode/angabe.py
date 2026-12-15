"""Angabe „Kapitalwertmethode" (Arbeitsblatt Huber-AG) als sauber gesetztes Dokument, abgeschrieben vom Foto.
Aufruf: python3 angabe.py <ausgabe.html>   -> danach mit Chromium zu PDF drucken."""
import sys, io, base64
from PIL import Image, ImageOps

FOTO = '/root/.claude/uploads/a12a72ca-1e1f-5f0a-9d9d-c465b27ff07e/548dcfc3-image.jpg'

RUECKFLUESSE = [(1, '40.000', '30.000'), (2, '42.000', '35.000'), (3, '51.000', '41.000'),
                (4, '38.000', '23.000'), (5, '18.000', '24.000')]


def img_b64(path, maxw=1600, q=82):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


rows = ''.join(f'<tr><td>{j}</td><td>{a}</td><td>{b}</td></tr>' for j, a, b in RUECKFLUESSE)

html = f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Angabe: Kapitalwertmethode – Huber-AG</title>
<style>
@page {{ size: A4; margin: 0 0 16mm 0; }}
body {{ margin: 0; font-family: 'Liberation Sans', sans-serif; font-size: 11pt; line-height: 1.5; color: #222; }}
.band {{ background: #0f5f63; color: #fff; padding: 11mm 18mm 7mm 18mm; }}
.band .k {{ font-size: 9pt; letter-spacing: 1.5px; text-transform: uppercase; opacity: .8; }}
.band h1 {{ font-size: 22pt; margin: 1mm 0 0 0; font-weight: 700; }}
.felder {{ display: flex; gap: 10mm; padding: 5mm 18mm 0 18mm; font-size: 10pt; color: #444; }}
.felder div {{ flex: 1; border-bottom: 1px solid #888; padding-bottom: 1mm; }}
.inhalt {{ padding: 6mm 18mm 0 18mm; }}
p {{ margin: 0 0 3.2mm 0; text-align: justify; }}
.hinweis {{ border: 1.5px solid #0f5f63; border-radius: 2mm; padding: 2.5mm 4mm; margin: 4mm 0 6mm 0; background: #eef6f6; }}
h2 {{ font-size: 12pt; color: #0f5f63; margin: 6mm 0 2.5mm 0; }}
table {{ border-collapse: collapse; width: 120mm; font-size: 11pt; }}
th {{ background: #0f5f63; color: #fff; padding: 1.8mm 4mm; text-align: center; font-weight: 700; }}
td {{ padding: 1.6mm 4mm; text-align: center; border-bottom: 1px solid #c8d8d8; font-variant-numeric: tabular-nums; }}
td:first-child {{ width: 22mm; font-weight: 700; color: #0f5f63; }}
tr:nth-child(even) td {{ background: #f2f7f7; }}
.auftrag {{ margin-top: 8mm; padding: 3mm 0 3mm 5mm; border-left: 5px solid #e08a1e; font-weight: 700; }}
.anhang {{ break-before: page; padding: 12mm 18mm 0 18mm; }}
.anhang img {{ display: block; max-width: 100%; max-height: 230mm; margin: 0 auto; border: 1px solid #ccc; }}
.small {{ font-size: 9pt; color: #666; }}
</style></head><body>
<div class="band"><div class="k">Investitionsrechnung · Arbeitsblatt</div><h1>Kapitalwertmethode</h1></div>
<div class="felder"><div>Name:</div><div>Datum:</div></div>
<div class="inhalt">
<p>Die Huber-AG hat sich entschlossen, die bisher manuell durchgeführten Stanzarbeiten zu automatisieren.
Überprüfen Sie mit Hilfe der Kapitalwertrechnung, welche der zur Verfügung stehenden Maschinen vorteilhafter ist.</p>
<p>Das Modell „A“ hat einen Anschaffungswert von 150.000 €, eine Nutzungsdauer von fünf Jahren und einen
Liquidationserlös von 22.000 €.</p>
<p>Das Modell „B“ hat einen Anschaffungswert von 115.000 € und ebenfalls eine Nutzungsdauer von fünf Jahren.
Der Liquidationserlös beträgt 10.000 €.</p>
<div class="hinweis">Beide Objekte sollen eine Mindestverzinsung von <b>10 %</b> erzielen.</div>
<h2>Die Rückflüsse der beiden Modelle betragen:</h2>
<table><tr><th>Jahr</th><th>Modell A</th><th>Modell B</th></tr>{rows}</table>
<div class="auftrag">Ermitteln Sie außerdem die dynamische Amortisationsdauer und die dynamische Rentabilität.</div>
</div>
<div class="anhang"><h2>Anhang: Originalfoto</h2>
<p class="small">Zum Vergleich. Kleine Rechtschreibfehler des Originals wurden im abgeschriebenen Text korrigiert
(„eine Anschaffungswert“ → „einen Anschaffungswert“, zwei fehlende Kommas).</p>
<img src="{img_b64(FOTO)}"></div>
</body></html>'''
open(sys.argv[1] if len(sys.argv) > 1 else 'angabe.html', 'w', encoding='utf-8').write(html)
print('ok')
