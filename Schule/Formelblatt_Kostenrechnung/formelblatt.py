"""Formelblatt Kostenrechnung (korrigierte Fassung) mit Kontrollwerten aus Ü 4.26–4.29.

Aufruf:  python3 formelblatt.py formelblatt.html
         node drucken.js formelblatt.html Formelblatt_Kostenrechnung.pdf
Alle Beispielwerte werden hier berechnet, nicht abgetippt.
"""
import sys
from decimal import Decimal as D, ROUND_HALF_UP


def r2(x):
    return D(str(x)).quantize(D('0.01'), ROUND_HALF_UP)


def eur(x, dez=2):
    """Deutsches Zahlenformat: 1.234,56"""
    q = D('0.01') if dez == 2 else D('1')
    s = f"{D(str(x)).quantize(q, ROUND_HALF_UP):,.{dez}f}"
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def ganz(x):
    return eur(x, 0)


def fr(num, den):
    return f'<span class="frac"><span class="n">{num}</span><span class="d">{den}</span></span>'


# ======================================================================= Rechnungen
# --- Kontrollbeispiel Block 2 (eigene Zahlen)
EP2, RA2 = 80.0, 25.0
NVP2 = EP2 * (1 + RA2 / 100)
BVP2 = NVP2 * 1.2
HS2 = (NVP2 - EP2) * 100 / NVP2
MAXEP2 = NVP2 * (1 - HS2 / 100)
assert abs(HS2 - RA2 * 100 / (100 + RA2)) < 1e-9 and abs(MAXEP2 - EP2) < 1e-9

# --- Vergleich Block 3 / 4 (eigene Zahlen)
MENGE, STK_BR, RAB, SKO, SP_BR = 100, 12.00, 10.0, 2.0, 72.00
br = MENGE * STK_BR
net = br / 1.2
rab = net * RAB / 100
rp = net - rab
sp = SP_BR / 1.2
zw3 = rp + sp
sk3 = zw3 * SKO / 100
ep3 = zw3 - sk3
sk4 = rp * SKO / 100
kp4 = rp - sk4
ep4 = kp4 + sp

# --- Ü 4.26
LNK, GNK = 0.85, 0.45
FM, FL1, HL2, MH = 72000.0, 28500.0, 11000.0, 1300
gkM = 6500 + 6500 * GNK + 1000 + 800 + 16000
gkF1 = FL1 * LNK + 3500 + 500 + 63000
gkF2 = HL2 + HL2 * LNK + 3300 + 900 + 32000
gkV = 12000 + 12000 * GNK + 700 + 800 + 9000
HK26 = FM + gkM + FL1 + gkF1 + gkF2
u26 = dict(mgk=gkM / FM * 100, fgk1=gkF1 / FL1 * 100, msh=gkF2 / MH, vw=gkV / HK26 * 100)

# --- Ü 4.27
FM7, FL7 = 980000.0, 790000.0
G7 = dict(M=95300.0, F=157800.0, V=265500.0)
gk7 = {k: G7[k] * 1.55 + e + r + a + s for k, e, r, a, s in
       [('M', 120500, 76100, 35000, 85100), ('F', 190000, 200500, 480700, 260000),
        ('V', 75600, 55400, 115500, 115000)]}
gk7['F'] += FL7 * 0.87
HK27 = FM7 + gk7['M'] + FL7 + gk7['F']
u27 = dict(mgk=gk7['M'] / FM7 * 100, fgk=gk7['F'] / FL7 * 100, vw=gk7['V'] / HK27 * 100)


def kalk(mek, mgk_s, stufen, vw_s, vt_s, gew_s=None):
    """Zuschlagskalkulation; stufen = [(stundenlohn, minuten, fgk_satz), ...]"""
    z = dict(MEK=mek, MGK=mek * mgk_s / 100)
    z['MK'] = z['MEK'] + z['MGK']
    fk = 0
    for i, (lohn, minuten, s) in enumerate(stufen, 1):
        z[f'FL{i}'] = lohn * minuten / 60
        z[f'FGK{i}'] = z[f'FL{i}'] * s / 100
        fk += z[f'FL{i}'] + z[f'FGK{i}']
    z['FK'] = fk
    z['HK'] = z['MK'] + fk
    z['VW'] = z['HK'] * vw_s / 100
    z['VT'] = z['HK'] * vt_s / 100
    z['SK'] = z['HK'] + z['VW'] + z['VT']
    if gew_s is not None:
        z['GEW'] = z['SK'] * gew_s / 100
        z['NVP'] = z['SK'] + z['GEW']
        z['UST'] = z['NVP'] * 0.20
        z['BVP'] = z['NVP'] + z['UST']
    return z


