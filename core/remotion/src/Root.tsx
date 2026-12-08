import type React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {CoverArt, CoverOptions, EndCardOptions, EndCardStill} from './Extras';
import {FPS, TOTAL_FRAMES, W, H} from './lib';
import {reelSchema} from './schema';

/**
 * Compositions shown in Remotion Studio (the preview):
 * - Reel: the video. Its drop-downs (cover, end card, music) are the creator's picks; Studio's save button
 *   writes them into defaultProps below, and the final render uses them. Keep defaultProps an inline object.
 * - Cover-options, EndCard-options: every option side by side, to compare.
 * - Cover, EndOpt: single option renders for checks (pass {"spec": {...}} as input props).
 */
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Reel"
      component={Reel}
      schema={reelSchema}
      defaultProps={{cover: 'A', endCard: '1', music: 'Lo-fi'}}
      durationInFrames={TOTAL_FRAMES}
      fps={FPS}
      width={W}
      height={H}
    />
    <Composition id="Cover-options" component={CoverOptions} durationInFrames={1} fps={FPS} width={2400} height={1280} />
    <Composition id="EndCard-options" component={EndCardOptions} durationInFrames={1} fps={FPS} width={2400} height={1280} />
    <Composition id="Cover" component={CoverArt as any} durationInFrames={1} fps={FPS} width={W} height={H} />
    <Composition id="EndOpt" component={EndCardStill as any} durationInFrames={1} fps={FPS} width={W} height={H} />
  </>
);
