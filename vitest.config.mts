import fs from 'node:fs';
import path from 'node:path';
import {defineConfig, type Plugin} from 'vitest/config';

/**
 * Tests run the reel code where it lives, not in a built reel. In a reel, core's src, the use case's src and the look's
 * parts sit in one folder (prepare_reel.py), so `./lib` from the use case and `../lib` from a look part both mean core's lib.ts.
 * This does the same for tests: a relative import from those places is looked for in the test fixtures (the files a reel
 * makes: data.json, look.json, plan.ts), then the use case's src, then core's src. `./look/<part>` is the default look's part.
 */
const ROOT = import.meta.dirname;
const USE_CASE = path.join(ROOT, 'use-cases', 'explainer-reels');
const DEFAULT_LOOK = path.join(USE_CASE, 'looks', 'bigword');
const FIXTURES = path.join(ROOT, 'core', 'remotion', 'src', 'tests', 'fixtures');
const REEL_SOURCES = [FIXTURES, path.join(USE_CASE, 'remotion', 'src'), path.join(ROOT, 'core', 'remotion', 'src')];
const IN_A_REEL = [...REEL_SOURCES, path.join(USE_CASE, 'looks'), path.join(USE_CASE, 'parts'), path.join(USE_CASE, 'look-preview')];
const PART_FILES: Record<string, string> = {
  layout: 'layout.ts',
  captions: 'captions.tsx',
  cover: 'cover.tsx',
  'end-card': 'end-card.tsx',
  graphics: 'graphics.tsx',
};

const first = (base: string) => ['', '.ts', '.tsx', '.json'].map((ext) => base + ext).find((f) => fs.existsSync(f) && fs.statSync(f).isFile());

const reel = (): Plugin => ({
  name: 'reel-folder',
  enforce: 'pre',
  resolveId(id, importer) {
    if (!importer || !/^\.\.?\//.test(id) || !IN_A_REEL.some((d) => importer.startsWith(d + path.sep))) return null;
    const own = first(path.resolve(path.dirname(importer), id));
    if (own && !importer.includes(`${path.sep}looks${path.sep}`) && !importer.includes(`${path.sep}parts${path.sep}`)) return own;
    const name = id.replace(/^(\.\.?\/)+/, '');
    const part = name.match(/^look\/(.+)$/);
    if (part) return path.join(DEFAULT_LOOK, PART_FILES[part[1]] ?? PART_FILES[part[1].replace(/-\d+$/, '')]);
    for (const dir of REEL_SOURCES) {
      const hit = first(path.join(dir, name));
      if (hit) return hit;
    }
    return null;
  },
});

export default defineConfig({
  plugins: [reel()],
  test: {
    include: ['**/tests/**/*.test.{ts,tsx}'],
    exclude: ['**/node_modules/**', '.work/**', '.claude/worktrees/**', '.venv/**', '.cache/**'],
  },
});
