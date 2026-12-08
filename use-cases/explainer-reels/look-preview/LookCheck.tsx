/**
 * Measures a look in the browser, for `app.py check-look`. Every case is drawn out of sight at full size, then its text is
 * measured: all the words are there, inside the screen, clear of the face and the platform's buttons. Problems stop
 * the still with one message, which starts with LOOK-PROBLEMS.
 */
import React from 'react';
import {AbsoluteFill, Freeze, cancelRender, continueRender, delayRender} from 'remotion';
import {C, DATA, FPS, TOTAL_FRAMES, corner} from './lib';
import type {Caption, CaptionPlace, Captions as CaptionsPart} from './parts';
import {captions} from './look/captions';
import type {Layout, Window} from './layout-kit';
import {layout} from './look/layout';
import {CoverArt, EndCardStill} from './Extras';
import {LIST_CAPTIONS, LIST_CAPTIONS_ME} from './list';
import {BRAND, type AvatarSpec, type CoverSpec} from './choices';
import {Badge, Card, Chip, Em, HeadBlock, Label, Num, Title} from './ui';
import avatar from './avatar.json';

const {letters, Caption: LookCaption}: CaptionsPart = captions;
const LAYOUT: Layout = layout;

type Rect = {x0: number; y0: number; x1: number; y1: number};
type Case = {name: string; words: string[]; area: Rect; face?: Rect; node: React.ReactNode};

const AT = 3; // seconds into the case: everything has been said and has arrived
const say = (text: string): Caption => {
  const words = text.split(' ').map((w, i) => ({text: w, s: 0.3 + i * 0.2, e: 0.45 + i * 0.2}));
  return {s: 0.3, e: 4, words};
};
const SHORT = ['One small change', 'everything easier.', 'AI', 'responsibilities naman,'];
const LONG = ['This is one long line', 'with a few more words in it now'].filter((t) => t.length <= letters);

const HEAD = (DATA as any).head ?? {hair: 545, chin: 1073};
/** The face on the screen: from under the fringe to the chin, where no text may be. */
const faceIn = (w: Window, hair = 0.25): Rect => {
  const o = LAYOUT.zoomOrigin;
  const h = HEAD.chin - HEAD.hair;
  const y = (v: number) => w.top + o + (v - o) * w.scale + w.shift;
  const x = (v: number) => 540 + (v - 540) * w.scale + w.shiftX;
  return {x0: x(540 - h * 0.26), x1: x(540 + h * 0.26), y0: y(HEAD.hair + h * hair), y1: y(HEAD.chin)};
};
const FULL = LAYOUT.video({below: 0, above: 0});
const CAPTION_AREA: Rect = {x0: 30, x1: 1050, y0: 60, y1: 1640};

const places: [string, CaptionPlace, Rect | undefined][] = [
  ['full face', LAYOUT.captions({below: 0, above: 0}), faceIn(FULL)],
  ['a panel below', LAYOUT.captions({below: 1, above: 0}), faceIn(LAYOUT.video({below: 1, above: 0}))],
  ['a panel above', LAYOUT.captions({below: 0, above: 1}), faceIn(LAYOUT.video({below: 0, above: 1}))],
  ['a full-screen list', LIST_CAPTIONS, undefined],
  ['a list with the creator in the corner', LIST_CAPTIONS_ME, undefined],
];

const COVER: CoverSpec = {img: 'person', big: '3', title: ['Easy', 'steps'], chip: 'to start today'};
const COVER_AREA: Rect = {x0: 20, x1: 1060, y0: 60, y1: 1700};
const onCover = {
  x0: 540 - (HEAD.chin - HEAD.hair) * 0.26,
  x1: 540 + (HEAD.chin - HEAD.hair) * 0.26,
  y0: HEAD.hair + (HEAD.chin - HEAD.hair) * 0.25,
  y1: HEAD.chin,
};

const CASES: Case[] = [
  ...places.flatMap(([where, place, face]) =>
    [...SHORT, ...LONG].map((text) => ({
      name: `the caption "${text}" with ${where}`,
      words: text.split(' '),
      area: CAPTION_AREA,
      face,
      node: <LookCaption cap={say(text)} place={place} keywords={{}} big={{}} />,
    })),
  ),
  {name: 'the cover', words: ['3', 'Easy', 'steps', 'to', 'start', 'today'], area: COVER_AREA, face: onCover, node: <CoverArt spec={COVER} />},
  {
    name: 'a cover without a number',
    words: ['Save', 'money', 'today'],
    area: COVER_AREA,
    face: onCover,
    node: <CoverArt spec={{img: 'person', title: ['Save', 'money', 'today']}} />,
  },
  {
    name: 'a cover with a sticker',
    words: ['Easy', 'steps', 'Watch', 'Sunday', 'reset'],
    area: COVER_AREA,
    face: onCover,
    node: <CoverArt spec={{img: 'person', title: ['Easy', 'steps'], stickerTop: 'Watch', stickerMain: 'Sunday reset', stickerIcon: 'notebook'}} />,
  },
  {
    name: 'the end card',
    words: [...BRAND.name.split(' '), ...BRAND.byline.split(' '), BRAND.hashtag],
    area: {x0: 30, x1: 1050, y0: 100, y1: 1640},
    node: <EndCardStill spec={avatar as AvatarSpec} />,
  },
  {
    name: 'the graphics',
    words: ['Headline', 'chip', 'tag', '7', 'title', 'label', 'keyword', '3'],
    area: {x0: 30, x1: 1050, y0: 0, y1: 1640},
    node: (
      <div
        style={{
          position: 'absolute',
          left: 80,
          top: 140,
          width: 880,
          display: 'flex',
          flexDirection: 'column',
          gap: 24,
          borderRadius: corner(24),
          color: C.text,
        }}
      >
        <HeadBlock style={{fontSize: 90}}>Headline</HeadBlock>
        <div>
          <Chip label="chip" /> <Chip glass label="tag" />
        </div>
        <Card accent={C.front} style={{padding: 30}}>
          <Num n={7} /> <Title>title</Title> <Label>label</Label>{' '}
          <Title size={40}>
            <Em>keyword</Em>
          </Title>
        </Card>
        <Badge>3</Badge>
      </div>
    ),
  },
];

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

export const LookCheck: React.FC = () => {
  const box = React.useRef<HTMLDivElement>(null);
  const [handle] = React.useState(() => delayRender('measuring the look'));
  React.useEffect(() => {
    const done = async () => {
      // the fonts are loaded by lib.ts: wait until they are on the page, then for the new layout
      await new Promise((r) => setTimeout(r, 400));
      await (document as any).fonts.ready;
      const problems = CASES.flatMap((c, i) => problemsIn(box.current!.children[i] as HTMLElement, c));
      if (problems.length) cancelRender(new Error(`LOOK-PROBLEMS${JSON.stringify(problems)}END-PROBLEMS`));
      else continueRender(handle);
    };
    done().catch((e) => cancelRender(e));
  }, [handle]);
  return (
    <AbsoluteFill ref={box}>
      {CASES.map((c, i) => (
        <div key={i} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, overflow: 'hidden'}}>
          <Freeze frame={Math.min(TOTAL_FRAMES - 1, Math.round(AT * FPS))}>{c.node}</Freeze>
        </div>
      ))}
    </AbsoluteFill>
  );
};
