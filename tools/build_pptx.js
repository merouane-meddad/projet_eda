// Génère reports/slides/presentation.pptx (diapositives natives + notes orales).
// Usage : NODE_PATH=<dossier node_modules de pptxgenjs> node tools/build_pptx.js
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "reports", "slides", "presentation.pptx");
const data = JSON.parse(fs.readFileSync(path.join(ROOT, "reports", "slides", "chart_data.json"), "utf8"));

const NAVY = "14283D", ORANGE = "E07B00", LIGHT = "F3F5F7", INK = "1B2733", MUTE = "5F6B78", WHITE = "FFFFFF", GREY = "B8C2CC", BLUE = "1F4E79";
const HEAD = "Cambria", BODY = "Calibri";

// ---- notes orales : blocs "## N." de discours.md
const md = fs.readFileSync(path.join(ROOT, "reports", "slides", "discours.md"), "utf8");
const notesByBlock = {};
md.split(/\n## /).slice(1).forEach((b) => {
  const m = b.match(/^(\d+)\./);
  if (!m) return;
  const body = b.split("\n").slice(1).join("\n").split("\n---")[0].trim();
  notesByBlock[+m[1]] = body.replace(/\*/g, "");
});
const NOTE_MAP = [1, 2, 3, 4, 5, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 15];

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10" x 5.625"
pres.title = "Qu'est-ce qui rend une collision blessante à New York ?";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

pres.defineSlideMaster({
  title: "CONTENU", background: { color: WHITE },
  objects: [{ text: { text: "Source : NYC Open Data – NYPD Motor Vehicle Collisions", options: { x: 0.6, y: 5.2, w: 6, h: 0.3, fontFace: BODY, fontSize: 10, color: MUTE, margin: 0 } } }],
  slideNumber: { x: 9.0, y: 5.2, w: 0.4, h: 0.3, fontFace: BODY, fontSize: 10, color: MUTE, align: "right" },
});
pres.defineSlideMaster({ title: "SOMBRE", background: { color: NAVY } });

