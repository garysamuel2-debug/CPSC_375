// Builds Project_Presentation.pptx.  Run:  node _build/build_slides.js
// Figures are the PNGs saved by notebooks 02 and 03, so the slides match the report exactly.
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const FIG = (name) => path.join(ROOT, "figures", name);
const OUT = path.join(ROOT, "Project_Presentation.pptx");

// Palette taken from the notebook figures: blue = on time, orange = late.
const NAVY = "0F1B2D", NAVY2 = "1B2A44", INK = "1E2430", MUTED = "5B6472";
const BLUE = "2A78D6", ORANGE = "EB6834", AQUA = "1BAF7A", YELLOW = "EDA100";
const BLUE_TINT = "EEF4FC", ORANGE_TINT = "FDF0EA", GRID = "E6E5E1", ICE = "C9D8F0";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.title = "Why Is My Flight Late?";
pres.author = "Jude Arant and Gary Bennet Samuel";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

// Image sizes (px) of the figures, to keep aspect ratios exact.
const SIZES = {
  "F2_heatmap_hour_day.png": [1610, 578], "F3_airlines.png": [1532, 829],
  "F4_causes_by_month.png": [1567, 709], "F5_carryover.png": [1412, 690],
  "F6a_odds_ratios.png": [1198, 948], "F6c_model_comparison.png": [1524, 692],
};
function addFigure(slide, name, x, y, w, alt) {
  const [iw, ih] = SIZES[name];
  slide.addImage({ path: FIG(name), x, y, w, h: (w * ih) / iw, altText: alt, objectName: name });
}

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.42, w: 10.3, h: 0.85,
        fontSize: 34, bold: true, color: INK, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "Why Is My Flight Late?  |  CPSC 375 Final Project",
        options: { x: 0.6, y: 7.02, w: 7, h: 0.3, fontSize: 10, color: MUTED, margin: 0 } } },
  ],
  slideNumber: { x: 12.25, y: 7.02, w: 0.5, h: 0.3, fontSize: 10, color: MUTED, align: "right" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: NAVY }, objects: [] });

// ------------------------------------------------------------------ helpers
const T = (slide, text, opts) => slide.addText(text, Object.assign({ isTextBox: true, margin: 0,
  fontFace: "Calibri", color: INK, fontSize: 14, valign: "top" }, opts));

function card(slide, x, y, w, h, fill, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill },
    line: { color: fill, width: 0 }, rectRadius: 0.08, objectName: name });
}

// Q-badge motif: same position on every EDA slide, ties each slide to its question.
function badge(slide, label, color) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 11.15, y: 0.62, w: 1.6, h: 0.46,
    fill: { color }, line: { color, width: 0 }, rectRadius: 0.23, objectName: "badge" });
  T(slide, label, { x: 11.15, y: 0.62, w: 1.6, h: 0.46, align: "center", valign: "middle",
    fontSize: 13, bold: true, color: "FFFFFF", charSpacing: 1 });
}

// Big-number callout: number + one-line label.
function stat(slide, x, y, w, num, label, color, numSize = 40) {
  T(slide, num, { x, y, w, h: numSize / 60, fontSize: numSize, bold: true, color, fontFace: "Calibri" });
  T(slide, label, { x, y: y + numSize / 60 + 0.05, w, h: 0.75, fontSize: 14, color: MUTED });
}

// Side column of short findings, each a tinted card.
function findings(slide, x, y, w, items) {
  let cy = y;
  items.forEach(([head, body, tint], i) => {
    const h = body ? 1.12 : 0.62;
    card(slide, x, cy, w, h, tint || BLUE_TINT, `finding_${i + 1}`);
    const runs = [{ text: head, options: { bold: true, color: INK, breakLine: !!body } }];
    if (body) runs.push({ text: body, options: { color: MUTED } });
    T(slide, runs, { x: x + 0.2, y: cy + 0.12, w: w - 0.4, h: h - 0.2, fontSize: 14, valign: "middle",
      paraSpaceAfter: 2 });
    cy += h + 0.18;
  });
}

