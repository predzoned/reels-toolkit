/**
 * The pictures of a look, drawn by the same code as a real ad: the hook, the app on screen, the cover and the end card.
 * core/scripts/look_preview.py puts this next to the reel code, with the look to draw in look.json. The words and the app are
 * samples, the same for every look, so the creator compares the looks and not the words.
 */
import type React from 'react';
import {AbsoluteFill, Composition, useCurrentFrame} from 'remotion';
import {C, F, FPS, TOTAL_FRAMES, loadFonts} from './lib';
import {LookRow, ROW} from './look-kit';
import {stageStyle} from './ui';
import {Captions} from './captions';
import {CoverArt, EndCard, EndCardStill} from './Extras';
import type {AvatarSpec, CoverSpec} from './choices';
import {ARoll} from './ARoll';
import {ScreenShot} from './Shots';
import {Callout, Disclosure, HookTitle} from './AdGraphics';
import {captionPlace, type Shot} from './stage';
import {SCREEN, SampleApp} from './SampleApp';
import {LookCheck} from './LookCheck';
import avatar from './avatar.json';

loadFonts();

const COVER: CoverSpec = {img: 'person', title: ['Milk', 'twice again?']};
const SHOT: Shot = {a: 3.6, b: 8.4, taps: [{at: 4.9, x: 0.5, y: 0.91}]};

const App: React.FC = () => {
  const f = useCurrentFrame();
  if (f < F(SHOT.a)) return null;
  return (
    <>
      <ScreenShot shot={SHOT} drawn={{...SCREEN, node: <SampleApp f={f} add={5} />}} />
      <Callout f={f} a={5.5} b={8.4} n={1} text="Add it once" />
    </>
  );
};

/** A few seconds of an ad in this look, to see how things move. */
const Clip: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{...stageStyle, color: C.text}}>
      <ARoll />
      <App />
      <HookTitle f={f} a={0.2} b={3.5} lines={['Milk', 'twice again?']} />
      <Captions place={captionPlace([SHOT])} />
      <Disclosure seconds={3.5} />
      <EndCard spec={avatar as AvatarSpec} />
    </AbsoluteFill>
  );
};

const Row: React.FC<{n?: number}> = ({n}) => (
  <LookRow
    n={n}
    pictures={[{at: 2.6, node: <Clip />}, {at: 7.4, node: <Clip />}, {node: <CoverArt spec={COVER} />}, {node: <EndCardStill spec={avatar as AvatarSpec} />}]}
  />
);

export const RemotionRoot: React.FC = () => (
  <>
    {/* as long as the clip: Freeze can't show a moment past the end of its composition */}
    <Composition id="Row" component={Row as any} durationInFrames={TOTAL_FRAMES} fps={FPS} {...ROW} />
    <Composition id="Clip" component={Clip} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1080} height={1920} />
    <Composition id="Check" component={LookCheck} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1080} height={1920} />
  </>
);