k28 = kalk(25.0, 38, [(13.30, 195, 320)], 7, 5)
k29 = kalk(31.0, 25, [(13.00, 110, 340), (11.40, 75, 424)], 6, 7, 20)

# Gegenprobe "jede Zeile sofort gerundet" für Ü 4.29
g = {}
g['MGK'] = r2(31 * 0.25); g['MK'] = r2(31) + g['MGK']
g['FL1'] = r2(13 * 110 / 60); g['FGK1'] = r2(g['FL1'] * D('3.40'))
g['FL2'] = r2(D('11.40') * 75 / 60); g['FGK2'] = r2(g['FL2'] * D('4.24'))
g['HK'] = g['MK'] + g['FL1'] + g['FGK1'] + g['FL2'] + g['FGK2']
g['SK'] = g['HK'] + r2(g['HK'] * D('0.06')) + r2(g['HK'] * D('0.07'))
g['NVP'] = g['SK'] + r2(g['SK'] * D('0.20'))
BVP_GERUNDET = g['NVP'] + r2(g['NVP'] * D('0.20'))

# ======================================================================= Bausteine


def card(nr, titel, inhalt, extra=''):
    return f'''<section class="card {extra}"><header><span class="nr">{nr}</span><h2>{titel}</h2></header>
<div class="body">{inhalt}</div></section>'''


def schema(zeilen):
    """zeilen: (op, text, zusatz, ergebnis?)"""
    h = '<div class="schema">'
    for op, text, zus, erg in zeilen:
        cls = 'erg' if erg else ''
        z = f' <span class="zus">{zus}</span>' if zus else ''
        h += f'<div class="row {cls}"><span class="op">{op}</span><span class="t">{text}{z}</span></div>'
    return h + '</div>'


def formel(links, rechts, badge=''):
    b = f' <span class="badge">{badge}</span>' if badge else ''
    return f'<div class="f"><span class="l">{links}</span><span class="eq">=</span><span class="r">{rechts}</span>{b}</div>'


def legende(paare):
    return '<div class="leg">' + ' '.join(f'<span><b>{a}</b> {b}</span>' for a, b in paare) + '</div>'


def achtung(punkte, titel='Achtung'):
    return f'<div class="achtung"><b>{titel}:</b><ul>' + ''.join(f'<li>{p}</li>' for p in punkte) + '</ul></div>'


def bsp(text):
    return f'<div class="bsp">{text}</div>'


# ======================================================================= Block 1
b1 = card(1, 'Kalkulatorische Abschreibung',
          formel('<b>kalk. AfA</b>', fr('WBW − RW', 'ND'))
          + formel('<b>WBW</b>', 'AW × ' + fr('Index aktuelles Jahr', 'Index Kaufjahr'))
          + formel('<b>AW</b>', 'Kaufpreis netto − Rabatt − Skonto<br>+ Transport netto + Montage netto', 'ergänzt')
          + formel('<b>Netto</b>', 'Brutto ÷ 1,20 <span class="zus">(10 %: ÷ 1,10 · 13 %: ÷ 1,13)</span>')
          + achtung([
              'Im Kaufjahr ist WBW = AW (beide Indexwerte gleich).',
              'RW immer <b>netto</b> einsetzen. Ob der Restwert auch indexiert wird, sagt die Angabe.',
              'Nicht in den AW: Zinsen, Finanzierungskosten, Schulungen.',
              'Keine Halbjahresregel, die gilt nur für die steuerliche AfA.',
              'Taschenrechner: Klammer um den ganzen Zähler (WBW − RW).'])
          + legende([('kalk. AfA', 'kalkulatorische Abschreibung'), ('WBW', 'Wiederbeschaffungswert'),
                     ('AW', 'Anschaffungswert'), ('RW', 'Restwert netto'), ('ND', 'Nutzungsdauer (Jahre)')]))

