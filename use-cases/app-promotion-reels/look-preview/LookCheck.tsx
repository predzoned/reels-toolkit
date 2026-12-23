/**
 * What `app.py check-look` measures of an ad look: its captions in every place they can be, the cover, the end card and the
 * graphics of an ad. How it is measured: look-kit.tsx.
 */
import type React from 'react';
import {BRAND, type AvatarSpec, type CoverSpec} from './choices';
import {CoverArt, EndCardStill} from './Extras';
import {DATA, FPS} from './lib';
import {type Case, Measure, type Rect, say} from './look-kit';
import type {CaptionPlace, Captions as CaptionsPart} from './parts';
import {captions} from './look/captions';
import {APP} from './promo';
import {AppReveal, BeforeAfter, Callout, GetIt, HookTitle, Proof, Quote} from './AdGraphics';
import {FACE_CAPTIONS, ME_BOTTOM, SCENE_CAPTIONS, SCREEN_CAPTIONS, SIDE} from './stage';
import avatar from './avatar.json';

const {letters, Caption: LookCaption}: CaptionsPart = captions;
const TEXTS = ['One list', 'everyone sees it.', 'AI', 'responsibilities naman,', 'This is one long line'].filter((t, i) => i < 4 || t.length <= letters);

const HEAD = (DATA as any).head ?? {hair: 545, chin: 1073};
const tall = HEAD.chin - HEAD.hair;
/** From under the fringe to the chin, where no text may be. */
const FACE: Rect = {x0: 540 - tall * 0.26, x1: 540 + tall * 0.26, y0: HEAD.hair + tall * 0.25, y1: HEAD.chin};
const SAFE: Rect = {x0: 30, x1: 1050, y0: 60, y1: 1640};

const places: [string, CaptionPlace, Rect, Rect?][] = [
  ['the creator', FACE_CAPTIONS, SAFE, FACE],
  ['a scene', SCENE_CAPTIONS, SAFE],
  ['the app on screen', SCREEN_CAPTIONS, {...SAFE, y0: ME_BOTTOM + 10}],
];

const words = (...texts: string[]) => texts.flatMap((t) => t.split(' '));
const AT = {f: 3 * FPS, a: 0, b: 9};
/** The graphics that go above the head. */
const above: [string, string[], React.ReactNode][] = [
  ['the hook title', words('Milk', 'twice again?'), <HookTitle key="h" {...AT} lines={['Milk', 'twice again?']} />],
  ['the app reveal', words(APP.name, APP.line), <AppReveal key="r" {...AT} />],
  [
    'a proof',
    words('3,200', 'lists made', 'Counted in the app, June 2025'),
    <Proof key="p" {...AT} number="3,200" what="lists made" source="Counted in the app, June 2025" />,
  ],
  [
    'a quote',
    words('We stopped texting photos of the fridge', 'Mia'),
    <Quote key="q" {...AT} words="We stopped texting photos of the fridge" name="Mia" who="mother of two" />,
  ],
  [
    'before and after',
    words('Five chats, one list', 'One list'),
    <BeforeAfter key="b" {...AT} turn={1} before="Five chats, one list" after="One list for everyone" />,
  ],
  ['the ask', words(APP.name, APP.where, APP.button), <GetIt key="g" {...AT} press={8} />],
];

const COVER_AREA: Rect = {x0: 20, x1: 1060, y0: 60, y1: 1700};
const covers: [string, string[], CoverSpec][] = [
  ['the cover', words('Milk', 'twice again?', APP.name, APP.line), {img: 'person', title: ['Milk', 'twice again?']}],
  ['a cover with a number', words('3', 'Easy', 'steps', 'to start today'), {img: 'person', big: '3', title: ['Easy', 'steps'], chip: 'to start today'}],
  [
    'a cover with a sticker',
    words('Save', 'money', 'today', 'Watch', 'Sunday reset', 'with me'),
    {img: 'person', title: ['Save', 'money', 'today'], stickerTop: 'Watch', stickerMain: 'Sunday reset', stickerSub: 'with me', stickerIcon: 'notebook'},
  ],
];

const CASES: Case[] = [
  ...places.flatMap(([where, place, area, face]) =>
    TEXTS.map((text) => ({
      name: `the caption "${text}" over ${where}`,
      words: text.split(' '),
      area,
      face,
      node: <LookCaption cap={say(text)} place={place} keywords={{}} big={{}} />,
    })),
  ),
  ...above.map(([name, w, node]) => ({name, words: w, area: SAFE, face: FACE, node})),
  {
    name: 'a callout next to the phone',
    words: words('1', 'Everyone sees it'),
    area: {x0: SIDE.left - 6, x1: SIDE.left + SIDE.width + 10, y0: SIDE.top, y1: SIDE.top + SIDE.height},
    node: <Callout {...AT} n={1} text="Everyone sees it" />,
  },
  ...covers.map(([name, w, spec]) => ({name, words: w, area: COVER_AREA, face: FACE, node: <CoverArt spec={spec} />})),
  {
    name: 'the end card',
    words: words(APP.name, APP.line, APP.button, APP.where, APP.disclosure, BRAND.name),
    area: {x0: 30, x1: 1050, y0: 100, y1: 1640},
    node: <EndCardStill spec={avatar as AvatarSpec} />,
  },
];

export const LookCheck: React.FC = () => <Measure cases={CASES} />;
