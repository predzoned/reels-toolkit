/* The timing of the look preview: 3.6 s of the creator, then the app. Same shape as a reel's plan.ts. */
import type {Shot} from './stage';

export const SHOTS: Shot[] = [];
export const PUNCH: [number, number, number][] = [];
export const DARKEN: [number, number][] = [];
export const NO_CAPTIONS: [number, number][] = [];
export const KEYWORDS: Record<string, string> = {};
export const BIG_WORDS: Record<string, boolean> = {};