// ================================================================== 1. Title
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Introduction" });
T(s, "CPSC 375  ·  FINAL PROJECT", { x: 0.8, y: 1.55, w: 6.5, h: 0.4, fontSize: 14, bold: true,
  color: ORANGE, charSpacing: 3 });
T(s, "Why Is My Flight Late?", { x: 0.8, y: 2.05, w: 6.6, h: 1.9, fontSize: 50, bold: true, color: "FFFFFF",
  fontFace: "Cambria", valign: "top" });
T(s, "Explaining and predicting U.S. flight delays with 7 million flights", { x: 0.8, y: 4.05, w: 6.2,
  h: 0.9, fontSize: 20, color: ICE });
T(s, [{ text: "Jude Arant (Project Manager)  ·  Gary Bennet Samuel", options: { breakLine: true } },
      { text: "December 1, 2026", options: { color: "93A3BD" } }],
  { x: 0.8, y: 5.55, w: 6.5, h: 0.8, fontSize: 16, color: "FFFFFF", paraSpaceAfter: 4 });

// Departure board: the project's main finding, told as an airport screen.
const bx = 7.75, by = 1.55, bw = 4.85;
card(s, bx, by, bw, 4.45, NAVY2, "departure_board");
T(s, "DEPARTURES", { x: bx + 0.3, y: by + 0.25, w: 3, h: 0.4, fontSize: 15, bold: true, color: YELLOW,
  fontFace: "Courier New", charSpacing: 2 });
[["TIME", 0.3], ["FLIGHT", 1.25], ["STATUS", 2.65]].forEach(([h, dx]) =>
  T(s, h, { x: bx + dx, y: by + 0.8, w: 1.6, h: 0.3, fontSize: 11, color: "93A3BD", fontFace: "Courier New" }));
[["06:00", "AS 0310", "ON TIME", "6FB1FF"], ["07:00", "DL 1922", "ON TIME", "6FB1FF"],
 ["12:30", "UA 0847", "ON TIME", "6FB1FF"], ["17:15", "AA 2215", "DELAYED", ORANGE],
 ["19:00", "B6 0591", "DELAYED", ORANGE], ["20:05", "NK 1408", "DELAYED", ORANGE]]
  .forEach(([t, f, st, c], i) => {
    const ry = by + 1.2 + i * 0.5;
    T(s, t, { x: bx + 0.3, y: ry, w: 0.9, h: 0.4, fontSize: 15, color: "FFFFFF", fontFace: "Courier New" });
    T(s, f, { x: bx + 1.25, y: ry, w: 1.4, h: 0.4, fontSize: 15, color: "FFFFFF", fontFace: "Courier New" });
    T(s, st, { x: bx + 2.65, y: ry, w: 1.9, h: 0.4, fontSize: 15, bold: true, color: c, fontFace: "Courier New" });
  });
s.addNotes("PRESENTER: Jude\n\nHi, I'm Jude and this is Gary. Our project asks a simple question: why is my flight " +
  "late? We used about 7 million real U.S. flights to find out when, where and why flights arrive late, and then we " +
  "built a model that predicts whether a flight will be late using only what you know when you buy the ticket. " +
  "The board on the right is basically our main finding: morning flights tend to leave on time, and evening " +
  "flights are the ones that get delayed.");

// ================================================================== 2. Problem
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
s.addText("Delays cost the U.S. about $33 billion a year", { placeholder: "title" });
stat(s, 0.6, 1.65, 3.8, "$33B", "Yearly cost of flight delays to the U.S. economy (FAA/NEXTOR, 2019)", ORANGE, 48);
stat(s, 4.75, 1.65, 3.8, "22.7%", "Of our flights arrived 15 or more minutes late", ORANGE, 48);
stat(s, 8.9, 1.65, 3.8, "7.05M", "U.S. domestic flights, Sep 2025 to Aug 2026", BLUE, 48);
card(s, 0.6, 3.95, 12.15, 2.75, BLUE_TINT, "goal_card");
T(s, [{ text: "Our goal", options: { bold: true, breakLine: true, fontSize: 18 } },
      { text: "Find out what makes flights late, then predict whether a flight will arrive 15+ minutes late " +
        "using only what a traveler knows when booking.", options: { color: MUTED } }],
  { x: 0.9, y: 4.15, w: 11.5, h: 1.1, fontSize: 16, paraSpaceAfter: 4 });
