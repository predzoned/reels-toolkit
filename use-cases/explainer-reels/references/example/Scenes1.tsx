import React from 'react';
import {useCurrentFrame, Easing} from 'remotion';
import {C, FONT, F, FPS, T, clipStart, clipEnd, corner, pop, ramp, mix} from './lib';
import {Badge, Chip, Em, Mark, HeadBlock, Label, popStyle, Card, MapHeader} from './ui';
import {PanelScene, PANEL_H} from './layout';
import {Bread, Gear, Check, Arrow, Bulb, Sparkle} from './Icons';

/*
 * Sample explainer: "Every habit has 3 parts, explained with a bakery" (see sample_script.json).
 * Every time comes from a spoken word via T(clip, word, nth, 's'|'e'). For a real video, rewrite the texts
 * and the cues; keep the patterns.
 */

/* ---------------- 01 HOOK (full face): title at once, chips on each named thing, analogy sticker ---------------- */
export const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const end = clipEnd('01');
  if (f > F(end) + 2) return null;
  const t = f / FPS;
  const tAnalogy = T('01', 'bakery') - 0.15;
  const titleOut = ramp(f, tAnalogy - 0.25, tAnalogy);
  const pTitle = pop(f, 0.0, 11, 260);
  const items = [
    {w: 'coffee', n: 1, label: 'Coffee', x: 40, y: 450, c: C.back},
    {w: 'gym', n: 0, label: 'Gym', x: 760, y: 420, c: C.front},
    {w: 'social', n: 0, label: 'Scrolling', x: 30, y: 640, c: C.ai},
    {w: 'snacks', n: 0, label: 'Snacks', x: 780, y: 620, c: C.red},
  ];
  const itemsOut = ramp(f, T('01', 'let') - 0.2, T('01', 'let') + 0.1);
  const pA = pop(f, tAnalogy, 11, 200);
  return (
    <>
      <div
        style={{
          position: 'absolute',
          top: 96,
          width: 1080,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          opacity: 1 - titleOut,
          transform: `scale(${(0.5 + 0.5 * pTitle) * (1 - 0.2 * titleOut)})`,
        }}
      >
        <HeadBlock style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            <Badge size={124}>3</Badge>
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 96, lineHeight: 1}}>main parts</div>
          </div>
          <div style={{marginTop: 14, ...popStyle(f, T('01', 'habit') - 0.05)}}>
            <Chip label="of every habit" glass color={C.yellow} size={34} />
          </div>
        </HeadBlock>
      </div>
      {items.map((a, _i) => {
        const p = pop(f, T('01', a.w, a.n) - 0.05, 10, 240);
        return (
          <div
            key={a.w}
            style={{position: 'absolute', left: a.x, top: a.y, opacity: Math.min(1, p * 2) * (1 - itemsOut), transform: `scale(${p * (1 - 0.3 * itemsOut)})`}}
          >
            <Chip label={a.label} color={a.c} size={44} />
          </div>
        );
      })}
      {f >= F(tAnalogy) - 1 && (
        <div style={{position: 'absolute', top: 150, width: 1080, display: 'flex', justifyContent: 'center', transform: `scale(${pA})`}}>
          <Card accent={C.yellow} style={{display: 'flex', alignItems: 'center', gap: 18, padding: '14px 36px 14px 22px'}}>
            <Bread size={104} t={t} />
            <div>
              <Label color={C.muted} size={28}>
                with a
              </Label>
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 60, color: C.text, lineHeight: 1.1, letterSpacing: '-0.03em'}}>
                <Em>Bakery</Em> analogy
              </div>
            </div>
          </Card>
        </div>
      )}
    </>
  );
};

/* ---------------- 02 INTRO (full face): name, credentials as they're said, then the goal ---------------- */
const NAME = 'Alex'; // the spoken name; for a real creator take it from the profile byline (BRAND.byline)

