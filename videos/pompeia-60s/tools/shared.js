// Shared drawing helpers, injected into every scene by tools/build.py.
// Deterministic: no Math.random, no time. Characters are cartoon SVG rigs.
const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function rng(seed) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
}
// person(parent, id, {x, y, s, skin, outfit, hair, hairColor, hat, beard, mustache, flip})
// Ids made: id-body, id-head, id-eyes, id-pupils, id-browL, id-browR,
// id-mSmile, id-mO, id-mFrown, id-mGrin, id-armL, id-armR, id-handL, id-handR
function person(parent, id, o) {
  const p = Object.assign({ x: 0, y: 0, s: 1, skin: "#f2c49b", outfit: "#e8e0cc", hair: "short", hairColor: "#3a2414", hat: null, beard: false, mustache: false, flip: false, legs: "#7a4a2a", trim: "#b8862e" }, o);
  const outer = el("g", { transform: `translate(${p.x} ${p.y}) scale(${p.flip ? -p.s : p.s} ${p.s})` }, parent);
  const g = el("g", { id }, outer);
  const body = el("g", { id: `${id}-body` }, g);
  el("rect", { x: -40, y: -92, width: 30, height: 92, rx: 12, fill: p.legs }, body);
  el("rect", { x: 10, y: -92, width: 30, height: 92, rx: 12, fill: p.legs }, body);
  el("ellipse", { cx: -26, cy: -2, rx: 24, ry: 9, fill: "#5a3418" }, body);
  el("ellipse", { cx: 26, cy: -2, rx: 24, ry: 9, fill: "#5a3418" }, body);
  el("path", { d: "M -58 -200 Q 0 -216 58 -200 L 72 -78 Q 0 -66 -72 -78 Z", fill: p.outfit }, body);
  el("path", { d: "M -66 -112 Q 0 -100 66 -112", stroke: p.trim, "stroke-width": 9, fill: "none" }, body);
  el("path", { d: "M -24 -204 Q 0 -186 24 -204", stroke: "rgba(0,0,0,.15)", "stroke-width": 5, fill: "none" }, body);
  const arm = (side) => {
    const sx = side * 56;
    const a = el("g", { id: `${id}-arm${side < 0 ? "L" : "R"}` }, g);
    el("path", { d: `M ${sx} -192 Q ${sx + side * 26} -150 ${sx + side * 18} -104`, stroke: p.outfit, "stroke-width": 30, "stroke-linecap": "round", fill: "none" }, a);
    el("circle", { id: `${id}-hand${side < 0 ? "L" : "R"}`, cx: sx + side * 18, cy: -100, r: 16, fill: p.skin }, a);
    return a;
  };
  arm(-1);
  arm(1);
  const head = el("g", { id: `${id}-head` }, g);
  el("rect", { x: -14, y: -226, width: 28, height: 28, fill: p.skin }, head);
  el("ellipse", { cx: -60, cy: -268, rx: 12, ry: 18, fill: p.skin }, head);
  el("ellipse", { cx: 60, cy: -268, rx: 12, ry: 18, fill: p.skin }, head);
  el("ellipse", { cx: 0, cy: -272, rx: 62, ry: 68, fill: p.skin }, head);
  const hc = p.hairColor;
  if (p.hair === "short") el("path", { d: "M -64 -282 Q -66 -346 0 -346 Q 66 -346 64 -282 Q 40 -316 0 -314 Q -40 -316 -64 -282 Z", fill: hc }, head);
  if (p.hair === "curly") [[-48, -318, 24], [-18, -336, 26], [16, -336, 26], [46, -318, 24], [-62, -290, 18], [62, -290, 18]].forEach(([cx, cy, r]) => el("circle", { cx, cy, r, fill: hc }, head));
  if (p.hair === "long") { el("path", { d: "M -66 -270 Q -70 -350 0 -350 Q 70 -350 66 -270 L 70 -200 Q 50 -230 50 -290 Q 0 -320 -50 -290 Q -50 -230 -70 -200 Z", fill: hc }, head); }
  if (p.hair === "bun") { el("path", { d: "M -64 -282 Q -66 -346 0 -346 Q 66 -346 64 -282 Q 40 -316 0 -314 Q -40 -316 -64 -282 Z", fill: hc }, head); el("circle", { cx: 0, cy: -352, r: 22, fill: hc }, head); }
  if (p.beard) el("path", { d: "M -58 -258 Q -54 -192 0 -186 Q 54 -192 58 -258 Q 34 -232 0 -232 Q -34 -232 -58 -258 Z", fill: p.beard === true ? hc : p.beard }, head);
  // eyes
  const eyes = el("g", { id: `${id}-eyes` }, head);
  el("ellipse", { cx: -24, cy: -280, rx: 16, ry: 19, fill: "#fff" }, eyes);
  el("ellipse", { cx: 24, cy: -280, rx: 16, ry: 19, fill: "#fff" }, eyes);
  const pu = el("g", { id: `${id}-pupils` }, eyes);
  el("circle", { cx: -21, cy: -277, r: 8.5, fill: "#22140c" }, pu);
  el("circle", { cx: 27, cy: -277, r: 8.5, fill: "#22140c" }, pu);
  el("circle", { cx: -18, cy: -281, r: 3, fill: "#fff" }, pu);
  el("circle", { cx: 30, cy: -281, r: 3, fill: "#fff" }, pu);
  el("path", { id: `${id}-browL`, d: "M -42 -306 Q -24 -316 -8 -306", stroke: "#2a1a10", "stroke-width": 7, "stroke-linecap": "round", fill: "none" }, head);
  el("path", { id: `${id}-browR`, d: "M 8 -306 Q 24 -316 42 -306", stroke: "#2a1a10", "stroke-width": 7, "stroke-linecap": "round", fill: "none" }, head);
  el("ellipse", { cx: 2, cy: -254, rx: 13, ry: 11, fill: "rgba(160,60,40,.35)" }, head);
  el("circle", { cx: -38, cy: -248, r: 11, fill: "#ff8a8a", opacity: 0.35 }, head);
  el("circle", { cx: 40, cy: -248, r: 11, fill: "#ff8a8a", opacity: 0.35 }, head);
  if (p.mustache) el("path", { d: "M -30 -238 Q -14 -252 0 -240 Q 14 -252 30 -238 Q 14 -230 0 -236 Q -14 -230 -30 -238 Z", fill: p.mustache === true ? hc : p.mustache }, head);
  el("path", { id: `${id}-mSmile`, d: "M -18 -226 Q 0 -212 18 -226", stroke: "#6a1a18", "stroke-width": 6, "stroke-linecap": "round", fill: "none" }, head);
  el("ellipse", { id: `${id}-mO`, cx: 0, cy: -222, rx: 11, ry: 14, fill: "#6a1a18", opacity: 0 }, head);
  el("path", { id: `${id}-mFrown`, d: "M -18 -216 Q 0 -230 18 -216", stroke: "#6a1a18", "stroke-width": 6, "stroke-linecap": "round", fill: "none", opacity: 0 }, head);
  el("path", { id: `${id}-mGrin`, d: "M -24 -232 Q 0 -232 24 -232 Q 20 -206 0 -204 Q -20 -206 -24 -232 Z", fill: "#6a1a18", opacity: 0 }, head);
  // hats
  if (p.hat === "baker") { el("path", { d: "M -50 -320 Q -70 -380 -30 -392 Q -10 -420 20 -398 Q 70 -396 52 -320 Z", fill: "#fffaf0" }, head); el("rect", { x: -54, y: -330, width: 108, height: 22, rx: 8, fill: "#f2ead8" }, head); }
  if (p.hat === "laurel") [-1, 1].forEach((sd) => { for (let i = 0; i < 5; i++) el("ellipse", { cx: sd * (20 + i * 9), cy: -338 + i * 9, rx: 10, ry: 5, fill: "#5f9a3a", transform: `rotate(${sd * (20 + i * 12)} ${sd * (20 + i * 9)} ${-338 + i * 9})` }, head); });
  if (p.hat === "helmet") { el("path", { d: "M -66 -286 Q -66 -360 0 -362 Q 66 -360 66 -286 Q 40 -300 0 -300 Q -40 -300 -66 -286 Z", fill: "#d9b048" }, head); el("path", { d: "M -50 -352 Q 0 -420 50 -352 Q 0 -380 -50 -352 Z", fill: "#c8262c" }, head); }
  if (p.hat === "tricorne") el("path", { d: "M -90 -318 Q -40 -330 0 -380 Q 40 -330 90 -318 Q 40 -300 0 -310 Q -40 -300 -90 -318 Z", fill: "#1f1a2a" }, head);
  if (p.hat === "tophat") { el("rect", { x: -44, y: -410, width: 88, height: 88, rx: 6, fill: "#1a1a22" }, head); el("rect", { x: -70, y: -330, width: 140, height: 14, rx: 7, fill: "#1a1a22" }, head); el("rect", { x: -44, y: -350, width: 88, height: 12, fill: "#7a1a2a" }, head); }
  if (p.hat === "hardhat") { el("path", { d: "M -68 -296 Q -64 -364 0 -366 Q 64 -364 68 -296 Z", fill: "#ffc21a" }, head); el("rect", { x: -78, y: -302, width: 156, height: 12, rx: 6, fill: "#e8a800" }, head); }
  if (p.hat === "scarf") el("path", { d: "M -70 -260 Q -74 -350 0 -352 Q 74 -350 70 -260 Q 60 -320 0 -322 Q -60 -320 -70 -260 Z", fill: "#3f7fbf" }, head);
  return outer;
}
// mood(tl, id, m, t): face take with anticipation; m = happy | shock | sad | angry | grin | neutral
function mood(tl, id, m, t) {
  const mouths = { happy: "mSmile", neutral: "mSmile", shock: "mO", sad: "mFrown", angry: "mFrown", grin: "mGrin" };
  ["mSmile", "mO", "mFrown", "mGrin"].forEach((k) => tl.set(`#${id}-${k}`, { opacity: k === mouths[m] ? 1 : 0 }, t));
  const brow = { happy: [0, 0, 0], neutral: [0, 0, 0], grin: [-4, 0, 0], shock: [-16, 0, 0], sad: [4, -14, 14], angry: [6, 16, -16] }[m];
  tl.to(`#${id}-browL`, { y: brow[0], rotation: brow[1], svgOrigin: "-24 -308", duration: 0.18, ease: "back.out(3)" }, t);
  tl.to(`#${id}-browR`, { y: brow[0], rotation: brow[2], svgOrigin: "24 -308", duration: 0.18, ease: "back.out(3)" }, t);
  const es = { shock: 1.3, happy: 1, neutral: 1, grin: 0.9, sad: 0.95, angry: 0.85 }[m];
  tl.to(`#${id}-eyes`, { scale: es, svgOrigin: "0 -280", duration: 0.18, ease: "back.out(3)" }, t);
  // squash-and-settle take on the head
  tl.to(`#${id}-head`, { scaleY: 0.94, svgOrigin: "0 -200", duration: 0.08, ease: "power2.in" }, t - 0.08);
  tl.to(`#${id}-head`, { scaleY: 1.04, duration: 0.14, ease: "back.out(3)" }, t);
  tl.to(`#${id}-head`, { scaleY: 1, duration: 0.2, ease: "power2.out" }, t + 0.14);
}
// walk(tl, id, t0, t1, step): a little bob while moving
function walk(tl, id, t0, t1, step) {
  const n = Math.max(1, Math.floor((t1 - t0) / (step * 2)));
  tl.fromTo(`#${id}`, { y: 0 }, { y: -10, duration: step, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1, immediateRender: false }, t0);
}
// Vesuvius: two-peaked mountain (Somma + cone); returns group
function vesuvius(parent, id, o) {
  const p = Object.assign({ x: 540, y: 1000, s: 1, fill: "#6f7f5a", shade: "#4f5f3f", snow: false }, o);
  const g = el("g", { id, transform: `translate(${p.x} ${p.y}) scale(${p.s})` }, parent);
  el("path", { d: "M -620 0 Q -420 -200 -250 -330 Q -170 -380 -120 -350 Q -60 -420 20 -440 Q 120 -420 200 -330 Q 380 -170 620 0 Z", fill: p.fill }, g);
  el("path", { d: "M -120 -350 Q -60 -420 20 -440 Q 120 -420 200 -330 Q 120 -360 40 -300 Q -40 -330 -120 -350 Z", fill: p.shade, opacity: 0.6 }, g);
  return g;
}
// a Roman house block with a terracotta roof
function house(parent, x, y, w, h, wall, roof) {
  const g = el("g", { transform: `translate(${x} ${y})` }, parent);
  el("rect", { x: -w / 2, y: -h, width: w, height: h, fill: wall }, g);
  el("path", { d: `M ${-w / 2 - 8} ${-h} L 0 ${-h - w * 0.28} L ${w / 2 + 8} ${-h} Z`, fill: roof }, g);
  el("rect", { x: -w * 0.12, y: -h * 0.55, width: w * 0.24, height: h * 0.55, fill: "#5a3418" }, g);
  return g;
}
// a fluted column
function column(parent, x, y, h, fill) {
  const g = el("g", { transform: `translate(${x} ${y})` }, parent);
  el("rect", { x: -20, y: -h, width: 40, height: h, fill }, g);
  el("rect", { x: -28, y: -h - 14, width: 56, height: 16, rx: 4, fill }, g);
  el("rect", { x: -26, y: -10, width: 52, height: 12, rx: 3, fill }, g);
  el("path", { d: `M -8 ${-h + 6} V -14 M 8 ${-h + 6} V -14`, stroke: "rgba(0,0,0,.12)", "stroke-width": 4 }, g);
  return g;
}
// puffy cloud made of circles
function puff(parent, id, cx, cy, r, fill, n, seed) {
  const g = el("g", { id }, parent);
  const R = rng(seed);
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    el("circle", { cx: cx + Math.cos(a) * r * 0.6 * (0.7 + R() * 0.5), cy: cy + Math.sin(a) * r * 0.35, r: r * (0.45 + R() * 0.3), fill }, g);
  }
  el("circle", { cx, cy, r: r * 0.7, fill }, g);
  return g;
}
