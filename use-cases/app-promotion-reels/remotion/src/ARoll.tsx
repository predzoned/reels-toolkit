/**
 * The creator talking, full screen: jump-cut zoom, punch-ins and darkening, driven by plan.ts. It carries the voice, so it
 * is always there, also under a shot. Where the voice has no picture, the look's background shows. The picture stays as filmed.
 */
import type React from 'react';
import {AbsoluteFill, Freeze, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {jumpZoom} from './camera';
import {voiceOnly} from './footage';
import {DATA, FPS, ramp} from './lib';
import {DARKEN, PUNCH} from './plan';

const HEAD = (DATA as any).head;
const MIDDLE = HEAD ? (HEAD.hair + HEAD.chin) / 2 : 760;

export const ARoll: React.FC = () => {
  const f = useCurrentFrame();
  const lastFrame = Math.floor(DATA.duration * FPS) - 2;
  const dark = DARKEN.reduce((m, [a, b]) => Math.max(m, Math.min(ramp(f, a, a + 0.3), 1 - ramp(f, b - 0.2, b))), 0);
  const video = <OffthreadVideo src={staticFile((DATA as any).video ?? 'aroll.mp4')} style={{width: 1080, height: 1920}} />;
  return (
    <AbsoluteFill style={{opacity: voiceOnly(DATA.timeline, f / FPS) ? 0 : 1, overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: `540px ${MIDDLE}px`, transform: `scale(${jumpZoom(f, PUNCH)})`}}>
        {f >= lastFrame ? <Freeze frame={lastFrame}>{video}</Freeze> : video}
      </AbsoluteFill>
      {dark > 0 && (
        <AbsoluteFill
          style={{
            background: `linear-gradient(180deg, rgba(8,10,16,${0.5 * dark}) 0%, rgba(8,10,16,${0.12 * dark}) 34%, rgba(8,10,16,${0.12 * dark}) 58%, rgba(8,10,16,${0.8 * dark}) 100%)`,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
