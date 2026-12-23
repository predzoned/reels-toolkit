import type React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, staticFile} from 'remotion';
import {C, corner, CORNER, type CornerCrop, DATA, F, FONT, FPS, inWin, NOTE, pop, ramp} from './lib';
import type {CaptionPlace} from './captions';
import {Label, Num, stageStyle} from './ui';

/** Where captions go while a CleanList covers the screen: the clear band under the list, in the compact style. */
export const LIST_CAPTIONS: CaptionPlace = {y: 1440, anchor: 0.5, surface: 'panel', compact: true};

/** With the creator's video in the corner (CornerVideo), the captions move up into the band between list and video. */
export const LIST_CAPTIONS_ME: CaptionPlace = {y: 1174, anchor: 0.5, surface: 'panel', compact: true};

/**
 * Caption placement for a reel with full-screen lists: inside a list window (seconds) the captions sit under the
 * list, everywhere else where `fallback` puts them. In Reel.tsx: place={listPlace(LISTS, captionPlace)}; with
 * `me={false}` on the lists (no corner video), listPlace(LISTS, captionPlace, false).
 */
export const listPlace =
  (wins: [number, number][], fallback: (f: number) => CaptionPlace, me = true) =>
  (f: number): CaptionPlace =>
    inWin(f / FPS, wins) ? (me ? LIST_CAPTIONS_ME : LIST_CAPTIONS) : fallback(f);

export type {CornerCrop};

export type ListItem = {at: number; text: React.ReactNode; sub?: React.ReactNode; color?: string; hi?: number};

/**
 * A clean full-screen list (steps, parts, reasons): the whole frame becomes the look's panel surface, and each
 * line comes in with its number when it is said. It covers the video, so show it only while the list is being
 * said, and go in from full face like any full-screen cutaway.
 *  - a, b: seconds the list covers the screen (list the same window in LISTS in plan.ts, for the captions)
 *  - items: `at` = when that line comes in (use T()); `text` = a few words, never the spoken sentence;
 *    `sub` = a small line under it; `color` = the number's color (a concept color); `hi` = a later moment when
 *    the line is pointed at again (its number gives a short pulse), e.g. while the steps are counted off
 *  - title: a small line above the list
 *  - me: the creator's own video in the bottom-right corner (CornerVideo), on by default so the face stays on
 *    screen; `false` leaves it out, a CornerCrop sets the framing (default: data.json's corner, from captions.py)
 * Up to five lines fit; from four on they are drawn a little smaller.
 */
export const CleanList: React.FC<{f: number; a: number; b: number; items: ListItem[]; title?: React.ReactNode; me?: CornerCrop | false}> = ({
  f,
  a,
  b,
  items,
  title,
  me,
}) => {
  if (f < F(a) - 2 || f > F(b) + 2) return null;
  const vin = ramp(f, a, a + 0.28, Easing.out(Easing.cubic));
  const vout = ramp(f, b - 0.22, b);
  const k = items.length > 3 ? 0.84 : 1;
  return (
    <>
      <AbsoluteFill style={{...stageStyle, opacity: Math.min(vin, 1 - vout), transform: `scale(${1.04 - 0.04 * vin})`}}>
        <div
          style={{
            position: 'absolute',
            left: 90,
            top: 190,
            width: 900,
            height: 1130,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 62 * k,
          }}
        >
          {title && (
            <Label size={30} style={{opacity: ramp(f, a + 0.1, a + 0.4)}}>
              {title}
            </Label>
          )}
          {items.map((it, i) => {
            const x = it.hi === undefined ? -1 : (f - F(it.hi)) / 14;
            const p = pop(f, it.at, 12, 220) * (1 + (x >= 0 && x <= 1 ? 0.22 * Math.sin(Math.PI * x) : 0));
            const q = ramp(f, it.at + 0.06, it.at + 0.4, Easing.out(Easing.cubic));
            return (
              <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18 * k, textAlign: 'center'}}>
                <div style={{transform: `scale(${p})`, opacity: Math.min(1, p * 3)}}>
                  <Num n={i + 1} size={84 * k} color={it.color ?? C.label} />
                </div>
                <div style={{opacity: q, transform: `translateY(${(1 - q) * 22}px)`, filter: q < 1 ? `blur(${(1 - q) * 8}px)` : undefined}}>
                  <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 60 * k, lineHeight: 1.15, letterSpacing: '-0.025em', color: C.text}}>{it.text}</div>
                  {it.sub && <div style={{fontFamily: NOTE, fontWeight: 500, fontSize: 38 * k, lineHeight: 1.25, color: C.muted, marginTop: 8}}>{it.sub}</div>}
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      {me !== false && <CornerVideo f={f} a={a} b={b} crop={me || undefined} />}
    </>
  );
};

/**
 * The creator's own video in a small rounded box at the bottom right, on top of a full-screen list, so the face
 * stays on screen while the list is read. CleanList shows it by default (its `me` prop). It sits inside the safe
 * area (right edge x 960, bottom y 1585) and comes in and out with the list. Muted: the a-roll carries the voice.
 * listPlace puts the captions above it. `crop`: head and shoulders, found by captions.py (data.json corner).
 * `bottom`: where its lower edge is, for a scene with the captions under it.
 * No blur on the way in: the face is never blurred or filtered.
 */
export const CornerVideo: React.FC<{f: number; a: number; b: number; crop?: CornerCrop; bottom?: number}> = ({f, a, b, crop = CORNER, bottom = 1585}) => {
  const w = 255,
    h = 340,
    s = w / crop.w;
  const vin = ramp(f, a + 0.15, a + 0.5, Easing.out(Easing.cubic));
  const k = Math.min(vin, 1 - ramp(f, b - 0.25, b));
  if (k <= 0) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: 960 - w,
        top: bottom - h,
        width: w,
        height: h,
        borderRadius: corner(30),
        overflow: 'hidden',
        opacity: k,
        transform: `translateY(${(1 - vin) * 28}px) scale(${0.96 + 0.04 * vin})`,
        border: `5px solid ${C.white}`,
        boxSizing: 'border-box',
        boxShadow: '0 16px 38px rgba(40,30,15,0.28)',
      }}
    >
      <OffthreadVideo
        muted
        src={staticFile((DATA as any).video ?? 'aroll.mp4')}
        style={{position: 'absolute', left: -crop.x * s - 5, top: -crop.y * s - 5, width: 1080 * s, height: 1920 * s}}
      />
    </div>
  );
};
