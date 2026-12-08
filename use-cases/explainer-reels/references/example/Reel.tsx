import type React from 'react';
import {AbsoluteFill} from 'remotion';
import {CoverFrame, EndCard} from './Extras';
import {avatarSpec, coverSpec, musicFile} from './choices';
import type {ReelProps} from './schema';
import {T, clipEnd, inWin, loadFonts} from './lib';
import {Captions} from './captions';
import {Progress} from './progress';
import {SoundLayer, type Sfx} from './sound';
import {ARoll} from './ARoll';
import {captionPlace} from './layout';
import {listPlace} from './list';
import {stageStyle} from './ui';
import {SPLITS, LISTS, FX, NO_CAPTIONS, KEYWORDS, BIG_WORDS, CHAPTERS} from './plan';
import {Hook, Intro, Smell, Counter, Bite, Cue, Routine, Example, Reward, Recap} from './Scenes1';
import {Story, Mistakes, Testing, Quote, Lanes, Plan, Tip, CTA, SignOff} from './Scenes2';

loadFonts();

const buildSfx = (): Sfx[] => {
  const s: Sfx[] = [];
  const add = (at: number, name: string, vol?: number) => s.push({at, name, vol});
  // mode changes: the whoosh starts at the cut, not before it, so it never covers the soft end of the line before
  SPLITS.forEach(([a, b]) => {
    if (!inWin(a, LISTS)) add(a - 0.05, 'whoosh', 0.18); // a split that slides in under a full-screen list gets no whoosh of its own
    if (Math.abs(b - FX.reveal[0]) > 0.5) add(b, 'whoosh', 0.1); // the first split ends on the spotlight: its swell is the sound there
  });
  // hook
  add(0.0, 'pop', 0.35);
  add(T('01', 'coffee', 1) - 0.05, 'pop', 0.3);
  for (const w of ['gym', 'social', 'snacks']) add(T('01', w) - 0.05, 'pop', 0.3);
  add(T('01', 'bakery') - 0.3, 'whoosh', 0.25);
  add(T('01', 'bakery') - 0.15, 'ding', 0.18);
  // intro
  add(T('02', 'alex') - 0.1, 'pop', 0.25);
  add(T('02', 'health') - 0.05, 'pop', 0.22);
  add(T('02', 'goal') - 0.1, 'whoosh', 0.16);
  // bakery analogy
  add(T('03', 'bread') - 0.1, 'pop', 0.2);
  add(T('03', 'smell') - 0.1, 'pop', 0.2);
  add(T('04', 'point') + 0.2, 'click', 0.4);
  add(T('04', 'pay') - 0.1, 'pop', 0.22);
  add(T('04', 'counter') - 0.05, 'ding', 0.14);
  add(T('05', 'great') - 0.1, 'pop', 0.22);
  // video effects (effects.json) are silent: each gets its sound on the moment it lands
  add(FX.reveal[0], 'swell', 0.2);
  add(FX.oldWay[0] + 0.6, 'scribble', 0.16); // the line crosses the word 0.6 s in
  // mapping
  add(T('07', 'cue') - 0.1, 'ding', 0.16);
  add(T('07', 'trigger') - 0.05, 'pop', 0.2);
  add(T('08', 'routine') - 0.1, 'ding', 0.16);
  add(T('09', 'buzzes') - 0.05, 'click', 0.35);
  add(T('09', 'unlock') - 0.05, 'click', 0.35);
  add(T('09', 'open') - 0.05, 'pop', 0.2);
  add(T('10', 'reward') - 0.1, 'ding', 0.16);
  add(T('11', 'basic') - 0.1, 'ding', 0.18);
  // story
  add(T('12', 'first') - 0.1, 'pop', 0.22);
  add(T('12', 'broke') - 0.05, 'click', 0.3);
  // full-screen list: a whoosh as it fills the screen, a pop per line, a softer whoosh as it cuts into the split
  add(LISTS[0][0], 'whoosh', 0.2);
  for (const w of ['wrong', 'gym', 'clear', 'reward']) add(T('13', w) - 0.08, 'pop', 0.2);
  add(LISTS[0][1] - 0.2, 'whoosh', 0.1);
  add(T('14', 'testing') - 0.1, 'pop', 0.22);
  // takeaway
  add(T('15', 'you') - 1.2, 'riser', 0.16);
  add(T('15', 'bake') - 0.1, 'pop', 0.2);
  add(T('15', 'belong') - 0.1, 'click', 0.3);
  add(T('15', 'kitchen') + 0.35, 'ding', 0.16);
  // plan
  for (const i of [0, 1, 2]) add(T('16', 'whats', i) - 0.08, 'pop', 0.2);
  // tip
  add(T('17', 'friendly') - 0.1, 'ding', 0.22);
  for (const i of [0, 1, 2]) add(T('17', 'draw') + 0.5 + i * 0.45, 'scribble', 0.16);
  // cta + end
  add(T('18', 'comments') - 0.1, 'pop', 0.25);
  add(T('18', 'small') - 0.15, 'whoosh', 0.18);
  add(T('18', 'see') - 0.08, 'pop', 0.25);
  add(clipEnd('18') + 0.05, 'ding', 0.2);
  return s;
};

const SFX = buildSfx();

/** Props come from the preview's drop-downs (schema.ts). */
export const Reel: React.FC<ReelProps> = ({cover, endCard, music}) => (
  <AbsoluteFill style={stageStyle}>
    <ARoll />
    <Hook />
    <Intro />
    <Smell />
    <Counter />
    <Bite />
    <Cue />
    <Routine />
    <Example />
    <Reward />
    <Recap />
    <Story />
    <Mistakes />
    <Testing />
    <Quote />
    <Lanes />
    <Plan />
    <Tip />
    <CTA />
    <SignOff />
    <Captions place={listPlace(LISTS, captionPlace)} hidden={NO_CAPTIONS} keywords={KEYWORDS} big={BIG_WORDS} />
    <EndCard spec={avatarSpec(endCard)} />
    <Progress chapters={CHAPTERS} />
    <CoverFrame spec={coverSpec(cover)} />
    <SoundLayer sfx={SFX} music={musicFile(music)} />
  </AbsoluteFill>
);