[["Q1", "When?"], ["Q2", "Who?"], ["Q3", "Where?"], ["Q4", "Why?"], ["Q5", "Carry-over?"]].forEach(([q, l], i) => {
  const x = 0.9 + i * 2.32;
  card(s, x, 5.45, 2.1, 0.95, "FFFFFF", `question_${q}`);
  T(s, [{ text: q + "  ", options: { bold: true, color: ORANGE } }, { text: l, options: { color: INK } }],
    { x, y: 5.45, w: 2.1, h: 0.95, align: "center", valign: "middle", fontSize: 18 });
});
s.addNotes("PRESENTER: Jude\n\nFlight delays aren't just annoying. An FAA-funded study estimated delays cost the U.S. " +
  "economy around 33 billion dollars a year, split between passengers' lost time and airlines' extra crew, fuel and " +
  "maintenance costs. In our data, almost 23 percent of flights that arrived were 15 or more minutes late, which is " +
  "the official BTS definition of late. Our goal had two parts: first explain delays with five questions (when, who, " +
  "where, why, and how delays carry over), and then build a model that could help someone compare flights before " +
  "booking.");

// ================================================================== 3. Data
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
s.addText("12 months of real flight records", { placeholder: "title" });
const steps = [
  ["1", "Download", "12 monthly files straight from the Bureau of Transportation Statistics (360 MB). Kept 32 of about 110 columns."],
  ["2", "Clean", "Converted hhmm times, named airlines and causes, checked that delay causes add up (100%), removed 15 impossible rows."],
  ["3", "Tidy", "Three tables: flights (7.05M rows), delay_causes (7.84M rows), airports (360 rows), saved as Parquet."],
];
steps.forEach(([n, head, body], i) => {
  const x = 0.6 + i * 4.15;
  card(s, x, 1.65, 3.85, 3.1, BLUE_TINT, `step_${n}`);
  s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.95, w: 0.7, h: 0.7, fill: { color: ORANGE },
    line: { color: ORANGE, width: 0 }, objectName: `step_${n}_circle` });
  T(s, n, { x: x + 0.3, y: 1.95, w: 0.7, h: 0.7, align: "center", valign: "middle", fontSize: 22, bold: true,
    color: "FFFFFF" });
  T(s, head, { x: x + 1.15, y: 1.95, w: 2.5, h: 0.7, valign: "middle", fontSize: 22, bold: true });
  T(s, body, { x: x + 0.3, y: 2.85, w: 3.25, h: 1.75, fontSize: 16, color: MUTED });
  if (i < 2) T(s, "→", { x: x + 3.85, y: 2.9, w: 0.3, h: 0.6, align: "center", fontSize: 24, color: MUTED });
});
card(s, 0.6, 5.15, 12.15, 1.25, ORANGE_TINT, "definition_card");
T(s, [{ text: "\"Late\" = arrived 15+ minutes after schedule ", options: { bold: true } },
      { text: "(the BTS definition). 6,895,983 flights arrived; 1.89% were cancelled. Each late flight's delay is " +
        "split into five causes by the airline.", options: { color: MUTED } }],
  { x: 0.9, y: 5.15, w: 11.6, h: 1.25, valign: "middle", fontSize: 16 });
s.addNotes("PRESENTER: Gary\n\nOur data is the BTS Reporting Carrier On-Time Performance data. Every large U.S. " +
  "airline has to report every domestic flight it flies. Notebook 01 downloads the 12 most recent months directly " +
  "from the BTS website, so it runs in Colab with no uploads. We converted the hhmm time format to minutes, replaced " +
  "codes with names, and checked the data: the five delay causes add up to the total delay for every late flight, " +
  "and we only had to remove 15 rows that were impossible. Then we split everything into three tidy tables. One " +
  "thing to remember for the rest of the talk: late means 15 or more minutes after the scheduled arrival.");

