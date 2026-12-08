import {LineCaption} from '../caption-kit';
import type {Captions} from '../parts';

/** A few words on a box in the accent, each getting its full color as it is said. */
export const captions: Captions = {letters: 0, Caption: (p) => <LineCaption {...p} style="boxed" />};
