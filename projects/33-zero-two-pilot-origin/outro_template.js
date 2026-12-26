// Reusable @zero.2agent Anime Manga Outro Card Template
// Usage: drawZero2AgentOutro(el, parentLayer, t, nextPartLabel)
window.drawZero2AgentOutro = function(el, parent, t, nextPartLabel) {
  const pulse = 1.0 + 0.045 * Math.sin(t * 7.0);
  const g = el("g", {transform: "translate(540, 390)", filter: "url(#cardShadow)"}, parent);

  // Pink-gold anime manga card
  el("rect", {x: -440, y: -195, width: 880, height: 390, rx: 26, fill: "#FFFDF5", stroke: "#EC4899", "stroke-width": 7}, g);
  el("rect", {x: -424, y: -179, width: 848, height: 358, rx: 18, fill: "#FDF2F8"}, g);

  // NEXT PART badge at top
  el("rect", {x: -240, y: -222, width: 480, height: 54, rx: 27, fill: "#1E293B", stroke: "#FACC15", "stroke-width": 4}, g);
  const nxt = el("text", {x: 0, y: -186, class: "ui-sans", "font-size": "25", "text-anchor": "middle", fill: "#FDE047"}, g);
  nxt.textContent = nextPartLabel || "NEXT PART COMING SOON ▶";

  // Glowing @zero.2agent Instagram pill
  el("rect", {x: -280, y: -125, width: 560, height: 92, rx: 46, fill: "#0F172A", stroke: "#EC4899", "stroke-width": 5}, g);
  // Mini Instagram camera glyph
  el("rect", {x: -242, y: -101, width: 44, height: 44, rx: 11, fill: "none", stroke: "#F472B6", "stroke-width": 4.5}, g);
  el("circle", {cx: -220, cy: -79, r: 10, fill: "none", stroke: "#F472B6", "stroke-width": 4}, g);
  el("circle", {cx: -207, cy: -92, r: 3, fill: "#FACC15"}, g);
  const handleTxt = el("text", {x: 24, y: -67, class: "ui-sans", "font-size": "42", "text-anchor": "middle", fill: "#FFFFFF"}, g);
  handleTxt.textContent = "@zero.2agent";

  // Bouncing FOLLOW FOR MORE CTA button
  const btnG = el("g", {transform: `translate(0, 62) scale(${pulse.toFixed(3)})`}, g);
  el("rect", {x: -310, y: -52, width: 620, height: 104, rx: 24, fill: "#EC4899", stroke: "#FACC15", "stroke-width": 5}, btnG);
  const ctaTxt = el("text", {x: 0, y: 14, class: "ui-sans", "font-size": "42", "text-anchor": "middle", fill: "#FFFFFF"}, btnG);
  ctaTxt.textContent = "FOLLOW FOR MORE ▶";
};
