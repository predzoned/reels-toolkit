import React from 'react';
import {Easing} from 'remotion';
import {ACCENT_LIGHT, C, DARK, F, FONT, LETTER_WIDTH, corner, mix, mixHex, pop, ramp, textOn} from './lib';
import {Card, Chip, Em, TAG, popStyle, pulse} from './ui';
import {Doc, LinkIcon, Seat} from './Icons';
import {BRAND} from './choices';

/*
 * Ready-made graphics: give them times (in seconds, from T()) and words. The moment each one is for is in
 * core/references/collection.md.
 * - Over the video, full face: RecFrame, StepTracker, FollowButton. They show from `a` to `b` by themselves.
 * - Inside a PanelScene (1080 x 500): LinkInComments, OfferTicket, CommentWord. The PanelScene shows and hides them.
 *   They end at x 950, clear of the platform buttons on the right.
 * Words and numbers come from the creator; keep them short (long text shrinks to fit, and gets hard to read).
 */

type IconType = React.FC<{size?: number; color?: string}>;

/** Placeholder lines, empty avatars, quiet borders: visible on the cards of both looks. */
const SOFT = DARK ? 'rgba(255,255,255,0.2)' : C.line;

/** A font size that keeps `text` within `width` pixels, at most `max`. */
const fit = (text: string, width: number, max: number) => Math.min(max, width / (0.62 * LETTER_WIDTH * Math.max(1, text.length)));

const line = (size: number, color: string = C.text, weight = 700): React.CSSProperties => ({
  fontFamily: FONT,
  fontWeight: weight,
  fontSize: size,
  color,
  letterSpacing: '-0.02em',
  lineHeight: 1.15,
  whiteSpace: 'nowrap',
});

/** Centered at the top of the frame, above the head. */
const TOP_ROW: React.CSSProperties = {position: 'absolute', top: 140, left: 0, width: 1080, display: 'flex', justifyContent: 'center', alignItems: 'center'};

/**
 * The video as seen through a camera: white corners close in, with a REC tag and its blinking dot. `wave` (seconds)
 * adds moving bars at the top right, for the moment the voice is named. The bars are drawn, not measured from the sound.
 */
export const RecFrame: React.FC<{f: number; a: number; b: number; wave?: number; label?: string}> = ({f, a, b, wave, label = 'REC'}) => {
  if (f < F(a) || f > F(b)) return null;
  const k = Math.min(ramp(f, a, a + 0.35, Easing.out(Easing.cubic)), 1 - ramp(f, b - 0.2, b));
  const m = mix(20, 64, k);
  const L = 90;
  const [x0, y0, x1, y1] = [m, 70 + m, 1080 - m, 1690 - m];
  const corners = `M${x0} ${y0 + L} V${y0} H${x0 + L} M${x1 - L} ${y0} H${x1} V${y0 + L} M${x0} ${y1 - L} V${y1} H${x0 + L} M${x1 - L} ${y1} H${x1} V${y1 - L}`;
  const dotOn = Math.floor((f - F(a)) / 15) % 2 === 0; // half a second on, half a second dim
  return (
    <div style={{position: 'absolute', inset: 0, opacity: k}}>
      <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
        <path d={corners} fill="none" stroke={C.white} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <div style={{position: 'absolute', left: 104, top: 172}}>
        <Chip glass label={label} size={34} icon={<span style={{width: 20, height: 20, borderRadius: 999, background: C.red, opacity: dotOn ? 1 : 0.35}} />} />
      </div>
      {wave !== undefined && (
        <div
          style={{
            position: 'absolute',
            right: 120,
            top: 168,
            height: 70,
            padding: '0 26px',
            borderRadius: corner(999),
            ...TAG,
            display: 'flex',
            gap: 8,
            alignItems: 'center',
            ...popStyle(f, wave),
          }}
        >
          {Array.from({length: 16}).map((_, i) => (
            <span
              key={i}
              style={{width: 8, borderRadius: 8, background: ACCENT_LIGHT, height: 10 + 34 * Math.abs(Math.sin(f / 4 + i * 1.7) * Math.cos(f / 9 + i))}}
            />
          ))}
        </div>
      )}
    </div>
  );
};

/**
 * Where we are in the steps: one circle per step on a line, lit up to step `on` (0 = the first), that one bigger.
 * Show it again with the next `on` as each step starts. A step shows its `Icon`, or its number without one.
 * Give each step the color of its concept. 2 to 6 steps.
 */
