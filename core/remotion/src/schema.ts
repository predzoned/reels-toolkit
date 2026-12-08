import {z} from 'zod';
import {AVATAR_OPTIONS, COVER_OPTIONS, MUSIC_OPTIONS} from './choices';

/**
 * The drop-downs the creator sees next to the "Reel" preview in Remotion Studio. They list exactly the options
 * in choices.ts. Picking a value changes the preview right away, Studio saves it into Root.tsx (defaultProps),
 * and the final render uses what is saved there.
 */
const keys = (r: Record<string, unknown>) => Object.keys(r) as [string, ...string[]];

export const reelSchema = z.object({
  cover: z.enum(keys(COVER_OPTIONS)).describe('Cover (the first frame). Compare them in "Cover-options".'),
  endCard: z.enum(keys(AVATAR_OPTIONS)).describe('End card photo. Compare them in "EndCard-options".'),
  music: z.enum(keys(MUSIC_OPTIONS)).describe('Background music, always under your voice.'),
});

export type ReelProps = z.infer<typeof reelSchema>;
