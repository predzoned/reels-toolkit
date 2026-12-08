import {AbsoluteFill} from 'remotion';
import {C, FONT, NOTE, pop} from '../lib';
import {BRAND} from '../choices';
import {AvatarID} from '../cover-kit';
import type {EndCard} from '../parts';
import {Chip, popStyle, stageStyle} from '../ui';

/** Big Word's end card: the photo in a circle, the name, what the creator does, and the hashtag. */
export const endCard: EndCard = ({spec, f, at}) => (
  <AbsoluteFill style={stageStyle}>
    <div style={{position: 'absolute', left: (1080 - 460) / 2, top: 330, transform: `scale(${pop(f, at + 0.1, 12, 160)})`}}>
      <AvatarID spec={spec} size={460} />
    </div>
    <div style={{position: 'absolute', top: 830, width: 1080, textAlign: 'center', ...popStyle(f, at + 0.3)}}>
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 84, color: C.text, letterSpacing: -3.5}}>{BRAND.name}</div>
      <div style={{fontFamily: NOTE, fontWeight: 700, fontSize: 36, color: C.muted, marginTop: 8}}>{BRAND.byline}</div>
    </div>
    <div style={{position: 'absolute', top: 1040, width: 1080, display: 'flex', justifyContent: 'center', ...popStyle(f, at + 0.55)}}>
      <Chip label={BRAND.hashtag} color={C.yellow} size={48} />
    </div>
  </AbsoluteFill>
);
