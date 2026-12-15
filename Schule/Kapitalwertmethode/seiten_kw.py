"""Heftseiten Kapitalwertmethode (Huber-AG) in der Handschrift aus der Schriftprobe.
Aufruf (im Ordner Schule/Kapitalwertmethode):
    python3 seiten_kw.py vorbereiten     # einmalig: Glyphen-Bibliothek + Karogitter in cache/ (nach Containerwechsel)
    python3 seiten_kw.py preview|final [seite]"""
import sys, os, pickle, random, math, subprocess
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..', 'Hausuebung_Kostenstellenrechnung'))
import heft
from loesung_kw import MODELLE, ERG, PROBE, de, faktor

UP = '/root/.claude/uploads/a12a72ca-1e1f-5f0a-9d9d-c465b27ff07e/'
CACHE = os.path.join(HIER, 'cache')
XL, XR = 27.0, 179.0
S_TXT, S_TAB, S_HEAD = 0.68, 0.62, 0.74
LIFT = 0.55


def vorbereiten():
    os.makedirs(CACHE, exist_ok=True)
    subprocess.run([sys.executable, 'build_lib.py', os.path.join(CACHE, 'lib.pkl')], check=True,
                   cwd=os.path.join(HIER, '..', 'Hausuebung_Kostenstellenrechnung'))
    for n, pitch in (('bec61ce8', 28), ('bd38cdaa', None)):
        nodes, p, bad = heft.track_grid(heft.load(UP + n + '-image.jpg'), pitch=pitch)
        pickle.dump(dict(nodes=heft.clean_nodes(nodes), pitch=p), open(os.path.join(CACHE, 'nodes_%s.pkl' % n), 'wb'))


class Writer:
    """y-Werte = untere Karolinie der Kästchenzeile."""
    def __init__(self, p, seed):
        self.p, self.r = p, random.Random(seed)

    def ang(self, k=1.0):
        return self.r.uniform(-0.45, 0.45) * k

    def t(self, x, y, s, size=S_TXT, ang=None, jit=0.7):
        a = self.ang() if ang is None else ang
        x = x + self.r.uniform(-jit, jit); yb = y - LIFT + self.r.uniform(-0.2, 0.15)
        x1 = self.p.text(x, yb, s, size, a)
        assert XL - 1.5 <= x and x1 <= XR + 1.5, ('außerhalb', s, round(x, 1), round(x1, 1))
        return x, x1, yb

    def rt(self, xr, y, s, size=S_TAB, jit=0.5):
        a = self.ang(0.5)
        xr = xr + self.r.uniform(-jit, jit); yb = y - LIFT + self.r.uniform(-0.2, 0.15)
        x0 = self.p.rtext(xr, yb, s, size, a)
        assert XL - 1.5 <= x0 and xr <= XR + 1.5, ('außerhalb', s)
        return x0, xr, yb

    def kopf(self, y):
        return y - 0.7          # Tabellenkopf etwas höher, damit die Linie darunter frei bleibt

    def ct(self, xa, xb, y, s, size=S_TAB):
        w = self.p.width(s, size)
        return self.t((xa + xb) / 2 - w / 2, y, s, size, jit=0.4)

    def tb(self, x, yb, s, size=S_TXT, jit=0.3):
        x = x + self.r.uniform(-jit, jit)
        x1 = self.p.text(x, yb + self.r.uniform(-0.15, 0.15), s, size, self.ang(0.4))
        assert XL - 1.5 <= x and x1 <= XR + 1.5, ('außerhalb', s)
        return x, x1

    def hline(self, x1, x2, y):
        """Waagrechte Linie; hängt nur leicht nach unten durch (weg von der Schrift darüber)."""
        r = self.r
        xa, xb = x1 + r.uniform(-.5, .5), x2 + r.uniform(-.6, .6)
        ya, yb = y + 0.2 + r.uniform(-.1, .1), y + 0.2 + r.uniform(-.15, .15)
        pts = self.p.curve([(xa, ya), ((xa + xb) / 2, (ya + yb) / 2 + abs(r.gauss(0, .25))), (xb, yb)])
        self.p.stroke(pts)

    def vline(self, x, y1, y2):
        self.p.line(x + self.r.uniform(-.3, .3), y1 + self.r.uniform(-.4, .4), x + self.r.uniform(-.5, .5), y2 + self.r.uniform(-.4, .4))

    def rahmen(self, x0, x1, yb, h=4.3):
        """Handgezeichneter Kasten um Text mit Grundlinie yb (neu: statt Doppelunterstreichung)."""
        r = self.r
        self.p.box(x0 - 1.4 + r.uniform(-.3, .3), yb - h - 0.9 + r.uniform(-.2, .2), x1 + 1.6 + r.uniform(-.3, .3), yb + 1.3 + r.uniform(-.2, .2))

    def kasten_titel(self, y, s):
        x0, x1, yb = self.t(XL + 2, y, s, S_HEAD, ang=self.r.uniform(-0.2, 0.25), jit=0.3)
        self.rahmen(x0, x1, yb, 4.9)
        return x1

    def unter_titel(self, y, s, size=S_TXT * 1.05):
        x0, x1, yb = self.t(XL + 1, y, s, size, jit=0.3)
        self.p.line(x0 - 0.3, yb + 1.0, x1 + 0.8, yb + 1.0 + self.r.uniform(-.25, .25))
        return x1

    def bruch(self, x, ybar, num, den, size=S_TAB):
        wn, wd = self.p.width(num, size), self.p.width(den, size); wb = max(wn, wd) + 3
        self.tb(x + (wb - wn) / 2, ybar - LIFT, num, size)
        self.p.line(x, ybar - 0.1, x + wb, ybar - 0.1 + self.r.uniform(-.3, .3))
        self.tb(x + (wb - wd) / 2, ybar + 5 - LIFT, den, size)
        return x + wb + 1.0


