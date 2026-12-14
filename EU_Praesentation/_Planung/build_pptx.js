// Baut die Präsentation "Europäischer Ausschuss der Regionen" (Leon Sturm, 4AHME)
// Aufruf: NODE_PATH=<node_modules> node build_pptx.js <ausgabe.pptx> <apply_theme.js>
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const OUT = process.argv[2];
const { applyTheme } = require(process.argv[3]);
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "inhalt.json"), "utf8"));

// ---------- Theme ----------
const HEX = {
  ink: "16204A", white: "FFFFFF", navy: "0B1F5C", tint: "EEF2FA",
  euBlue: "003399", gold: "FFCC00", green: "1E7B4F", red: "B3261E",
  muted: "4A5578", soft: "BFCBEA",
};
const THEME = {
  name: "AdR Referat",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.ink, lt1: HEX.white, dk2: HEX.navy, lt2: HEX.tint,
    accent1: HEX.euBlue, accent2: HEX.gold, accent3: HEX.green, accent4: HEX.red,
    accent5: HEX.muted, accent6: HEX.soft, hlink: HEX.euBlue, folHlink: HEX.muted,
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.author = "Leon Sturm";
pres.title = D.meta.titel;
pres.subject = "Referat EU-Präsentationen, 4AHME";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const S = pres.ShapeType;

// Farbrollen (Schemafarben)
const NAVY = C.text2, INK = C.text1, WHITE = C.background1, TINT = C.background2;
const BLUE = C.accent1, GOLD = C.accent2, GREEN = C.accent3, RED = C.accent4, MUTED = C.accent5, SOFT = C.accent6;

// ---------- Icons ----------
async function icon(Comp, hex, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: px }));
  const buf = await sharp(Buffer.from(svg)).resize(px, px).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// ---------- Layouts ----------
const FOOT = `${D.meta.name} · ${D.meta.klasse} · Europäischer Ausschuss der Regionen`;
pres.defineSlideMaster({
  title: "TITEL_DUNKEL",
  background: { color: NAVY },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.35, w: 5.4, h: 1.6, fontSize: 36, bold: true, color: WHITE, valign: "top", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.05, w: 5.2, h: 0.8, fontSize: 18, color: SOFT, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "INHALT",
  background: { color: WHITE },
  margin: [0.5, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75, fontSize: 32, bold: true, color: NAVY, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: 0.5, y: 5.2, w: 7.0, h: 0.3, fontSize: 10, color: MUTED, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: MUTED, align: "right" },
});
pres.defineSlideMaster({
  title: "SCHLUSS_DUNKEL",
  background: { color: NAVY },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75, fontSize: 32, bold: true, color: WHITE, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: SOFT, align: "right" },
});

// ---------- Helfer ----------
function starCircle(slide, cx, cy, r, starSize, name) {
  for (let k = 0; k < 12; k++) {
    const a = (k * 30 - 90) * Math.PI / 180;
    slide.addShape(S.star5, {
      x: cx + r * Math.cos(a) - starSize / 2, y: cy + r * Math.sin(a) - starSize / 2,
      w: starSize, h: starSize, fill: { color: GOLD }, line: { color: GOLD, width: 0 },
      objectName: `${name} Stern ${k + 1}`,
    });
  }
}
function iconCircle(slide, img, x, y, d, fill, name) {
  slide.addShape(S.ellipse, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name + " Kreis" });
  const p = d * 0.25;
  slide.addImage({ data: img, x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, altText: name, objectName: name + " Symbol" });
}
const shadow = () => ({ type: "outer", color: "0B1F5C", opacity: 0.12, blur: 6, offset: 2, angle: 90 });

