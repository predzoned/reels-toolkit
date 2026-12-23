import {AbsoluteFill, Img, staticFile} from 'remotion';
import {AppIcon} from '../AppIcon';
import {StickerIcon} from '../cover-kit';
import {C, FONT, LABEL, LETTER_WIDTH, NOTE} from '../lib';
import type {Cover} from '../parts';
import {APP} from '../promo';
import {Badge, Card, Chip, Em, HeadBlock, Title} from '../ui';

/**
 * An ad's cover: the photo, the hook above the head with its last line in the accent, and a card with the app under the face.
 * The card shows the app's name and what it does, or the sticker's own lines when the spec has them.
 */
export const cover: Cover = ({spec}) => {
  const longest = Math.max(...spec.title.map((l) => l.length));
  const size = Math.min(124, (spec.big ? 650 : 880) / (longest * 0.6 * LETTER_WIDTH));
  const main = spec.stickerMain ?? APP.name;
  const sub = spec.stickerMain ? spec.stickerSub : APP.line;
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <Img src={staticFile(`cands/${spec.img}.jpg`)} style={{width: 1080, height: 1920, objectFit: 'cover'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,10,16,0.6) 0%, rgba(8,10,16,0) 28%, rgba(8,10,16,0) 64%, rgba(8,10,16,0.6) 100%)'}} />
      <div style={{position: 'absolute', top: 150, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 24}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
          {spec.big && <Badge size={170}>{spec.big}</Badge>}
          <HeadBlock
            style={{fontFamily: FONT, fontWeight: 800, fontSize: size, lineHeight: 1.04, whiteSpace: 'nowrap', textAlign: spec.big ? 'left' : 'center'}}
          >
            {spec.title.map((l, i) => (
              <div key={i}>{i > 0 && i === spec.title.length - 1 ? <Em>{l}</Em> : l}</div>
            ))}
          </HeadBlock>
        </div>
        {spec.chip && <Chip label={spec.chip} size={44} />}
      </div>
      <div style={{position: 'absolute', top: 1340, width: 1080, display: 'flex', justifyContent: 'center'}}>
        <Card style={{display: 'flex', alignItems: 'center', gap: 32, padding: '28px 48px 28px 30px'}}>
          {spec.stickerIcon ? <StickerIcon name={spec.stickerIcon} /> : <AppIcon size={160} />}
          <div>
            {spec.stickerTop && <div style={{fontFamily: LABEL, fontWeight: 700, fontSize: 32, color: C.muted}}>{spec.stickerTop}</div>}
            <Title size={Math.min(84, 600 / (main.length * 0.6 * LETTER_WIDTH))}>{main}</Title>
            {sub && (
              <div
                style={{
                  fontFamily: NOTE,
                  fontWeight: 600,
                  fontSize: Math.min(38, 610 / (sub.length * 0.56 * LETTER_WIDTH)),
                  color: C.muted,
                  marginTop: 12,
                  whiteSpace: 'nowrap',
                }}
              >
                {sub}
              </div>
            )}
          </div>
        </Card>
      </div>
    </AbsoluteFill>
  );
};
