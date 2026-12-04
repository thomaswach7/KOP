"""Formelzettel Kostenrechnung: nur die 4 Blöcke des Original-Formelzettels, Korrekturen orange markiert.

Aufruf:  python3 formelblatt.py formelblatt.html
         node drucken.js formelblatt.html Formelblatt_Kostenrechnung.pdf
"""
import sys


def fr(num, den):
    return f'<span class="frac"><span class="n">{num}</span><span class="d">{den}</span></span>'


def card(nr, titel, inhalt):
    return f'''<section class="card"><header><span class="nr">{nr}</span><h2>{titel}</h2></header>
<div class="body">{inhalt}</div></section>'''


def schema(zeilen):
    """zeilen: (op, text, zusatz, ergebnis?)"""
    h = '<div class="schema">'
    for op, text, zus, erg in zeilen:
        z = f' <span class="zus">{zus}</span>' if zus else ''
        h += f'<div class="row{" erg" if erg else ""}"><span class="op">{op}</span><span class="t">{text}{z}</span></div>'
    return h + '</div>'


def formel(links, rechts, badge=''):
    b = f'<span class="badge">{badge}</span>' if badge else ''
    return f'<div class="f"><span class="l">{links}{b}</span><span class="eq">=</span><span class="r">{rechts}</span></div>'


def legende(paare):
    return '<div class="leg">' + ''.join(f'<span><b>{a}</b> {b}</span>' for a, b in paare) + '</div>'


def neu(text):
    """Vom Original abweichender Text (Korrektur/Ergänzung)"""
    return f'<span class="neu">{text}</span>'


def hinweis(text):
    return f'<div class="hinweis">{text}</div>'


# ---------------------------------------------------------------- 1
b1 = card(1, 'Kalkulatorische Abschreibung',
          formel('<b>kalk. AfA</b>', fr('WBW − RW', 'ND'))
          + formel('<b>WBW</b>', 'AW × ' + fr('Index aktuelles Jahr', 'Index Kaufjahr'))
          + formel('<b>AW</b>', f'Kaufpreis netto + Transport {neu("netto")}<br>+ Montage {neu("netto")}', 'ergänzt')
          + hinweis('Rabatt und Skonto vorher vom Kaufpreis abziehen.')
          + legende([('kalk. AfA', 'kalkulatorische Abschreibung'), ('WBW', 'Wiederbeschaffungswert'),
                     ('AW', 'Anschaffungswert'), ('RW', f'Restwert {neu("netto")}'),
                     ('ND', 'Nutzungsdauer (Jahre)')]))

# ---------------------------------------------------------------- 2
b2 = card(2, 'Verkaufspreis im Handel',
          schema([('', 'Einstandspreis (EP)', '', False),
                  ('+', 'Rohaufschlag', '(% vom EP)', False),
                  ('=', 'Nettoverkaufspreis (NVP)', '', True),
                  ('+', '20 % USt', '', False),
                  ('=', 'Bruttoverkaufspreis (BVP)', '', True)])
          + formel('<b>Bruttogewinn</b>', 'NVP − EP')
          + formel('<b>Rohaufschlag %</b>', fr('(NVP − EP) × 100', 'EP'))
          + formel('<b>Handelsspanne %</b>', fr('(NVP − EP) × 100', 'NVP'))
          + formel('<b>max. EP</b>', 'NVP × <span class="neu flex">(1 − ' + fr('Handelsspanne %', '100') + ')</span>', 'korrigiert')
          + legende([('EP', 'Einstandspreis'), ('NVP', 'Nettoverkaufspreis'), ('BVP', 'Bruttoverkaufspreis'),
                     ('USt', 'Umsatzsteuer')]))

# ---------------------------------------------------------------- 3 + 4
kopf = [('', 'Bruttopreis', '', False),
        ('−', 'Umsatzsteuer', neu('(= Bruttopreis ÷ 6)'), False),
        ('=', 'Nettopreis', neu('(= Bruttopreis ÷ 1,20)'), True),
        ('−', 'Rabatt', '', False),
        ('=', 'rabattierter Preis', '', True)]
b3 = card(3, 'Einstandspreis: Verkäufer der Ware stellt Bezugsspesen in Rechnung',
          schema(kopf + [('+', 'Bezugsspesen', '(exkl. USt)', False),
                         ('=', 'Zwischensumme', '', True),
                         ('−', 'Skonto', '', False),
                         ('=', 'Einstandspreis', '', True)]))
