import type React from 'react';
import {useCurrentFrame, Easing} from 'remotion';
import {C, FONT, HAND, F, FPS, T, DATA, clipStart, clipEnd, corner, pop, ramp, mix, norm, textOn} from './lib';
import {Chip, Em, HeadBlock, popStyle, Card} from './ui';
import {PanelScene} from './layout';
import {CleanList} from './list';
import {LISTS, FX} from './plan';
import {Bread, Check, Cross, Bulb, Comment, Sparkle, Notebook, Pot} from './Icons';

/* ---------------- 12 STORY (full face): a "when" tag, a video effect for the old way, "???" for confusion, a flat drawing for the mistake ---------------- */
/** The plan as a small flat card: three lines that get crossed out when it breaks. Nothing shakes, and the video stays as filmed. */
const PlanCard: React.FC<{f: number; breakAt: number}> = ({f, breakAt}) => (
  <Card style={{width: 340, padding: '26px 30px', display: 'flex', flexDirection: 'column', gap: 20, border: `3px solid ${f >= F(breakAt) ? C.red : C.line}`}}>
    {[C.front, C.back, C.db].map((c, i) => {
      const w = [200, 150, 180][i];
      const cut = ramp(f, breakAt + i * 0.08, breakAt + 0.3 + i * 0.08, Easing.out(Easing.cubic));
      return (
        <div key={i} style={{position: 'relative', display: 'flex', alignItems: 'center', gap: 16, height: 22}}>
          <div style={{width: 22, height: 22, borderRadius: 99, background: c, opacity: 1 - 0.6 * cut}} />
          <div style={{height: 12, width: w, borderRadius: 6, background: C.muted, opacity: 0.5 - 0.25 * cut}} />
          <div style={{position: 'absolute', left: -8, top: 9, height: 4, width: (w + 54) * cut, borderRadius: 2, background: C.red}} />
        </div>
      );
    })}
  </Card>
);

export const Story: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('12');
  const b = LISTS[0][0]; // the drawing stays until the mistakes list fills the screen
  if (f < F(a) - 2 || f > F(b) + 2) return null;
  const tWhen = T('12', 'first') - 0.1;
  const whenOut = ramp(f, FX.oldWay[0] - 0.35, FX.oldWay[0] - 0.1); // gone before the video effect: its word needs the room above the head
  const tQ = T('12', 'idea') - 0.1;
  const tPlan = T('12', 'so');
  const qOut = ramp(f, tPlan - 0.25, tPlan);
  const tBreak = T('12', 'broke') - 0.05;
  return (
    <>
      <div style={{position: 'absolute', top: 130, width: 1080, display: 'flex', justifyContent: 'center', opacity: 1 - whenOut}}>
        <div style={popStyle(f, tWhen)}>
          <Chip label="Year 1" glass color={C.yellow} size={40} />
        </div>
      </div>
      {/* FX.oldWay ("I tried to change everything at once"): nothing here. effects.json puts the crossed-out word above the head. */}
      {f >= F(tQ) - 1 && f <= F(tPlan) + 1 && (
        <HeadBlock style={{position: 'absolute', top: 110, width: 1080, display: 'flex', justifyContent: 'center', gap: 18, opacity: 1 - qOut}}>
          {[0, 1, 2].map((i) => (
            <div key={i} style={{fontFamily: FONT, fontWeight: 800, fontSize: 120, lineHeight: 1.1, ...popStyle(f, tQ + i * 0.12)}}>
              <Em>?</Em>
            </div>
          ))}
        </HeadBlock>
      )}
      {f >= F(tPlan) - 1 && (
        <div style={{position: 'absolute', top: 104, width: 1080, display: 'flex', justifyContent: 'center', opacity: 1 - ramp(f, b - 0.2, b)}}>
          <div style={popStyle(f, tPlan + 0.05)}>
            <PlanCard f={f} breakAt={tBreak} />
          </div>
        </div>
      )}
    </>
  );
};