export const Intro: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('02');
  const b = clipEnd('02');
  if (f < F(a) - 2 || f > F(b) + 2) return null;
  const tName = T('02', 'alex') - 0.1;
  const tGoal = T('02', 'goal') - 0.1;
  const nameOut = ramp(f, tGoal - 0.3, tGoal);
  const allOut = ramp(f, b - 0.25, b);
  const under = ramp(f, tName + 0.1, tName + 0.5, Easing.out(Easing.cubic));
  return (
    <div style={{opacity: 1 - allOut}}>
      <div style={{position: 'absolute', top: 110, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16, opacity: 1 - nameOut}}>
        <HeadBlock style={{...popStyle(f, tName), textAlign: 'center'}}>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 92, lineHeight: 1}}>{NAME}</div>
          <div style={{height: 12, width: 360 * under, background: C.yellow, borderRadius: 8, margin: '10px auto 0'}} />
        </HeadBlock>
      </div>
      <div style={{position: 'absolute', top: 1500, width: 1080, display: 'flex', justifyContent: 'center', gap: 18, opacity: 1 - nameOut}}>
        <div style={popStyle(f, T('02', 'health') - 0.05)}>
          <Chip label="Health Coach" glass color={C.front} size={36} />
        </div>
        <div style={popStyle(f, T('02', '10') - 0.05)}>
          <Chip label="10+ years" glass color={C.back} size={36} />
        </div>
      </div>
      {f >= F(tGoal) - 1 && (
        <div style={{position: 'absolute', top: 110, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          {/* Mark lightens the concept color so it reads over the video; a plain `color: C.ai` there would be too dark */}
          <HeadBlock style={{...popStyle(f, T('02', 'habits') - 0.05), textAlign: 'center'}}>
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 78, lineHeight: 1.05}}>
              <Mark color={C.ai}>Habits</Mark>
            </div>
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 52}}>
              <span style={{opacity: ramp(f, T('02', 'simply') - 0.1, T('02', 'simply'))}}>simply </span>
              <span style={{opacity: ramp(f, T('02', 'yet') - 0.1, T('02', 'yet'))}}>yet </span>
              <span style={{opacity: ramp(f, T('02', 'effectively') - 0.1, T('02', 'effectively'))}}>
                <Em>effectively</Em>
              </span>
            </div>
          </HeadBlock>
        </div>
      )}
    </div>
  );
};

/* ---------------- 03-05 THE ANALOGY (split): build the everyday picture piece by piece ---------------- */
const Awning: React.FC<{w: number}> = ({w}) => (
  <svg width={w} height={70} viewBox={`0 0 ${w} 70`}>
    {Array.from({length: Math.ceil(w / 60)}).map((_, i) => (
      <path key={i} d={`M${i * 60} 0 h60 v40 a30 30 0 0 1 -60 0z`} fill={i % 2 ? C.white : C.back} />
    ))}
  </svg>
);

const Shelf: React.FC<{f: number; at: number; select?: number}> = ({f, at, select}) => (
  <div style={{position: 'absolute', left: 0, top: 70, width: 560, height: 200}}>
    <div
      style={{position: 'absolute', left: 0, top: 0, width: 560, height: 200, borderRadius: corner(24), background: C.panel, border: `3px solid ${C.line}`}}
    />
    {[0, 1, 2, 3].map((i) => {
      const p = pop(f, at + i * 0.08, 10, 220);
      return (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: 22 + i * 134,
            top: 50,
            transform: `scale(${p})`,
            opacity: Math.min(1, p * 2),
            borderRadius: corner(16),
            boxShadow: select === i ? `0 0 0 6px ${C.db}` : undefined,
          }}
        >
          <Bread size={110} steam={false} />
        </div>
      );
    })}
  </div>
);

