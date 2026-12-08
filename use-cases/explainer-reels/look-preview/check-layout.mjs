// Tests a look's layout (src/look/layout.ts) on many ways a head can be in the picture: high, low, close, far, to the side.
// Run by look_check.py from the preview app's folder: node check-layout.mjs   -> prints a JSON list of problems
import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';

const src = path.resolve('src');
const real = createRequire(path.join(src, 'index.ts'));
const ts = real('typescript');
const code = {};

/** The layout as the reel would load it, for one head. */
const load = (data) => {
  const loaded = {};
  const get = (file) => {
    if (loaded[file]) return loaded[file].exports;
    const m = {exports: {}};
    loaded[file] = m;
    code[file] ??= ts.transpileModule(fs.readFileSync(file, 'utf8'), {
      fileName: file,
      compilerOptions: {module: 'commonjs', target: 'es2020', jsx: 'react-jsx', esModuleInterop: true},
    }).outputText;
    new Function('require', 'module', 'exports', code[file])(
      (name) => {
        if (!name.startsWith('.')) return real(name);
        const full = path.resolve(path.dirname(file), name);
        if (full.endsWith('data.json')) return data;
        if (full.endsWith('.json')) return JSON.parse(fs.readFileSync(full, 'utf8'));
        return get([`${full}.ts`, `${full}.tsx`].find((f) => fs.existsSync(f)));
      },
      m,
      m.exports,
    );
    return m.exports;
  };
  return get(path.join(src, 'look', 'layout.ts')).layout;
};

const base = JSON.parse(fs.readFileSync(path.join(src, 'data.json'), 'utf8'));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const heads = [null];
// left out: a tiny head against the top edge, and a chin below y 1500, where nothing can fit
for (const hair of [40, 120, 300, 440, 600, 800]) {
  for (const size of [300, 450, 640, 800, 1000, 1100]) {
    for (const cx of [300, 540, 800]) if (hair + size < 1500 && hair + size / 4 > 140) heads.push({hair, chin: hair + size, cx});
  }
}
const found = new Map(); // problem -> the heads that have it
const STATES = {'full face': {below: 0, above: 0}, 'a panel below': {below: 1, above: 0}, 'a panel above': {below: 0, above: 1}};
const PANEL = {'a panel below': 'below', 'a panel above': 'above'};

for (const head of heads) {
  const h = head ?? {hair: 440, chin: 1080, cx: 540}; // null: no face was found, so the layout has to guess
  const faceW = (h.chin - h.hair) * 0.62;
  const w = Math.min(1080, faceW * 1.7); // head and shoulders, the way captions.py measures them
  const corner = {x: clamp(h.cx - w / 2, 0, 1080 - w), y: clamp(h.chin - (h.chin - h.hair) * 0.4 - faceW * 1.22, 0, 1920 - (w * 4) / 3), w};
  const L = load({...base, ...(head ? {head: {hair: h.hair, chin: h.chin}, corner} : {head: undefined, corner: undefined})});
  const bad = (text) => found.set(text, [...(found.get(text) ?? []), head ? `hair ${h.hair}, chin ${h.chin}, middle ${h.cx}` : 'no face found']);
  const inWindow = (v, z) => {
    const k = v.scale * z;
    return {x: (x) => 540 + (x - 540) * k + v.shiftX - v.left, y: (y) => L.zoomOrigin + (y - L.zoomOrigin) * k + v.shift};
  };
  // the picture always fills its window, also halfway between two states
  for (const below of [0, 0.25, 0.5, 0.75, 1]) {
    for (const above of [0, 0.25, 0.5, 0.75, 1]) {
      const v = L.video({below, above});
      const {x, y} = inWindow(v, 1);
      const numbers = [v.left, v.top, v.width, v.height, v.scale, v.shift, v.shiftX, v.shadow, ...v.round];
      if (!numbers.every(Number.isFinite)) bad('a position is not a number');
      else if (below + above <= 1 && (x(0) > 1 || x(1080) < v.width - 1 || y(0) > 1 || y(1920) < v.height - 1))
        bad(`the picture doesn't fill its window (${below === 1 || above === 1 || below + above === 0 ? 'when it stands still' : 'while it moves'})`);
    }
  }
  for (const [name, s] of Object.entries(STATES)) {
    const v = L.video(s);
    const c = L.captions(s);
    const one = inWindow(v, 1);
    const chin = v.top + one.y(h.chin);
    const eyes = v.top + one.y(h.hair + (h.chin - h.hair) * 0.25);
    if (c.y < 60 || c.y > 1600) bad(`${name}: the captions are at y ${Math.round(c.y)}: they have to stay between 60 and 1600`);
    if (name === 'full face') {
      if (v.left > 70 || v.left + v.width < 1010 || v.top > 110 || v.top + v.height < 1500)
        bad('full face: the video has to fill nearly the whole screen, because titles are drawn on it');
      const top = c.y - c.anchor * (c.size ?? 150) * 1.04 - 56; // the tallest style: a small line and the big word
      if (head && h.chin <= 1300 && top < chin - 5) bad('full face: the captions sit on the chin');
      continue;
    }
    for (const z of [1, 1.066]) {
      // the slow zoom in a split
      const {x, y} = inWindow(v, z);
      if (y(h.hair) < -1) bad(`${name}: the hair is cut off`);
      if (y(h.chin) > v.height + 1) bad(`${name}: the chin is cut off`);
      if (z === 1 && (x(Math.max(0, h.cx - faceW / 2)) < -1 || x(Math.min(1080, h.cx + faceW / 2)) > v.width + 1))
        bad(`${name}: the side of the face is cut off`);
    }
    const p = L.panel[PANEL[name]];
    const panel = [p.top, p.top + 500 * p.scale];
    if (panel[0] < 60 || panel[1] > 1625)
      bad(`${name}: the panel is at y ${Math.round(panel[0])} to ${Math.round(panel[1])}: it has to stay between 60 and 1625`);
    if (p.scale < 0.8) bad(`${name}: the panel is too small to read (scale ${p.scale}, at least 0.8)`);
    if (v.top < panel[1] - 1 && v.top + v.height > panel[0] + 1) bad(`${name}: the video and the panel overlap`);
    const line = [c.y - c.anchor * 92, c.y + (1 - c.anchor) * 92]; // one caption line, with its tag
    if (line[0] < panel[1] - 1 && line[1] > panel[0] + 1) bad(`${name}: the captions and the panel overlap`);
    for (const edge of [v.top, v.top + v.height])
      if (edge > 0 && edge < 1920 && line[0] < edge && line[1] > edge) bad(`${name}: the captions sit on the edge of the video`);
    if (line[0] < chin && line[1] > eyes && v.top < line[1] && v.top + v.height > line[0]) bad(`${name}: the captions cover the face`);
  }
}
console.log(JSON.stringify([...found].map(([text, list]) => `${text} (${list.length} of ${heads.length} test heads, like: ${list[0]})`)));