// ================================================================== 4. When
pres.addSection({ title: "What we found" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we found" });
s.addText("Delays build up through the day", { placeholder: "title" });
badge(s, "Q1  WHEN", BLUE);
addFigure(s, "F2_heatmap_hour_day.png", 0.6, 1.45, 12.15, "Heatmap of percent of flights arriving late by departure hour and day of week");
[["15.1%", "late, morning (6-11 AM)", BLUE],
 ["32.2%", "late, evening (5-8 PM)", ORANGE],
 ["28.3%", "late in July (worst month)", ORANGE]].forEach(([n, l, c], i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 5.95, 3.9, 0.85, i === 0 ? BLUE_TINT : ORANGE_TINT, `callout_${i + 1}`);
  T(s, [{ text: n + "  ", options: { bold: true, color: c, fontSize: 22 } }, { text: l, options: { color: INK } }],
    { x: x + 0.2, y: 5.95, w: 3.55, h: 0.85, valign: "middle", fontSize: 14 });
});
s.addNotes("PRESENTER: Gary\n\nFirst question: when are flights late? Each cell is the percent of flights leaving at " +
  "that hour on that day that arrived late. Look how the color gets darker from left to right. Only about 7 to 11 " +
  "percent of 5 and 6 AM flights arrive late, but by 6 to 8 PM it's 26 to 40 percent. Overall, evening flights are " +
  "late more than twice as often as morning flights. Sunday evening is the worst spot on the whole chart at 40 " +
  "percent, and Tuesday and Wednesday are the best days. By month, July was the worst at 28 percent and September " +
  "the best at about 17, with peaks in the summer and in December.");

// ================================================================== 5. Who
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we found" });
s.addText("Who's late isn't always who cancels", { placeholder: "title" });
badge(s, "Q2  WHO", BLUE);
addFigure(s, "F3_airlines.png", 0.6, 1.45, 8.6, "Bar charts of percent late and percent cancelled by airline");
findings(s, 9.55, 1.55, 3.2, [
  ["Most often late", "JetBlue 28.7%, Spirit 28.0%, Frontier 27.3%", ORANGE_TINT],
  ["Least often late", "Delta 18.9%, Envoy 19.0%, Hawaiian 19.2%", BLUE_TINT],
  ["Most cancellations", "PSA 4.8%, Republic 4.5%, Spirit 4.5%", ORANGE_TINT],
  ["Southwest, Allegiant", "Cancel under 1%, even though they're often late", BLUE_TINT],
]);
s.addNotes("PRESENTER: Gary\n\nSecond question: which airlines? On the left is percent late and on the right " +
  "percent cancelled, in the same order. JetBlue, Spirit and Frontier were late most often, at 27 to 29 percent, and " +
  "Delta was the best at about 19 percent. But the cancellation bars don't follow the same order. PSA and Republic, " +
  "which are regional airlines flying for the big carriers, cancelled the most, while Southwest and Allegiant cancelled " +
  "under 1 percent even though they're in the worse half for being late. So being late and cancelling are kind of " +
  "separate problems.");

// ================================================================== 6. Where (native chart)
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we found" });
s.addText("Crowded hubs have the worst delays", { placeholder: "title" });
badge(s, "Q3  WHERE", BLUE);
const airports = [["ORD Chicago", 29.2], ["DCA Washington", 27.8], ["LGA New York", 27.6], ["DFW Dallas", 27.2],
  ["MCO Orlando", 25.4], ["BOS Boston", 25.4], ["SFO San Francisco", 24.7], ["CLT Charlotte", 23.9],
  ["DEN Denver", 23.4], ["LAS Las Vegas", 23.1], ["EWR Newark", 22.6], ["ATL Atlanta", 22.1],
  ["PHX Phoenix", 22.1], ["LAX Los Angeles", 20.5], ["SEA Seattle", 20.5]];
const labels = airports.map((a) => a[0]);
s.addChart(pres.charts.BAR, [
  { name: "Worst four", labels, values: airports.map((a, i) => (i < 4 ? a[1] : 0)) },
  { name: "Other busy airports", labels, values: airports.map((a, i) => (i >= 4 ? a[1] : 0)) },
], {
  x: 0.6, y: 1.4, w: 7.9, h: 5.45, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 45,
  chartColors: [ORANGE, BLUE], showLegend: false,
  showValue: true, dataLabelPosition: "inEnd", dataLabelColor: "FFFFFF", dataLabelFontSize: 12,
  dataLabelFontBold: true, dataLabelFormatCode: "0.0;;;", dataLabelFontFace: "+mn-lt",
  catAxisOrientation: "maxMin", catAxisLabelFontSize: 12, catAxisLabelColor: INK, catAxisLabelFontFace: "+mn-lt",
  catGridLine: { style: "none" },
  valAxisMinVal: 0, valAxisMaxVal: 32, valAxisMajorUnit: 5, valAxisLabelFontSize: 11, valAxisLabelColor: MUTED,
  valAxisLabelFontFace: "+mn-lt", valGridLine: { color: GRID, size: 0.75 },
  showValAxisTitle: true, valAxisTitle: "% of departures arriving 15+ min late", valAxisTitleFontSize: 12,
  valAxisTitleColor: MUTED, valAxisTitleFontFace: "+mn-lt",
  altText: "Bar chart of percent of departures arriving late at the 15 busiest airports",
});
findings(s, 9.0, 1.55, 3.75, [
  ["Chicago O'Hare is worst", "29.2% late, 15.9 min average delay", ORANGE_TINT],
  ["Northeast cancels most", "LaGuardia 5.0%, DCA 4.0%, Newark 3.4%", ORANGE_TINT],
  ["Same root cause", "Late-arriving aircraft caused the most delay at 12 of the 15 airports", BLUE_TINT],
  ["Best: Seattle and LAX", "20.5% late", BLUE_TINT],
]);
s.addNotes("PRESENTER: Jude\n\nThird question: which airports? These are the 15 busiest origin airports, sorted by " +
  "percent of departures that arrived late. Chicago O'Hare was the worst at 29 percent, with almost a 16 minute " +
  "average delay, followed by Washington National, LaGuardia and Dallas-Fort Worth, highlighted in orange. The crowded " +
  "Northeast airports also cancel the most: LaGuardia cancelled 5 percent of its flights. And at 12 of these 15 " +
  "airports, the biggest cause of delay minutes was a late-arriving aircraft, which leads into our next question.");

// ================================================================== 7. Why
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we found" });
s.addText("73% of delay: late planes and airlines", { placeholder: "title" });
badge(s, "Q4  WHY", BLUE);
addFigure(s, "F4_causes_by_month.png", 0.6, 1.55, 8.75, "Stacked bar chart of delay hours by cause and month");
const causes = [["39.8%", "Late-arriving aircraft", BLUE], ["32.9%", "Carrier (crew, maintenance)", ORANGE],
  ["21.1%", "National Aviation System", AQUA], ["6.0%", "Extreme weather", YELLOW]];
causes.forEach(([n, l, c], i) => {
  const y = 1.55 + i * 0.92;
  s.addShape(pres.shapes.OVAL, { x: 9.75, y: y + 0.1, w: 0.3, h: 0.3, fill: { color: c },
    line: { color: c, width: 0 }, objectName: `cause_dot_${i + 1}` });
  T(s, [{ text: n, options: { bold: true, fontSize: 22, color: INK, breakLine: true } },
        { text: l, options: { color: MUTED } }],
    { x: 10.2, y, w: 2.6, h: 0.8, fontSize: 14 });
});
card(s, 9.6, 5.35, 3.15, 1.35, ORANGE_TINT, "weather_note");
T(s, "Weather looks small because normal bad weather counts under the National Aviation System.",
  { x: 9.8, y: 5.35, w: 2.8, h: 1.35, valign: "middle", fontSize: 14, color: INK });
s.addNotes("PRESENTER: Jude\n\nFourth question: why are flights late? Airlines split each late flight's delay " +
  "minutes into five causes. Late-arriving aircraft, meaning the plane was late from its previous flight, is the " +
  "biggest cause at about 40 percent, and the airline itself is 33 percent, so together they're almost three quarters " +
  "of all delay. Extreme weather is only 6 percent. That surprised us, but normal bad weather is counted under the " +
  "National Aviation System, and some late-aircraft delays probably started as weather earlier in the day. Total " +
  "delay was highest in July, and the late-aircraft share goes up in summer when schedules are full.");

// ================================================================== 8. Carry-over
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "What we found" });
s.addText("Leave late, arrive late", { placeholder: "title" });
badge(s, "Q5  CARRY-OVER", BLUE);
addFigure(s, "F5_carryover.png", 0.6, 1.55, 8.75, "Bar charts of chance of arriving late and minutes made up by distance");
stat(s, 9.75, 1.6, 3.0, "79.7%", "of flights that left 15+ min late also arrived late", ORANGE, 46);
stat(s, 9.75, 3.35, 3.0, "5.9%", "of flights that left on time arrived late", BLUE, 46);
card(s, 9.6, 5.1, 3.15, 1.6, BLUE_TINT, "made_up_note");
T(s, [{ text: "Only 3-9 minutes ", options: { bold: true } },
      { text: "are made up in the air, even on flights over 2,000 miles", options: { color: MUTED } }],
  { x: 9.8, y: 5.1, w: 2.8, h: 1.6, valign: "middle", fontSize: 14 });