# ======================================================================= Block 2
b2 = card(2, 'Verkaufspreis im Handel',
          schema([('', 'Einstandspreis (EP)', '', False),
                  ('+', 'Rohaufschlag', '(% vom EP)', False),
                  ('=', 'Nettoverkaufspreis (NVP)', '', True),
                  ('+', '20 % USt', '(% vom NVP)', False),
                  ('=', 'Bruttoverkaufspreis (BVP)', '', True)])
          + formel('<b>Rohgewinn</b>', 'NVP − EP')
          + formel('<b>Rohaufschlag %</b>', fr('(NVP − EP) × 100', 'EP'))
          + formel('<b>Handelsspanne %</b>', fr('(NVP − EP) × 100', 'NVP'))
          + formel('<b>max. EP</b>', 'NVP × (1 − ' + fr('Handelsspanne', '100') + ')', 'korrigiert')
          + formel('<b>NVP</b>', 'EP × (1 + ' + fr('Rohaufschlag', '100') + ')  <span class="zus">oder</span>  BVP ÷ 1,20')
          + formel('<b>Handelsspanne %</b>', fr('Rohaufschlag × 100', '100 + Rohaufschlag'))
          + formel('<b>Rohaufschlag %</b>', fr('Handelsspanne × 100', '100 − Handelsspanne'))
          + bsp(f'<b>Kontrolle</b> (eigene Zahlen): EP {eur(EP2)}&nbsp;€, Rohaufschlag {ganz(RA2)}&nbsp;% → NVP {eur(NVP2)}&nbsp;€, '
                f'BVP {eur(BVP2)}&nbsp;€, Handelsspanne {ganz(HS2)}&nbsp;%. Rückwärts: {eur(NVP2)} × (1 − {ganz(HS2)}/100) = '
                f'<b>{eur(MAXEP2)} €</b> ✓')
          + legende([('EP', 'Einstandspreis'), ('NVP', 'Nettoverkaufspreis'), ('BVP', 'Bruttoverkaufspreis'),
                     ('USt', 'Umsatzsteuer')]))

# ======================================================================= Block 3 + 4
kopf = [('', 'Bruttopreis', '(= Menge × Stückpreis)', False),
        ('−', 'Umsatzsteuer', '(= Brutto ÷ 6, <u>nicht</u> 20 % vom Brutto)', False),
        ('=', 'Nettopreis', '(= Brutto ÷ 1,20)', True),
        ('−', 'Rabatt', '(% vom Nettopreis)', False),
        ('=', 'rabattierter Preis', '', True)]
b3 = card(3, 'Einstandspreis: Verkäufer der Ware stellt Bezugsspesen in Rechnung',
          schema(kopf + [('+', 'Bezugsspesen netto', '', False),
                         ('=', 'Zwischensumme', '', True),
                         ('−', 'Skonto', '(% von der Zwischensumme)', False),
                         ('=', 'Einstandspreis', '', True)])
          + '<p class="hinweis">Skonto gilt hier auch für die Bezugsspesen, weil sie auf derselben Rechnung stehen.</p>')
b4 = card(4, 'Einstandspreis: Dritter (z. B. Spediteur) stellt Bezugsspesen in Rechnung',
          schema(kopf + [('−', 'Skonto', '(% vom rabattierten Preis)', False),
                         ('=', 'Kassapreis', '', True),
                         ('+', 'Bezugsspesen netto', '(brutto ÷ 1,20)', False),
                         ('=', 'Einstandspreis', '', True)])
          + '<p class="hinweis">Netto angegeben? Dann direkt beim Nettopreis starten.</p>')

