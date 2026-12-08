/**
 * The options the creator picks from in the preview (Remotion Studio): cover, end card and music.
 * The agent fills COVER_TEXT and the option lists; the creator picks with the drop-downs on the "Reel"
 * composition (the picks are saved in Root.tsx defaultProps).
 */
import brand from './brand.json';

/** Creator profile settings (written from profile/profile.md by prepare_reel.py): name, byline, hashtag, colors ... */
export const BRAND = brand as {name: string; byline: string; hashtag: string; [k: string]: any};

export type CoverSpec = {
  img: string; // file in public/cands/ without .jpg
  big?: string; // big badge in the accent color, e.g. "3" (optional)
  title: string[]; // 1-3 short lines, e.g. ["Main", "parts"]
  chip?: string; // small accent chip under the title
  stickerTop?: string; // small grey label on the bottom sticker
  stickerMain?: string; // big accent word on the sticker
  stickerSub?: string; // line under it
  stickerIcon?: 'bowl' | 'bread' | 'pot' | 'notebook' | 'bulb' | 'sparkle' | 'monitor' | 'gear' | 'comment'; // optional icon on the sticker
  raw?: boolean; // true = creator's uploaded image used as-is, no text
};

/** End-card avatar framed like a 1x1 ID photo. Coordinates are in the source image's pixels. */
export type AvatarSpec = {
  img: string; // file in public/cands/ without .jpg
  imgW: number; // source image width in px (e.g. 1240 for an uncropped full-width frame)
  imgH: number;
  win: number; // square window size shown inside the circle
  left: number; // window left edge
  top: number; // window top edge (leave ~10% of win above the hair)
};

/** Cover text from the hook: the same on every cover option. */
export const COVER_TEXT: Omit<CoverSpec, 'img'> = {
  title: ['Your', 'title'],
};

/** Cover options A to D: a frame picked from the clips (or an image the creator sent; raw: true = no text on it). */
export const COVER_OPTIONS: Record<string, {img: string; raw?: boolean}> = {
  A: {img: 'cover'},
};

/** End-card options 1 to 4, each framed like a 1x1 ID photo (all the hair inside the circle). */
export const AVATAR_OPTIONS: Record<string, AvatarSpec> = {
  '1': {img: 'avatar', imgW: 1240, imgH: 1920, win: 1180, left: 0, top: 205},
};

/** Music options (made by prepare_reel.py). Keys match the drop-down in schema.ts. */
export const MUSIC_OPTIONS: Record<string, string> = {
  'Lo-fi': 'audio/music_lofi.wav',
  'Sunny Startup': 'audio/music_A.wav',
  'Merienda Bounce': 'audio/music_B.wav',
  'Tech Flow': 'audio/music_C.wav',
  'Island Hop': 'audio/music_D.wav',
  'Sari-sari Swing': 'audio/music_E.wav',
  'Fiesta Pop': 'audio/music_F.wav',
  'Soft Pulse': 'audio/music_G.wav',
  'Glass Keys': 'audio/music_H.wav',
  'Night Drive': 'audio/music_I.wav',
  'No music': '', // voice and sound effects only
};

const first = <T>(r: Record<string, T>) => r[Object.keys(r)[0]];
export const coverSpec = (key?: string): CoverSpec => ({...COVER_TEXT, ...(COVER_OPTIONS[key ?? ''] ?? first(COVER_OPTIONS))}) as CoverSpec;
export const avatarSpec = (key?: string): AvatarSpec => AVATAR_OPTIONS[key ?? ''] ?? first(AVATAR_OPTIONS);
export const musicFile = (key?: string): string => MUSIC_OPTIONS[key ?? ''] ?? MUSIC_OPTIONS['Lo-fi'];
