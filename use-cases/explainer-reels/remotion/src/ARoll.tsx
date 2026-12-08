/**
 * Talking-head a-roll for explainer reels: full-face <-> split-screen layout (panel below or above, see layout.tsx),
 * jump-cut zoom alternation, punch-ins and darkening, all driven by plan.ts. The video window is framed
 * as the look's layout says (layout.tsx). Nothing here shakes the picture or shifts its colors.
 */
import type React from 'react';
import {AbsoluteFill, Freeze, OffthreadVideo, staticFile, useCurrentFrame, Easing} from 'remotion';
import {DATA, FPS, corner, mix, ramp} from './lib';
import {GRAPHICS} from './ui';
import {PUNCH, DARKEN} from './plan';
import {ZOOM_ORIGIN, splitAmount, videoWindow} from './layout';

const segIndexAt = (t: number) => {
  const tl = DATA.timeline;
  for (let i = 0; i < tl.length; i++) if (t < tl[i].end) return i;
  return tl.length - 1;
};

export const zoomAt = (f: number) => {
  const t = f / FPS;
  const p = splitAmount(f);
  const i = segIndexAt(t);
  const base = i % 2 ? mix(1.09, 1.04, p) : 1.0;
  // slow drift so the frame never feels static
  const seg = DATA.timeline[i];
  const drift = 1 + 0.025 * Math.min(1, (t - seg.start) / Math.max(1, seg.end - seg.start));
  let punch = 1;
  for (const [a, b, s] of PUNCH) {
    const k = Math.min(ramp(f, a, a + 0.22, Easing.out(Easing.back(1.4))), 1 - ramp(f, b - 0.1, b + 0.25));
    punch = Math.max(punch, 1 + (s - 1) * k);
  }
  // hook: zoom-out reveal in the first second
  const hook = 1 + 0.22 * (1 - ramp(f, 0, 0.9, Easing.out(Easing.cubic)));
  return base * drift * punch * hook;
};

export const ARoll: React.FC = () => {
  const f = useCurrentFrame();
  const {left, top, width, height, scale, shift, shiftX, round, shadow} = videoWindow(f);
  const [rTop, rBottom] = round.map((k) => corner(56) * k);
  const Frame = GRAPHICS.Frame;
  const z = zoomAt(f);
  const lastFrame = Math.floor(DATA.duration * FPS) - 2;
  const ended = f >= lastFrame;
  const dark = DARKEN.reduce((m, [a, b]) => Math.max(m, Math.min(ramp(f, a, a + 0.3), 1 - ramp(f, b - 0.2, b))), 0);
  const fadeEnd = 1 - ramp(f, DATA.duration - 0.05, DATA.duration + 0.35);
  const video = <OffthreadVideo src={staticFile((DATA as any).video ?? 'aroll.mp4')} style={{width: 1080, height: 1920}} />;
  return (
    <AbsoluteFill style={{opacity: fadeEnd}}>
      <div
        style={{
          position: 'absolute',
          left,
          top,
          width,
          height,
          overflow: 'hidden',
          borderRadius: `${rTop}px ${rTop}px ${rBottom}px ${rBottom}px`,
          boxShadow: shadow > 0 ? `0 18px 40px rgba(40,30,15,${0.3 * shadow})` : undefined,
        }}
      >
        <div
          style={{
            position: 'absolute',
            // the picture stays where it would be in an unframed window
            left: -left,
            top: 0,
            width: 1080,
            height: 1920,
            transformOrigin: `540px ${ZOOM_ORIGIN}px`,
            transform: `${shiftX ? `translateX(${shiftX}px) ` : ''}translateY(${shift}px) scale(${z * scale})`,
          }}
        >
          {ended ? <Freeze frame={lastFrame}>{video}</Freeze> : video}
        </div>
        {dark > 0 && (
          <AbsoluteFill
            style={{
              background: `linear-gradient(180deg, rgba(8,10,16,${0.15 * dark}) 0%, rgba(8,10,16,${0.35 * dark}) 45%, rgba(8,10,16,${0.86 * dark}) 100%)`,
            }}
          />
        )}
      </div>
      {Frame && <Frame left={left} top={top} width={width} height={height} split={splitAmount(f)} />}
    </AbsoluteFill>
  );
};
