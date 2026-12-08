import type React from 'react';
import {C} from './lib';

type P = {size?: number; t?: number; style?: React.CSSProperties};

export const Bowl: React.FC<P & {color?: string; steam?: boolean}> = ({size = 120, t = 0, color = C.back, steam = true, style}) => (
  <svg width={size} height={size} viewBox="0 0 120 120" style={style}>
    {steam &&
      [0, 1, 2].map((i) => (
        <path
          key={i}
          d={`M${42 + i * 18} 46 q -8 -10 0 -20 q 8 -10 0 -20`}
          stroke="#ffffff"
          strokeOpacity={0.55 - 0.15 * Math.sin(t * 4 + i)}
          strokeWidth={5}
          fill="none"
          strokeLinecap="round"
          transform={`translate(0 ${-4 * Math.sin(t * 3 + i * 1.7)})`}
        />
      ))}
    <ellipse cx="60" cy="62" rx="44" ry="10" fill={color} />
    <path d="M14 62 h92 a46 40 0 0 1 -92 0z" fill="#F4F1EA" />
    <path d="M14 62 h92 a46 40 0 0 1 -92 0z" fill="none" stroke="#D9D2C3" strokeWidth={3} />
    <rect x="44" y="100" width="32" height="7" rx="3" fill="#D9D2C3" />
  </svg>
);

export const Pot: React.FC<P & {flame?: number}> = ({size = 160, t = 0, style}) => (
  <svg width={size} height={size} viewBox="0 0 160 160" style={style}>
    {[0, 1, 2].map((i) => (
      <path
        key={i}
        d={`M${55 + i * 25} 40 q -10 -12 0 -24 q 10 -12 0 -24`}
        stroke="#fff"
        strokeOpacity={0.5 + 0.2 * Math.sin(t * 5 + i)}
        strokeWidth={6}
        fill="none"
        strokeLinecap="round"
        transform={`translate(0 ${-5 * Math.sin(t * 3 + i)})`}
      />
    ))}
    <rect x="22" y="52" width="116" height="12" rx="6" fill="#5A6275" />
    <rect x="70" y="42" width="20" height="12" rx="5" fill="#5A6275" />
    <path d="M28 64 h104 v40 a18 18 0 0 1 -18 18 h-68 a18 18 0 0 1 -18 -18z" fill="#8C95A8" />
    <rect x="10" y="74" width="22" height="10" rx="5" fill="#5A6275" />
    <rect x="128" y="74" width="22" height="10" rx="5" fill="#5A6275" />
    <rect x="20" y="126" width="120" height="10" rx="5" fill="#2B3142" />
    {[0, 1, 2, 3].map((i) => (
      <path
        key={i}
        d={`M${44 + i * 24} 150 q -8 -10 0 -${16 + 6 * Math.abs(Math.sin(t * 9 + i * 2))} q 8 10 0 ${16 + 6 * Math.abs(Math.sin(t * 9 + i * 2))}`}
        fill={i % 2 ? C.yellow : C.back}
      />
    ))}
  </svg>
);

export const Notebook: React.FC<P> = ({size = 160, style}) => (
  <svg width={size} height={size} viewBox="0 0 160 160" style={style}>
    <rect x="26" y="14" width="110" height="136" rx="10" fill="#FFF6DA" />
    <rect x="26" y="14" width="18" height="136" rx="6" fill={C.yellow} />
    {[40, 62, 84, 106, 128].map((y) => (
      <line key={y} x1="54" x2="124" y1={y} y2={y} stroke="#C9BFA2" strokeWidth={4} strokeLinecap="round" />
    ))}
  </svg>
);

export const Shelf: React.FC<P> = ({size = 160, style}) => (
  <svg width={size} height={size} viewBox="0 0 160 160" style={style}>
    <rect x="14" y="20" width="8" height="130" fill="#7A5A3A" />
    <rect x="138" y="20" width="8" height="130" fill="#7A5A3A" />
    {[64, 108, 146].map((y) => (
      <rect key={y} x="14" y={y} width="132" height="8" fill="#9B7650" />
    ))}
    <rect x="28" y="34" width="34" height="30" rx="3" fill="#E0A458" />
    <rect x="68" y="40" width="26" height="24" rx="3" fill="#C98B3F" />
    <rect x="100" y="30" width="34" height="34" rx="3" fill="#E0A458" />
    <path d="M30 108 q 0 -34 18 -34 q 18 0 18 34z" fill="#EDE3CF" />
    <path d="M74 108 q 0 -28 15 -28 q 15 0 15 28z" fill="#EDE3CF" />
    <rect x="110" y="80" width="24" height="28" rx="4" fill={C.db} />
    <rect x="30" y="118" width="40" height="28" rx="3" fill="#C98B3F" />
    <rect x="80" y="122" width="52" height="24" rx="3" fill="#E0A458" />
  </svg>
);

