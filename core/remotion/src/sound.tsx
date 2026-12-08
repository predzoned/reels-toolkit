import type React from 'react';
import {Audio, Sequence, interpolate, staticFile} from 'remotion';
import {DATA, F, FPS, TOTAL_FRAMES} from './lib';

export type Sfx = {at: number; name: string; vol?: number};

/**
 * Big Word plays the modern, softer effects in place of the classic ones, so a scene names the moment (whoosh
 * for a layout change, pop for something arriving, click for a tap) and the look picks the sound. Name a file
 * directly to get exactly that one in any look: swish, tick, blip, hit, shutter, swell.
 */
const MODERN: Record<string, string> = {whoosh: 'swish', pop: 'blip', click: 'tick'};
const fileOf = (name: string) => MODERN[name] ?? name;

/**
 * Background music ducked under speech (none when `music` is empty: the "No music" pick), plus timed sound
 * effects from public/audio/<name>.wav.
 * Levels: 0.09 under speech, 0.17 in gaps, 0.3 on the end card, fading out at the end.
 */
export const SoundLayer: React.FC<{sfx: Sfx[]; music?: string}> = ({sfx, music = 'audio/music_lofi.wav'}) => {
  const words = DATA.words;
  const speechAt = (t: number) => words.some((w: any) => t >= w.s - 0.15 && t <= w.e + 0.35);
  const musicVol = (f: number) => {
    const t = f / FPS;
    let v = speechAt(t) ? 0.09 : 0.17;
    if (t < 0.4) v = 0.17;
    if (t > DATA.duration - 0.1)
      v = interpolate(t, [DATA.duration - 0.1, DATA.duration + 0.4, TOTAL_FRAMES / FPS - 0.6, TOTAL_FRAMES / FPS], [0.09, 0.3, 0.3, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    return v;
  };
  const smooth = (f: number) => {
    let s = 0;
    for (let k = -4; k <= 4; k++) s += musicVol(f + k);
    return s / 9;
  };
  return (
    <>
      {music ? <Audio src={staticFile(music)} loop volume={(f) => smooth(f)} /> : null}
      {sfx.map((s, i) => (
        <Sequence key={i} from={Math.max(0, F(s.at))} durationInFrames={60}>
          <Audio src={staticFile(`audio/${fileOf(s.name)}.wav`)} volume={s.vol ?? 0.3} />
        </Sequence>
      ))}
    </>
  );
};
