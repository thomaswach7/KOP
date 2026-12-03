"""Angaben Ü 4.26 – Ü 4.29 (Buch S. 138–139) als sauber gesetztes Dokument, abgeschrieben von den Buchfotos.
Aufruf: python3 aufgaben.py <ausgabe.html>   -> danach mit Chromium zu PDF drucken."""
import sys, base64, cv2

UP = '/root/.claude/uploads/a12a72ca-1e1f-5f0a-9d9d-c465b27ff07e/'


def eur(v):
    return '' if v is None else '€&nbsp;' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def table(cols, rows):
    h = '<table><tr><th>Kostenart</th>' + ''.join(f'<th>{c}</th>' for c in cols) + '</tr>'
    for lab, vals in rows:
        h += f'<tr><td>{lab}</td>' + ''.join(f'<td class="r">{eur(v)}</td>' for v in vals) + '</tr>'
    return h + '</table>'


def img_b64(img, maxw=1500, q=82):
    s = min(1.0, maxw / img.shape[1]); img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return 'data:image/jpeg;base64,' + base64.b64encode(cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, q])[1]).decode()


N = None
t26 = table(['Material', 'Fertigung 1', 'Fertigung 2', 'Verwaltung'], [
    ('Fertigungsmaterial', [72000, N, N, N]),
    ('Fertigungslöhne', [N, 28500, N, N]),
    ('Hilfslöhne', [N, N, 11000, N]),
    ('Lohnnebenkosten', [N, N, N, N]),
    ('Gehälter', [6500, N, N, 12000]),
    ('Gehaltsnebenkosten', [N, N, N, N]),
    ('Energie', [1000, 3500, 3300, 700]),
    ('Reinigung', [800, 500, 900, 800]),
    ('diverse Kosten', [16000, 63000, 32000, 9000]),
    ('Summe Gemeinkosten', [N, N, N, N]),
    ('Zuschlagsbasis', [N, N, N, N]),
    ('Zuschlagssatz', [N, N, N, N])])
t27 = table(['Material', 'Fertigung', 'Verwaltung'], [
    ('Fertigungsmaterial', [980000, N, N]),
    ('Fertigungslöhne', [N, 790000, N]),
    ('Lohnnebenkosten', [N, N, N]),
    ('Gehälter', [95300, 157800, 265500]),
    ('Gehaltsnebenkosten', [N, N, N]),
    ('Energiekosten', [120500, 190000, 75600]),
    ('Raumkosten', [76100, 200500, 55400]),
    ('Abschreibungen', [35000, 480700, 115500]),
    ('sonstige Kosten', [85100, 260000, 115000]),
    ('Summe Gemeinkosten', [N, N, N]),
    ('Zuschlagsbasis', [N, N, N]),
    ('Zuschlagssatz', [N, N, N])])

# Originalfotos (gerade gedreht) für den Anhang
f1 = cv2.imread(UP + '89e2e45b-image.jpg')
f2 = cv2.rotate(cv2.imread(UP + '46fd7f5d-image.jpg'), cv2.ROTATE_90_COUNTERCLOCKWISE)[0:1800, 0:1300]

