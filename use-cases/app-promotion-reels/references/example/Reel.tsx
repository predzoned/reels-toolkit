import type React from 'react';
import {AbsoluteFill} from 'remotion';
import {T, clipStart, loadFonts} from './lib';
import {stageStyle} from './ui';
import {Captions} from './captions';
import {SoundLayer, type Sfx} from './sound';
import {CoverFrame, EndCard} from './Extras';
import {avatarSpec, coverSpec, musicFile} from './choices';
import type {ReelProps} from './schema';
import {ARoll} from './ARoll';
import {Shots} from './Shots';
import {Disclosure} from './AdGraphics';
import {captionPlace, planProblems} from './stage';
import {BIG_WORDS, KEYWORDS, NO_CAPTIONS, SHOTS} from './plan';
import {Scenes} from './Scenes';

loadFonts();

const problems = planProblems(SHOTS);
if (problems.length) throw new Error(`plan.ts: ${problems.join('; ')}`);

/** Sound where something happens on screen, and nowhere else: a cut to the app, a tap, a tick, the ask. */
const buildSfx = (): Sfx[] => {
  const s: Sfx[] = [];
  const add = (at: number, name: string, vol?: number) => s.push({at, name, vol});
  add(0, 'pop', 0.25);
  add(clipStart('02'), 'whoosh', 0.12);
  add(T('03', 'called'), 'ding', 0.16);
  for (const x of SHOTS) {
    if (x.screen && x.me !== false) add(x.a, 'whoosh', 0.14);
    for (const tap of x.taps ?? []) add(tap.at, 'click', 0.35);
  }
  add(T('06', 'one'), 'pop', 0.22);
  add(T('07', 'comments'), 'click', 0.35);
  return s;
};
const SFX = buildSfx();

/** Props come from the preview's drop-downs (schema.ts). */
export const Reel: React.FC<ReelProps> = ({cover, endCard, music}) => (
  <AbsoluteFill style={stageStyle}>
    <ARoll />
    <Shots shots={SHOTS} />
    <Scenes />
    <Captions place={captionPlace(SHOTS)} hidden={NO_CAPTIONS} keywords={KEYWORDS} big={BIG_WORDS} />
    <Disclosure />
    <EndCard spec={avatarSpec(endCard)} />
    <CoverFrame spec={coverSpec(cover)} />
    <SoundLayer sfx={SFX} music={musicFile(music)} />
  </AbsoluteFill>
);
