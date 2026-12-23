/**
 * What every use case's look-preview shares: measuring a look's text in the browser (`app.py check-look`), and the row of
 * pictures a look is chosen from (`app.py look`). A use case brings its own cases and scenes.
 */
import React from 'react';
import {AbsoluteFill, Freeze, cancelRender, continueRender, delayRender} from 'remotion';
import {FPS, TOTAL_FRAMES} from './lib';
import {LOOK} from './looks';
import type {Caption} from './parts';

// ---------- measuring ----------
/*
 * Every case is drawn out of sight at full size, then its text is measured: all the words are there, inside the area, clear
 * of the face and the platform's buttons. Problems stop the still with one message, which starts with LOOK-PROBLEMS.
 */
export type Rect = {x0: number; y0: number; x1: number; y1: number};
export type Case = {name: string; words: string[]; area: Rect; face?: Rect; node: React.ReactNode};

const AT = 3; // seconds into the case: everything has been said and has arrived
/** A caption with these words, as if someone said them. */
export const say = (text: string): Caption => {
  const words = text.split(' ').map((w, i) => ({text: w, s: 0.3 + i * 0.2, e: 0.45 + i * 0.2}));
  return {s: 0.3, e: 4, words};
};
const flat = (s: string) => s.toLowerCase().replace(/\s+/g, '');

/** Every problem in one drawn case. Its left edge on the page is `dx`. */
const problemsIn = (el: HTMLElement, c: Case): string[] => {
  const out: string[] = [];
  const text = flat(el.textContent ?? '');
  const missing = c.words.filter((w) => !text.includes(flat(w)));
  if (missing.length) out.push(`${c.name}: these words are not shown: ${missing.join(', ')}`);
  const o = el.getBoundingClientRect();
  const k = o.width / 1080;
  const seen = new Set<string>();
  const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const node = walk.currentNode;
    const word = (node.textContent ?? '').trim();
    if (!word) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    const style = getComputedStyle(node.parentElement!);
    const size = parseFloat(style.fontSize);
    for (const r of Array.from(range.getClientRects())) {
      // a line's box is taller than its letters: leave out what is above the capitals and below the baseline
      const slack = Math.max(0, (r.height / k - size * 0.75) / 2);
      const b = {x0: (r.left - o.left) / k, x1: (r.right - o.left) / k, y0: (r.top - o.top) / k + slack, y1: (r.bottom - o.top) / k - slack};
      const say = (what: string) => {
        if (!seen.has(what)) out.push(`${c.name}: "${word.slice(0, 30)}" ${what}`);
        seen.add(what);
      };
      if (b.x0 < c.area.x0 || b.x1 > c.area.x1) say(`runs off the side (x ${Math.round(b.x0)} to ${Math.round(b.x1)}, allowed ${c.area.x0} to ${c.area.x1})`);
      if (b.y0 < c.area.y0 || b.y1 > c.area.y1)
        say(`is too high or too low (y ${Math.round(b.y0)} to ${Math.round(b.y1)}, allowed ${c.area.y0} to ${c.area.y1})`);
      if (c.face && b.x0 < c.face.x1 && b.x1 > c.face.x0 && b.y0 < c.face.y1 && b.y1 > c.face.y0)
        say(`covers the face (y ${Math.round(b.y0)} to ${Math.round(b.y1)}, the face is y ${Math.round(c.face.y0)} to ${Math.round(c.face.y1)})`);
      if (size < 22) say(`is too small to read on a phone (${Math.round(size)} px, at least 22)`);
    }
    for (let p: HTMLElement | null = node.parentElement, o2 = 1; p && p !== el; p = p.parentElement) {
      o2 *= parseFloat(getComputedStyle(p).opacity);
      if (o2 < 0.35) {
        if (!seen.has('hidden')) out.push(`${c.name}: "${word.slice(0, 30)}" can hardly be seen after it was said`);
        seen.add('hidden');
        break;
      }
    }
  }
  return out;
};

export const Measure: React.FC<{cases: Case[]}> = ({cases}) => {
  const box = React.useRef<HTMLDivElement>(null);
  const [handle] = React.useState(() => delayRender('measuring the look'));
  React.useEffect(() => {
    const done = async () => {
      // the fonts are loaded by lib.ts: wait until they are on the page, then for the new layout
      await new Promise((r) => setTimeout(r, 400));
      await (document as any).fonts.ready;
      const problems = cases.flatMap((c, i) => problemsIn(box.current!.children[i] as HTMLElement, c));
      if (problems.length) cancelRender(new Error(`LOOK-PROBLEMS${JSON.stringify(problems)}END-PROBLEMS`));
      else continueRender(handle);
    };
    done().catch((e) => cancelRender(e));
  }, [handle]);
  return (
    <AbsoluteFill ref={box}>
      {cases.map((c, i) => (
        <div key={i} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, overflow: 'hidden'}}>
          <Freeze frame={Math.min(TOTAL_FRAMES - 1, Math.round(AT * FPS))}>{c.node}</Freeze>
        </div>
      ))}
    </AbsoluteFill>
  );
};

// ---------- the row of pictures ----------
/** One moment of a reel, small. */
const Small: React.FC<{at?: number; children: React.ReactNode}> = ({at = 0, children}) => (
  <div style={{width: 432, height: 768, position: 'relative', overflow: 'hidden', borderRadius: 20, boxShadow: '0 6px 24px rgba(0,0,0,0.25)'}}>
    <div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, transform: 'scale(0.4)', transformOrigin: 'top left'}}>
      <Freeze frame={Math.round(at * FPS)}>{children}</Freeze>
    </div>
  </div>
);

/** The size of a look's row: four pictures. */
export const ROW = {width: 1904, height: 902};

/** One row: the look's number and name, then its four pictures. */
export const LookRow: React.FC<{n?: number; pictures: {at?: number; node: React.ReactNode}[]}> = ({n, pictures}) => (
  <AbsoluteFill style={{background: '#D5D7DB', padding: '28px 40px', gap: 22}}>
    <div style={{fontFamily: "'Inter', sans-serif", fontWeight: 800, fontSize: 46, color: '#15171C', letterSpacing: -1}}>
      {n ? `${n}.  ` : ''}
      {LOOK.name}
    </div>
    <div style={{display: 'flex', gap: 32}}>
      {pictures.map((p, i) => (
        <Small key={i} at={p.at}>
          {p.node}
        </Small>
      ))}
    </div>
  </AbsoluteFill>
);
