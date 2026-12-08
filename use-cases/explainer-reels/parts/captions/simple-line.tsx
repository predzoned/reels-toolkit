import {LineCaption} from '../caption-kit';
import type {Captions} from '../parts';

/** The whole line at once, like subtitles in a film. */
export const captions: Captions = {letters: 32, Caption: (p) => <LineCaption {...p} style="simple-line" />};