vgl = f'''<table class="vgl"><tr><th></th><th>Block 3</th><th>Block 4</th></tr>
<tr><td>rabattierter Preis</td><td>{eur(rp)}</td><td>{eur(rp)}</td></tr>
<tr><td>+ Bezugsspesen / − Skonto</td><td>+ {eur(sp)} = {eur(zw3)}</td><td>− {eur(sk4)} = {eur(kp4)}</td></tr>
<tr><td>− Skonto / + Bezugsspesen</td><td>− {eur(sk3)}</td><td>+ {eur(sp)}</td></tr>
<tr class="erg"><td>Einstandspreis</td><td>{eur(ep3)} €</td><td>{eur(ep4)} €</td></tr></table>'''
b4b = card(5, 'Angebotsvergleich',
           formel('<b>EP je Stück</b>', fr('Einstandspreis gesamt', 'Menge'))
           + formel('<b>Ersparnis</b>', 'höherer EP − niedrigerer EP')
           + formel('<b>Ersparnis %</b>', fr('Ersparnis × 100', 'höherer EP'), 'neu')
           + '<p class="hinweis">Jedes Angebot einzeln rechnen, dann das mit dem <b>niedrigeren Einstandspreis</b> wählen. '
             'Bei verschiedenen Mengen je Stück vergleichen. Mengenrabatt nur, wenn die Mindestmenge erreicht ist.</p>'
           + bsp(f'<b>Gleiche Zahlen, anderes Ergebnis</b> (eigene Zahlen): {MENGE}&nbsp;Stk à {eur(STK_BR)} € brutto, '
                 f'{ganz(RAB)}&nbsp;% Rabatt, {ganz(SKO)}&nbsp;% Skonto, Bezugsspesen {eur(SP_BR)} € brutto') + vgl)

# ======================================================================= Block 6 (Stundensätze)
schritte = [
    ('Direkte Stunden je Gruppe', 'Gesamtstunden × direkt verrechenbar&nbsp;% / 100'),
    ('Direkte Stunden gesamt', 'direkte Meisterstd. + direkte Gesellenstd.'),
    ('Meisterstundenlohn', 'Gesellenstundenlohn × (1 + Dispositionszuschlag / 100)'),
    ('Direkte Löhne je Gruppe', 'direkte Stunden × Stundenlohn'),
    ('Lohnnebenkosten (LNK)', 'direkte Löhne gesamt × LNK-Satz / 100'),
    ('Materialgemeinkosten', 'MEK × MGK-Zuschlag / 100'),
    ('Restliche GK', 'Gesamtkosten − MEK − MGK − direkte Löhne − LNK'),
    ('GK-Stundensatz', 'restliche GK ÷ direkte Stunden gesamt'),
    ('<b>Selbstkosten je Stunde</b>', '<b>Stundenlohn × (1 + LNK-Satz / 100) + GK-Stundensatz</b> <span class="zus">je Gruppe</span>'),
    ('Verkaufspreis je Stunde', 'Selbstkosten × (1 + Gewinn / 100) × 1,20 <span class="badge">neu</span>'),
]
b5 = card(6, 'Selbstkosten-Stundensätze (Meister / Geselle)',
          '<table class="steps">' + ''.join(f'<tr><td class="nr">{i}</td><td>{a}</td><td>= {b}</td></tr>'
                                            for i, (a, b) in enumerate(schritte, 1)) + '</table>'
          + achtung([
              'Beim Meister den <b>Meisterstundenlohn</b> aus Schritt 3 einsetzen.',
              'Schritt 7: Meisterlöhne nur abziehen, wenn sie in den Gesamtkosten enthalten sind.',
              'Löhne der nicht verrechenbaren Stunden bleiben in den restlichen GK.']))

