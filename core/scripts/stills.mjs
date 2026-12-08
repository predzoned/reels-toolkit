// Render full-size stills of the reel at chosen times, to check layouts before a full render.
// Usage (from the app folder): node stills.mjs '[["hook", 0.2], ["front", 61.5]]'   -> ../stills/<name>.jpg
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
const B = process.env.REELS_BROWSER || undefined; // the browser setup found (app.py passes it)
const shots = JSON.parse(process.argv[2]);
const serveUrl = await bundle({entryPoint: './src/index.ts'});
const comp = await selectComposition({serveUrl, id: 'Reel', browserExecutable: B});
fs.mkdirSync('../stills', {recursive: true});
for (const [name, t] of shots) {
  const frame = Math.min(comp.durationInFrames - 1, Math.round(t * 30));
  await renderStill({serveUrl, composition: comp, frame, output: `../stills/${name}.jpg`, imageFormat: 'jpeg', jpegQuality: 85, browserExecutable: B});
  console.log(name, t, frame);
}