export const Gear: React.FC<P & {color?: string; rot?: number}> = ({size = 120, color = C.back, rot = 0, style}) => {
  const teeth = 8;
  return (
    <svg width={size} height={size} viewBox="0 0 120 120" style={style}>
      <g transform={`rotate(${rot} 60 60)`}>
        {Array.from({length: teeth}).map((_, i) => (
          <rect key={i} x="52" y="4" width="16" height="22" rx="4" fill={color} transform={`rotate(${(360 / teeth) * i} 60 60)`} />
        ))}
        <circle cx="60" cy="60" r="38" fill={color} />
        <circle cx="60" cy="60" r="15" fill={C.panel} />
      </g>
    </svg>
  );
};

export const Cylinder: React.FC<P & {color?: string; fill?: number}> = ({size = 150, color = C.db, fill = 1, style}) => (
  <svg width={size} height={size} viewBox="0 0 150 150" style={style}>
    {[0, 1, 2].map((i) => (
      <g key={i} opacity={fill > i / 3 ? 1 : 0.25}>
        <path d={`M20 ${30 + i * 36} v30 a55 14 0 0 0 110 0 v-30`} fill={color} opacity={0.85 - i * 0.12} />
        <ellipse cx="75" cy={30 + i * 36} rx="55" ry="14" fill={color} />
        <ellipse cx="75" cy={30 + i * 36} rx="55" ry="14" fill="#fff" opacity={0.18} />
      </g>
    ))}
  </svg>
);

export const BugIcon: React.FC<P & {color?: string}> = ({size = 70, color = C.red, style}) => (
  <svg width={size} height={size} viewBox="0 0 70 70" style={style}>
    {[-1, 1].map((s) =>
      [22, 34, 46].map((y) => (
        <line key={`${s}${y}`} x1={35} y1={y} x2={35 + s * 26} y2={y - 6 + (y - 34) * 0.3} stroke={color} strokeWidth={5} strokeLinecap="round" />
      )),
    )}
    <ellipse cx="35" cy="38" rx="15" ry="20" fill={color} />
    <circle cx="35" cy="16" r="9" fill={color} />
    <line x1="35" y1="22" x2="35" y2="56" stroke={C.panel} strokeWidth={3} />
  </svg>
);