# ======================================================================= Block 6
t26 = f'''<table class="bab"><tr><th>Ü 4.26</th><th>Material</th><th>Fert. 1</th><th>Fert. 2</th><th>Verwaltung</th></tr>
<tr><td>Summe GK</td><td>{ganz(gkM)}</td><td>{ganz(gkF1)}</td><td>{ganz(gkF2)}</td><td>{ganz(gkV)}</td></tr>
<tr><td>Basis</td><td>{ganz(FM)} <i>MEK</i></td><td>{ganz(FL1)} <i>FL</i></td><td>{ganz(MH)} <i>Mh</i></td><td>{ganz(HK26)} <i>HK</i></td></tr>
<tr class="erg"><td>Satz</td><td>{eur(u26['mgk'])} %</td><td>{eur(u26['fgk1'])} %</td><td>{eur(u26['msh'])} €/h</td><td>{eur(u26['vw'])} %</td></tr></table>'''
b6 = card(7, 'Kostenstellenrechnung (BAB)',
          formel('<b>LNK</b>', 'Löhne × ' + fr('LNK-Satz', '100') + '  <span class="zus">GNK = Gehälter × GNK-Satz / 100</span>')
          + formel('<b>MGK-Satz %</b>', fr('MGK × 100', 'MEK'))
          + formel('<b>FGK-Satz %</b>', fr('FGK × 100', 'FL derselben Stelle'))
          + formel('<b>Maschinenstundensatz</b>', fr('FGK der Maschinenstelle', 'Maschinenstunden') + ' <span class="zus">in €/h</span>')
          + formel('<b>HK</b>', 'MEK + MGK + FL + FGK <span class="zus">(alle Fertigungsstellen)</span>')
          + formel('<b>VwGK-Satz %</b>', fr('VwGK × 100', 'HK') + '  <span class="zus">VtGK-Satz gleich, mit VtGK</span>')
          + '<p class="hinweis">Fertigungsmaterial und Fertigungslöhne sind <b>Einzelkosten</b>: nicht in die Summe GK, '
            'nur ihre LNK. Hilfslöhne sind Gemeinkosten ihrer Stelle.</p>'
          + t26
          + bsp(f'<b>Ü 4.27:</b> MGK {eur(u27["mgk"])}&nbsp;% · FGK {eur(u27["fgk"])}&nbsp;% · HK {ganz(HK27)}&nbsp;€ · '
                f'VwGK {eur(u27["vw"])}&nbsp;%'))

# ======================================================================= Block 7


def zrow(op, pos, a, b, erg=False):
    return f'<tr class="{"erg" if erg else ""}"><td class="op">{op}</td><td>{pos}</td><td>{a}</td><td>{b}</td></tr>'


def pz(s, v):
    return f'<span class="pz">{s} %</span> {eur(v)}'


a, b = k28, k29
t7 = '<table class="zk"><tr><th></th><th>Position</th><th>Ü 4.28</th><th>Ü 4.29</th></tr>' + ''.join([
    zrow('', 'Materialeinzelkosten (MEK)', eur(a['MEK']), eur(b['MEK'])),
    zrow('+', 'Materialgemeinkosten', pz(38, a['MGK']), pz(25, b['MGK'])),
    zrow('=', 'Materialkosten', eur(a['MK']), eur(b['MK']), True),
    zrow('', 'Fertigungslohn 1 <span class="zus">Lohn × min ÷ 60</span>', eur(a['FL1']), eur(b['FL1'])),
    zrow('+', 'Fertigungsgemeinkosten 1', pz(320, a['FGK1']), pz(340, b['FGK1'])),
    zrow('', 'Fertigungslohn 2', '–', eur(b['FL2'])),
    zrow('+', 'Fertigungsgemeinkosten 2', '–', pz(424, b['FGK2'])),
    zrow('=', 'Fertigungskosten', eur(a['FK']), eur(b['FK']), True),
    zrow('=', 'Herstellkosten (MK + FK)', eur(a['HK']), eur(b['HK']), True),
    zrow('+', 'Verwaltungsgemeinkosten', pz(7, a['VW']), pz(6, b['VW'])),
    zrow('+', 'Vertriebsgemeinkosten', pz(5, a['VT']), pz(7, b['VT'])),
    zrow('=', 'Selbstkosten', eur(a['SK']), eur(b['SK']), True),
    zrow('+', 'Gewinnaufschlag', '–', pz(20, b['GEW'])),
    zrow('=', 'Nettoverkaufspreis', '–', eur(b['NVP']), True),
    zrow('+', 'Umsatzsteuer', '–', pz(20, b['UST'])),
    zrow('=', 'Bruttoverkaufspreis', '–', eur(b['BVP']), True)]) + '</table>'
b7 = card(8, 'Zuschlagskalkulation (je Stück)',
          formel('<b>Kosten je Stück</b>', 'Satz je Stunde × ' + fr('Minuten', '60'))
          + '<p class="hinweis" style="margin-top:0">Satz je Stunde = <b>Stundenlohn</b> → Fertigungslohn, '
            '<b>Maschinenstundensatz</b> → Maschinenkosten.</p>'
          + t7 + '<p class="hinweis">Alle Beträge in € je Stück. Ü 4.28 endet bei den Selbstkosten.</p>')

