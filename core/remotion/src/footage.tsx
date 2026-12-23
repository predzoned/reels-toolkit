/**
 * Footage shown while the voice goes on: screen recordings in a phone or browser frame, and filmed scenes.
 * core/scripts/footage.py gets the files ready and lists them in footage.json; scenes name them.
 */
import type React from 'react';
import {Easing, Freeze, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {C, F, FPS, ramp} from './lib';
import list from './footage.json';

export type Footage = {w: number; h: number; seconds: number; sound?: boolean};
export const FOOTAGE = list as unknown as {screens: Record<string, Footage>; scenes: Record<string, Footage>; voice: string[]; icon: string | null};

const find = (kind: 'screens' | 'scenes', name: string): Footage => {
  const hit = FOOTAGE[kind][name];
  if (!hit) throw new Error(`there is no ${name} in ${kind}. There is: ${Object.keys(FOOTAGE[kind]).join(', ') || 'nothing yet'}`);
  return hit;
};

// ---------- timing ----------
/** [second in the recording, second in the reel]: what happens then in the recording lands on that moment of the reel. */
export type Cue = [number, number];
/** A stretch of the reel, the second of the recording it starts at, and how fast it plays (0 = a still picture). */
export type Stretch = {from: number; to: number; src: number; rate: number};

/** Faster than this and nobody can follow what happens on the screen. */
export const FASTEST = 6;

/**
 * How a recording plays from a to b (seconds in the reel). Without cues: from `start`, at its own speed. With cues, it
 * reaches each one exactly on time: a slow part of the recording is sped up, and where the voice needs longer the
 * picture waits and then moves at its own speed, because a screen in slow motion looks broken. After the last cue it
 * goes on at its own speed, and at the end of the recording the last picture stays.
 */
export const stretches = (a: number, b: number, seconds: number, start?: number, cues: Cue[] = []): Stretch[] => {
  const end = Math.max(0, seconds - 2 / FPS); // the last picture that is surely there
  const out: Stretch[] = [];
  const add = (from: number, to: number, src: number, rate: number) => {
    if (to - from > 0.5 / FPS) out.push({from, to, src: Math.min(src, end), rate});
  };
  const first = cues[0];
  let t = a;
  let src = start ?? (first ? Math.max(0, first[0] - (first[1] - a)) : 0);
  for (const [s, at] of cues) {
    if (at < t || at > b || s < src || s > seconds)
      throw new Error(
        `cue [${s}, ${at.toFixed(2)}] doesn't fit: cues go forward, inside the shot (${a.toFixed(2)} to ${b.toFixed(2)}) and the recording (${src.toFixed(2)} to ${seconds})`,
      );
    const [need, have] = [s - src, at - t];
    if (need > have * FASTEST)
      throw new Error(`${need.toFixed(1)} s of the recording don't fit in ${have.toFixed(1)} s before the cue at ${at.toFixed(2)}: start later in it`);
    if (need <= have) {
      add(t, at - need, src, 0);
      add(at - need, at, src, 1);
    } else add(t, at, src, need / have);
    [t, src] = [at, s];
  }
  const stop = Math.min(b, t + Math.max(0, end - src));
  add(t, stop, src, 1);
  add(stop, b, end, 0);
  return out;
};

/** The second of the recording that shows at `t`. */
export const sourceAt = (parts: Stretch[], t: number) => {
  const p = [...parts].reverse().find((x) => t >= x.from) ?? parts[0];
  return p.src + Math.max(0, Math.min(t, p.to) - p.from) * p.rate;
};

/** A recording or scene, played along its stretches. Silent, unless `volume` is above 0 (a scene's own sound). */
const Play: React.FC<{src: string; parts: Stretch[]; volume?: number; style: React.CSSProperties}> = ({src, parts, volume = 0, style}) => (
  <>
    {parts.map((p) => {
      const video = (
        <OffthreadVideo
          src={staticFile(src)}
          trimBefore={Math.round(p.src * FPS)}
          playbackRate={p.rate || 1}
          muted={!volume || !p.rate}
          volume={volume}
          style={style}
        />
      );
      return (
        <Sequence key={p.from} from={F(p.from)} durationInFrames={Math.max(1, F(p.to) - F(p.from))} layout="none">
          {p.rate ? video : <Freeze frame={0}>{video}</Freeze>}
        </Sequence>
      );
    })}
  </>
);

// ---------- a screen ----------
/** A finger on the screen at `at` seconds. x and y: 0 to 1 over the screen's width and height, from its top left. */
export type Tap = {at: number; x: number; y: number};
/** A closer look at one place on the screen, from a to b seconds. */
export type Focus = {a: number; b: number; x: number; y: number; scale: number};
/** A place that is covered: something private. x, y, w and h from 0 to 1; without a and b, the whole time. */
export type Hide = {x: number; y: number; w: number; h: number; a?: number; b?: number};
export type Rect = {left: number; top: number; width: number; height: number};

const BEZEL = 16;
const BAR = 54; // the browser window's top bar
const isPhone = (w: number, h: number) => h > w;

/** The frame around a screen of w x h, as big as fits in the box, in the middle of it. */
export const deviceRect = (w: number, h: number, box: Rect): Rect => {
  const [ex, ey] = isPhone(w, h) ? [2 * BEZEL, 2 * BEZEL] : [0, BAR];
  const k = Math.min((box.width - ex) / w, (box.height - ey) / h);
  const [width, height] = [w * k + ex, h * k + ey];
  return {left: box.left + (box.width - width) / 2, top: box.top + (box.height - height) / 2, width, height};
};

/** Zoom, and how far the screen moves (in parts of its size) to bring the place to the middle without showing an edge. */
export const focusAt = (focus: Focus[], f: number) => {
  let best = {s: 1, x: 0, y: 0};
  for (const z of focus) {
    const k = Math.min(ramp(f, z.a, z.a + 0.45, Easing.inOut(Easing.cubic)), 1 - ramp(f, z.b - 0.35, z.b, Easing.inOut(Easing.cubic)));
    const s = 1 + (z.scale - 1) * k;
    const move = (v: number) => Math.max(1 - s, Math.min(0, 0.5 - v * s));
    if (s > best.s) best = {s, x: move(z.x), y: move(z.y)};
  }
  return best;
};

/**
 * A screen recording in a plain phone, or in a browser window when it is wide. `name`: from footage.json, or give
 * `children` with their size to show something drawn. The frame is nobody's: no brand, no logo.
 */
export const Device: React.FC<{
  f: number;
  a: number;
  b: number;
  box: Rect;
  name?: string;
  size?: {w: number; h: number};
  start?: number;
  cues?: Cue[];
  taps?: Tap[];
  focus?: Focus[];
  hide?: Hide[];
  children?: React.ReactNode;
}> = ({f, a, b, box, name, size, start, cues, taps = [], focus = [], hide = [], children}) => {
  const info = name ? find('screens', name) : undefined;
  const {w, h} = info ?? size ?? {w: 1080, h: 2340};
  const r = deviceRect(w, h, box);
  const phone = isPhone(w, h);
  const [sw, sh] = phone ? [r.width - 2 * BEZEL, r.height - 2 * BEZEL] : [r.width, r.height - BAR];
  const z = focusAt(focus, f);
  const t = f / FPS;
  return (
    <div
      style={{
        position: 'absolute',
        ...r,
        boxSizing: 'border-box',
        borderRadius: phone ? 74 : 22,
        background: '#14161B',
        boxShadow: '0 0 0 3px rgba(255,255,255,0.3), 0 40px 90px rgba(0,0,0,0.38), 0 10px 26px rgba(0,0,0,0.24)',
        overflow: 'hidden',
      }}
    >
      {!phone && (
        <div style={{height: BAR, display: 'flex', alignItems: 'center', gap: 12, paddingLeft: 24}}>
          {[0, 1, 2].map((i) => (
            <span key={i} style={{width: 16, height: 16, borderRadius: 999, background: 'rgba(255,255,255,0.28)'}} />
          ))}
        </div>
      )}
      <div
        style={{
          position: 'absolute',
          left: phone ? BEZEL : 0,
          top: phone ? BEZEL : BAR,
          width: sw,
          height: sh,
          borderRadius: phone ? 58 : 0,
          overflow: 'hidden',
          background: '#FFFFFF',
        }}
      >
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: sw,
            height: sh,
            transformOrigin: '0 0',
            transform: `translate(${z.x * sw}px, ${z.y * sh}px) scale(${z.s})`,
          }}
        >
          {info && (
            <Play
              src={`screens/${name}.mp4`}
              parts={stretches(a, b, info.seconds, start, cues)}
              style={{position: 'absolute', left: 0, top: 0, width: sw, height: sh}}
            />
          )}
          {children && <div style={{width: w, height: h, transformOrigin: '0 0', transform: `scale(${sw / w})`}}>{children}</div>}
          {hide.map((c, i) =>
            t >= (c.a ?? a) && t < (c.b ?? b) ? (
              <div
                key={i}
                style={{position: 'absolute', left: c.x * sw, top: c.y * sh, width: c.w * sw, height: c.h * sh, borderRadius: 8, background: '#A7ADB8'}}
              />
            ) : null,
          )}
          {taps.map((p, i) => (
            <TapMark key={i} f={f} at={p.at} left={p.x * sw} top={p.y * sh} size={92 / z.s} />
          ))}
        </div>
      </div>
    </div>
  );
};

