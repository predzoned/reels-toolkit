/**
 * What `app.py check-look` measures of an explainer look: its captions in every place they can be, the cover, the end card and
 * the graphics. How it is measured: look-kit.tsx.
 */
import type React from 'react';
import {C, DATA, corner} from './lib';
import {type Case, Measure, type Rect, say} from './look-kit';
import type {CaptionPlace, Captions as CaptionsPart} from './parts';
import {captions} from './look/captions';
import type {Layout, Window} from './layout-kit';
import {layout} from './look/layout';
import {CoverArt, EndCardStill} from './Extras';
import {LIST_CAPTIONS, LIST_CAPTIONS_ME} from './list';
import {BRAND, type AvatarSpec, type CoverSpec} from './choices';
import {Badge, Card, Chip, Em, HeadBlock, Label, Num, Title} from './ui';
import avatar from './avatar.json';

const {letters, Caption: LookCaption}: CaptionsPart = captions;
const LAYOUT: Layout = layout;

const SHORT = ['One small change', 'everything easier.', 'AI', 'responsibilities naman,'];
const LONG = ['This is one long line', 'with a few more words in it now'].filter((t) => t.length <= letters);

const HEAD = (DATA as any).head ?? {hair: 545, chin: 1073};
/** The face on the screen: from under the fringe to the chin, where no text may be. */
const faceIn = (w: Window, hair = 0.25): Rect => {
  const o = LAYOUT.zoomOrigin;
  const h = HEAD.chin - HEAD.hair;
  const y = (v: number) => w.top + o + (v - o) * w.scale + w.shift;
  const x = (v: number) => 540 + (v - 540) * w.scale + w.shiftX;
  return {x0: x(540 - h * 0.26), x1: x(540 + h * 0.26), y0: y(HEAD.hair + h * hair), y1: y(HEAD.chin)};
};
const FULL = LAYOUT.video({below: 0, above: 0});
const CAPTION_AREA: Rect = {x0: 30, x1: 1050, y0: 60, y1: 1640};

const places: [string, CaptionPlace, Rect | undefined][] = [
  ['full face', LAYOUT.captions({below: 0, above: 0}), faceIn(FULL)],
  ['a panel below', LAYOUT.captions({below: 1, above: 0}), faceIn(LAYOUT.video({below: 1, above: 0}))],
  ['a panel above', LAYOUT.captions({below: 0, above: 1}), faceIn(LAYOUT.video({below: 0, above: 1}))],
  ['a full-screen list', LIST_CAPTIONS, undefined],
  ['a list with the creator in the corner', LIST_CAPTIONS_ME, undefined],
];

const COVER: CoverSpec = {img: 'person', big: '3', title: ['Easy', 'steps'], chip: 'to start today'};
const COVER_AREA: Rect = {x0: 20, x1: 1060, y0: 60, y1: 1700};
const onCover = {
  x0: 540 - (HEAD.chin - HEAD.hair) * 0.26,
  x1: 540 + (HEAD.chin - HEAD.hair) * 0.26,
  y0: HEAD.hair + (HEAD.chin - HEAD.hair) * 0.25,
  y1: HEAD.chin,
};

const CASES: Case[] = [
  ...places.flatMap(([where, place, face]) =>
    [...SHORT, ...LONG].map((text) => ({
      name: `the caption "${text}" with ${where}`,
      words: text.split(' '),
      area: CAPTION_AREA,
      face,
      node: <LookCaption cap={say(text)} place={place} keywords={{}} big={{}} />,
    })),
  ),
  {name: 'the cover', words: ['3', 'Easy', 'steps', 'to', 'start', 'today'], area: COVER_AREA, face: onCover, node: <CoverArt spec={COVER} />},
  {
    name: 'a cover without a number',
    words: ['Save', 'money', 'today'],
    area: COVER_AREA,
    face: onCover,
    node: <CoverArt spec={{img: 'person', title: ['Save', 'money', 'today']}} />,
  },
  {
    name: 'a cover with a sticker',
    words: ['Easy', 'steps', 'Watch', 'Sunday', 'reset'],
    area: COVER_AREA,
    face: onCover,
    node: <CoverArt spec={{img: 'person', title: ['Easy', 'steps'], stickerTop: 'Watch', stickerMain: 'Sunday reset', stickerIcon: 'notebook'}} />,
  },
  {
    name: 'the end card',
    words: [...BRAND.name.split(' '), ...BRAND.byline.split(' '), BRAND.hashtag],
    area: {x0: 30, x1: 1050, y0: 100, y1: 1640},
    node: <EndCardStill spec={avatar as AvatarSpec} />,
  },
  {
    name: 'the graphics',
    words: ['Headline', 'chip', 'tag', '7', 'title', 'label', 'keyword', '3'],
    area: {x0: 30, x1: 1050, y0: 0, y1: 1640},
    node: (
      <div
        style={{
          position: 'absolute',
          left: 80,
          top: 140,
          width: 880,
          display: 'flex',
          flexDirection: 'column',
          gap: 24,
          borderRadius: corner(24),
          color: C.text,
        }}
      >
        <HeadBlock style={{fontSize: 90}}>Headline</HeadBlock>
        <div>
          <Chip label="chip" /> <Chip glass label="tag" />
        </div>
        <Card accent={C.front} style={{padding: 30}}>
          <Num n={7} /> <Title>title</Title> <Label>label</Label>{' '}
          <Title size={40}>
            <Em>keyword</Em>
          </Title>
        </Card>
        <Badge>3</Badge>
      </div>
    ),
  },
];

export const LookCheck: React.FC = () => <Measure cases={CASES} />;