html = f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Angaben Ü 4.26 bis Ü 4.29 – Kostenstellenrechnung</title>
<style>
@page {{ size: A4; margin: 15mm 16mm 16mm 16mm; }}
body {{ font-family: 'Carlito', sans-serif; font-size: 11pt; line-height: 1.38; color: #1d1d1f; }}
h1 {{ font-size: 18pt; color: #14365d; margin: 0 0 1mm 0; }}
.sub {{ color: #555; margin-bottom: 4mm; }}
.auftrag {{ border: 1px solid #c9d3df; background: #eef2f7; padding: 2.5mm 4mm; margin-bottom: 5mm; border-radius: 3px; }}
.auftrag p {{ margin: 0.5mm 0; }}
.ue {{ border-left: 4px solid #b3123f; padding: 0.5mm 0 0.5mm 4mm; margin: 0 0 6mm 0; break-inside: avoid; }}
h2 {{ font-size: 13pt; margin: 0 0 1.5mm 0; }} h2 .nr {{ color: #b3123f; }}
table {{ border-collapse: collapse; width: 100%; margin: 2mm 0 2.5mm 0; font-size: 10.5pt; }}
th, td {{ border: 1px solid #9aa7b6; padding: 1.1mm 2.2mm; height: 5.2mm; }}
th {{ background: #b3123f; color: #fff; font-weight: 700; text-align: center; }}
th:first-child {{ background: #3b3f8f; text-align: left; }}
td:first-child {{ width: 46mm; }} td.r {{ text-align: right; white-space: nowrap; }}
ul {{ margin: 1mm 0 2mm 0; padding-left: 6mm; }}
.daten p {{ margin: 0.4mm 0; }} .daten .grp {{ margin-top: 2mm; font-weight: 700; }}
.task {{ font-weight: 700; margin-top: 2mm; }}
.anhang img {{ display: block; max-width: 100%; max-height: 232mm; width: auto; margin: 0 auto; border: 1px solid #ccc; }}
.pb {{ break-before: page; }}
.small {{ font-size: 9.5pt; color: #555; }}
</style></head><body>
<h1>Angaben: Ü 4.26 bis Ü 4.29</h1>
<div class="sub">Kapitel 4, Lerneinheit 4: Kostenstellenrechnung – Buch Seite 138–139 (abgeschrieben von deinen Fotos)</div>
<div class="auftrag"><b>Arbeitsauftrag (AA_W4.4_Kostenstellenrechnung)</b>
<p>Wiederholung der theoretischen Grundlagen, Kapitel 4.4 – Kostenstellenrechnung, Buch: Seite 128–137</p>
<p>Lösen Sie die Aufgaben Ü 4.26 bis Ü 4.29 im Buch auf Seite 138–139.</p></div>

<div class="ue"><h2><span class="nr">Ü 4.26</span> Betriebsabrechnungsbogen</h2>
In einem Betrieb sind im vergangenen Jahr folgende Kosten angefallen:
{t26}
<ul><li>Die Lohnnebenkosten betrugen 85 %. Die Gehaltsnebenkosten betrugen 45 %.</li>
<li>In der Fertigung 1 wird vorwiegend Handarbeit geleistet.</li>
<li>In der Fertigung 2 wird mit den Maschinenstunden kalkuliert. Es wurden 1.300 Maschinenstunden geleistet.</li></ul>
<div class="task">Ergänze im Betriebsabrechnungsbogen die fehlenden Daten und berechne die Zuschlagssätze und den Maschinenstundensatz.</div></div>

<div class="ue pb"><h2><span class="nr">Ü 4.27</span> Betriebsabrechnungsbogen</h2>
In einem Betrieb sind folgende Kosten angefallen:
{t27}
<p>Die Lohnnebenkosten betrugen 87 %. Die Gehaltsnebenkosten betrugen 55 %.</p>
<div class="task">Stelle den Betriebsabrechnungsbogen auf und berechne die Zuschlagssätze.</div></div>

<div class="ue"><h2><span class="nr">Ü 4.28</span> Zuschlagskalkulation</h2>
<div class="daten"><p>Ein Unternehmen möchte die Selbstkosten für ein Produkt ermitteln. Dafür stehen ihm folgende Daten zur Verfügung:</p>
<p>Materialeinzelkosten pro Stück: € 25,–</p>
<p>Materialgemeinkostenzuschlagssatz: 38 %</p>
<p>Fertigungslöhne: € 13,30</p>
<p>Fertigungszeit je Stück: 195 Minuten</p>
<p>Fertigungszuschlagssatz: 320 %</p>
<p>Verwaltungsgemeinkostenzuschlagssatz: 7 %</p>
<p>Vertriebsgemeinkostenzuschlagssatz: 5 %</p></div>
<div class="task">Berechne die Höhe der Selbstkosten für das Produkt.</div></div>

<div class="ue"><h2><span class="nr">Ü 4.29</span> Zuschlagskalkulation</h2>
<div class="daten"><p>Ein Unternehmen möchte den Preis für seine Produkte kalkulieren. Folgende Daten sind bekannt:</p>
<p class="grp">Lohnkosten:</p>
<p>Stundenlohn in Fertigung 1: € 13,00</p>
<p>Stundenlohn in Fertigung 2: € 11,40</p>
<p class="grp">Gemeinkostensätze:</p>
<p>Materialgemeinkostenzuschlagssatz: 25 %</p>
<p>Fertigungszuschlagssatz Fertigung 1: 340 %</p>
<p>Fertigungszuschlagssatz Fertigung 2: 424 %</p>
<p>Verwaltungsgemeinkostenzuschlagssatz: 6 %</p>
<p>Vertriebsgemeinkostenzuschlagssatz: 7 %</p>
<p class="grp">Verbrauch pro erzeugtem Stück:</p>
<p>Materialeinzelkosten pro Stück: € 31,–</p>
<p>Fertigung 1: 110 Minuten</p>
<p>Fertigung 2: 75 Minuten</p>
<p class="grp" style="font-weight:400">Gewinnaufschlag: 20 %</p>
<p>Umsatzsteuer: 20 %</p></div>
<div class="task">Ermittle, welcher Betrag für den Bruttoverkaufspreis angesetzt werden soll.</div></div>

<div class="anhang pb"><h2>Anhang: Originalfotos</h2>
<p class="small">Zum Vergleich. Auf dem ersten Foto stehen in der Tabelle von Ü 4.26 bereits deine handschriftlichen Einträge.</p>
<img src="{img_b64(f1)}"><img class="pb" src="{img_b64(f2)}"></div>
</body></html>'''
open(sys.argv[1] if len(sys.argv) > 1 else 'aufgaben.html', 'w', encoding='utf-8').write(html)
print('ok')
