import type React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFonts} from './lib';
import {stageStyle} from './ui';
import {Captions} from './captions';
import {Progress} from './progress';
import {SoundLayer, type Sfx} from './sound';
import {CoverFrame, EndCard} from './Extras';
import {avatarSpec, coverSpec, musicFile} from './choices';
import type {ReelProps} from './schema';
import {ARoll} from './ARoll';
import {captionPlace} from './layout';
import {listPlace} from './list';
import {NO_CAPTIONS, LISTS, KEYWORDS, BIG_WORDS, CHAPTERS} from './plan';
import {Scenes} from './Scenes';

loadFonts();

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
    <Scenes />
    <Captions place={listPlace(LISTS, captionPlace)} hidden={NO_CAPTIONS} keywords={KEYWORDS} big={BIG_WORDS} />
    <EndCard spec={avatarSpec(endCard)} />
    <Progress chapters={CHAPTERS} />
    <CoverFrame spec={coverSpec(cover)} />
    <SoundLayer sfx={SFX} music={musicFile(music)} />
  </AbsoluteFill>
);