export const StepTracker: React.FC<{f: number; a: number; b: number; on: number; steps: {Icon?: IconType; color?: string}[]}> = ({f, a, b, on, steps}) => {
  if (f < F(a) || f > F(b)) return null;
  const k = Math.min(1, 860 / (steps.length * 140 + (steps.length - 1) * 90)); // always inside the safe width
  return (
    <div style={{...TOP_ROW, opacity: 1 - ramp(f, b - 0.22, b)}}>
      {steps.map(({Icon, color = C.yellow}, i) => {
        const lit = i <= on;
        const ink = lit ? textOn(color) : C.white;
        const s = i === on ? 1.16 + 0.1 * pulse(f, a + 0.15, 0.5) : 0.86;
        return (
          <React.Fragment key={i}>
            {i > 0 && (
              <div style={{width: 90 * k, height: 8, borderRadius: 8, background: lit ? C.white : 'rgba(255,255,255,0.35)', ...popStyle(f, a + i * 0.06)}} />
            )}
            <div style={popStyle(f, a + i * 0.06)}>
              <div
                style={{
                  width: 140 * k,
                  height: 140 * k,
                  boxSizing: 'border-box',
                  borderRadius: 999,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  transform: `scale(${s})`,
                  ...(lit ? {background: color, border: `5px solid ${C.white}`} : TAG),
                }}
              >
                {Icon ? <Icon size={76 * k} color={ink} /> : <span style={line(72 * k, ink, 800)}>{i + 1}</span>}
              </div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

/** A follow button with the page's name (from the profile): at `tap` it is pressed, turns green and gets a check. */
export const FollowButton: React.FC<{f: number; a: number; b: number; tap: number; name?: string}> = ({f, a, b, tap, name = BRAND.name}) => {
  if (f < F(a) || f > F(b)) return null;
  const on = f >= F(tap);
  const size = fit(name, 720, 58);
  const ink = on ? textOn(C.db) : C.onAccent;
  return (
    <div style={{...TOP_ROW, opacity: 1 - ramp(f, b - 0.2, b)}}>
      <div style={popStyle(f, a)}>
        <div style={{transform: `scale(${1 - 0.1 * pulse(f, tap - 0.08, 0.25)})`}}>
          <Chip
            label={name}
            size={size}
            color={on ? C.db : C.yellow}
            text={ink}
            icon={
              <svg width={size * 0.9} height={size * 0.9} viewBox="0 0 52 52">
                <path
                  d={on ? 'M8 28 l12 12 l24 -28' : 'M26 8 V44 M8 26 H44'}
                  fill="none"
                  stroke={ink}
                  strokeWidth={8}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            }
          />
        </div>
      </div>
    </div>
  );
};

/**
 * "The link is in the comments": a comments card where the creator's comment, with a link, comes in at `at`.
 * `hi` (seconds) gives it a small nudge when the link is named. Goes in a PanelScene.
 */
export const LinkInComments: React.FC<{f: number; at: number; hi?: number; name?: string; title?: string}> = ({
  f,
  at,
  hi,
  name = BRAND.name,
  title = 'Comments',
}) => {
  const dot = (color: string) => <div style={{width: 84, height: 84, borderRadius: 999, background: color, flexShrink: 0}} />;
  const row: React.CSSProperties = {display: 'flex', alignItems: 'center', gap: 24};
  return (
    <Card
      style={{
        position: 'absolute',
        left: 75,
        top: 20,
        width: 875,
        height: 440,
        boxSizing: 'border-box',
        padding: '32px 36px',
        display: 'flex',
        flexDirection: 'column',
        gap: 32,
      }}
    >
      <div style={line(38, C.muted)}>{title}</div>
      <div style={{...row, ...popStyle(f, at)}}>
        {dot(C.yellow)}
        <div
          style={{
            flex: 1,
            borderRadius: corner(24),
            background: C.bg,
            border: `4px solid ${C.front}`,
            padding: '20px 26px',
            display: 'flex',
            alignItems: 'center',
            gap: 20,
            transform: `scale(${1 + (hi === undefined ? 0 : 0.03 * pulse(f, hi, 0.6))})`,
          }}
        >
          <LinkIcon size={64} color={C.front} />
          <div>
            <div style={line(fit(name, 520, 36))}>{name}</div>
            <div style={{width: 430 * ramp(f, at + 0.2, at + 0.6), height: 16, borderRadius: 9, background: C.front, marginTop: 14}} />
          </div>
        </div>
      </div>
      <div style={row}>
        {dot(SOFT)}
        <div>
          <div style={{width: 420, height: 22, borderRadius: 9, background: SOFT}} />
          <div style={{width: 280, height: 22, borderRadius: 9, background: SOFT, marginTop: 16}} />
        </div>
      </div>
    </Card>
  );
};

/**
 * An offer as a ticket: what it is, the seats (filling in one by one at `seatsAt`) and the price (at `priceAt`).
 * Without `seats` it is just the price, for a product. Up to 30 seats are drawn; more show as a number.
 * `unit` ("per seat") and `currency` are optional. Goes in a PanelScene; hide the captions while the price shows.
 */
export const OfferTicket: React.FC<{
  f: number;
  title: string;
  Icon?: IconType;
  price: string;
  priceAt: number;
  currency?: string;
  unit?: string;
  unitAt?: number;
  seats?: number;
  seatsAt?: number;
}> = ({f, title, Icon, price, priceAt, currency, unit, unitAt = priceAt + 0.2, seats, seatsAt = priceAt}) => {
  const head = DARK ? mixHex(C.card, '#FFFFFF', 0.12) : C.ink;
  const cols = (seats ?? 0) <= 20 ? 5 : 6;
  const k = cols === 6 ? 0.82 : (seats ?? 0) <= 3 ? 1.6 : 1;
  const half = seats !== undefined;
  return (
    <Card
      accent={DARK ? mixHex(C.card, '#FFFFFF', 0.25) : C.ink}
      style={{position: 'absolute', left: 75, top: 20, width: 875, height: 440, boxSizing: 'border-box', overflow: 'hidden'}}
    >
      <div style={{height: 120, background: head, display: 'flex', alignItems: 'center', gap: 22, padding: '0 36px'}}>
        {Icon && <Icon size={64} color={C.yellow} />}
        <span style={line(fit(title, Icon ? 710 : 790, 48), C.white)}>{title}</span>
      </div>
      {seats !== undefined && (
        <>
          <div style={{position: 'absolute', left: 0, top: 120, width: 462, height: 314, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            {seats <= 30 ? (
              <div style={{display: 'grid', gridTemplateColumns: `repeat(${Math.min(cols, seats)}, ${62 * k}px)`, gap: `${14 * k}px ${18 * k}px`}}>
                {Array.from({length: seats}).map((_, i) => {
                  const at = seatsAt + i * 0.03;
                  return <Seat key={i} size={62 * k} color={f >= F(at) ? C.db : C.muted} style={{opacity: 0.25 + 0.75 * ramp(f, at, at + 0.12)}} />;
                })}
              </div>
            ) : (
              <div style={{display: 'flex', alignItems: 'center', gap: 24, ...popStyle(f, seatsAt)}}>
                <Seat size={130} color={C.db} />
                <span style={line(fit(String(seats), 230, 110), C.text, 800)}>{seats}</span>
              </div>
            )}
          </div>
          <div style={{position: 'absolute', left: 462, top: 120, height: 320, borderLeft: `5px dashed ${SOFT}`}} />
        </>
      )}
      <div
        style={{
          position: 'absolute',
          left: half ? 467 : 0,
          top: 120,
          width: half ? 402 : 869,
          height: 314,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          ...popStyle(f, priceAt),
        }}
      >
        {currency && <div style={line(46, C.muted)}>{currency}</div>}
        <div style={line(fit(price, half ? 340 : 760, 150), C.text, 800)}>
          <Em>{price}</Em>
        </div>
        {unit && <div style={{...line(fit(unit, half ? 350 : 760, 40), C.muted), marginTop: 8, opacity: ramp(f, unitAt - 0.05, unitAt + 0.15)}}>{unit}</div>}
      </div>
    </Card>
  );
};

/**
 * "Comment <word>": the word lands in a comment box at `at`, and Post is pressed at `send`. With `reply` (seconds)
 * the answer comes in under it, for "and I'll send you the details"; leave it out when nothing is promised.
 * Goes in a PanelScene.
 */
export const CommentWord: React.FC<{f: number; word: string; at: number; send: number; reply?: number; post?: string}> = ({
  f,
  word,
  at,
  send,
  reply,
  post = 'Post',
}) => {
  const sent = ramp(f, send, send + 0.3, Easing.out(Easing.cubic));
  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: 75,
          top: reply === undefined ? 170 : mix(170, 20, sent),
          width: 875,
          display: 'flex',
          alignItems: 'center',
          gap: 24,
        }}
      >
        <div style={{width: 110, height: 110, borderRadius: 999, background: SOFT, flexShrink: 0}} />
        <Card accent={C.yellow} style={{flex: 1, height: 160, boxSizing: 'border-box', display: 'flex', alignItems: 'center', padding: '0 40px'}}>
          <span style={{...line(fit(word, 440, 120), C.text, 800), display: 'inline-block', transformOrigin: 'left center', transform: `scale(${pop(f, at)})`}}>
            {word}
          </span>
          <span style={{width: 6, height: 90, marginLeft: 14, background: C.text, opacity: (Math.floor(f / 10) % 2) * (1 - sent)}} />
          <span style={{marginLeft: 'auto', opacity: 1 - sent, transform: `scale(${1 - 0.15 * pulse(f, send - 0.1, 0.3)})`}}>
            <Chip label={post} color={C.front} size={40} />
          </span>
        </Card>
      </div>
      {reply !== undefined && (
        <div style={{position: 'absolute', left: 210, top: 220, width: 740, ...popStyle(f, reply)}}>
          <Card accent={C.db} style={{height: 220, boxSizing: 'border-box', padding: '30px 36px', display: 'flex', alignItems: 'center', gap: 30}}>
            <Doc size={120} color={C.db} />
            <div>
              {[380, 440, 260].map((w, i) => (
                <div
                  key={i}
                  style={{
                    width: w * ramp(f, reply + 0.15 + i * 0.12, reply + 0.45 + i * 0.12),
                    height: 24,
                    borderRadius: 10,
                    background: SOFT,
                    marginBottom: i < 2 ? 20 : 0,
                  }}
                />
              ))}
            </div>
          </Card>
        </div>
      )}
    </>
  );
};