export const Smell: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('03');
  const b = clipEnd('03');
  const t = f / FPS;
  const tSmell = T('03', 'smell');
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div style={{position: 'absolute', left: 90, top: 0, width: 900, height: PANEL_H}}>
        <div style={{position: 'absolute', left: 0, top: 0, ...popStyle(f, a + 0.1)}}>
          <Awning w={900} />
        </div>
        <div style={{position: 'absolute', left: 0, top: 6, width: 900, display: 'flex', justifyContent: 'center', ...popStyle(f, T('03', 'bakery') - 0.1)}}>
          <Chip label="Bakery" glass color={C.yellow} size={34} />
        </div>
        <div style={{position: 'absolute', left: 170, top: 120}}>
          <Shelf f={f} at={T('03', 'bread') - 0.1} />
        </div>
        {f > F(tSmell) - 3 &&
          [0, 1, 2, 3, 4].map((i) => (
            <svg
              key={i}
              width={60}
              height={160}
              style={{
                position: 'absolute',
                left: 230 + i * 100,
                top: 100 - 20 * ramp(f, tSmell, tSmell + 1.5),
                opacity: ramp(f, tSmell - 0.1, tSmell + 0.3) * (0.6 + 0.3 * Math.sin(t * 3 + i)),
              }}
            >
              <path d={`M30 150 q -20 -25 0 -50 q 20 -25 0 -50 q -20 -25 0 -45`} stroke={C.text} strokeWidth={6} fill="none" strokeLinecap="round" />
            </svg>
          ))}
        <div style={{position: 'absolute', left: 0, top: 412, width: 900, display: 'flex', justifyContent: 'center', ...popStyle(f, tSmell - 0.05)}}>
          <Chip label="the smell" color={C.front} size={34} />
        </div>
      </div>
    </PanelScene>
  );
};

export const Counter: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('04');
  const b = clipEnd('04');
  const tPoint = T('04', 'point');
  const cursorP = ramp(f, tPoint - 0.2, tPoint + 0.35, Easing.inOut(Easing.cubic));
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div style={{position: 'absolute', left: 90, top: 0, width: 900, height: PANEL_H}}>
        <div style={{position: 'absolute', left: 0, top: 10, width: 900, display: 'flex', justifyContent: 'center', ...popStyle(f, T('04', 'walk') - 0.1)}}>
          <Chip label="walk in" color={C.back} size={34} />
        </div>
        <div style={{position: 'absolute', left: 0, top: 50}}>
          <Shelf f={f} at={a + 0.1} select={f > F(T('04', 'bread')) ? 1 : undefined} />
        </div>
        {f > F(tPoint) - 8 && (
          <div style={{position: 'absolute', left: mix(560, 210, cursorP), top: mix(330, 210, cursorP), opacity: ramp(f, tPoint - 0.25, tPoint - 0.1)}}>
            <svg width={70} height={80} viewBox="0 0 70 80">
              <path d="M10 4 L10 60 L24 48 L34 72 L44 68 L34 44 L54 44z" fill={C.white} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
            </svg>
          </div>
        )}
        {/* register */}
        <div style={{position: 'absolute', left: 620, top: 110, ...popStyle(f, T('04', 'pay') - 0.1)}}>
          <Card
            accent={C.back}
            style={{width: 260, height: 240, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 12}}
          >
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 44, color: C.text}}>Pay</div>
            <div style={{transform: `scale(${pop(f, T('04', 'counter'))})`}}>
              <Check size={70} color={C.back} />
            </div>
          </Card>
        </div>
      </div>
    </PanelScene>
  );
};

