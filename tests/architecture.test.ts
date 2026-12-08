/**
 * The layers of AGENTS.md ("How the code is built"), checked on the files themselves:
 *   core/  ->  use-cases/<name>/  ->  looks (use-cases/<name>/looks/<key>/)
 * Each layer only uses the layers before it. A reel's code is put together in one folder (prepare_reel.py), so an import
 * like './lib' from a use case means core's lib.ts there: these tests look for an import's file the same way.
 */
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {describe, expect, it} from 'vitest';

const ROOT = path.resolve(import.meta.dirname, '..');
const at = (...p: string[]) => path.join(ROOT, ...p);
const rel = (f: string) => path.relative(ROOT, f).split(path.sep).join('/');
const read = (f: string) => fs.readFileSync(f, 'utf8');
const SKIP = new Set(['node_modules', '.work', '.venv', '.cache', '.git', 'worktrees', '__pycache__', 'raw', 'generated-output', 'profile']);

/** Every file under a folder with one of these endings, leaving out tests unless asked. */
const files = (dir: string, exts: string[], withTests = false): string[] =>
  !fs.existsSync(dir)
    ? []
    : fs.readdirSync(dir, {withFileTypes: true}).flatMap((e) => {
        const p = path.join(dir, e.name);
        if (e.isDirectory()) return SKIP.has(e.name) || (!withTests && e.name === 'tests') ? [] : files(p, exts, withTests);
        return exts.some((x) => e.name.endsWith(x)) ? [p] : [];
      });

const TS = ['.ts', '.tsx', '.mjs'];
const CORE_SRC = at('core', 'remotion', 'src');
const USE_CASES = fs.readdirSync(at('use-cases')).filter((d) => fs.existsSync(at('use-cases', d, 'use-case.json')));
const info = (uc: string) => JSON.parse(read(at('use-cases', uc, 'use-case.json')));
const looksOf = (uc: string) => fs.readdirSync(at('use-cases', uc, 'looks')).filter((k) => fs.existsSync(at('use-cases', uc, 'looks', k, 'look.md')));
/** The parts every use case has (core's) and its own, from looks.py and use-case.json. */
const CORE_PARTS = [...read(at('core', 'scripts', 'looks.py')).matchAll(/'file': '([^']+)'/g)].map((m) => m[1]);
const partFiles = (uc: string) => [...CORE_PARTS, ...Object.values<any>(info(uc).parts ?? {}).map((p) => p.file)];