/* ---------------- 13 WHAT WENT WRONG (full screen): a clean list, each line numbered in the color of the part it belongs to ---------------- */
export const Mistakes: React.FC = () => {
  const f = useCurrentFrame();
  const [a, b] = LISTS[0]; // the same window moves the captions under the list (listPlace in Reel.tsx)
  const items = [
    {w: 'wrong', text: 'Wrong time', color: C.front},
    {w: 'gym', text: 'Gym too far', color: C.back},
    {w: 'clear', text: 'No clear first step', color: C.back},
    {w: 'reward', text: 'No reward', color: C.db},
  ];
  // four lines is the most that fits above the captions and the corner video, so no title and no small lines here
  return <CleanList f={f} a={a} b={b} items={items.map((it) => ({at: T('13', it.w) - 0.08, text: it.text, color: it.color}))} />;
};

/* ---------------- 14 THE FIX (split): a term card + a list that a highlight steps through, line by line ---------------- */
export const Testing: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('14');
  const b = clipEnd('14');
  const tTitle = T('14', 'testing') - 0.1;
  const tStep = T('14', 'went');
  const tEnd = T('14', 'day', 0, 'e');
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const step = Math.floor(Math.max(0, (f - F(tStep)) / F(0.5)));
  const active = f >= F(tStep) && f <= F(tEnd) + 10 ? Math.min(step, days.length - 1) : -1;
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, textAlign: 'center', ...popStyle(f, tTitle)}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 64, color: C.text, lineHeight: 1.05, letterSpacing: '-0.03em'}}>
          <Em>Test + tweak</Em>
        </div>
        <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.muted, marginTop: 6}}>watch what happens each day</div>
      </div>
      <div style={{position: 'absolute', left: 150, top: 130, ...popStyle(f, T('14', 'plan') - 0.4)}}>
        <Card style={{width: 780, padding: '20px 26px', background: C.panel}}>
          {days.map((d, i) => (
            <div
              key={d}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 16,
                height: 44,
                padding: '0 12px',
                borderRadius: corner(10),
                background: i === active ? `${C.yellow}2E` : 'transparent',
                border: i === active ? `3px solid ${C.yellow}` : '3px solid transparent',
              }}
            >
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 24, color: C.muted, width: 70}}>{d}</div>
              <div style={{height: 12, width: `${[40, 55, 30, 62, 48, 36][i]}%`, background: [C.front, C.back, C.db][i % 3], borderRadius: 6}} />
              {i < active && <Check size={30} color={C.db} />}
            </div>
          ))}
        </Card>
      </div>
      <div style={{position: 'absolute', left: 660, top: 448, ...popStyle(f, T('14', 'step') - 0.05)}}>
        <Chip label="step by step" color={C.yellow} size={30} />
      </div>
    </PanelScene>
  );
};

/* ---------------- 15a KEY TAKEAWAY (full face, darkened): the sentence word by word, captions hidden ---------------- */
const QUOTE_FROM = 'you';
const QUOTE_TO = 'once';
const QUOTE_HI = ['fix', 'once.'];

