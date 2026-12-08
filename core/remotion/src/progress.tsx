import type React from 'react';
import {useCurrentFrame} from 'remotion';
import {DATA, FPS, ramp} from './lib';
import {GRAPHICS as G, TAG} from './ui';

/** Thin progress bar along the top + a chapter chip (top left) for 3 s at each chapter start. */
export const Progress: React.FC<{chapters?: {at: number; label: string}[]}> = ({chapters = []}) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const prog = Math.min(1, t / DATA.duration);
  const end = ramp(f, DATA.duration - 0.2, DATA.duration + 0.2);
  const ch = [...chapters].reverse().find((c) => t >= c.at);
  let chip = null;
  if (ch) {
    const v = Math.min(ramp(f, ch.at, ch.at + 0.3), 1 - ramp(f, ch.at + 2.6, ch.at + 3.0));
    chip =
      v > 0 ? (
        <div style={{position: 'absolute', top: 46, left: 40, opacity: v, transform: `translateX(${(1 - v) * -40}px)`}}>
          <G.Chapter n={chapters.indexOf(ch) + 1} label={ch.label} tag={TAG} />
        </div>
      ) : null;
  }
  return (
    <>
      <div style={{position: 'absolute', top: 0, left: 0, opacity: 1 - end}}>
        <G.Bar progress={prog} />
      </div>
      {chip}
    </>
  );
};