# --------------------------------------------------------------------------- Bausteine
def barwert_tabelle(w, y_head, name):
    """Kapitalwert bei 10 %: Jahr | Rückfluss | Abzinsungsfaktor | Barwert | kumuliert"""
    m, k = MODELLE[name], ERG[name]['k']
    C = dict(jahr=(XL + 1, XL + 10), rf=60, f=106, bw=139, kum=175)
    yk = w.kopf(y_head)
    w.t(C['jahr'][0], yk, 'Jahr', S_TAB * 0.95, jit=0.3)
    w.rt(C['rf'], yk, 'Rückfluss', S_TAB * 0.95)
    w.rt(C['f'], yk, 'Abzinsungsfaktor', S_TAB * 0.95)
    w.rt(C['bw'], yk, 'Barwert', S_TAB * 0.95)
    w.rt(C['kum'], yk, 'kumuliert', S_TAB * 0.95)
    w.hline(XL - 0.5, XR - 3, y_head + 0.1)
    w.vline(XL + 12.5, y_head - 5.2, y_head + 5 * 6 + 0.5)
    y = y_head
    for t, R, f, bw, kum in k['rows']:
        y += 5
        w.ct(C['jahr'][0], C['jahr'][1], y, str(t), S_TAB)
        w.rt(C['rf'], y, de(R, 0)); w.rt(C['f'], y, f'{f:.6f}'.replace('.', ','))
        w.rt(C['bw'], y, de(bw)); w.rt(C['kum'], y, de(kum))
    y += 5
    w.t(XL + 14, y, 'Liquidationserlös ' + de(m['L'], 0), S_TAB * 0.92, jit=0.2)
    w.rt(C['f'], y, f"{k['fL']:.6f}".replace('.', ',')); w.rt(C['bw'], y, de(k['bwL'])); w.rt(C['kum'], y, de(k['summe']))
    w.hline(C['bw'] - 25, C['bw'] + 1.5, y + 0.1)
    y += 5
    w.rt(C['f'], y, 'Summe der Barwerte', S_TAB); w.rt(C['bw'], y, de(k['summe']))
    y += 5
    w.rt(C['f'], y, '- Anschaffungswert', S_TAB); w.rt(C['bw'], y, de(m['AW']))
    w.hline(C['bw'] - 25, C['bw'] + 1.5, y + 0.1)
    y += 5
    w.rt(C['f'], y, '= Kapitalwert', S_TXT)
    x0, x1, yb = w.rt(C['bw'], y, de(k['kw']) + ' €', S_TXT)
    w.rahmen(x0, x1, yb)
    return y, C


