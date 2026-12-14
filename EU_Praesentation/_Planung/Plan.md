# Referat „Europäischer Ausschuss der Regionen“ – Umsetzungsplan

> Ausführung: superpowers:executing-plans (Native, in dieser Sitzung). Checkbox-Schritte.

**Ziel:** Fertige 7-Folien-PowerPoint (16:9) mit Sprechtext in den Notizen + PDF-Kopie + Sprechzettel für Leon Sturm, 4AHME.
**Aufbau:** Fakten zuerst in ein Faktenblatt mit Quelle je Fakt, daraus Folientext + Sprechtext, daraus per Skript die .pptx; Kontrolle über gerenderte Folienbilder.
**Werkzeuge:** Websuche (offizielle Quellen), anthropic-skills:pptx, LibreOffice (PDF/Render), Unsplash/Wikimedia.
**Spec:** `EU_Praesentation/_Planung/Design.md`

## Globale Vorgaben
- Redezeit gesamt 2–5 min, Ziel ≈ 3,5 min (430–480 Wörter Sprechtext)
- 7 Folien: Titel · Was ist der AdR? · Aufbau/Zahlen · Aufgaben · Österreich · Kritik · Fazit+Quellen
- Schriften nur Arial/Calibri, Fließtext ≥ 20 pt, max. 4 Punkte je Folie
- Jede Zahl mit offizieller Quelle, Stand Dez. 2026
- Titelfolie: „Leon Sturm · 4AHME · 17.12.2026“

## Prüf-Schwerpunkte
1. Veraltete Zahl/Person (Mitglieder, Präsident:in, Mandatsperiode) → gegen cor.europa.eu / EUR-Lex prüfen
2. Text läuft aus Textfeld / überlappt → jede Folie gerendert ansehen
3. Notizen fehlen auf einer Folie → Skript prüft alle 7 Notizfelder
4. PDF weicht vom Original ab (Schrift ersetzt) → PDF rendern und vergleichen
5. Bildlizenz unklar → nur Unsplash-/gemeinfreie Bilder, Quelle notiert

### Aufgabe 1: Faktenblatt
- [ ] Fakten recherchieren → `_Planung/Faktenblatt.md` (Fakt | Wert | Quelle-URL)
- [ ] Prüfen: jeder Fakt hat eine URL; widersprüchliche Angaben aufgelöst

### Aufgabe 2: Inhalt + Sprechtext
- [ ] Folientexte, Sprechtext je Folie, 3 Lehrerfragen → `_Planung/Inhalt.md`
- [ ] Prüfen: Wortzahl Sprechtext 430–480; jede Aussage steht im Faktenblatt

### Aufgabe 3: PowerPoint bauen
- [ ] Skript `_Planung/build_pptx.*` → `Ausschuss_der_Regionen_Sturm_4AHME.pptx`
- [ ] Prüfen: 7 Folien, 7 Notizen, Render als PNG, jede Folie visuell kontrolliert

### Aufgabe 4: PDF + Sprechzettel
- [ ] PDF-Export der Folien, Sprechzettel-PDF (Sprechtext + Fragen)
- [ ] Prüfen: Seitenzahl, Schrift korrekt

### Aufgabe 5: Abschlussprüfung + Abgabe
- [ ] verification-before-completion + Barrierefreiheit (Kontrast/Größe)
- [ ] Commit + Push auf `claude/bold-pasteur-j3oiqi`, Dateien an Nutzer senden
