import type React from 'react';
import {Img, staticFile} from 'remotion';
import {C, FONT, textOn} from './lib';
import {FOOTAGE} from './footage';
import {APP} from './promo';

/** The app's own icon (raw/<reel>/icon.png), or a tile with its first letter when there is none. */
export const AppIcon: React.FC<{size: number}> = ({size}) => {
  const tile: React.CSSProperties = {
    width: size,
    height: size,
    borderRadius: size * 0.225,
    flexShrink: 0,
    overflow: 'hidden',
    boxShadow: `0 ${size * 0.06}px ${size * 0.18}px rgba(0,0,0,0.26)`,
  };
  return FOOTAGE.icon ? (
    <Img src={staticFile(FOOTAGE.icon)} style={{...tile, objectFit: 'cover'}} />
  ) : (
    <div
      style={{
        ...tile,
        background: C.yellow,
        color: textOn(C.yellow),
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: FONT,
        fontWeight: 800,
        fontSize: size * 0.56,
        lineHeight: 1,
      }}
    >
      {APP.name.slice(0, 1).toUpperCase()}
    </div>
  );
};