# ======================================================================= Block 8
basis = [('Rabatt', 'Nettopreis'), ('Skonto', 'rabattierter Preis (Block 3: Zwischensumme)'),
         ('Rohaufschlag', 'Einstandspreis'), ('Handelsspanne', 'Nettoverkaufspreis'),
         ('Umsatzsteuer', 'Nettopreis / NVP'), ('LNK / GNK', 'Löhne / Gehälter'),
         ('Dispositionszuschlag', 'Gesellenstundenlohn'), ('MGK', 'Materialeinzelkosten'),
         ('FGK', 'Fertigungslöhne derselben Stelle'), ('VwGK / VtGK', 'Herstellkosten'),
         ('Gewinn', 'Selbstkosten')]
b8 = card(9, 'Worauf bezieht sich welcher %-Satz?',
          '<table class="basis"><tr><th>Zuschlag / Abzug</th><th>Basis (= 100 %)</th></tr>'
          + ''.join(f'<tr><td>{x}</td><td>{y}</td></tr>' for x, y in basis) + '</table>'
          + achtung([
              'Zwischenergebnisse <b>ungerundet</b> weiterrechnen, erst am Ende auf 2 Kommastellen runden. '
              f'Ü 4.29 sofort gerundet ergibt {eur(BVP_GERUNDET)} € statt {eur(b["BVP"])} €.',
              'Immer zuerst alles auf <b>netto</b> bringen, dann rechnen.',
              'Einheit dazuschreiben: Maschinenstundensatz in €/h, Zuschlagssätze in %.'], 'Merke'))

# ======================================================================= Seite
CSS = '''
@page { size: A4; margin: 9mm 9mm 9mm 9mm; }
* { box-sizing: border-box; }
body { font-family: 'Inter', sans-serif; font-size: 8.6pt; line-height: 1.32; color: #1b2430; margin: 0; }
.page { height: 278mm; display: flex; flex-direction: column; break-after: page; }
.page:last-child { break-after: auto; }
.top { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #1f5c8a;
       padding-bottom: 1.2mm; margin-bottom: 3mm; }
.top h1 { font-size: 14pt; margin: 0; color: #163f61; letter-spacing: -0.2px; }
.top .s { color: #5a6878; font-size: 8pt; }
.cols { display: flex; gap: 3.5mm; flex: 1; align-items: flex-start; }
.col { flex: 1; display: flex; flex-direction: column; gap: 3.5mm; min-width: 0; }
.fuss { font-size: 7pt; color: #7a8695; text-align: right; margin-top: 1mm; }
.card { border: 1px solid #cfd9e4; border-radius: 6px; overflow: hidden; break-inside: avoid; background: #fff; }
.card header { background: #1f5c8a; color: #fff; display: flex; align-items: center; gap: 2.4mm; padding: 1.8mm 3mm; }
.card header .nr { background: #fff; color: #1f5c8a; border-radius: 50%; min-width: 5.6mm; height: 5.6mm;
                   display: inline-flex; align-items: center; justify-content: center; font-weight: 800;
                   font-size: 8pt; padding: 0 1mm; border-radius: 3mm; }
.card h2 { font-size: 10pt; margin: 0; font-weight: 700; line-height: 1.2; }
.card .body { padding: 2.2mm 3mm 2.4mm 3mm; }
.f { display: flex; align-items: center; gap: 1.6mm; margin: 1.1mm 0; flex-wrap: wrap; }
.f .l { white-space: nowrap; }
.f .r { display: inline-flex; align-items: center; gap: 1mm; flex-wrap: wrap; }
.frac { display: inline-flex; flex-direction: column; text-align: center; vertical-align: middle; margin: 0 0.6mm; }
.frac .n { border-bottom: 0.9px solid #1b2430; padding: 0 1.2mm 0.2mm; }
.frac .d { padding: 0.2mm 1.2mm 0; }
.badge { font-size: 6.6pt; font-weight: 700; text-transform: uppercase; letter-spacing: .3px; color: #fff;
         background: #c2410c; border-radius: 2px; padding: 0.2mm 1.2mm; }
.zus { color: #5a6878; font-size: 7.6pt; font-weight: 400; }
.schema { background: #eef3f8; border-radius: 4px; padding: 1.2mm 3mm; margin: 0 0 1.6mm 0; }
.schema .row { display: flex; gap: 2mm; padding: 0.55mm 0; }
.schema .row.erg { border-top: 1px solid #1b2430; font-weight: 700; }
.schema .op { color: #1f5c8a; font-weight: 800; width: 3mm; text-align: center; }
.achtung { background: #fff7e6; border-left: 3px solid #d97706; padding: 1.2mm 2.4mm; margin: 1.8mm 0 1.2mm;
           border-radius: 0 3px 3px 0; }
.achtung ul { margin: 0.4mm 0 0 0; padding-left: 4mm; }
.achtung li { margin: 0.25mm 0; }
.bsp { background: #eef3f8; border-radius: 3px; padding: 1.2mm 2.4mm; margin-top: 1.6mm; }
.hinweis { margin: 1.4mm 0 0; color: #34404d; }
.leg { border-top: 1px dashed #cfd9e4; margin-top: 1.8mm; padding-top: 1.2mm; font-size: 7.6pt; color: #34404d;
       display: flex; flex-wrap: wrap; gap: 0.6mm 3mm; }
.leg b { color: #1f5c8a; }
table { border-collapse: collapse; width: 100%; margin-top: 1.6mm; font-size: 8pt; }
th { background: #1f5c8a; color: #fff; font-weight: 600; padding: 0.9mm 1.6mm; text-align: right; }
th:first-child, th:nth-child(2) { text-align: left; }
td { border-bottom: 1px solid #dde5ee; padding: 0.75mm 1.6mm; text-align: right; white-space: nowrap; }
td:first-child { text-align: left; }
tr.erg td { font-weight: 700; background: #eef3f8; }
.bab td:first-child { font-weight: 600; } .bab i { color: #5a6878; font-style: normal; font-size: 7pt; }
.bab th:nth-child(2) { text-align: right; }
.vgl th:nth-child(2) { text-align: right; } .vgl td { font-size: 7.8pt; }
.zk td.op { color: #1f5c8a; font-weight: 800; width: 3mm; text-align: center; padding: 0.6mm 0.6mm; }
.zk td:nth-child(2) { text-align: left; } .zk th:first-child { width: 3mm; }
.zk .pz { color: #5a6878; font-size: 7pt; margin-right: 1mm; }
.basis td { text-align: left; white-space: normal; } .basis th { text-align: left; }
.basis td:first-child { font-weight: 600; width: 34%; }
.steps { margin-top: 0; } .steps td { text-align: left; white-space: normal; vertical-align: top; padding: 0.8mm 1.2mm; }
.steps td.nr { color: #1f5c8a; font-weight: 800; width: 4mm; text-align: right; }
.steps td:nth-child(2) { width: 37%; font-weight: 600; }
.steps tr:nth-last-child(2) td { background: #eef3f8; }
'''


