/**
 * Ready-made graphics for an ad: give them times (seconds, from T()) and words. The moment each one is for is in
 * references/style.md. They follow the look, and shrink long text to fit, so keep the words few.
 * Names, numbers, quotes and prices come from the script or the recording, never from here.
 */
import type React from 'react';
import {Easing, useCurrentFrame} from 'remotion';
import {C, F, FONT, LETTER_WIDTH, NOTE, corner, pop, ramp, textOn} from './lib';
import {Card, Em, HeadBlock, Label, Num, TAG, Title, popStyle} from './ui';
import {Check, Cross} from './Icons';
import {AppIcon} from './AppIcon';
import {APP} from './promo';
import {SIDE} from './stage';

/** A font size that keeps `text` within `width` pixels, at most `max`. */
const fit = (text: string, width: number, max: number) => Math.min(max, width / (0.6 * LETTER_WIDTH * Math.max(1, text.length)));
/** The same for a text that may wrap: its longest word decides. */
const fitWord = (text: string, width: number, max: number) =>
  fit(
    text.split(/\s+/).reduce((m, w) => (w.length > m.length ? w : m), ''),
    width,
    max,
  );

type Window = {f: number; a: number; b: number};
/** Shown from a to b, with a short fade out. Returns null outside it. */
const Show: React.FC<Window & {style?: React.CSSProperties; children: React.ReactNode}> = ({f, a, b, style, children}) =>
  f < F(a) || f > F(b) ? null : <div style={{position: 'absolute', opacity: 1 - ramp(f, b - 0.2, b), ...style}}>{children}</div>;
const ROW: React.CSSProperties = {left: 70, width: 890, display: 'flex', justifyContent: 'center'};

/** The hook in big words above the head, over the creator or a scene. Lines in `key` take the accent. */
export const HookTitle: React.FC<Window & {lines: string[]; keyLine?: number; top?: number}> = ({f, a, b, lines, keyLine = lines.length - 1, top = 150}) => (
  <Show f={f} a={a} b={b} style={{...ROW, top}}>
    <HeadBlock style={{fontFamily: FONT, fontWeight: 800, lineHeight: 1.04, textAlign: 'center', fontSize: Math.min(...lines.map((l) => fit(l, 880, 104)))}}>
      {lines.map((l, i) => (
        <div key={l} style={{whiteSpace: 'nowrap', ...popStyle(f, a + i * 0.14)}}>
          {i === keyLine ? <Em>{l}</Em> : l}
        </div>
      ))}
    </HeadBlock>
  </Show>
);

/** The moment the app is named: its icon, name and what it does. */
export const AppReveal: React.FC<Window & {top?: number}> = ({f, a, b, top = 150}) => (
  <Show f={f} a={a} b={b} style={{...ROW, top}}>
    <div style={popStyle(f, a)}>
      <Card style={{display: 'flex', alignItems: 'center', gap: 30, padding: '28px 44px 28px 30px'}}>
        <div style={{transform: `scale(${0.6 + 0.4 * pop(f, a + 0.08, 12, 190)})`}}>
          <AppIcon size={150} />
        </div>
        <div>
          <Title size={fit(APP.name, 560, 76)}>{APP.name}</Title>
          <div style={{fontFamily: NOTE, fontWeight: 600, fontSize: fit(APP.line, 600, 36), color: C.muted, marginTop: 10, whiteSpace: 'nowrap'}}>
            {APP.line}
          </div>
        </div>
      </Card>
    </div>
  </Show>
);

/** Beside the phone, while the creator is in the corner: a few words on what to look at, with a step number if it is a step. */
export const Callout: React.FC<Window & {text: string; n?: number; top?: number}> = ({f, a, b, text, n, top = 300}) => (
  <Show f={f} a={a} b={b} style={{left: SIDE.left, width: SIDE.width, top}}>
    <div style={popStyle(f, a)}>
      {n !== undefined && (
        <div style={{marginBottom: 20}}>
          <Num n={n} size={76} />
        </div>
      )}
      <Title size={fitWord(text, SIDE.width, 52)} style={{lineHeight: 1.12}}>
        {text}
      </Title>
      <div
        style={{
          width: SIDE.width * 0.4 * ramp(f, a + 0.15, a + 0.55, Easing.out(Easing.cubic)),
          height: 8,
          borderRadius: corner(8),
          background: C.yellow,
          marginTop: 22,
        }}
      />
    </div>
  </Show>
);