s.addNotes("PRESENTER: Jude\n\nLast EDA question: if a flight leaves late, does it arrive late? Almost always. 80 " +
  "percent of flights that left 15 minutes late or more also arrived late, compared to only 6 percent of flights that " +
  "left on time. The correlation between departure delay and arrival delay is 0.97. Pilots do make up a little time, " +
  "and longer flights make up more, but it's only 3 to 9 minutes, so even 72 percent of late long-haul flights still " +
  "arrive late. Departure delay would be a great predictor, but a traveler can't know it when booking, so we left it " +
  "out of our model.");

// ================================================================== 9. Model results
pres.addSection({ title: "Model" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Model" });
s.addText("Our model catches 80% of late flights", { placeholder: "title" });
addFigure(s, "F6c_model_comparison.png", 0.6, 1.5, 8.9, "Bar chart of model metrics and ROC curves for logistic regression and kNN");
findings(s, 9.85, 1.5, 2.9, [
  ["Inputs known at booking", "Airline, airports, hour, day, season, distance"],
  ["Train Sep-Jun, test Jul-Aug", "5.7M training and 1.2M test flights"],
  ["Logistic regression wins", "Recall 0.80, ROC-AUC 0.69. kNN (k = 301): 0.67 and 0.67", ORANGE_TINT],
  ["Baseline is useless", "72% accurate, catches zero late flights", ORANGE_TINT],
]);
s.addNotes("PRESENTER: Jude\n\nFor the model, we only used things you know when booking: airline, origin and " +
  "destination, departure hour, day of week, season, and distance. We trained on September through June and tested " +
  "on July and August, so the model is tested on flights it has never seen. A baseline that always says on time is " +
  "72 percent accurate but never catches a late flight, which is why we didn't use accuracy alone. Logistic regression " +
  "caught 80 percent of late flights with a ROC-AUC of 0.69. kNN, with k = 301 picked by 5-fold cross-validation, was " +
  "slightly worse on everything except precision and was much slower, so the simpler model wins.");

// ================================================================== 10. Drivers
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Model" });
s.addText("Evening flights have 3× the odds of delay", { placeholder: "title" });
addFigure(s, "F6a_odds_ratios.png", 0.6, 1.4, 6.85, "Odds ratios from logistic regression for the factors with the biggest effect");
findings(s, 7.85, 1.55, 4.9, [
  ["Departure hour matters most", "4-8 PM: about 3× the odds of a 7 AM flight", ORANGE_TINT],
  ["Airlines matter less", "Envoy, United, Republic, Delta: 33-43% lower odds than Southwest", BLUE_TINT],
  ["Midweek helps", "Tuesday and Wednesday: about 27% lower odds than Monday", BLUE_TINT],
  ["Flying into SFO", "About 2.3× the odds, the biggest airport effect", ORANGE_TINT],
]);
s.addNotes("PRESENTER: Gary\n\nThe nice thing about logistic regression is that we can read it. Each bar is an " +
  "odds ratio compared to a Southwest flight between two smaller airports leaving at 7 AM on a Monday in the spring. " +
  "Almost all of the top factors are the departure hour: flights leaving between 4 and 8 PM have about three times the " +
  "odds of arriving late. That matches the heatmap from the start. Airline still matters, but less: the best airlines " +
  "have about 40 percent lower odds than Southwest. The best and worst hours differ by almost 5 times in odds, but the " +
  "best and worst airlines only differ by about 2 times. Tuesday and Wednesday help, and flying into San Francisco is " +
  "the biggest airport effect.");

// ================================================================== 11. Takeaways
pres.addSection({ title: "Wrap-up" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Wrap-up" });
T(s, "Takeaways", { x: 0.8, y: 0.6, w: 8, h: 0.9, fontSize: 40, bold: true, color: "FFFFFF", fontFace: "Cambria" });
card(s, 0.8, 1.75, 5.6, 3.95, NAVY2, "example_card");
T(s, "Same Delta flight, Atlanta to LaGuardia", { x: 1.1, y: 1.95, w: 5.1, h: 0.45, fontSize: 16, bold: true,
  color: ICE });
T(s, "11%", { x: 1.1, y: 2.55, w: 2.4, h: 1.0, fontSize: 60, bold: true, color: "6FB1FF" });
T(s, "Tuesday, 7 AM, fall", { x: 1.1, y: 3.6, w: 2.4, h: 0.45, fontSize: 15, color: "FFFFFF" });
T(s, "47%", { x: 3.7, y: 2.55, w: 2.4, h: 1.0, fontSize: 60, bold: true, color: ORANGE });
T(s, "Sunday, 7 PM, summer", { x: 3.7, y: 3.6, w: 2.5, h: 0.45, fontSize: 15, color: "FFFFFF" });
T(s, "Predicted chance of arriving 15+ minutes late, from our logistic regression model",
  { x: 1.1, y: 4.45, w: 5.1, h: 0.9, fontSize: 14, color: "93A3BD" });
const takeaways = [
  ["1", "Fly early and midweek.", "The time you fly matters more than the airline."],
  ["2", "Delays snowball.", "Late planes and airline problems cause 73% of delay minutes."],
  ["3", "Simple wins.", "Logistic regression beat kNN and is fast and easy to explain."],
];
takeaways.forEach(([n, head, body], i) => {
  const y = 1.8 + i * 1.45;
  s.addShape(pres.shapes.OVAL, { x: 6.95, y, w: 0.6, h: 0.6, fill: { color: ORANGE }, line: { color: ORANGE, width: 0 },
    objectName: `takeaway_${n}_circle` });
  T(s, n, { x: 6.95, y, w: 0.6, h: 0.6, align: "center", valign: "middle", fontSize: 18, bold: true, color: "FFFFFF" });
  T(s, [{ text: head, options: { bold: true, breakLine: true, color: "FFFFFF", fontSize: 18 } },
        { text: body, options: { color: ICE } }],
    { x: 7.8, y: y - 0.05, w: 4.9, h: 1.15, fontSize: 15, paraSpaceAfter: 2 });
});
T(s, "Questions?", { x: 6.95, y: 6.1, w: 5.7, h: 0.6, fontSize: 24, bold: true, color: YELLOW });
s.addNotes("PRESENTER: Gary (example and demo), then Jude (wrap-up)\n\nGARY: Here's how a traveler could actually use " +
  "this. It's the same Delta flight from Atlanta to LaGuardia. On a Tuesday morning in the fall our model gives it " +
  "about an 11 percent chance of being late. On a Sunday evening in the summer, it's 47 percent. [Optional live demo: " +
  "in 03_modeling.ipynb, section 7, change the inputs to any two flights and rerun the cell.]\n\nJUDE: So our three " +
  "takeaways. One, fly early and midweek, because the time you fly matters more than the airline. Two, delays snowball: " +
  "late planes and airline problems cause almost three quarters of delay minutes. Three, the simple model won: logistic " +
  "regression did as well as kNN, ran much faster, and we can explain exactly why it predicts what it does. Our main " +
  "limitation is that we only use booking-time information, so we can't see that day's weather. Thank you, we're happy " +
  "to take questions.");

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote " + f));