export const Quote: React.FC = () => {
  const f = useCurrentFrame();
  const a = T('15', 'my') - 0.1;
  const b = T('15', QUOTE_TO, 0, 'e') + 0.3;
  if (f < F(a) - 2 || f > F(b) + 2) return null;
  const out = ramp(f, b - 0.25, b);
  const w15 = DATA.words.filter((w: any) => w.clip === '15');
  const i0 = w15.findIndex((w: any) => norm(w.text) === QUOTE_FROM);
  const i1 = w15.findIndex((w: any) => norm(w.text) === QUOTE_TO);
  const qw = w15.slice(i0, i1 + 1);
  return (
    <div style={{opacity: 1 - out}}>
      <div style={{position: 'absolute', top: 1060, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, a + 0.05)}}>
        <Chip label="My key takeaway" color={C.yellow} size={36} icon={<Sparkle size={34} color={C.onAccent} />} />
      </div>
      {/* HeadBlock: white words with the look's soft shadow, key words in the accent (Em) */}
      <HeadBlock style={{position: 'absolute', top: 1170, left: 70, width: 940, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 22px'}}>
        {qw.map((w: any, i: number) => {
          const p = pop(f, w.s - 0.04, 11, 240);
          const word = i === 0 ? w.text.charAt(0).toUpperCase() + w.text.slice(1) : w.text;
          return (
            <span
              key={i}
              style={{
                fontFamily: FONT,
                fontWeight: 800,
                fontSize: 100,
                lineHeight: 1.12,
                opacity: Math.min(1, p * 2),
                transform: `translateY(${(1 - p) * 40}px) scale(${0.7 + 0.3 * p})`,
                display: 'inline-block',
              }}
            >
              {QUOTE_HI.includes(w.text.toLowerCase()) ? <Em>{word}</Em> : word}
            </span>
          );
        })}
      </HeadBlock>
    </div>
  );
};

/* ---------------- 15b APPLY IT (split): each part has its own job; right place vs wrong place ---------------- */
export const Lanes: React.FC = () => {
  const f = useCurrentFrame();
  const a = T('15', 'each') - 0.1;
  const b = clipEnd('15');
  const t = f / FPS;
  const tIn = T('15', 'could') - 0.1; // boxes replace the lanes once the bakery example starts
  const lanesOut = ramp(f, tIn - 0.2, tIn);
  const tBake = T('15', 'bake') - 0.1;
  const tNo = T('15', 'belong') - 0.1;
  const tKitchen = T('15', 'kitchen') - 0.15;
  const move = ramp(f, tKitchen, tKitchen + 0.6, Easing.inOut(Easing.cubic));
  const parts = [
    {tech: 'Cue', c: C.front},
    {tech: 'Routine', c: C.back},
    {tech: 'Reward', c: C.db},
  ];
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      {/* no title here: the captions already say "each part has its own job", so the cards only show the three parts */}
      <div style={{position: 'absolute', left: 0, top: 130, width: 1080, display: 'flex', justifyContent: 'center', gap: 20, opacity: 1 - lanesOut}}>
        {parts.map((p, i) => (
          <div key={p.tech} style={popStyle(f, a + 0.1 + i * 0.12)}>
            <Card accent={p.c} style={{width: 270, height: 200, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 40, color: p.c}}>{p.tech}</div>
            </Card>
          </div>
        ))}
      </div>
      {f >= F(tIn) - 2 && (
        <div style={{position: 'absolute', left: 90, top: 20, width: 900, height: 460}}>
          {[
            {label: 'Counter', c: C.front, x: 0, icon: <Bread size={70} steam={false} />},
            {label: 'Kitchen', c: C.back, x: 470, icon: null},
          ].map((box, i) => (
            <div key={box.label} style={{position: 'absolute', left: box.x, top: 0, ...popStyle(f, tIn + i * 0.15)}}>
              <Card
                accent={box.c}
                style={{width: 430, height: 440, display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: 22, boxSizing: 'border-box'}}
              >
                <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 40, color: box.c}}>{box.label}</div>
                <div style={{marginTop: 8}}>{box.icon}</div>
              </Card>
            </div>
          ))}
          {f >= F(tBake) - 2 && (
            <div style={{position: 'absolute', left: mix(115, 585, move), top: 150, transform: `scale(${pop(f, tBake, 10, 200)})`}}>
              <Pot size={200} t={t} />
            </div>
          )}
          <div style={{position: 'absolute', left: 310, top: 120, ...popStyle(f, T('15', 'right') - 0.05)}}>
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 90, color: C.label, opacity: 1 - ramp(f, tNo - 0.1, tNo)}}>?</div>
          </div>
          {f >= F(tNo) - 2 && (
            <div style={{position: 'absolute', left: 140, top: 150, transform: `scale(${pop(f, tNo, 8, 240)})`}}>
              <Cross size={150} />
            </div>
          )}
          {f >= F(tKitchen + 0.5) - 2 && (
            <div style={{position: 'absolute', left: 760, top: 40, transform: `scale(${pop(f, tKitchen + 0.5)})`}}>
              <Check size={100} />
            </div>
          )}
        </div>
      )}
    </PanelScene>
  );
};