/** One real result: the number, what it is, and where it comes from. Without a source there is no number to show. */
export const Proof: React.FC<Window & {number: string; what: string; source: string; top?: number}> = ({f, a, b, number, what, source, top = 150}) => (
  <Show f={f} a={a} b={b} style={{...ROW, top}}>
    <div style={popStyle(f, a)}>
      <Card accent={C.yellow} style={{padding: '30px 56px 34px', textAlign: 'center'}}>
        <Title size={fit(number, 700, 150)}>{number}</Title>
        <div style={{fontFamily: FONT, fontWeight: 700, fontSize: fit(what, 760, 44), color: C.text, whiteSpace: 'nowrap', marginTop: 12}}>{what}</div>
        <div style={{fontFamily: NOTE, fontWeight: 500, fontSize: fit(source, 760, 28), color: C.muted, whiteSpace: 'nowrap', marginTop: 14}}>{source}</div>
      </Card>
    </div>
  </Show>
);

/** What a real person said about the app, word for word, with their name (they said yes to showing it). */
export const Quote: React.FC<Window & {words: string; name: string; who?: string; top?: number}> = ({f, a, b, words, name, who, top = 150}) => (
  <Show f={f} a={a} b={b} style={{...ROW, top}}>
    <div style={popStyle(f, a)}>
      <Card style={{padding: '40px 48px', width: 794}}>
        <Title size={words.length > 70 ? 44 : 54} style={{lineHeight: 1.2}}>
          “{words}”
        </Title>
        <Label size={30} style={{marginTop: 24}}>
          {name}
          {who ? `, ${who}` : ''}
        </Label>
      </Card>
    </div>
  </Show>
);

/** The old way and the new way, one line each. The second line comes in at `turn`. */
export const BeforeAfter: React.FC<Window & {turn: number; before: string; after: string; top?: number}> = ({f, a, b, turn, before, after, top = 150}) => {
  const size = Math.min(fit(before, 680, 48), fit(after, 680, 48));
  const line = (at: number, icon: React.ReactNode, text: string, now: boolean) => (
    <div style={popStyle(f, at)}>
      <Card accent={now ? C.db : undefined} style={{display: 'flex', alignItems: 'center', gap: 28, padding: '26px 40px 26px 30px', width: 820}}>
        {icon}
        <Title size={size} color={now ? C.text : C.muted} style={{whiteSpace: 'nowrap'}}>
          {text}
        </Title>
      </Card>
    </div>
  );
  return (
    <Show f={f} a={a} b={b} style={{...ROW, top, flexDirection: 'column', alignItems: 'center', gap: 22}}>
      {line(a, <Cross size={64} />, before, false)}
      {f >= F(turn) && line(turn, <Check size={64} />, after, true)}
    </Show>
  );
};

/** The one ask: the app, and a button that gets pressed at `press`. The same words as the end card. */
export const GetIt: React.FC<Window & {press: number; top?: number}> = ({f, a, b, press, top = 150}) => {
  const down = Math.max(0, 1 - Math.abs(f - F(press)) / 5);
  return (
    <Show f={f} a={a} b={b} style={{...ROW, top}}>
      <div style={popStyle(f, a)}>
        <Card style={{padding: 34, width: 820, display: 'flex', flexDirection: 'column', gap: 28}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
            <AppIcon size={124} />
            <div>
              <Title size={fit(APP.name, 580, 64)}>{APP.name}</Title>
              <div style={{fontFamily: NOTE, fontWeight: 600, fontSize: fit(APP.where, 590, 34), color: C.muted, marginTop: 8, whiteSpace: 'nowrap'}}>
                {APP.where}
              </div>
            </div>
          </div>
          <div
            style={{
              ...popStyle(f, a + 0.2),
              background: C.yellow,
              color: textOn(C.yellow),
              borderRadius: corner(999),
              padding: '24px 30px 27px',
              textAlign: 'center',
              fontFamily: FONT,
              fontWeight: 800,
              fontSize: fit(APP.button, 640, 50),
              letterSpacing: '-0.02em',
              scale: String(1 - 0.05 * down),
              filter: `brightness(${1 - 0.12 * down})`,
            }}
          >
            {APP.button}
          </div>
        </Card>
      </div>
    </Show>
  );
};

/** Who is talking (APP.disclosure), small at the top left for the first seconds of the ad. The end card shows it again. */
export const Disclosure: React.FC<{seconds?: number}> = ({seconds = 6}) => {
  const f = useCurrentFrame();
  if (!APP.disclosure || f < 1) return null;
  return (
    <Show f={f} a={0} b={seconds} style={{left: 40, top: 46}}>
      <div
        style={{
          ...TAG,
          borderRadius: corner(999),
          padding: '10px 24px 12px',
          fontFamily: NOTE,
          fontWeight: 600,
          fontSize: fit(APP.disclosure, 840, 28),
          color: C.white,
          whiteSpace: 'nowrap',
        }}
      >
        {APP.disclosure}
      </div>
    </Show>
  );
};