/** Code without its comments, so a comment may mention anything. */
const code = (f: string) =>
  f.endsWith('.py')
    ? read(f)
        .replace(/("""|''')[\s\S]*?\1/g, '""')
        .replace(/^\s*#.*$/gm, '')
        .replace(/ {2}#.*$/gm, '')
    : read(f)
        .replace(/\/\*[\s\S]*?\*\//g, '')
        .replace(/(^|[^:'"`])\/\/.*$/gm, '$1');
const imports = (f: string) => [...code(f).matchAll(/(?:\bfrom|\bimport)\s*\(?\s*['"]([^'"]+)['"]/g)].map((m) => m[1]);
const exists = (base: string) => ['', '.ts', '.tsx', '.json', '.mjs'].some((x) => fs.existsSync(base + x) && fs.statSync(base + x).isFile());
/** What a reel makes for itself: the look's parts, its settings, and the words and head of the clips (and for a look's
 * pictures, the end-card photo: look_preview.py). */
const MADE_IN_A_REEL = /^\.\/(look\/[\w-]+|look\.json|data\.json|avatar\.json)$/;

const packages = (dev: boolean) => {
  const pkg = JSON.parse(read(at('package.json')));
  return new Set(Object.keys({...pkg.dependencies, ...(dev ? pkg.devDependencies : {})}));
};
const packageOf = (name: string) => (name.startsWith('@') ? name.split('/').slice(0, 2).join('/') : name.split('/')[0]);

describe('core never depends on a use case or a look', () => {
  const names = USE_CASES.flatMap((uc) => [uc, ...looksOf(uc)]);
  const coreCode = files(at('core'), [...TS, '.py']);

  it.each(coreCode.map(rel))('%s names no use case or look', (f) => {
    const found = names.filter((n) => new RegExp(`['"\`/]${n}['"\`/]`).test(code(at(f))));
    expect(found, 'take it from use-case.json, or as a setting').toEqual([]);
  });

  it.each(files(CORE_SRC, TS).map(rel))('%s imports only core, packages and what a reel makes', (f) => {
    for (const name of imports(at(f))) {
      if (!name.startsWith('.')) expect(packages(false), `${name} is not a dependency in package.json`).toContain(packageOf(name));
      else if (name === './Reel')
        continue; // every use case brings its Reel.tsx: checked below
      else {
        const target = path.resolve(path.dirname(at(f)), name);
        expect(MADE_IN_A_REEL.test(name) || (target.startsWith(CORE_SRC + path.sep) && exists(target)), `${name} is not in core`).toBe(true);
      }
    }
  });

  const local = new Set(files(at('core', 'scripts'), ['.py']).map((f) => path.basename(f, '.py')));
  const stdlib = new Set(
    execFileSync(at('.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python'), ['-c', 'import sys; print(*sys.stdlib_module_names)'])
      .toString()
      .trim()
      .split(' '),
  );
  // the Python packages in pyproject.toml, by the names they are imported as
  const THIRD_PARTY = new Set(['faster_whisper', 'av', 'cv2', 'numpy', 'scipy', 'PIL']);
  it.each(files(at('core', 'scripts'), ['.py']).map(rel))('%s imports only core, Python and its packages', (f) => {
    const mods = [...code(at(f)).matchAll(/^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))/gm)].map((m) => (m[1] ?? m[2]).split('.')[0]);
    for (const m of mods) expect(local.has(m) || stdlib.has(m) || THIRD_PARTY.has(m), `${m} is not core, Python or a package in pyproject.toml`).toBe(true);
  });
});

describe('a use case only uses core and itself', () => {
  for (const uc of USE_CASES) {
    const own = at('use-cases', uc, 'remotion', 'src');
    const reelFiles = [own, at('use-cases', uc, 'look-preview')];
    it.each(reelFiles.flatMap((d) => files(d, TS)).map(rel))('%s', (f) => {
      for (const name of imports(at(f)).filter((n) => n.startsWith('.'))) {
        const base = name.replace(/^\.\//, '');
        const ok =
          MADE_IN_A_REEL.test(name) || exists(path.resolve(path.dirname(at(f)), name)) || exists(path.join(own, base)) || exists(path.join(CORE_SRC, base));
        expect(!name.startsWith('../') && ok, `${name} is not in ${uc} or core`).toBe(true);
      }
    });
  }
});

describe('a look part only uses core and its use case', () => {
  for (const uc of USE_CASES) {
    const own = at('use-cases', uc, 'remotion', 'src');
    const parts = [...files(at('use-cases', uc, 'looks'), TS), ...files(at('use-cases', uc, 'parts'), TS)];
    it.each(parts.map(rel))('%s', (f) => {
      for (const name of imports(at(f)).filter((n) => n.startsWith('.'))) {
        // in a reel the part sits in src/look/, so '../x' is a file of core or the use case, never of another look
        const m = name.match(/^\.\.\/([\w-]+)$/);
        expect(m && (exists(path.join(own, m[1])) || exists(path.join(CORE_SRC, m[1]))), `${name}: a part can only use core and ${uc}`).toBeTruthy();
      }
    });
  }
});

describe('every use case has what core and the skills count on', () => {
  for (const uc of USE_CASES) {
    const u = info(uc);
    it.each(['remotion/src/Reel.tsx', 'references/style.md', 'look-preview/LookPreview.tsx', 'look-preview/LookCheck.tsx'])(`${uc} has %s`, (f) => {
      expect(fs.existsSync(at('use-cases', uc, f))).toBe(true);
    });

    it(`${uc}: its default looks exist, and the default look has every part`, () => {
      for (const k of [u.default_look, u.default_dark_look].filter(Boolean)) expect(looksOf(uc)).toContain(k);
      for (const f of partFiles(uc)) expect(fs.existsSync(at('use-cases', uc, 'looks', u.default_look, f)), f).toBe(true);
    });

    it(`${uc}: the names it gives parts point to looks that have them`, () => {
      for (const [part, names] of Object.entries<Record<string, string>>(u.part_names ?? {})) {
        const file = [...partFiles(uc)].find((f) => f.startsWith(part.replace('_', '-')));
        for (const look of Object.values(names)) expect(fs.existsSync(at('use-cases', uc, 'looks', look, file!)), `${part}: ${look}`).toBe(true);
      }
    });
  }
});

describe('skills only run what is pre-approved', () => {
  // these ask the creator on purpose: they install things
  const ASK = ['setup/setup.py install'];
  const allowed = JSON.parse(read(at('.claude', 'settings.json')))
    .permissions.allow.filter((p: string) => p.startsWith('Bash('))
    .map(
      (p: string) =>
        new RegExp(
          `^${p
            .slice(5, -1)
            .replace(/[.+?^${}()|[\]\\]/g, '\\$&')
            .replace(/\*/g, '.*')}$`,
        ),
    );
  const docs = [...files(at('.claude'), ['.md']), at('AGENTS.md')];
  const commands = [...new Set(docs.flatMap((f) => [...read(f).matchAll(/`(uv run [^`]+)`/g)].map((m) => m[1])))];

  it.each(commands)('%s', (c) => {
    if (ASK.some((a) => c.includes(a)) || c.includes('<name>')) return;
    const example = c.replace(/<[^>]+>/g, 'x').replace(/\s*\[[^\]]*\]/g, '');
    expect(
      allowed.some((r: RegExp) => r.test(example)),
      'add it to .claude/settings.json, or run it another way',
    ).toBe(true);
  });
});

describe('tests sit next to what they test', () => {
  const tests = files(ROOT, [...TS, '.py'], true).filter((f) => /\.test\.(ts|tsx|mjs)$|[/\\]test_[\w-]+\.py$/.test(f));

  it.each(tests.map(rel))('%s', (f) => {
    const dir = path.dirname(at(f));
    expect(path.basename(dir), 'put it in a tests folder').toBe('tests');
    if (path.dirname(dir) === ROOT) return; // the repo's own tests, like the layers here
    const name = path
      .basename(f)
      .replace(/\.test\.\w+$/, '')
      .replace(/^test_|\.py$/g, '');
    const parent = path.dirname(dir);
    const tested = fs.readdirSync(parent).some((e) => e.replace(/\.\w+$/, '').replace(/-/g, '_') === name.replace(/-/g, '_')) || path.basename(parent) === name;
    expect(tested, `there is no ${name} next to ${rel(dir)}`).toBe(true);
  });
});
