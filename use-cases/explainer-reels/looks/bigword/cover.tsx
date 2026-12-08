import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ACCENT_LIGHT, C, FONT, LABEL} from '../lib';
import {StickerIcon} from '../cover-kit';
import type {Cover} from '../parts';
import {Badge, Card, Chip, Em} from '../ui';

/** Big Word's cover: the photo, the title above the head with its last line in the accent, and an optional sticker under the face. */
export const cover: Cover = ({spec}) => {
  // no tilts; the last line of the title is the key line, in the accent
  const title = (
    <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
      {spec.big && <Badge size={170}>{spec.big}</Badge>}
      <div
        style={{
          fontFamily: FONT,
          fontWeight: 800,
          fontSize: 118,
          lineHeight: 1,
          letterSpacing: -5,
          color: C.white,
          textShadow: '0 6px 24px rgba(0,0,0,0.7)',
          textAlign: spec.big ? 'left' : 'center',
        }}
      >
        {spec.title.map((l, i) => (
          <div key={i} style={i > 0 && i === spec.title.length - 1 ? {color: ACCENT_LIGHT} : undefined}>
            {l}
          </div>
        ))}
      </div>
    </div>
  );
  const chip = spec.chip && (
    <div style={{marginTop: 22}}>
      <Chip label={spec.chip} color={C.yellow} size={44} />
    </div>
  );
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <Img src={staticFile(`cands/${spec.img}.jpg`)} style={{width: 1080, height: 1920, objectFit: 'cover'}} />
      {/* the bottom shade is only for the sticker's sake: without one it would just darken the mouth and chin */}
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(8,10,16,0.55) 0%, rgba(8,10,16,0) 28%${spec.stickerMain ? ', rgba(8,10,16,0) 62%, rgba(8,10,16,0.7) 100%' : ''})`,
        }}
      />
      <div style={{position: 'absolute', top: 150, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {title}
        {chip}
      </div>
      {spec.stickerMain && (
        <div style={{position: 'absolute', top: 1360, width: 1080, display: 'flex', justifyContent: 'center'}}>
          <Card accent={C.yellow} style={{display: 'flex', alignItems: 'center', gap: 18, padding: '18px 40px 18px 24px'}}>
            {spec.stickerIcon && <StickerIcon name={spec.stickerIcon} />}
            <div>
              {spec.stickerTop && (
                <div style={{fontFamily: LABEL, fontWeight: 800, fontSize: 32, color: C.muted, letterSpacing: 3, textTransform: 'uppercase'}}>
                  {spec.stickerTop}
                </div>
              )}
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 70, color: C.text, lineHeight: 1.1}}>
                <Em>{spec.stickerMain}</Em>
              </div>
              {spec.stickerSub && <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 42, color: C.text}}>{spec.stickerSub}</div>}
            </div>
          </Card>
        </div>
      )}
    </AbsoluteFill>
  );
};