/* ---------------- 16 PLAN IT (split): the topic, then one question card per part ---------------- */
export const Plan: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('16');
  const b = clipEnd('16');
  const tPlan = T('16', 'decide') - 0.1;
  const introOut = ramp(f, tPlan - 0.2, tPlan);
  const qs = [
    {text: "What's your cue?", part: 'Cue', c: C.front},
    {text: "What's the routine?", part: 'Routine', c: C.back},
    {text: "What's the reward?", part: 'Reward', c: C.db},
  ];
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 60,
          width: 1080,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          gap: 40,
          opacity: 1 - introOut,
        }}
      >
        <div style={{textAlign: 'center', ...popStyle(f, T('16', 'habits') - 0.2)}}>
          <Notebook size={220} />
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 40, color: C.text}}>New habit</div>
        </div>
        <div style={{textAlign: 'center', ...popStyle(f, T('16', 'plan') - 0.1)}}>
          <Bulb size={220} />
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 40, color: C.text, marginTop: 6}}>
            <Em>Plan</Em>
          </div>
        </div>
      </div>
      {f >= F(tPlan) - 2 && (
        <>
          <div style={{position: 'absolute', left: 0, top: 0, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, tPlan)}}>
            <Chip label="Decide each part first" color={C.yellow} size={34} />
          </div>
          <div style={{position: 'absolute', left: 120, top: 100, width: 840, display: 'flex', flexDirection: 'column', gap: 18}}>
            {qs.map((q, i) => (
              <div key={q.part} style={popStyle(f, T('16', 'whats', i) - 0.08)}>
                <Card accent={q.c} style={{height: 108, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 28px'}}>
                  <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 40, color: C.text}}>{q.text}</div>
                  <div
                    style={{
                      fontFamily: FONT,
                      fontWeight: 700,
                      fontSize: 26,
                      color: textOn(q.c),
                      background: q.c,
                      borderRadius: corner(99),
                      padding: '6px 18px 8px',
                    }}
                  >
                    {q.part}
                  </div>
                </Card>
              </div>
            ))}
          </div>
        </>
      )}
    </PanelScene>
  );
};

/* ---------------- 17 FRIENDLY TIP (split): a sheet in the look's own colors where boxes and labels are drawn by hand ---------------- */
const HandBox: React.FC<{w: number; h: number; color: string; progress: number}> = ({w, h, color, progress}) => {
  const d = `M6 10 Q ${w / 2} 2 ${w - 8} 8 Q ${w - 2} ${h / 2} ${w - 6} ${h - 8} Q ${w / 2} ${h - 2} 8 ${h - 6} Q 2 ${h / 2} 6 10`;
  const len = 2 * (w + h) + 40;
  return (
    <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      <path d={d} fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - progress)} />
    </svg>
  );
};

export const Tip: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('17');
  const b = clipEnd('17');
  const tTip = T('17', 'friendly') - 0.1;
  const tDraw = T('17', 'draw');
  const tWrite = T('17', 'write') - 0.05;
  const boxes = [
    {label: 'Cue', c: C.front, w: 'cue'},
    {label: 'Routine', c: C.back, w: 'routine'},
    {label: 'Reward', c: C.db, w: 'reward'},
  ];
  return (
    <PanelScene f={f} a={a} b={b + 0.05}>
      <div
        style={{
          position: 'absolute',
          left: 80,
          top: 66,
          width: 920,
          height: 424,
          boxSizing: 'border-box',
          background: C.card,
          border: `2px solid ${C.line}`,
          borderRadius: corner(24),
          backgroundImage: `repeating-linear-gradient(180deg, transparent 0 46px, ${C.line} 46px 49px)`,
          ...popStyle(f, Math.min(tDraw - 0.3, a + 1.2)),
        }}
      >
        {boxes.map((bx, i) => {
          const at = tDraw + 0.5 + i * 0.45;
          const pr = ramp(f, at, at + 0.7, Easing.inOut(Easing.cubic));
          const tl = T('17', bx.w) - 0.05;
          return (
            <div key={bx.w} style={{position: 'absolute', left: 36 + i * 290, top: 40, width: 260, height: 340}}>
              <HandBox w={260} h={340} color={C.text} progress={pr} />
              <div
                style={{
                  position: 'absolute',
                  top: 16,
                  width: 260,
                  textAlign: 'center',
                  fontFamily: HAND,
                  fontSize: 62,
                  color: bx.c,
                  clipPath: `inset(0 ${100 - ramp(f, tl, tl + 0.4) * 100}% 0 0)`,
                }}
              >
                {bx.label}
              </div>
              {[0, 1, 2].map((k) => {
                const at2 = tWrite + i * 0.35 + k * 0.18;
                return (
                  <svg key={k} width={200} height={30} style={{position: 'absolute', left: 30, top: 130 + k * 62}}>
                    <path
                      d="M4 16 q 15 -14 30 0 t 30 0 t 30 0 t 30 0 t 30 0 t 30 0"
                      fill="none"
                      stroke={C.muted}
                      strokeWidth={5}
                      strokeLinecap="round"
                      strokeDasharray={220}
                      strokeDashoffset={220 * (1 - ramp(f, at2, at2 + 0.35))}
                    />
                  </svg>
                );
              })}
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, tTip)}}>
        <Chip label="Friendly tip" glass size={36} icon={<Bulb size={48} />} />
      </div>
    </PanelScene>
  );
};