b4 = card(4, 'Einstandspreis: Dritter (z. B. Spediteur) stellt Bezugsspesen in Rechnung',
          schema(kopf + [('−', 'Skonto', '', False),
                         ('=', 'Kassapreis', '', True),
                         ('+', 'Bezugsspesen', '(exkl. USt)', False),
                         ('=', 'Einstandspreis', '', True)]))

CSS = '''
@page { size: A4; margin: 10mm; }
* { box-sizing: border-box; }
body { font-family: 'Inter', sans-serif; font-size: 11pt; line-height: 1.35; color: #1b2430; margin: 0; }
.page { display: flex; flex-direction: column; }
.top { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #1f5c8a;
       padding-bottom: 1.5mm; margin-bottom: 4mm; }
.top h1 { font-size: 15pt; margin: 0; color: #163f61; }
.top .s { color: #5a6878; font-size: 8.5pt; }
.cols { display: flex; gap: 4mm; align-items: flex-start; }
.col { flex: 1; display: flex; flex-direction: column; gap: 4mm; min-width: 0; }
.card { border: 1px solid #cfd9e4; border-radius: 7px; overflow: hidden; break-inside: avoid; }
.card header { background: #1f5c8a; color: #fff; display: flex; align-items: center; gap: 2.6mm; padding: 2.2mm 3.4mm; }
.card header .nr { background: #fff; color: #1f5c8a; border-radius: 50%; width: 6.4mm; height: 6.4mm; flex: none;
                   display: inline-flex; align-items: center; justify-content: center; font-weight: 800; font-size: 10pt; }
.card h2 { font-size: 11.5pt; margin: 0; font-weight: 700; line-height: 1.2; }
.card .body { padding: 3mm 3.6mm 3.2mm; }
.f { display: flex; align-items: center; gap: 1.8mm; margin: 1.6mm 0; }
.f .l { white-space: nowrap; display: inline-flex; flex-direction: column; align-items: flex-start; gap: 0.8mm; }
.f .r { display: block; min-width: 0; }
.f .r:has(.frac) { display: inline-flex; align-items: center; gap: 1mm; white-space: nowrap; }
.frac { display: inline-flex; flex-direction: column; text-align: center; vertical-align: middle; margin: 0 0.6mm; }
.frac .n { border-bottom: 1px solid currentColor; padding: 0 1.4mm 0.3mm; }
.frac .d { padding: 0.3mm 1.4mm 0; }
.neu { color: #c2410c; font-weight: 600; }
.neu.flex { display: inline-flex; align-items: center; }
.badge { font-size: 7pt; font-weight: 700; text-transform: uppercase; letter-spacing: .3px; color: #fff;
         background: #c2410c; border-radius: 2px; padding: 0.3mm 1.4mm; }
.hinweis { color: #c2410c; font-size: 9pt; margin: -0.4mm 0 1mm; }
.zus { color: #5a6878; font-size: 9pt; }
.schema { background: #eef3f8; border-radius: 5px; padding: 1.6mm 3.4mm; margin-bottom: 2mm; }
.schema .row { display: flex; gap: 2.4mm; padding: 0.8mm 0; }
.schema .row.erg { border-top: 1px solid #1b2430; font-weight: 700; }
.schema .row.erg .zus, .schema .row.erg .neu { font-weight: 600; }
.schema .op { color: #1f5c8a; font-weight: 800; width: 3.4mm; text-align: center; }
.leg { border-top: 1px dashed #cfd9e4; margin-top: 2.4mm; padding-top: 1.6mm; font-size: 8.6pt; color: #34404d;
       display: flex; flex-wrap: wrap; gap: 0.8mm 3.4mm; }
.leg b { color: #1f5c8a; }
.fuss { margin-top: 4mm; font-size: 8.5pt; color: #5a6878; }
.fuss .badge { font-size: 6.6pt; }
'''

html = f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Formelzettel Kostenrechnung</title>
<style>{CSS}</style></head><body><div class="page">
<div class="top"><h1>Formelzettel Kostenrechnung</h1><span class="s">Bei 20 % USt: Netto = Brutto ÷ 1,20</span></div>
<div class="cols"><div class="col">{b1}{b2}</div><div class="col">{b3}{b4}</div></div>
<div class="fuss"><span class="neu">Orange</span> = gegenüber deinem Formelzettel korrigiert oder ergänzt.</div>
</div></body></html>'''

out = sys.argv[1] if len(sys.argv) > 1 else 'formelblatt.html'
open(out, 'w', encoding='utf-8').write(html)
print('ok', out)
