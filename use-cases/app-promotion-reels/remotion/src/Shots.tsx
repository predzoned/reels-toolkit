/** The shots of plan.ts over the creator: hard cuts, except that the phone rises when it first comes in. */
import type React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame} from 'remotion';
import {Device, SceneClip} from './footage';
import {F, ramp} from './lib';
import {CornerVideo} from './list';
import {ME_BOTTOM, goesOn, isWide, screenBox, withMe, type Shot} from './stage';
import {stageStyle} from './ui';

/** A screen on the look's background. `drawn`: something drawn in place of a recording, with its size. */
export const ScreenShot: React.FC<{shot: Shot; stays?: boolean; drawn?: {w: number; h: number; node: React.ReactNode}}> = ({shot, stays, drawn}) => {
  const f = useCurrentFrame();
  const me = withMe(shot);
  const come = stays ? 1 : ramp(f, shot.a, shot.a + 0.45, Easing.out(Easing.cubic));
  const {a, b, screen, start, cues, taps, focus, hide} = shot;
  return (
    <AbsoluteFill style={stageStyle}>
      <AbsoluteFill style={{transform: `translateY(${(1 - come) * 220}px)`}}>
        <Device f={f} box={screenBox(isWide(shot), me)} name={screen} size={drawn} {...{a, b, start, cues, taps, focus, hide}}>
          {drawn?.node}
        </Device>
      </AbsoluteFill>
      {me && <CornerVideo f={stays ? f + 30 : f} a={a} b={b + 1} bottom={ME_BOTTOM} />}
    </AbsoluteFill>
  );
};

export const Shots: React.FC<{shots: Shot[]}> = ({shots}) => {
  const f = useCurrentFrame();
  return (
    <>
      {shots
        .filter((s) => f >= F(s.a) && f < F(s.b))
        .map((s) =>
          s.scene ? (
            <AbsoluteFill key={s.a}>
              <SceneClip f={f} name={s.scene} {...{a: s.a, b: s.b, start: s.start, cues: s.cues, at: s.at, push: s.push, volume: s.volume}} />
              {/* a soft shade at the bottom only, so the captions read on any picture */}
              <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,10,16,0) 58%, rgba(8,10,16,0.62) 78%, rgba(8,10,16,0.7) 100%)'}} />
            </AbsoluteFill>
          ) : (
            <ScreenShot key={s.a} shot={s} stays={goesOn(shots, s)} />
          ),
        )}
    </>
  );
};