/* ---------------- 18 CTA (split) + SIGN-OFF (full face, darkened) ---------------- */
export const CTA: React.FC = () => {
  const f = useCurrentFrame();
  const a = clipStart('18');
  const b = T('18', 'thats') - 0.05;
  const opts = [
    {t: 'Cue', c: C.front},
    {t: 'Routine', c: C.back},
    {t: 'Reward', c: C.db},
  ];
  const tC = T('18', 'comments') - 0.1;
  const tWhich = T('18', 'which') - 0.1;
  return (
    <PanelScene f={f} a={a} b={b}>
      <div style={{position: 'absolute', left: 110, top: 30, ...popStyle(f, a + 0.1)}}>
        <Card accent={C.yellow} style={{width: 860, padding: '26px 32px', boxSizing: 'border-box'}}>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 44, color: C.text, lineHeight: 1.1, letterSpacing: '-0.02em', paddingRight: 120}}>
            Which part is the hardest for you?
          </div>
          <div style={{display: 'flex', flexDirection: 'column', gap: 14, marginTop: 20}}>
            {opts.map((o, i) => (
              <div key={o.t} style={{display: 'flex', alignItems: 'center', gap: 16, ...popStyle(f, tWhich + i * 0.15)}}>
                <div style={{width: 40, height: 40, borderRadius: 99, border: `5px solid ${o.c}`}} />
                <div style={{flex: 1, height: 64, borderRadius: corner(18), background: C.panel, position: 'relative', overflow: 'hidden'}}>
                  <div
                    style={{
                      position: 'absolute',
                      left: 0,
                      top: 0,
                      bottom: 0,
                      width: `${ramp(f, tWhich + 0.3 + i * 0.15, tWhich + 1.2 + i * 0.15) * [62, 48, 70][i]}%`,
                      background: `${o.c}55`,
                    }}
                  />
                  <div style={{position: 'absolute', left: 22, top: 12, fontFamily: FONT, fontWeight: 800, fontSize: 34, color: o.c}}>{o.t}</div>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>
      <div style={{position: 'absolute', left: 820, top: -20, ...popStyle(f, tC)}}>
        <Comment size={130} />
      </div>
    </PanelScene>
  );
};

const MOTTO_FROM = 'small';
const MOTTO_WORDS = 4; // "small steps, big change."

export const SignOff: React.FC = () => {
  const f = useCurrentFrame();
  const a = T('18', MOTTO_FROM) - 0.1;
  const end = DATA.duration;
  if (f < F(a) - 2 || f > F(end) + 2) return null;
  const w18 = DATA.words.filter((w: any) => w.clip === '18');
  const i0 = w18.findIndex((w: any) => norm(w.text) === MOTTO_FROM);
  const line = w18.slice(i0, i0 + MOTTO_WORDS);
  const out = ramp(f, end - 0.15, end + 0.2);
  return (
    <div style={{opacity: 1 - out}}>
      <HeadBlock
        style={{
          position: 'absolute',
          top: 1110,
          left: 60,
          width: 960,
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: '0 26px',
          letterSpacing: 0,
        }}
      >
        {line.map((w: any, i: number) => {
          const p = pop(f, w.s - 0.05, 12, 200);
          return (
            <span
              key={i}
              style={{
                fontFamily: HAND,
                fontSize: 132,
                lineHeight: 1.05,
                opacity: Math.min(1, p * 2),
                transform: `translateY(${(1 - p) * 30}px)`,
                display: 'inline-block',
              }}
            >
              {i < 2 ? w.text : <Em>{w.text}</Em>}
            </span>
          );
        })}
      </HeadBlock>
      <div style={{position: 'absolute', top: 1490, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, T('18', 'see') - 0.08)}}>
        <Chip label="See you!" color={C.yellow} size={56} />
      </div>
    </div>
  );
};