export const Check: React.FC<P & {color?: string}> = ({size = 80, color = C.db, style}) => (
  <svg width={size} height={size} viewBox="0 0 80 80" style={style}>
    <circle cx="40" cy="40" r="36" fill={color} />
    <path d="M22 41 l12 12 l24 -26" stroke="#fff" strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const Cross: React.FC<P & {color?: string}> = ({size = 80, color = C.red, style}) => (
  <svg width={size} height={size} viewBox="0 0 80 80" style={style}>
    <circle cx="40" cy="40" r="36" fill={color} />
    <path d="M26 26 l28 28 M54 26 l-28 28" stroke="#fff" strokeWidth={9} strokeLinecap="round" />
  </svg>
);

export const Arrow: React.FC<P & {color?: string; w?: number}> = ({w = 90, color = '#fff', style}) => (
  <svg width={w} height={40} viewBox={`0 0 ${w} 40`} style={style}>
    <path
      d={`M4 20 H${w - 14} M${w - 26} 8 L${w - 8} 20 L${w - 26} 32`}
      stroke={color}
      strokeWidth={7}
      fill="none"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </svg>
);

export const Bulb: React.FC<P & {glow?: number}> = ({size = 90, glow = 1, style}) => (
  <svg width={size} height={size} viewBox="0 0 90 90" style={style}>
    {Array.from({length: 8}).map((_, i) => (
      <line
        key={i}
        x1="45"
        y1="6"
        x2="45"
        y2="0"
        stroke={C.yellow}
        strokeWidth={5}
        strokeLinecap="round"
        opacity={glow}
        transform={`rotate(${i * 45 - 90} 45 40) translate(0 ${-4})`}
      />
    ))}
    <circle cx="45" cy="38" r="22" fill={C.yellow} />
    <rect x="35" y="56" width="20" height="14" rx="3" fill="#E9E2CF" />
    <rect x="38" y="72" width="14" height="5" rx="2" fill="#B8B0A0" />
  </svg>
);

export const Comment: React.FC<P & {color?: string}> = ({size = 90, color = C.yellow, style}) => (
  <svg width={size} height={size} viewBox="0 0 90 90" style={style}>
    <path d="M12 16 h66 a8 8 0 0 1 8 8 v36 a8 8 0 0 1 -8 8 h-38 l-18 14 v-14 h-10 a8 8 0 0 1 -8 -8 v-36 a8 8 0 0 1 8 -8z" fill={color} />
    {[30, 45, 60].map((x) => (
      <circle key={x} cx={x} cy="42" r="5" fill={C.ink} />
    ))}
  </svg>
);

export const Magnifier: React.FC<P> = ({size = 90, style}) => (
  <svg width={size} height={size} viewBox="0 0 90 90" style={style}>
    <circle cx="38" cy="38" r="24" fill="none" stroke="#fff" strokeWidth={9} />
    <line x1="56" y1="56" x2="80" y2="80" stroke="#fff" strokeWidth={11} strokeLinecap="round" />
  </svg>
);

export const Sparkle: React.FC<P & {color?: string}> = ({size = 50, color = C.yellow, style}) => (
  <svg width={size} height={size} viewBox="0 0 50 50" style={style}>
    <path d="M25 2 C27 18 32 23 48 25 C32 27 27 32 25 48 C23 32 18 27 2 25 C18 23 23 18 25 2z" fill={color} />
  </svg>
);

export const Monitor: React.FC<P> = ({size = 120, style}) => (
  <svg width={size} height={size} viewBox="0 0 120 120" style={style}>
    <rect x="8" y="16" width="104" height="70" rx="8" fill="#2B3142" stroke="#4A5470" strokeWidth={4} />
    <rect x="18" y="26" width="40" height="8" rx="4" fill={C.front} />
    <rect x="18" y="42" width="84" height="6" rx="3" fill="#4A5470" />
    <rect x="18" y="54" width="64" height="6" rx="3" fill="#4A5470" />
    <rect x="18" y="66" width="30" height="10" rx="5" fill={C.back} />
    <rect x="50" y="88" width="20" height="14" fill="#4A5470" />
    <rect x="32" y="100" width="56" height="8" rx="4" fill="#4A5470" />
  </svg>
);

export const Bread: React.FC<P & {steam?: boolean}> = ({size = 120, t = 0, steam = true, style}) => (
  <svg width={size} height={size} viewBox="0 0 120 120" style={style}>
    {steam &&
      [0, 1, 2].map((i) => (
        <path
          key={i}
          d={`M${40 + i * 20} 34 q -7 -9 0 -18 q 7 -9 0 -18`}
          stroke="#fff"
          strokeOpacity={0.55 - 0.15 * Math.sin(t * 4 + i)}
          strokeWidth={5}
          fill="none"
          strokeLinecap="round"
          transform={`translate(0 ${-4 * Math.sin(t * 3 + i * 1.7)})`}
        />
      ))}
    <path d="M12 80 q0 -42 48 -42 q48 0 48 42 v12 a8 8 0 0 1 -8 8 h-80 a8 8 0 0 1 -8 -8z" fill="#E0A458" />
    <path d="M12 80 q0 -42 48 -42 q48 0 48 42" fill="none" stroke="#C98B3F" strokeWidth={4} />
    {[30, 54, 78].map((x) => (
      <path key={x} d={`M${x} 56 l12 16`} stroke="#B9783A" strokeWidth={6} strokeLinecap="round" />
    ))}
  </svg>
);

/* Line icons: one stroke in `color`, for circles, chips and cards. */
const stroke = (color: string) => ({fill: 'none', stroke: color, strokeWidth: 5, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const});

export const Doc: React.FC<P & {color?: string}> = ({size = 60, color = C.text, style}) => (
  <svg width={size} height={size} viewBox="0 0 60 60" style={style}>
    <path d="M14 6 h22 l12 12 v36 h-34z M36 6 v12 h12 M22 30 h18 M22 41 h12" {...stroke(color)} />
  </svg>
);

export const Camera: React.FC<P & {color?: string}> = ({size = 60, color = C.text, style}) => (
  <svg width={size} height={size} viewBox="0 0 60 60" style={style}>
    <path d="M8 16 h30 v28 h-30z M38 27 l14 -8 v22 l-14 -8" {...stroke(color)} />
  </svg>
);

export const Scissors: React.FC<P & {color?: string}> = ({size = 60, color = C.text, style}) => (
  <svg width={size} height={size} viewBox="0 0 60 60" style={style}>
    <circle cx="15" cy="17" r="7" {...stroke(color)} />
    <circle cx="15" cy="43" r="7" {...stroke(color)} />
    <path d="M21 21 L52 44 M21 39 L52 16" {...stroke(color)} />
  </svg>
);

export const LinkIcon: React.FC<P & {color?: string}> = ({size = 60, color = C.text, style}) => (
  <svg width={size} height={size} viewBox="0 0 60 60" style={style}>
    <path d="M26 34 a11 11 0 0 0 16 0 l8 -8 a11 11 0 0 0 -16 -16 l-4 4 M34 26 a11 11 0 0 0 -16 0 l-8 8 a11 11 0 0 0 16 16 l4 -4" {...stroke(color)} />
  </svg>
);

/** A seat, `size` wide. */
export const Seat: React.FC<P & {color?: string}> = ({size = 62, color = C.text, style}) => (
  <svg width={size} height={(size * 46) / 62} viewBox="0 0 62 46" style={style}>
    <path d="M14 26 V10 a7 7 0 0 1 7 -7 h20 a7 7 0 0 1 7 7 v16 M6 20 v20 h50 v-20" {...stroke(color)} />
  </svg>
);
