// Render cover / end-card options as single frames.
// Usage (from the app folder): node render_options.mjs '[["Cover", {spec}, "../options/cover_A.jpg"], ["EndOpt", {spec}, "../options/end_1.jpg"]]'
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
const B = process.env.REELS_BROWSER || undefined; // the browser setup found (app.py passes it)
const serveUrl = await bundle({entryPoint: './src/index.ts'});
for (const [id, spec, out] of JSON.parse(process.argv[2])) {
  const inputProps = {spec};
  const comp = await selectComposition({serveUrl, id, inputProps, browserExecutable: B});
  await renderStill({serveUrl, composition: comp, frame: 0, inputProps, output: out, imageFormat: 'jpeg', jpegQuality: 92, browserExecutable: B});
  console.log('ok', id, out);
}
