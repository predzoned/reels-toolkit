/** A made-up app's screen, drawn, for the pictures of a look. Its own colors stay the same in every look, as a real app's do. */
import type React from 'react';
import {F, FONT, ramp} from './lib';

const INK = '#17211C';
const LEAF = '#14865A';
const ITEMS: [string, string][] = [
  ['Rice, 5 kg', 'Added by Mia'],
  ['Eggs, one tray', 'Added by you'],
  ['Milk', 'Added by you, just now'],
  ['Coffee', 'Added by Leo'],
  ['Dish soap', 'Added by Mia'],
];

export const SCREEN = {w: 1080, h: 2280};

/** `add`: when the new item comes in. */
export const SampleApp: React.FC<{f: number; add: number}> = ({f, add}) => (
  <div style={{width: SCREEN.w, height: SCREEN.h, background: '#F5F8F6', fontFamily: FONT, color: INK, position: 'relative'}}>
    <div style={{padding: '150px 76px 0'}}>
      <div style={{fontSize: 44, fontWeight: 600, color: '#61736A'}}>Saturday</div>
      <div style={{fontSize: 104, fontWeight: 700, letterSpacing: -4, marginTop: 6}}>Groceries</div>
    </div>
    <div style={{padding: '60px 60px 0', display: 'flex', flexDirection: 'column', gap: 28}}>
      {ITEMS.map(([name, by], i) => {
        const now = i === 2;
        const q = now ? ramp(f, add, add + 0.35) : 1;
        return (
          <div
            key={name}
            style={{
              height: 200 * q,
              opacity: q,
              overflow: 'hidden',
              boxSizing: 'border-box',
              background: '#FFFFFF',
              borderRadius: 44,
              boxShadow: now ? `inset 0 0 0 6px ${LEAF}` : 'inset 0 0 0 3px #E2EAE5',
              display: 'flex',
              alignItems: 'center',
              gap: 40,
              padding: '0 48px',
            }}
          >
            <span
              style={{
                width: 76,
                height: 76,
                borderRadius: 99,
                boxSizing: 'border-box',
                border: `7px solid ${i === 0 ? LEAF : '#C4D1CA'}`,
                background: i === 0 ? LEAF : 'none',
              }}
            />
            <div>
              <div style={{fontSize: 60, fontWeight: 700, letterSpacing: -1.5}}>{name}</div>
              <div style={{fontSize: 38, fontWeight: 500, color: '#61736A', marginTop: 4}}>{by}</div>
            </div>
          </div>
        );
      })}
    </div>
    <div
      style={{
        position: 'absolute',
        left: 60,
        right: 60,
        bottom: 110,
        height: 170,
        borderRadius: 99,
        background: LEAF,
        color: '#FFFFFF',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: 60,
        fontWeight: 700,
        filter: f >= F(add - 0.15) && f < F(add) ? 'brightness(0.85)' : undefined,
      }}
    >
      Add an item
    </div>
  </div>
);