def probe_tabelle(w, y_top, name):
    """Kapitalwert bei den Probezinssätzen 12 % und 13 % (Jahr 5 mit Liquidationserlös)."""
    m = MODELLE[name]; z = ERG[name]['irr']
    C = dict(jahr=(XL + 1, XL + 9), rf=59, f1=85, b1=113, f2=139, b2=171)
    w.ct(64, C['b1'], y_top, 'Probezinssatz 12 %', S_TAB * 0.95)
    w.ct(C['b1'] + 4, C['b2'], y_top, 'Probezinssatz 13 %', S_TAB * 0.95)
    y_head = y_top + 5
    yk = w.kopf(y_head)
    w.t(C['jahr'][0], yk, 'Jahr', S_TAB * 0.92, jit=0.2)
    w.rt(C['rf'], yk, 'Rückfluss', S_TAB * 0.92, jit=0.2)
    for col, s in (('f1', 'Faktor'), ('b1', 'Barwert'), ('f2', 'Faktor'), ('b2', 'Barwert')):
        w.rt(C[col], yk, s, S_TAB * 0.95)
    w.hline(XL - 0.5, XR - 3, y_head + 0.1)
    w.vline(C['b1'] + 2.5, y_top - 5.2, y_head + 5 * 8 + 0.5)
    y = y_head
    for t, R in enumerate(m['R'], 1):
        y += 5
        Rt = R + (m['L'] if t == len(m['R']) else 0)
        w.ct(C['jahr'][0], C['jahr'][1], y, str(t), S_TAB)
        w.rt(C['rf'], y, de(Rt, 0))
        for kk, fc, bc in ((z['k1'], 'f1', 'b1'), (z['k2'], 'f2', 'b2')):
            i = PROBE[0] if fc == 'f1' else PROBE[1]
            f = faktor(i, t); w.rt(C[fc], y, f'{f:.6f}'.replace('.', ','))
            # Barwert der Zeile (Jahr 5: Rückfluss + Liquidationserlös zusammen, ergibt dieselbe Summe)
            w.rt(C[bc], y, de(kk['rows'][t - 1][3] + (kk['bwL'] if t == len(m['R']) else 0)))
    w.hline(C['b1'] - 24, C['b1'] + 1.5, y + 0.1); w.hline(C['b2'] - 24, C['b2'] + 1.5, y + 0.1)
    y += 5
    w.t(C['jahr'][0], y, 'Summe', S_TAB, jit=0.3)
    w.rt(C['b1'], y, de(z['k1']['summe'])); w.rt(C['b2'], y, de(z['k2']['summe']))
    y += 5
    w.t(C['jahr'][0], y, '- Anschaffungswert', S_TAB, jit=0.3)
    w.rt(C['b1'], y, de(m['AW'])); w.rt(C['b2'], y, de(m['AW']))
    w.hline(C['b1'] - 24, C['b1'] + 1.5, y + 0.1); w.hline(C['b2'] - 24, C['b2'] + 1.5, y + 0.1)
    y += 5
    w.t(C['jahr'][0], y, '= Kapitalwert', S_TAB, jit=0.3)
    w.rt(C['b1'], y, de(z['k1']['kw'])); w.rt(C['b2'], y, de(z['k2']['kw']))
    return y, z


# --------------------------------------------------------------------------- Seite 1
def seite1(p):
    w = Writer(p, 31)
    x1 = w.kasten_titel(15, 'Kapitalwertmethode')
    w.t(x1 + 8, 15, 'Huber-AG', S_TXT, jit=0.3)
    w.t(XL + 1, 25, 'Mindestverzinsung i = 10 %')

    w.unter_titel(35, 'Modell A')
    w.t(XL + 29, 35, 'Anschaffungswert 150.000 €, Liquidationserlös 22.000 €', S_TAB)
    yA, C = barwert_tabelle(w, 45, 'A')

    w.unter_titel(yA + 15, 'Modell B')
    w.t(XL + 29, yA + 15, 'Anschaffungswert 115.000 €, Liquidationserlös 10.000 €', S_TAB)
    yB, _ = barwert_tabelle(w, yA + 25, 'B')

    y = yB + 12
    w.t(XL + 1, y, 'Kapitalwert A: ' + de(ERG['A']['k']['kw']) + ' €     Kapitalwert B: ' + de(ERG['B']['k']['kw']) + ' €')
    x0, x1, yb = w.t(XL + 1, y + 5, 'Modell A hat den höheren Kapitalwert und ist vorteilhafter.')
    p.underline(x0, x1, yb)

    y += 17
    w.unter_titel(y, 'Dynamische Amortisationsdauer')
    for name in ('A', 'B'):
        a = ERG[name]['amo']; k = ERG[name]['k']; m = MODELLE[name]
        y += 9
        w.t(XL + 1, y, 'Modell ' + name + ':', S_TXT)
        w.t(XL + 27, y, 'kumuliert nach 4 Jahren ' + de(a['kum_vor']) + ' €', S_TAB)
        y += 5
        w.t(XL + 27, y, 'fehlt noch: ' + de(m['AW']) + ' - ' + de(a['kum_vor']) + ' = ' + de(a['fehlt']), S_TAB)
        y += 5
        w.t(XL + 27, y, 'Barwert Jahr 5: ' + de(k['rows'][4][3]) + ' + ' + de(k['bwL']) + ' = ' + de(a['bw_jahr']), S_TAB)
        y += 10
        ybar = y - 2.4
        x0, xa, _ = w.t(XL + 27, y, 'Dauer = 4 +', S_TAB)
        xf = w.bruch(xa + 2.5, ybar, de(a['fehlt']), de(a['bw_jahr']))
        x2, x3 = w.tb(xf + 1.5, y - LIFT - 0.6, '= 4 + ' + de(a['anteil']) + ' = ', S_TAB)
        x4, x5 = w.tb(x3 + 0.5, y - LIFT - 0.6, de(a['dauer']) + ' Jahre', S_TXT)
        w.rahmen(x4, x5, y - LIFT - 0.6)
        y += 5
    return p