let n = 0;
function slide(dark = false) {
  const s = pres.addSlide({ masterName: dark ? "SOMBRE" : "CONTENU" });
  s.addNotes(notesByBlock[NOTE_MAP[n]] || "");
  n++;
  return s;
}
function title(s, text) {
  s.addText(text, { x: 0.6, y: 0.35, w: 8.8, h: 0.95, fontFace: HEAD, fontSize: 28, bold: true, color: NAVY, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
}
const card = (s, x, y, w, h, fill = LIGHT) =>
  s.addShape(pres.ShapeType.roundRect, { x, y, w, h, fill: { color: fill }, line: { color: fill, width: 0 }, rectRadius: 0.12 });
function stat(s, x, y, w, h, big, label, opts = {}) {
  card(s, x, y, w, h, opts.fill);
  s.addText(big, { x: x + 0.15, y: y + 0.12, w: w - 0.3, h: h * 0.5, fontFace: HEAD, fontSize: opts.size || 40, bold: true, color: opts.color || ORANGE, valign: "middle", margin: 0, isTextBox: true, fit: "shrink" });
  s.addText(label, { x: x + 0.15, y: y + h * 0.58, w: w - 0.3, h: h * 0.38, fontFace: BODY, fontSize: opts.lsize || 14, color: opts.lcolor || INK, valign: "top", margin: 0, isTextBox: true });
}
const chartBase = {
  catAxisLabelColor: MUTE, valAxisLabelColor: MUTE, catAxisLabelFontFace: BODY, valAxisLabelFontFace: BODY,
  catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, valGridLine: { color: "E8ECF0", size: 0.75 }, catGridLine: { style: "none" },
  showLegend: false, dataLabelFontFace: BODY, dataLabelFontSize: 16, dataLabelColor: INK, dataLabelFontBold: true,
};
function hbar(s, labels, values, colors, fmt, x, y, w, h, extra = {}) {
  s.addChart(pres.charts.BAR, [{ name: "v", labels, values }], {
    ...chartBase, x, y, w, h, barDir: "bar", chartColors: colors, catAxisOrientation: "maxMin", showValue: true, dataLabelPosition: "outEnd",
    dataLabelFormatCode: fmt, valAxisHidden: true, valGridLine: { style: "none" }, barGapWidthPct: 55, ...extra,
  });
}

// 1 Titre
{
  const s = slide(true);
  s.addText("Qu'est-ce qui rend une collision blessante à New York ?", { x: 0.7, y: 1.2, w: 8.6, h: 1.8, fontFace: HEAD, fontSize: 40, bold: true, color: WHITE, valign: "top", margin: 0, isTextBox: true, fit: "shrink" });
  s.addText("Règles d'association · classification · clustering spatial", { x: 0.7, y: 3.15, w: 8.6, h: 0.5, fontFace: BODY, fontSize: 20, color: ORANGE, margin: 0, isTextBox: true });
  s.addText("NYC Open Data / NYPD, 2012-2026   |   Prénom NOM   |   Fouille de données", { x: 0.7, y: 4.7, w: 8.6, h: 0.4, fontFace: BODY, fontSize: 14, color: GREY, margin: 0, isTextBox: true });
}
// 2 Question
{
  const s = slide(); title(s, "Une question de sécurité publique");
  s.addText("Vision Zero : New York vise zéro mort et zéro blessé grave sur ses routes.", { x: 0.6, y: 1.4, w: 8.8, h: 0.5, fontFace: BODY, fontSize: 18, color: INK, margin: 0, isTextBox: true });
  card(s, 0.6, 2.05, 8.8, 1.15, NAVY);
  s.addText("Quels facteurs sont associés à une blessure, et où piétons et cyclistes sont-ils le plus exposés ?", { x: 0.85, y: 2.1, w: 8.3, h: 1.05, fontFace: HEAD, fontSize: 22, bold: true, color: WHITE, valign: "middle", margin: 0, isTextBox: true });
  [["A", "Règles d'association", "Quelles combinaisons ?"], ["B", "Classification", "Peut-on prédire ?"], ["C", "Clustering spatial", "Où ?"]].forEach(([l, t, q], i) => {
    const x = 0.6 + i * 3.0;
    card(s, x, 3.5, 2.8, 1.45);
    s.addShape(pres.ShapeType.ellipse, { x: x + 0.2, y: 3.7, w: 0.55, h: 0.55, fill: { color: ORANGE }, line: { color: ORANGE, width: 0 } });
    s.addText(l, { x: x + 0.2, y: 3.7, w: 0.55, h: 0.55, fontFace: HEAD, fontSize: 20, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.9, y: 3.7, w: 1.8, h: 0.55, fontFace: BODY, fontSize: 16, bold: true, color: INK, valign: "middle", margin: 0, isTextBox: true });
    s.addText(q, { x: x + 0.2, y: 4.4, w: 2.4, h: 0.4, fontFace: BODY, fontSize: 16, color: MUTE, margin: 0, isTextBox: true });
  });
}
// 3 Données
{
  const s = slide(); title(s, "2,3 millions de collisions réelles, enrichies par la météo");
  stat(s, 0.6, 1.55, 2.8, 1.8, "2,3 M", "collisions enregistrées par la police (NYPD)");
  stat(s, 3.6, 1.55, 2.8, 1.8, "14 ans", "de juillet 2012 à novembre 2026");
  stat(s, 6.6, 1.55, 2.8, 1.8, "75", "colonnes après enrichissement (29 à l'origine)");
  s.addText([
    { text: "Source officielle : ", options: { bold: true } }, { text: "NYC Open Data, Motor Vehicle Collisions – Crashes.", options: { breakLine: true } },
    { text: "Ajouté par nous : ", options: { bold: true } }, { text: "météo quotidienne (Open-Meteo), jours fériés, saison, week-end, période post-COVID." },
  ], { x: 0.6, y: 3.7, w: 8.8, h: 1.2, fontFace: BODY, fontSize: 16, color: INK, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
}
// 4 Prétraitement
{
  const s = slide(); title(s, "Un prétraitement lourd pour rendre les données exploitables");
  [["471 k", "arrondissements imputés (exactitude 99,9 %)"], ["70 → 10", "libellés de causes regroupés en familles"], ["2 000 → 12", "libellés de véhicules regroupés en classes"], ["8 693", "coordonnées absentes ou hors NYC corrigées"]].forEach(([b, l], i) =>
    stat(s, 0.6 + i * 2.2, 1.55, 2.0, 2.0, b, l, { size: 24, lsize: 14 }));
  card(s, 0.6, 3.85, 8.8, 1.05, NAVY);
  s.addText([
    { text: "35,7 % de causes inconnues", options: { bold: true, color: ORANGE, breakLine: true } },
    { text: "Aucune variable du bilan humain n'est utilisée comme prédicteur : pas de fuite de cible.", options: { color: WHITE } },
  ], { x: 0.85, y: 3.9, w: 8.3, h: 0.95, fontFace: BODY, fontSize: 16, valign: "middle", margin: 0, isTextBox: true });
}
// 5 COVID
{
  const s = slide(); title(s, "Le COVID casse la série : le volume ne revient pas");
  s.addChart(pres.charts.LINE, [{ name: "Collisions par mois (milliers)", labels: data.qlabels, values: data.q }], {
    ...chartBase, x: 0.5, y: 1.4, w: 6.3, h: 3.7, chartColors: [BLUE], lineSize: 3, lineDataSymbol: "none",
    catAxisLabelFrequency: 8, valAxisMinVal: 0, valAxisMaxVal: 25, showValAxisTitle: true, valAxisTitle: "Collisions par mois (milliers)", valAxisTitleFontSize: 12, valAxisTitleColor: MUTE,
  });
  stat(s, 7.1, 1.6, 2.3, 1.7, "≈ 17 k → 7 k", "collisions par mois, 2019 contre 2025", { size: 22, lsize: 14 });
  s.addText("Chute brutale en mars 2020, puis un niveau durablement plus bas.", { x: 7.1, y: 3.5, w: 2.3, h: 1.5, fontFace: BODY, fontSize: 14, color: MUTE, valign: "top", margin: 0, isTextBox: true });
}
// 6 Taux de blessure
{
  const s = slide(); title(s, "La part de collisions blessantes a plus que doublé");
  s.addChart(pres.charts.LINE, [{ name: "% avec blessé(s)", labels: data.years.map(String), values: data.inj }], {
    ...chartBase, x: 0.5, y: 1.4, w: 6.3, h: 3.7, chartColors: [ORANGE], lineSize: 3, lineDataSymbolSize: 8, valAxisMinVal: 0, valAxisMaxVal: 60,
    showValue: true, dataLabelPosition: "t", dataLabelFormatCode: '0"%"', dataLabelFontSize: 12, catAxisLabelFontSize: 12,
  });
  stat(s, 7.1, 1.6, 2.3, 1.5, "20 → 44 %", "de collisions avec blessé(s), 2013 à 2025", { size: 26 });
  s.addText("Probable sous-déclaration des cas légers : on valide donc les modèles dans le temps.", { x: 7.1, y: 3.35, w: 2.3, h: 1.6, fontFace: BODY, fontSize: 14, color: MUTE, valign: "top", margin: 0, isTextBox: true });
}
// 7 Véhicules
{
  const s = slide(); title(s, "Un vélo impliqué : 85 % de collisions blessantes");
  hbar(s, ["Vélo", "Moto / mobylette", "Voiture"], [85, 70, 27], [ORANGE, ORANGE, GREY], '0"%"', 0.5, 1.45, 6.0, 3.5, { valAxisMaxVal: 100, valAxisMinVal: 0 });
  stat(s, 6.8, 1.6, 2.6, 1.6, "21 h", "heure où la blessure est la plus probable (33,8 %)", { size: 34 });
  s.addText("Le pic de collisions est à 16 h : l'heure compte moins que le type d'usager.", { x: 6.8, y: 3.45, w: 2.6, h: 1.5, fontFace: BODY, fontSize: 14, color: MUTE, valign: "top", margin: 0, isTextBox: true });
}
// 8 Méthodes
{
  const s = slide(); title(s, "Trois méthodes, trois questions, une même enquête");
  [["A", "Règles d'association", "Quelles combinaisons de facteurs accompagnent une blessure ?", "Règles interprétables"], ["B", "Classification", "Peut-on prédire une collision blessante sur des données futures ?", "Score et importance des variables"], ["C", "Clustering spatial", "Où sont les zones dangereuses pour piétons et cyclistes ?", "Hotspots cartographiés"]].forEach(([l, t, q, o], i) => {
    const x = 0.6 + i * 3.0;
    card(s, x, 1.5, 2.8, 3.1);
    s.addShape(pres.ShapeType.ellipse, { x: x + 0.2, y: 1.7, w: 0.6, h: 0.6, fill: { color: ORANGE }, line: { color: ORANGE, width: 0 } });
    s.addText(l, { x: x + 0.2, y: 1.7, w: 0.6, h: 0.6, fontFace: HEAD, fontSize: 22, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.2, y: 2.45, w: 2.4, h: 0.4, fontFace: BODY, fontSize: 18, bold: true, color: NAVY, margin: 0, isTextBox: true });
    s.addText(q, { x: x + 0.2, y: 2.9, w: 2.4, h: 1.0, fontFace: BODY, fontSize: 14, color: INK, valign: "top", margin: 0, isTextBox: true });
    s.addText(o, { x: x + 0.2, y: 4.0, w: 2.4, h: 0.45, fontFace: BODY, fontSize: 14, italic: true, color: MUTE, valign: "top", margin: 0, isTextBox: true });
  });
  s.addText("Fil conducteur : les trois conclusions convergent-elles ?", { x: 0.6, y: 4.75, w: 8.8, h: 0.35, fontFace: BODY, fontSize: 16, bold: true, color: ORANGE, margin: 0, isTextBox: true });
}
// 9 Règles
{
  const s = slide(); title(s, "A. Vélo et moto : la blessure est 2,4 à 2,9 fois plus probable");
  hbar(s, ["Vélo", "1 véhicule + non-respect de priorité", "Moto / mobylette"], [2.94, 2.83, 2.43], [ORANGE, ORANGE, ORANGE], '"×"0.00', 0.5, 1.45, 6.2, 3.4, { valAxisMaxVal: 3.6, valAxisMinVal: 0, catAxisLabelFontSize: 13 });
  card(s, 7.0, 1.6, 2.4, 2.1);
  s.addText([
    { text: "Lift", options: { bold: true, color: NAVY, fontSize: 18, breakLine: true } },
    { text: "confiance ÷ taux de base (28 %). Lift 1 = hasard.", options: { breakLine: true } },
    { text: " ", options: { fontSize: 8, breakLine: true } },
    { text: "FP-Growth sur 500 000 collisions, support ≥ 1 %.", options: {} },
  ], { x: 7.15, y: 1.75, w: 2.1, h: 2.7, fontFace: BODY, fontSize: 14, color: INK, valign: "top", margin: 0, isTextBox: true });
}
// 10 Un seul véhicule
{
  const s = slide(); title(s, "« Un seul véhicule » cache souvent un piéton ou un cycliste");
  stat(s, 0.6, 1.55, 4.2, 2.0, "≈ 11", "lift pour « piéton touché »", { size: 54 });
  stat(s, 5.2, 1.55, 4.2, 2.0, "> 23", "lift pour « cycliste touché »", { size: 54 });
  s.addText([
    { text: "Règle « 1 véhicule + priorité » : l'autre partie n'est pas dans la liste des véhicules.", options: { bullet: true, breakLine: true } },
    { text: "Stable après 2020 : les lifts baissent, l'ordre des règles reste.", options: { bullet: true, breakLine: true } },
    { text: "Association, pas causalité.", options: { bullet: true } },
  ], { x: 0.6, y: 3.8, w: 8.8, h: 1.3, fontFace: BODY, fontSize: 16, color: INK, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true });
}
// 11 Modèles
{
  const s = slide(); title(s, "B. Le gradient boosting prédit le mieux : AUC 0,743");
  hbar(s, ["Bayes naïf", "Régression logistique", "Arbre de décision", "Forêt aléatoire", "Gradient boosting"], [0.689, 0.706, 0.72, 0.735, 0.743], [GREY, GREY, GREY, GREY, ORANGE], "0.000", 0.5, 1.45, 6.2, 3.5, { valAxisMinVal: 0.5, valAxisMaxVal: 0.8 });
  stat(s, 7.0, 1.6, 2.4, 1.5, "2024", "année test ; entraînement 2016-2022", { size: 34 });
  s.addText("Test volontairement difficile : le taux de blessure passe de 24 % à 44 %.", { x: 7.0, y: 3.35, w: 2.4, h: 1.6, fontFace: BODY, fontSize: 14, color: MUTE, valign: "top", margin: 0, isTextBox: true });
}
// 12 Ablations
{
  const s = slide(); title(s, "Sans les véhicules, le modèle perd le plus");
  hbar(s, ["Toutes les variables", "Sans les causes", "Sans les véhicules", "Contexte seul"], [0.743, 0.687, 0.662, 0.563], [GREY, GREY, ORANGE, GREY], "0.000", 0.5, 1.45, 6.2, 3.4, { valAxisMinVal: 0.5, valAxisMaxVal: 0.8 });
  s.addText([
    { text: "Véhicules > causes > lieu et heure", options: { bold: true, color: NAVY, fontSize: 18, breakLine: true } },
    { text: "AUC ROC ; 0,5 = hasard.", options: { breakLine: true } },
    { text: " ", options: { fontSize: 8, breakLine: true } },
    { text: "Limite : vitesse, âge et ceinture absents des données.", options: {} },
  ], { x: 7.0, y: 1.7, w: 2.4, h: 3.0, fontFace: BODY, fontSize: 14, color: INK, valign: "top", margin: 0, isTextBox: true });
}
// 13 Hotspots
{
  const s = slide(); title(s, "C. 768 hotspots, concentrés à Manhattan");
  s.addImage({ path: path.join(ROOT, "reports", "figures", "06_hotspots_map.png"), x: 0.6, y: 1.4, w: 3.7, h: 3.7, altText: "Carte des hotspots piétons et cyclistes à New York" });
  stat(s, 4.6, 1.4, 1.5, 1.2, "768", "hotspots", { size: 26, lsize: 12 });
  stat(s, 6.2, 1.4, 1.5, 1.2, "11/15", "à Manhattan", { size: 26, lsize: 12 });
  stat(s, 7.8, 1.4, 1.6, 1.2, "0,60", "silhouette (k‑means 0,36)", { size: 26, lsize: 12 });
  s.addText([
    { text: "Top 5", options: { bold: true, color: NAVY, fontSize: 16, breakLine: true } },
    { text: "7th Ave / W 42nd St", options: { breakLine: true } },
    { text: "Delancey St / Grand St", options: { breakLine: true } },
    { text: "Av. of the Americas / W 23rd St", options: { breakLine: true } },
    { text: "Canal St / Broadway", options: { breakLine: true } },
    { text: "E Fordham Rd (Bronx)", options: {} },
  ], { x: 4.6, y: 2.85, w: 4.8, h: 1.7, fontFace: BODY, fontSize: 14, color: INK, valign: "top", margin: 0, paraSpaceAfter: 2, isTextBox: true });
  s.addText("DBSCAN : 75 m, 30 points min., 143 476 collisions · 73 % de hotspots stables 2016-19 → 2022+", { x: 4.6, y: 4.6, w: 4.8, h: 0.5, fontFace: BODY, fontSize: 12, color: MUTE, valign: "top", margin: 0, isTextBox: true });
}
// 14 Synthèse
{
  const s = slide(true);
  s.addText("Trois méthodes, un même message", { x: 0.6, y: 0.4, w: 8.8, h: 0.8, fontFace: HEAD, fontSize: 30, bold: true, color: WHITE, margin: 0, isTextBox: true });
  [["1", "Usagers vulnérables", "vélo, moto, piétons : facteur n°1, vu par les règles et par le modèle"], ["2", "Un seul véhicule", "cache souvent un piéton ou un cycliste"], ["3", "Risque concentré", "quelques grands carrefours, surtout à Manhattan"]].forEach(([k, t, d], i) => {
    const x = 0.6 + i * 3.0;
    s.addText(k, { x, y: 1.5, w: 0.8, h: 0.8, fontFace: HEAD, fontSize: 48, bold: true, color: ORANGE, margin: 0, isTextBox: true });
    s.addText(t, { x, y: 2.4, w: 2.7, h: 0.4, fontFace: BODY, fontSize: 20, bold: true, color: WHITE, margin: 0, isTextBox: true });
    s.addText(d, { x, y: 2.9, w: 2.7, h: 1.0, fontFace: BODY, fontSize: 16, color: GREY, valign: "top", margin: 0, isTextBox: true });
  });
  card(s, 0.6, 3.95, 8.8, 1.1, "1F3A57");
  s.addText([
    { text: "Recommandations : ", options: { bold: true, color: ORANGE } },
    { text: "aménager les ~15 principaux carrefours · renforcer la priorité piétons/cyclistes · mieux saisir les causes (35,7 % inconnues) · mesurer l'effet avant/après.", options: { color: WHITE } },
  ], { x: 0.85, y: 4.0, w: 8.3, h: 0.95, fontFace: BODY, fontSize: 16, valign: "middle", margin: 0, isTextBox: true });
}
// 15 Limites
{
  const s = slide(); title(s, "Limites et perspectives");
  [["Limites", ["Sous-déclaration des cas légers", "Dérive après 2020", "Causes manquantes ou peu fiables", "Vitesse, âge, trafic absents", "Résultat sensible au rayon DBSCAN"], MUTE], ["Perspectives", ["Tables Personnes et Véhicules", "Trafic comme mesure d'exposition", "Modèles spatio-temporels", "Évaluation avant/après aménagement"], ORANGE]].forEach(([t, items, c], i) => {
    const x = 0.6 + i * 4.5;
    card(s, x, 1.5, 4.3, 3.4);
    s.addText(t, { x: x + 0.25, y: 1.65, w: 3.8, h: 0.5, fontFace: HEAD, fontSize: 22, bold: true, color: c === ORANGE ? ORANGE : NAVY, margin: 0, isTextBox: true });
    s.addText(items.map((it, k) => ({ text: it, options: { bullet: true, breakLine: k < items.length - 1 } })), { x: x + 0.25, y: 2.25, w: 3.8, h: 2.5, fontFace: BODY, fontSize: 16, color: INK, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
  });
}
// 16 Merci
{
  const s = slide(true);
  s.addText("Merci", { x: 0.7, y: 1.6, w: 8.6, h: 1.2, fontFace: HEAD, fontSize: 54, bold: true, color: WHITE, margin: 0, isTextBox: true });
  s.addText("Des questions ?", { x: 0.7, y: 2.9, w: 8.6, h: 0.7, fontFace: BODY, fontSize: 28, color: ORANGE, margin: 0, isTextBox: true });
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("écrit", f));
