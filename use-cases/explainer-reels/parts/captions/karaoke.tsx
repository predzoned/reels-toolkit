import {LineCaption} from '../caption-kit';
import type {Captions} from '../parts';

/** The whole line is there, and the word being said lights up in the accent. */
export const captions: Captions = {letters: 24, Caption: (p) => <LineCaption {...p} style="karaoke" />};