def seite(nr, cols, titel=False):
    kopf = ('<div class="top"><h1>Formelblatt Kostenrechnung</h1>'
            '<span class="s">korrigierte Fassung · Kontrollwerte aus Ü 4.26–4.29 · Netto = Brutto ÷ 1,20</span></div>'
            if titel else '')
    spalten = ''.join(f'<div class="col">{"".join(c)}</div>' for c in cols)
    return f'<div class="page">{kopf}<div class="cols">{spalten}</div><div class="fuss">Seite {nr} von 2</div></div>'


html = f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Formelblatt Kostenrechnung</title>
<style>{CSS}</style></head><body>
{seite(1, [[b1, b2], [b3, b4, b4b]], titel=True)}
{seite(2, [[b5, b6], [b7, b8]])}
</body></html>'''

out = sys.argv[1] if len(sys.argv) > 1 else 'formelblatt.html'
open(out, 'w', encoding='utf-8').write(html)

# Kontrollausgabe
print('Block 2:', NVP2, BVP2, HS2, MAXEP2)
print('Block 3/4:', round(ep3, 2), round(ep4, 2))
print('Ü 4.26:', gkM, gkF1, gkF2, gkV, HK26, {k: round(v, 4) for k, v in u26.items()})
print('Ü 4.27:', gk7, HK27, {k: round(v, 4) for k, v in u27.items()})
print('Ü 4.28 SK:', round(k28['SK'], 4), ' Ü 4.29 BVP:', round(k29['BVP'], 4), ' gerundet:', BVP_GERUNDET)
