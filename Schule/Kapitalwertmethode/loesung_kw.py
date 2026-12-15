"""Lösung Kapitalwertmethode Huber-AG: Kapitalwert, dynamische Amortisationsdauer, dynamische Rentabilität
(= interner Zinssatz, Interpolation zwischen zwei Probezinssätzen). Alle Werte für die Heftseiten kommen von hier."""
from decimal import Decimal, ROUND_HALF_UP

I = 0.10
MODELLE = {
    'A': dict(AW=150000, L=22000, R=[40000, 42000, 51000, 38000, 18000]),
    'B': dict(AW=115000, L=10000, R=[30000, 35000, 41000, 23000, 24000]),
}
PROBE = (0.12, 0.13)          # Probezinssätze für den internen Zinssatz


def r2(x, nk=2):
    q = Decimal(1).scaleb(-nk)
    return float(Decimal(str(x)).quantize(q, ROUND_HALF_UP))


def de(x, nk=2):
    s = f"{r2(x, nk):,.{nk}f}"
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def faktor(i, t, nk=6):
    """Abzinsungsfaktor wie in der Zinstabelle, auf 6 Nachkommastellen gerundet."""
    return r2(1 / (1 + i) ** t, nk)


def kapitalwert(m, i):
    """Rechnet mit den gerundeten Tabellenfaktoren und gerundeten Barwerten (wie auf der Heftseite)."""
    rows, kum = [], 0.0
    for t, R in enumerate(m['R'], 1):
        f = faktor(i, t); bw = r2(R * f); kum = r2(kum + bw)
        rows.append((t, R, f, bw, kum))
    fL = faktor(i, len(m['R'])); bwL = r2(m['L'] * fL)
    summe = r2(sum(r[3] for r in rows) + bwL)
    return dict(rows=rows, fL=fL, bwL=bwL, summe=summe, kw=r2(summe - m['AW']))


def amortisation(m, k):
    """Dynamische Amortisationsdauer: Jahr, in dem die kumulierten Barwerte (letztes Jahr inkl. Liquidationserlös)
    den Anschaffungswert erreichen, innerhalb des Jahres linear interpoliert."""
    kum_vor = 0.0
    for t, R, f, bw, kum in k['rows']:
        bw_jahr = bw + (k['bwL'] if t == len(k['rows']) else 0)
        if kum_vor + bw_jahr >= m['AW']:
            fehlt = r2(m['AW'] - kum_vor)
            return dict(t_voll=t - 1, kum_vor=kum_vor, fehlt=fehlt, bw_jahr=r2(bw_jahr),
                        anteil=fehlt / bw_jahr, dauer=t - 1 + fehlt / bw_jahr)
        kum_vor = r2(kum_vor + bw)
    return None


def interner_zins(m):
    i1, i2 = PROBE
    k1, k2 = kapitalwert(m, i1), kapitalwert(m, i2)
    r = i1 + k1['kw'] * (i2 - i1) / (k1['kw'] - k2['kw'])
    return dict(k1=k1, k2=k2, r=r)


def exakter_irr(m):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        v = sum(R / (1 + mid) ** t for t, R in enumerate(m['R'], 1)) + m['L'] / (1 + mid) ** len(m['R']) - m['AW']
        lo, hi = (mid, hi) if v > 0 else (lo, mid)
    return mid


ERG = {}
for name, m in MODELLE.items():
    k = kapitalwert(m, I)
    ERG[name] = dict(k=k, amo=amortisation(m, k), irr=interner_zins(m), irr_exakt=exakter_irr(m))

if __name__ == '__main__':
    for name, m in MODELLE.items():
        e = ERG[name]; k = e['k']
        print(f'=== Modell {name} ===')
        for t, R, f, bw, kum in k['rows']:
            print(f'  {t}  {de(R,0):>8}  {f:.6f}  {de(bw):>10}  kum {de(kum):>11}')
        print(f'  L {de(m["L"],0)} · {k["fL"]:.6f} = {de(k["bwL"])}')
        print(f'  Summe Barwerte {de(k["summe"])}  - AW {de(m["AW"])}  = Kapitalwert {de(k["kw"])}')
        exakt = sum(R / 1.1 ** t for t, R in enumerate(m['R'], 1)) + m['L'] / 1.1 ** 5 - m['AW']
        print(f'  (exakt ohne Rundung: {exakt:.2f})   Kapitalwertrate {k["kw"]/m["AW"]*100:.2f} %')
        a = e['amo']
        print(f'  Amortisation: nach {a["t_voll"]} J. kum {de(a["kum_vor"])}, fehlt {de(a["fehlt"])}, '
              f'Barwert Jahr {a["t_voll"]+1} {de(a["bw_jahr"])} -> {a["anteil"]:.4f} -> {de(a["dauer"])} Jahre')
        z = e['irr']
        print(f'  Kapitalwert 12 %: Summe {de(z["k1"]["summe"])} -> {de(z["k1"]["kw"])};  13 %: Summe {de(z["k2"]["summe"])} -> {de(z["k2"]["kw"])}')
        print(f'  interner Zinssatz (Interpolation) {z["r"]*100:.4f} %  -> {de(z["r"]*100)} %   exakt {e["irr_exakt"]*100:.4f} %')
