import {base} from '../base-graphics';
import {C, DARK, mixHex} from '../lib';
import type {AllGraphics} from '../parts';

/** Spotlight's graphics: the plain ones, on a stage with one soft light behind the phone. */
const light = DARK ? mixHex(C.bg, '#AFC0E6', 0.24) : mixHex(C.bg, '#FFFFFF', 0.7);

export const graphics: AllGraphics = {
  ...base,
  stage: {
    backgroundColor: C.bg,
    backgroundImage: `radial-gradient(ellipse 760px 980px at 46% 40%, ${light} 0%, ${mixHex(C.bg, light, 0.45)} 45%, ${C.bg} 100%)`,
  },
};