/** Where a finger touches: a dot that lands, and a ring that spreads. */
const TapMark: React.FC<{f: number; at: number; left: number; top: number; size: number}> = ({f, at, left, top, size}) => {
  const come = ramp(f, at - 0.25, at, Easing.out(Easing.cubic));
  const go = ramp(f, at, at + 0.45, Easing.out(Easing.cubic));
  if (come <= 0 || go >= 1) return null;
  const dot = size * (1.5 - 0.5 * come);
  const ring = size * (1 + 1.1 * go);
  const circle = (d: number): React.CSSProperties => ({
    position: 'absolute',
    left: left - d / 2,
    top: top - d / 2,
    width: d,
    height: d,
    borderRadius: 999,
    boxSizing: 'border-box',
  });
  return (
    <>
      <div
        style={{
          ...circle(dot),
          background: C.yellow,
          opacity: 0.6 * come * (1 - go),
          border: `${size * 0.06}px solid #FFFFFF`,
          boxShadow: '0 2px 12px rgba(0,0,0,0.4)',
        }}
      />
      {go > 0 && <div style={{...circle(ring), border: `${size * 0.08 * (1 - go)}px solid ${C.yellow}`}} />}
    </>
  );
};

// ---------- a scene ----------
/**
 * A filmed scene over the whole screen, with a slow push in. at: which part of a wide scene stays in view, 0 to 1 from the
 * left and the top (default: the middle). volume: the scene's own sound under the voice, 0 to 0.3.
 */
export const SceneClip: React.FC<{
  f: number;
  a: number;
  b: number;
  name: string;
  start?: number;
  cues?: Cue[];
  at?: [number, number];
  push?: number;
  volume?: number;
}> = ({f, a, b, name, start, cues, at = [0.5, 0.5], push = 0.05, volume = 0}) => {
  const {seconds, sound} = find('scenes', name);
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', transform: `scale(${1 + push * ramp(f, a, b, Easing.linear)})`}}>
      <Play
        src={`scenes/${name}.mp4`}
        parts={stretches(a, b, seconds, start, cues)}
        volume={sound ? volume : 0}
        style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, objectFit: 'cover', objectPosition: `${at[0] * 100}% ${at[1] * 100}%`}}
      />
    </div>
  );
};

/** True while the voice is a recording without a picture. */
export const voiceOnly = (timeline: {clip: string; start: number; end: number}[], t: number) => {
  const seg = timeline.find((s) => t < s.end) ?? timeline[timeline.length - 1];
  return FOOTAGE.voice.includes(seg?.clip);
};
