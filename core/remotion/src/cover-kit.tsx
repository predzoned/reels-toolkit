/** What covers and end cards share (a look's cover.tsx and end-card.tsx): the photo in a circle, and the sticker's drawings. */
import type React from 'react';
import {Img, staticFile} from 'remotion';
import {C} from './lib';
import {Bowl, Bread, Pot, Notebook, Bulb, Sparkle, Monitor, Gear, Comment} from './Icons';
import {type AvatarSpec, avatarSpec} from './choices';

/** The drawing on a cover's sticker, by the name in the spec (stickerIcon). */
export const StickerIcon: React.FC<{name: string}> = ({name}) => {
  const m: Record<string, React.ReactNode> = {
    bowl: <Bowl size={120} t={0.6} />,
    bread: <Bread size={120} t={0.6} />,
    pot: <Pot size={120} t={0.6} />,
    notebook: <Notebook size={120} />,
    bulb: <Bulb size={110} />,
    sparkle: <Sparkle size={100} />,
    monitor: <Monitor size={120} />,
    gear: <Gear size={110} />,
    comment: <Comment size={110} />,
  };
  return <>{m[name] ?? null}</>;
};

/** Round avatar: a square window of the source image (ID-photo framing) inside a ring in the accent. */
export const AvatarID: React.FC<{spec?: AvatarSpec; size: number}> = ({spec = avatarSpec(), size}) => {
  const sc = size / spec.win;
  const b = 10;
  const ring = `${b}px solid ${C.yellow}`;
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: 999,
        overflow: 'hidden',
        position: 'relative',
        border: ring,
        boxSizing: 'border-box',
        background: '#ddd',
        boxShadow: '0 18px 44px rgba(40,30,15,0.3)',
      }}
    >
      <Img
        src={staticFile(`cands/${spec.img}.jpg`)}
        style={{position: 'absolute', left: -spec.left * sc - b, top: -spec.top * sc - b, width: spec.imgW * sc, height: spec.imgH * sc}}
      />
    </div>
  );
};
