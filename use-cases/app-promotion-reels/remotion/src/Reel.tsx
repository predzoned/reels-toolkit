import type React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFonts} from './lib';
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

/** Sound effects, timed to words with T(). See references/example/Reel.tsx for a full list. */
const buildSfx = (): Sfx[] => {
  const s: Sfx[] = [];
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
