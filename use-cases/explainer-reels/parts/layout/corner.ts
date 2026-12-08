import {type Layout, SCREEN, chest, cornerBox, states} from '../layout-kit';

/**
 * Full face fills the screen; in a split the graphics get the screen and the creator a box at the right.
 *   full     the whole screen
 *   below    box y 90-730, captions y 830, panel y 920
 *   above    panel y 150 (a little bigger), captions y 800, box y 905-1545
 */
export const layout: Layout = states({
  video: {full: SCREEN, below: cornerBox(480, 90, 480), above: cornerBox(480, 905, 480)},
  captions: {
    full: chest(SCREEN, 1600),
    below: {y: 830, anchor: 0.5, surface: 'panel', compact: true},
    above: {y: 800, anchor: 0.5, surface: 'panel', compact: true},
  },
  // above, the panel is clear of the buttons on the right, so it can be a little bigger
  panel: {below: {top: 920, scale: 1}, above: {top: 150, scale: 1.08}},
  jump: true,
});