export const Bite: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('05');
  const b = clipEnd('05');
  const t = f / FPS;
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div style={{position: 'absolute', left: 0, top: 10, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, T('05', 'warm') - 0.1)}}>
        <Chip label="the first warm bite" color={C.db} text={C.ink} size={36} />
      </div>
      <div style={{position: 'absolute', left: 170, top: 110, ...popStyle(f, a + 0.1)}}>
        <Bread size={300} t={t} />
      </div>
      {[0, 1, 2].map((i) => (
        <div key={i} style={{position: 'absolute', left: 470 + i * 70, top: 120 + (i % 2) * 70, ...popStyle(f, T('05', 'great') - 0.05 + i * 0.1)}}>
          <Sparkle size={60} color={C.yellow} />
        </div>
      ))}
      <div style={{position: 'absolute', left: 620, top: 300, ...popStyle(f, T('05', 'tomorrow') - 0.1)}}>
        <Chip label="again tomorrow" glass color={C.db} size={34} />
      </div>
    </PanelScene>
  );
};

/* ---------------- 07-11 THE 3 PARTS (split): analogy -> concept header + a visual that acts it out ---------------- */
export const Cue: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('07');
  const b = clipEnd('07');
  const items = [
    {w: 'time', text: 'A time'},
    {w: 'place', text: 'A place'},
    {w: 'feeling', text: 'A feeling'},
    {w: 'notification', text: 'A notification'},
  ];
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <MapHeader
        f={f}
        at={T('07', 'smell') - 0.1}
        atTech={T('07', 'cue') - 0.08}
        icon={<Bread size={46} steam={false} />}
        analog="The smell"
        tech="Cue"
        color={C.front}
      />
      <div style={{position: 'absolute', left: 140, top: 120, ...popStyle(f, T('07', 'trigger') - 0.1)}}>
        <Bulb size={260} />
      </div>
      <div style={{position: 'absolute', left: 500, top: 120, display: 'grid', gridTemplateColumns: '1fr', gap: 16}}>
        {items.map((it) => (
          <div key={it.w} style={popStyle(f, T('07', it.w) - 0.05)}>
            <Chip label={it.text} glass color={C.front} size={38} />
          </div>
        ))}
      </div>
    </PanelScene>
  );
};

export const Routine: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('08');
  const b = clipEnd('08');
  const t = f / FPS;
  const fast = ramp(f, T('08', 'do') - 0.3, T('08', 'do'));
  const rot = t * mix(60, 220, fast);
  const tSteps = T('08', 'thing') - 0.1; // start the list early: the clip ends right after "steps"
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <MapHeader
        f={f}
        at={T('08', 'walking') - 0.1}
        atTech={T('08', 'routine') - 0.08}
        icon={<Bread size={46} steam={false} />}
        analog="Walking in"
        tech="Routine"
        color={C.back}
      />
      <div style={{position: 'absolute', left: 120, top: 120, ...popStyle(f, T('08', 'thing') - 0.2)}}>
        <Gear size={230} rot={rot} color={C.back} />
        <div style={{position: 'absolute', left: 170, top: 170}}>
          <Gear size={150} rot={-rot * 1.5 + 22} color={C.yellow} />
        </div>
      </div>
      <div style={{position: 'absolute', left: 520, top: 120, ...popStyle(f, tSteps)}}>
        <Card accent={C.back} style={{width: 420, padding: '22px 26px'}}>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 44, color: C.back, marginBottom: 10}}>Steps</div>
          {['Step #1', 'Step #2', 'Step #3'].map((r, i) => {
            const at = tSteps + 0.3 + i * 0.22;
            return (
              <div key={r} style={{display: 'flex', alignItems: 'center', gap: 14, marginTop: 14, opacity: ramp(f, at - 0.1, at)}}>
                <div style={{transform: `scale(${pop(f, at)})`}}>
                  <Check size={46} color={C.back} />
                </div>
                <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 30, color: C.text}}>{r}</div>
              </div>
            );
          })}
        </Card>
      </div>
    </PanelScene>
  );
};