# --------------------------------------------------------------------------- Seite 2
def seite2(p):
    w = Writer(p, 47)
    w.kasten_titel(15, 'Dynamische Rentabilität (interner Zinssatz)')
    w.t(XL + 1, 25, 'Kapitalwert mit zwei Probezinssätzen, dann interpolieren')
    y = 30
    for name in ('A', 'B'):
        m = MODELLE[name]
        y += 5
        w.unter_titel(y, 'Modell ' + name)
        w.t(XL + 29, y, 'Jahr 5: ' + de(m['R'][4], 0) + ' + ' + de(m['L'], 0) + ' Liquidationserlös = ' + de(m['R'][4] + m['L'], 0), S_TAB)
        yE, z = probe_tabelle(w, y + 10, name)
        y = yE + 11
        ybar = y - 2.4
        x0, xa, _ = w.t(XL + 1, y, 'interner Zinssatz = 12 +', S_TAB)
        k1, k2 = de(z['k1']['kw']), de(-z['k2']['kw'])
        xf = w.bruch(xa + 2.5, ybar, k1 + ' · 1', k1 + ' + ' + k2)
        anteil = de((z['r'] - PROBE[0]) * 100)
        x2, x3 = w.tb(xf + 1.5, y - LIFT - 0.6, '= 12 + ' + anteil + ' = ', S_TAB)
        x4, x5 = w.tb(x3 + 0.5, y - LIFT - 0.6, de(z['r'] * 100) + ' %', S_TXT)
        w.rahmen(x4, x5, y - LIFT - 0.6)
        y += 8

    y += 7
    w.unter_titel(y, 'Vergleich')
    y += 9
    c1, c2 = 118, 160
    w.rt(c1, w.kopf(y), 'Modell A', S_TAB); w.rt(c2, w.kopf(y), 'Modell B', S_TAB)
    w.hline(XL - 0.5, c2 + 3, y + 0.1)
    rows = [('Kapitalwert', de(ERG['A']['k']['kw']) + ' €', de(ERG['B']['k']['kw']) + ' €'),
            ('Amortisationsdauer', de(ERG['A']['amo']['dauer']) + ' Jahre', de(ERG['B']['amo']['dauer']) + ' Jahre'),
            ('interner Zinssatz', de(ERG['A']['irr']['r'] * 100) + ' %', de(ERG['B']['irr']['r'] * 100) + ' %')]
    for lab, a, b in rows:
        y += 5
        w.t(XL + 1, y, lab, S_TAB, jit=0.3); w.rt(c1, y, a); w.rt(c2, y, b)
    y += 9
    w.t(XL + 1, y, 'Beide Modelle verzinsen sich mit mehr als 10 %.')
    y += 5
    x0, x1, yb = w.t(XL + 1, y, 'Nach der Kapitalwertmethode ist Modell A vorteilhafter.')
    p.underline(x0, x1, yb)
    return p


PAGES = {1: ('bd38cdaa', seite1, 311), 2: ('bec61ce8', seite2, 422)}   # Fotos getauscht ggü. Kostenstellenrechnung

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode == 'vorbereiten':
        vorbereiten(); sys.exit()
    LIB = pickle.load(open(os.path.join(CACHE, 'lib.pkl'), 'rb'))
    for n in [int(a) for a in sys.argv[2:]] or [1, 2]:
        photo, fn, seed = PAGES[n]
        nodes = pickle.load(open(os.path.join(CACHE, 'nodes_%s.pkl' % photo), 'rb'))['nodes']
        inv, fwd, Wm, Hm = heft.grid_mapping(nodes)
        p = heft.Page(LIB['lib'], LIB['pxmm'], Wm, Hm, seed=seed)
        fn(p)
        pickle.dump(p.ink, open(os.path.join(CACHE, 'ink_%d.pkl' % n), 'wb'))
        if mode == 'preview':
            p.preview(os.path.join(CACHE, 'flat_%d.png' % n), 0.25)
        else:
            img = heft.load(UP + photo + '-image.jpg')
            heft.composite(img, p, inv, fwd, os.path.join(HIER, 'Seite_%d.jpg' % n), ink_ratio=(0.52, 0.31, 0.32),
                           gamma=1.0, blur=0.4, aa=0.3, sharpen=(0.25, 1.0), quality=92, seed=n + 10)
        print('Seite', n, 'fertig')
