import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {C, FONT, DATA, loadFonts, ramp} from './lib';
import type {Cover, EndCard as EndCardPart} from './parts';
import {cover} from './look/cover';
import {endCard} from './look/end-card';
import {COVER_OPTIONS, AVATAR_OPTIONS, coverSpec, avatarSpec, type CoverSpec, type AvatarSpec} from './choices';

/*
 * The cover and the end card: when they show, and the sheets to choose from. How they are drawn comes from the look
 * (look/cover.tsx and look/end-card.tsx).
 */
loadFonts();

const LookCover: Cover = cover;
const LookEndCard: EndCardPart = endCard;

/** Thumbnail / cover. Shown on frame 0 of the reel and rendered alone as cover.jpg. */
export const CoverArt: React.FC<{spec?: CoverSpec}> = ({spec = coverSpec()}) => {
  if (spec.raw) {
    return (
      <AbsoluteFill style={{background: C.bg}}>
        <Img src={staticFile(`cands/${spec.img}.jpg`)} style={{width: 1080, height: 1920, objectFit: 'cover'}} />
      </AbsoluteFill>
    );
  }
  return <LookCover spec={spec} />;
};

/** Static end card, for the option sheet: 20 seconds in, so everything has arrived. */
export const EndCardStill: React.FC<{spec?: AvatarSpec}> = ({spec = avatarSpec()}) => <LookEndCard spec={spec} f={600} at={0} />;

/** Animated end card inside the reel, after the last word. */
export const EndCard: React.FC<{spec?: AvatarSpec}> = ({spec = avatarSpec()}) => {
  const f = useCurrentFrame();
  const a = DATA.duration - 0.05;
  if (f < Math.round(a * 30)) return null;
  return (
    <AbsoluteFill style={{opacity: ramp(f, a, a + 0.3)}}>
      <LookEndCard spec={spec} f={f} at={a} />
    </AbsoluteFill>
  );
};

/** Frame 0 only: the cover, so galleries and default platform covers show it. */
export const CoverFrame: React.FC<{spec?: CoverSpec}> = ({spec}) => {
  const f = useCurrentFrame();
  return f === 0 ? <CoverArt spec={spec} /> : null;
};

/** One labeled, half-size tile of a full 1080x1920 frame, for the option sheets. */
const Tile: React.FC<{label: string; children: React.ReactNode}> = ({label, children}) => (
  <div style={{width: 540, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 24}}>
    <div style={{width: 540, height: 960, position: 'relative', overflow: 'hidden', borderRadius: 24, boxShadow: '0 12px 40px rgba(0,0,0,0.5)'}}>
      <div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, transform: 'scale(0.5)', transformOrigin: 'top left'}}>{children}</div>
    </div>
    <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 88, color: C.yellow}}>{label}</div>
  </div>
);

/** Up to 4 options sit in one row. More wrap to rows of 4, and the whole grid shrinks to fit the sheet. */
const Sheet: React.FC<{title: string; children: React.ReactNode}> = ({title, children}) => {
  const rows = Math.ceil(React.Children.count(children) / 4);
  const gridH = rows * 1090 + (rows - 1) * 30;
  const scale = rows > 1 ? Math.min(1, 1130 / gridH) : 1;
  return (
    <AbsoluteFill style={{background: '#1A2133', alignItems: 'center', justifyContent: 'center', gap: 40 * scale}}>
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 48, color: '#fff'}}>{title}</div>
      <div style={{width: 2304 * scale, height: gridH * scale}}>
        <div
          style={{
            width: 2304,
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'center',
            gap: '30px 48px',
            transform: `scale(${scale})`,
            transformOrigin: '0 0',
          }}
        >
          {children}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Every cover option side by side (the "Cover-options" composition). */
export const CoverOptions: React.FC = () => (
  <Sheet title="Cover options: pick one with the Cover drop-down on Reel">
    {Object.keys(COVER_OPTIONS).map((k) => (
      <Tile key={k} label={k}>
        <CoverArt spec={coverSpec(k)} />
      </Tile>
    ))}
  </Sheet>
);

/** Every end-card option side by side (the "EndCard-options" composition). */
export const EndCardOptions: React.FC = () => (
  <Sheet title="End card options: pick one with the End card drop-down on Reel">
    {Object.keys(AVATAR_OPTIONS).map((k) => (
      <Tile key={k} label={k}>
        <EndCardStill spec={avatarSpec(k)} />
      </Tile>
    ))}
  </Sheet>
);