export const Example: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('09');
  const b = clipEnd('09');
  const steps = [
    {w: 'buzzes', label: 'Buzz', c: C.front},
    {w: 'unlock', label: 'Unlock', c: C.back},
    {w: 'open', label: 'Open app', c: C.back},
  ];
  // lit from its own word until the next step is said (the last one stays lit)
  const on = (i: number) => f >= F(T('09', steps[i].w) - 0.08) && (i === steps.length - 1 || f < F(T('09', steps[i + 1].w) - 0.08));
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, a)}}>
        <Chip label="For example" color={C.yellow} size={34} />
      </div>
      {/* the card that is being said gets a colored edge and a filled phone: it lights up, nothing shakes */}
      <div style={{position: 'absolute', left: 60, top: 150, width: 960, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10}}>
        {steps.map((s, i) => (
          <React.Fragment key={s.w}>
            {i > 0 && (
              <div style={{opacity: ramp(f, T('09', s.w) - 0.3, T('09', s.w) - 0.1)}}>
                <Arrow w={70} color={C.muted} />
              </div>
            )}
            <div style={popStyle(f, T('09', s.w) - 0.08)}>
              <Card
                accent={on(i) ? s.c : undefined}
                style={{
                  width: 240,
                  height: 240,
                  boxSizing: 'border-box',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 14,
                }}
              >
                <div
                  style={{
                    width: 70,
                    height: 120,
                    borderRadius: corner(16),
                    boxSizing: 'border-box',
                    border: `6px solid ${C.text}`,
                    background: on(i) ? s.c : 'transparent',
                  }}
                />
                <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 32, color: C.text}}>{s.label}</div>
              </Card>
            </div>
          </React.Fragment>
        ))}
      </div>
    </PanelScene>
  );
};

export const Reward: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('10');
  const b = clipEnd('10');
  const rows = [
    {w: 'feeling', text: 'Good feeling'},
    {w: 'remembers', text: 'Brain remembers'},
    {w: 'repeat', text: 'Wants to repeat'},
  ];
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <MapHeader
        f={f}
        at={T('10', 'warm') - 0.1}
        atTech={T('10', 'reward') - 0.08}
        icon={<Bread size={46} steam={false} />}
        analog="The warm bite"
        tech="Reward"
        color={C.db}
      />
      <div style={{position: 'absolute', left: 150, top: 130, ...popStyle(f, T('10', 'reward'))}}>
        <Sparkle size={260} color={C.db} />
      </div>
      <div style={{position: 'absolute', left: 500, top: 140, display: 'flex', flexDirection: 'column', gap: 20}}>
        {rows.map((r) => (
          <div key={r.w} style={popStyle(f, T('10', r.w) - 0.05)}>
            <Card accent={C.db} style={{padding: '18px 26px', display: 'flex', alignItems: 'center', gap: 14}}>
              <div style={{width: 18, height: 18, borderRadius: 99, background: C.db}} />
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 34, color: C.text, whiteSpace: 'nowrap'}}>{r.text}</div>
            </Card>
          </div>
        ))}
      </div>
    </PanelScene>
  );
};

export const Recap: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('11');
  const b = clipEnd('11');
  const cols = [
    {tech: 'Cue', analog: 'The smell', c: C.front, at: a + 0.05},
    {tech: 'Routine', analog: 'Walk in and buy', c: C.back, at: T('11', 'course') - 0.1},
    {tech: 'Reward', analog: 'The warm bite', c: C.db, at: T('11', 'basic') - 0.1},
  ];
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div style={{position: 'absolute', left: 60, top: 40, width: 960, display: 'flex', gap: 24, justifyContent: 'center'}}>
        {cols.map((c) => (
          <div key={c.tech} style={popStyle(f, c.at)}>
            <Card
              accent={c.c}
              style={{width: 290, height: 400, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 16}}
            >
              <Bread size={90} steam={false} />
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 44, color: c.c}}>{c.tech}</div>
              <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 28, color: C.muted, textAlign: 'center', padding: '0 12px'}}>{c.analog}</div>
            </Card>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 0, top: 455, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, T('11', 'loop') - 0.1)}}>
        <Chip label="the habit loop" color={C.yellow} size={30} />
      </div>
    </PanelScene>
  );
};
