/**
 * The pictures of a look, drawn by the same code as a real reel: a caption, a split screen, the cover and the end
 * card. core/scripts/look_preview.py puts this next to the reel code, with the look to draw in look.json.
 * The words are samples, the same for every look, so the creator compares the looks and not the words.
 */
import type React from 'react';
import {AbsoluteFill, Composition, Freeze, useCurrentFrame} from 'remotion';
import {C, FONT, FPS, TOTAL_FRAMES, loadFonts, windowVis} from './lib';
import {LOOK} from './looks';
import {Card, Chip, Em, HeadBlock, MapHeader, Num, Title, popStyle, stageStyle} from './ui';
import {Bulb, Check, Notebook} from './Icons';
import {Captions} from './captions';
import {Progress} from './progress';
import {CoverArt, EndCard, EndCardStill} from './Extras';
import type {AvatarSpec} from './choices';
import {ARoll} from './ARoll';
import {PanelScene, captionPlace} from './layout';
import {LookCheck} from './LookCheck';
import avatar from './avatar.json';

loadFonts();

const COVER = {img: 'person', big: '3', title: ['Easy', 'steps'], chip: 'to start today'};
const STEPS: [string, string, string][] = [
  ['1', 'Pick one thing', C.front],
  ['2', 'Do it daily', C.back],
  ['3', 'Keep going', C.db],
];

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const v = windowVis(f, 0.1, 3.6);
  if (v <= 0) return null;
  return (
    <div style={{position: 'absolute', top: 130, width: 1080, opacity: v, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
      <HeadBlock style={{fontFamily: FONT, fontWeight: 800, fontSize: 104, lineHeight: 1.05, textAlign: 'center', ...popStyle(f, 0.2)}}>
        3 easy <Em>steps</Em>
      </HeadBlock>
      <div style={popStyle(f, 0.6)}>
        <Chip glass label="to start today" size={40} />
      </div>
    </div>
  );
};

const Steps: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <PanelScene f={f} a={3.75} b={9}>
      <MapHeader f={f} at={3.9} atTech={4.4} icon={<Bulb size={40} />} analog="An idea" tech="Habit" color={C.front} />
      <div style={{position: 'absolute', left: 80, top: 112, width: 880, display: 'flex', flexDirection: 'column', gap: 18}}>
        {STEPS.map(([n, label, color], i) => (
          <div key={n} style={popStyle(f, 4.8 + i * 0.35)}>
            <Card accent={i === 0 ? color : undefined} style={{display: 'flex', alignItems: 'center', gap: 26, padding: '20px 30px'}}>
              <Num n={n} size={62} color={color} />
              <Title size={46} style={{flex: 1}}>
                {label}
              </Title>
              {i === 0 ? <Check size={56} /> : i === 1 ? <Notebook size={56} /> : <Chip label="Every day" size={26} />}
            </Card>
          </div>
        ))}
      </div>
    </PanelScene>
  );
};

/** A few seconds of a reel in this look, to see how things move. */
const Clip: React.FC = () => (
  <AbsoluteFill style={stageStyle}>
    <ARoll />
    <Hook />
    <Steps />
    <Captions place={captionPlace} />
    <EndCard spec={avatar as AvatarSpec} />
    <Progress chapters={[{at: 3.7, label: 'The steps'}]} />
  </AbsoluteFill>
);

const Phone: React.FC<{at?: number; children: React.ReactNode}> = ({at = 0, children}) => (
  <div style={{width: 432, height: 768, position: 'relative', overflow: 'hidden', borderRadius: 20, boxShadow: '0 6px 24px rgba(0,0,0,0.25)'}}>
    <div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, transform: 'scale(0.4)', transformOrigin: 'top left'}}>
      <Freeze frame={Math.round(at * FPS)}>{children}</Freeze>
    </div>
  </div>
);

/** One row: the look's number and name, then its four pictures. */
const Row: React.FC<{n?: number}> = ({n}) => (
  <AbsoluteFill style={{background: '#D5D7DB', padding: '28px 40px', gap: 22}}>
    <div style={{fontFamily: "'Inter', sans-serif", fontWeight: 800, fontSize: 46, color: '#15171C', letterSpacing: -1}}>
      {n ? `${n}.  ` : ''}
      {LOOK.name}
    </div>
    <div style={{display: 'flex', gap: 32}}>
      <Phone at={3}>
        <Clip />
      </Phone>
      <Phone at={7.8}>
        <Clip />
      </Phone>
      <Phone>
        <CoverArt spec={COVER} />
      </Phone>
      <Phone>
        <EndCardStill spec={avatar as AvatarSpec} />
      </Phone>
    </div>
  </AbsoluteFill>
);

export const RemotionRoot: React.FC = () => (
  <>
    {/* as long as the clip: Freeze can't show a moment past the end of its composition */}
    <Composition id="Row" component={Row as any} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1904} height={902} />
    <Composition id="Clip" component={Clip} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1080} height={1920} />
    <Composition id="Check" component={LookCheck} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1080} height={1920} />
  </>
);