(async () => {
  const I = {
    landmark: await icon(fa.FaLandmark, HEX.navy),
    calendar: await icon(fa.FaCalendarAlt, HEX.navy),
    pin: await icon(fa.FaMapMarkerAlt, HEX.navy),
    city: await icon(fa.FaCity, HEX.navy),
    users: await icon(fa.FaUsers, HEX.navy),
    gavelW: await icon(fa.FaGavel, HEX.navy),
    vote: await icon(fa.FaVoteYea, HEX.navy),
    file: await icon(fa.FaFileAlt, HEX.navy),
    send: await icon(fa.FaPaperPlane, HEX.navy),
    edit: await icon(fa.FaPenFancy, HEX.navy),
    check: await icon(fa.FaCheck, HEX.white),
    times: await icon(fa.FaTimes, HEX.white),
    bulb: await icon(fa.FaLightbulb, HEX.navy),
    home: await icon(fa.FaHome, HEX.navy),
    star: await icon(fa.FaStar, HEX.navy),
    arrow: await icon(fa.FaChevronRight, HEX.gold),
    euro: await icon(fa.FaEuroSign, HEX.navy),
  };

  // ===== Folie 1: Titel =====
  pres.addSection({ title: "Einstieg" });
  let s = pres.addSlide({ masterName: "TITEL_DUNKEL", sectionTitle: "Einstieg" });
  s.addText("REFERAT · EU-PRÄSENTATIONEN", { x: 0.6, y: 0.85, w: 5.2, h: 0.35, fontSize: 12, bold: true, color: GOLD, charSpacing: 2, margin: 0, isTextBox: true, objectName: "Kicker" });
  s.addText(D.meta.titel, { placeholder: "title" });
  s.addText(D.meta.untertitel, { placeholder: "body" });
  s.addText(`${D.meta.name}  ·  ${D.meta.klasse}  ·  ${D.meta.datum}`, { x: 0.6, y: 4.55, w: 5.2, h: 0.4, fontSize: 16, bold: true, color: WHITE, margin: 0, isTextBox: true, objectName: "Name Klasse Datum" });
  starCircle(s, 7.75, 2.8, 1.45, 0.36, "Sternenkreis");
  s.addText("AdR", { x: 6.65, y: 2.35, w: 2.2, h: 0.9, fontSize: 44, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "AdR Kürzel" });
  s.addNotes(D.notizen[0]);

  // ===== Folie 2: Was ist der AdR? =====
  pres.addSection({ title: "Hauptteil" });
  s = pres.addSlide({ masterName: "INHALT", sectionTitle: "Hauptteil" });
  s.addText("Was ist der AdR?", { placeholder: "title" });
  const rows2 = [
    [I.landmark, "Beratende Einrichtung der EU", "gibt Stellungnahmen ab, macht keine Gesetze"],
    [I.calendar, "Seit 1994", "geschaffen mit dem Vertrag von Maastricht"],
    [I.pin, "Sitz in Brüssel", "Plenartagungen in der Regel 6-mal pro Jahr"],
    [I.city, "Stimme von vor Ort", "vertritt Regionen, Städte und Gemeinden"],
  ];
  rows2.forEach(([img, h, t], i) => {
    const y = 1.3 + i * 0.93;
    iconCircle(s, img, 0.5, y, 0.62, GOLD, h);
    s.addText([
      { text: h, options: { fontSize: 18, bold: true, color: NAVY, breakLine: true } },
      { text: t, options: { fontSize: 15, color: INK } },
    ], { x: 1.3, y: y - 0.06, w: 4.6, h: 0.78, valign: "middle", margin: 0, isTextBox: true, objectName: "Punkt " + (i + 1) });
  });
  s.addShape(S.roundRect, { x: 6.2, y: 1.3, w: 3.3, h: 3.55, fill: { color: NAVY }, line: { color: NAVY, width: 0 }, rectRadius: 0.12, shadow: shadow(), objectName: "Karte Subsidiarität" });
  iconCircle(s, I.bulb, 6.5, 1.55, 0.62, GOLD, "Idee");
  s.addText([
    { text: "Grundidee: Subsidiarität", options: { fontSize: 18, bold: true, color: GOLD, breakLine: true } },
    { text: "Was vor Ort gut geregelt werden kann, soll auch vor Ort entschieden werden.", options: { fontSize: 16, color: WHITE, breakLine: true } },
    { text: "Der AdR achtet darauf, dass die EU dieses Prinzip einhält.", options: { fontSize: 14, color: SOFT } },
  ], { x: 6.5, y: 2.35, w: 2.75, h: 2.3, valign: "top", margin: 0, paraSpaceAfter: 10, isTextBox: true, objectName: "Text Subsidiarität" });
  s.addNotes(D.notizen[1]);

  // ===== Folie 3: Zahlen =====
  s = pres.addSlide({ masterName: "INHALT", sectionTitle: "Hauptteil" });
  s.addText("Der AdR in Zahlen", { placeholder: "title" });
  const stats = [
    ["329", "Mitglieder", "+ 329 Stellvertreter"],
    ["27", "EU-Länder", "alle Mitgliedstaaten"],
    ["5", "Jahre Amtszeit", "aktuell 2025–2030"],
    ["6", "Fachkommissionen", "bereiten alles vor"],
  ];
  stats.forEach(([n, l, sub], i) => {
    const x = 0.5 + i * 2.3;
    s.addShape(S.roundRect, { x, y: 1.25, w: 2.0, h: 1.75, fill: { color: TINT }, line: { color: TINT, width: 0 }, rectRadius: 0.1, objectName: "Kennzahl " + l });
    s.addText([
      { text: n, options: { fontSize: 44, bold: true, color: BLUE, breakLine: true } },
      { text: l, options: { fontSize: 15, bold: true, color: NAVY, breakLine: true } },
      { text: sub, options: { fontSize: 12, color: MUTED } },
    ], { x: x + 0.05, y: 1.3, w: 1.9, h: 1.65, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Kennzahl Text " + l });
  });
  const rows3 = [
    [I.users, "Gewählte Politiker:innen aus Regionen und Gemeinden – z. B. Bürgermeister:innen"],
    [I.landmark, "Ernannt vom Rat der EU auf Vorschlag der Mitgliedstaaten"],
    [I.star, "Präsidentin: Kata Tüttő (Ungarn), seit Februar 2025"],
  ];
  rows3.forEach(([img, t], i) => {
    const y = 3.3 + i * 0.58;
    iconCircle(s, img, 0.5, y, 0.44, GOLD, "Info " + (i + 1));
    s.addText(t, { x: 1.1, y, w: 8.4, h: 0.44, fontSize: 16, color: INK, valign: "middle", margin: 0, isTextBox: true, objectName: "Info Text " + (i + 1) });
  });
  s.addNotes(D.notizen[2]);

  // ===== Folie 4: Arbeitsweise =====
  s = pres.addSlide({ masterName: "INHALT", sectionTitle: "Hauptteil" });
  s.addText("So arbeitet der AdR", { placeholder: "title" });
  const steps = [
    [I.file, "EU-Kommission", "macht einen Gesetzes­vorschlag"],
    [I.edit, "Fachkommission", "AdR-Mitglieder schreiben einen Entwurf"],
    [I.vote, "Plenum", "alle Mitglieder stimmen ab"],
    [I.send, "Stellungnahme", "geht an Kommission, Parlament und Rat"],
  ];
  steps.forEach(([img, h, t], i) => {
    const x = 0.5 + i * 2.35;
    s.addShape(S.roundRect, { x, y: 1.2, w: 1.95, h: 1.9, fill: { color: TINT }, line: { color: TINT, width: 0 }, rectRadius: 0.1, objectName: "Schritt " + (i + 1) });
    iconCircle(s, img, x + 0.15, 1.35, 0.5, GOLD, "Schritt " + (i + 1) + " " + h);
    s.addText(String(i + 1), { x: x + 1.35, y: 1.35, w: 0.45, h: 0.5, fontSize: 24, bold: true, color: MUTED, align: "right", valign: "middle", margin: 0, isTextBox: true, objectName: "Nummer " + (i + 1) });
    s.addText([
      { text: h, options: { fontSize: 16, bold: true, color: NAVY, breakLine: true } },
      { text: t, options: { fontSize: 14, color: INK } },
    ], { x: x + 0.15, y: 1.95, w: 1.7, h: 1.05, valign: "top", margin: 0, isTextBox: true, objectName: "Schritt Text " + (i + 1) });
    if (i < 3) s.addImage({ data: I.arrow, x: x + 2.0, y: 1.98, w: 0.3, h: 0.3, altText: "Pfeil", objectName: "Pfeil " + (i + 1) });
  });
  // zwei Karten unten
  const cards4 = [
    [I.landmark, "Pflicht-Anhörung u. a. bei", "Bildung · Kultur · Gesundheit · Verkehrs- und Energienetze · Regionalförderung"],
    [I.gavelW, "Klagerecht beim EU-Gerichtshof", "seit dem Vertrag von Lissabon – wenn der AdR übergangen wird oder die Subsidiarität verletzt ist"],
  ];
  cards4.forEach(([img, h, t], i) => {
    const x = 0.5 + i * 4.6;
    s.addShape(S.roundRect, { x, y: 3.4, w: 4.4, h: 1.3, fill: { color: WHITE }, line: { color: SOFT, width: 1 }, rectRadius: 0.1, objectName: "Karte " + h });
    iconCircle(s, img, x + 0.2, 3.8, 0.5, GOLD, h);
    s.addText([
      { text: h, options: { fontSize: 16, bold: true, color: NAVY, breakLine: true } },
      { text: t, options: { fontSize: 14, color: INK } },
    ], { x: x + 0.85, y: 3.5, w: 3.4, h: 1.1, valign: "middle", margin: 0, isTextBox: true, objectName: "Karte Text " + h });
  });
  s.addNotes(D.notizen[3]);

  // ===== Folie 5: Österreich =====
  s = pres.addSlide({ masterName: "INHALT", sectionTitle: "Hauptteil" });
  s.addText("Österreich im AdR", { placeholder: "title" });
  const laender = ["Bgld", "Ktn", "NÖ", "OÖ", "Sbg", "Stmk", "T", "Vbg", "W", "", "", ""];
  const d5 = 0.78, g5 = 0.22;
  laender.forEach((lab, i) => {
    const col = i % 4, row = Math.floor(i / 4);
    const x = 0.6 + col * (d5 + g5), y = 1.3 + row * (d5 + g5);
    const isLand = i < 9;
    const isKtn = lab === "Ktn";
    s.addShape(S.ellipse, {
      x, y, w: d5, h: d5, fill: { color: isLand ? NAVY : GOLD },
      line: { color: isKtn ? GOLD : (isLand ? NAVY : GOLD), width: isKtn ? 4 : 0 },
      objectName: isLand ? "Sitz " + lab : "Sitz Städte und Gemeinden " + (i - 8),
    });
    if (isLand) {
      s.addText(lab, { x, y, w: d5, h: d5, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Beschriftung " + lab });
    } else {
      s.addImage({ data: I.home, x: x + 0.22, y: y + 0.22, w: d5 - 0.44, h: d5 - 0.44, altText: "Städte und Gemeinden", objectName: "Symbol Gemeinde " + (i - 8) });
    }
  });
  // Legende
  s.addShape(S.ellipse, { x: 0.6, y: 4.38, w: 0.22, h: 0.22, fill: { color: NAVY }, line: { color: NAVY, width: 0 }, objectName: "Legende Land" });
  s.addText("je 1 Sitz pro Bundesland (9)", { x: 0.9, y: 4.3, w: 3.0, h: 0.38, fontSize: 14, color: INK, valign: "middle", margin: 0, isTextBox: true, objectName: "Legende Land Text" });
  s.addShape(S.ellipse, { x: 0.6, y: 4.73, w: 0.22, h: 0.22, fill: { color: GOLD }, line: { color: GOLD, width: 0 }, objectName: "Legende Gemeinden" });
  s.addText("Städte und Gemeinden (3)", { x: 0.9, y: 4.65, w: 3.0, h: 0.38, fontSize: 14, color: INK, valign: "middle", margin: 0, isTextBox: true, objectName: "Legende Gemeinden Text" });
  // rechte Spalte
  s.addText([
    { text: "12 Mitglieder + 12 Stellvertreter", options: { fontSize: 22, bold: true, color: NAVY, breakLine: true } },
    { text: "Vorschläge: Bundesländer, Städtebund und Gemeindebund", options: { fontSize: 15, color: INK, bullet: true, breakLine: true } },
    { text: "Auswahl: Bundesregierung", options: { fontSize: 15, color: INK, bullet: true, breakLine: true } },
    { text: "Ernennung: Rat der EU", options: { fontSize: 15, color: INK, bullet: true } },
  ], { x: 4.75, y: 1.25, w: 4.75, h: 1.9, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true, objectName: "Österreich Fakten" });
  s.addShape(S.roundRect, { x: 4.75, y: 3.6, w: 4.75, h: 1.2, fill: { color: TINT }, line: { color: TINT, width: 0 }, rectRadius: 0.1, objectName: "Karte Kärnten" });
  iconCircle(s, I.pin, 4.95, 3.92, 0.55, GOLD, "Kärnten");
  s.addText([
    { text: "Kärnten im AdR", options: { fontSize: 18, bold: true, color: NAVY, breakLine: true } },
    { text: "Landeshauptmann Daniel Fellner – Mitglied seit Juni 2026", options: { fontSize: 15, color: INK } },
  ], { x: 5.7, y: 3.65, w: 3.65, h: 1.1, valign: "middle", margin: 0, isTextBox: true, objectName: "Text Kärnten" });
  s.addNotes(D.notizen[4]);

  // ===== Folie 6: Aktuell & Kritik =====
  s = pres.addSlide({ masterName: "INHALT", sectionTitle: "Hauptteil" });
  s.addText("Aktuell und Kritik", { placeholder: "title" });
  s.addShape(S.roundRect, { x: 0.5, y: 1.2, w: 4.3, h: 3.7, fill: { color: NAVY }, line: { color: NAVY, width: 0 }, rectRadius: 0.12, shadow: shadow(), objectName: "Karte Aktuell" });
  s.addText([
    { text: "AKTUELL", options: { fontSize: 12, bold: true, color: GOLD, charSpacing: 2, breakLine: true } },
    { text: "Streit ums EU-Budget 2028–2034", options: { fontSize: 20, bold: true, color: WHITE, breakLine: true } },
    { text: "Plan: u. a. Regional- und Agrarförderung in einem gemeinsamen Fonds", options: { fontSize: 16, color: WHITE, bullet: true, breakLine: true } },
    { text: "AdR warnt: Hauptstädte entscheiden, Regionen verlieren Mitsprache", options: { fontSize: 16, color: WHITE, bullet: true, breakLine: true } },
    { text: "EU-Gipfel am 17./18. Dezember 2026", options: { fontSize: 16, color: GOLD, bold: true, bullet: true } },
  ], { x: 0.8, y: 1.4, w: 3.8, h: 2.95, valign: "top", margin: 0, paraSpaceAfter: 12, isTextBox: true, objectName: "Text Aktuell" });
  s.addText("Quelle: AdR-Pressemitteilung vom 02.12.2026", { x: 0.8, y: 4.4, w: 3.8, h: 0.3, fontSize: 10, color: SOFT, margin: 0, isTextBox: true, objectName: "Quelle Aktuell" });
  const pc = [
    [true, "Wissen von vor Ort kommt nach Brüssel"],
    [true, "Pflicht-Anhörung und Klagerecht"],
    [false, "Stellungnahmen sind nicht bindend"],
    [false, "Kosten: rund 135 Mio. € pro Jahr (2026)"],
  ];
  pc.forEach(([pro, t], i) => {
    const y = 1.25 + i * 0.66;
    iconCircle(s, pro ? I.check : I.times, 5.2, y, 0.46, pro ? GREEN : RED, pro ? "Pro" : "Contra");
    s.addText(t, { x: 5.8, y, w: 3.7, h: 0.46, fontSize: 16, color: INK, valign: "middle", margin: 0, isTextBox: true, objectName: (pro ? "Pro " : "Contra ") + (i + 1) });
  });
  s.addShape(S.roundRect, { x: 5.2, y: 4.0, w: 4.3, h: 0.9, fill: { color: TINT }, line: { color: TINT, width: 0 }, rectRadius: 0.1, objectName: "Karte Meinung" });
  s.addText([
    { text: "Meine Meinung: ", options: { bold: true, color: NAVY } },
    { text: "wichtig – aber mit zu wenig Macht.", options: { italic: true, color: INK } },
  ], { x: 5.4, y: 4.0, w: 3.95, h: 0.9, fontSize: 16, valign: "middle", margin: 0, isTextBox: true, objectName: "Text Meinung" });
  s.addNotes(D.notizen[5]);

  // ===== Folie 7: Fazit =====
  pres.addSection({ title: "Schluss" });
  s = pres.addSlide({ masterName: "SCHLUSS_DUNKEL", sectionTitle: "Schluss" });
  s.addText("Fazit", { placeholder: "title" });
  const fazit = [
    "Der AdR ist die Stimme der Regionen und Gemeinden in der EU.",
    "Er berät – entscheidet aber nicht selbst.",
    "Österreich hat 12 Sitze – auch Kärnten ist vertreten.",
  ];
  fazit.forEach((t, i) => {
    const y = 1.25 + i * 0.9;
    s.addShape(S.ellipse, { x: 0.5, y: y + 0.11, w: 0.52, h: 0.52, fill: { color: GOLD }, line: { color: GOLD, width: 0 }, objectName: "Fazit Kreis " + (i + 1) });
    s.addText(String(i + 1), { x: 0.5, y: y + 0.11, w: 0.52, h: 0.52, fontSize: 18, bold: true, color: NAVY, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Fazit Nummer " + (i + 1) });
    s.addText(t, { x: 1.2, y, w: 5.5, h: 0.74, fontSize: 18, color: WHITE, valign: "middle", margin: 0, isTextBox: true, objectName: "Fazit " + (i + 1) });
  });
  starCircle(s, 8.0, 2.1, 0.95, 0.24, "Sternenkreis klein");
  s.addText("Danke!", { x: 7.0, y: 1.8, w: 2.0, h: 0.6, fontSize: 22, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Danke" });
  s.addText("Fragen?", { x: 7.0, y: 3.2, w: 2.0, h: 0.4, fontSize: 18, bold: true, color: GOLD, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Fragen" });
  s.addText([
    { text: "Quellen: ", options: { bold: true, breakLine: true } },
    ...D.quellen.map((q, i) => ({ text: q, options: { breakLine: i < D.quellen.length - 1 } })),
  ], { x: 0.5, y: 3.75, w: 8.3, h: 1.35, fontSize: 10, color: SOFT, valign: "bottom", margin: 0, isTextBox: true, objectName: "Quellen" });
  s.addNotes(D.notizen[6]);

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("geschrieben:", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
