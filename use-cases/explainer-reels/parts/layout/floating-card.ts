import {HEAD_MIDDLE, type Box, type Layout, card, chest, states} from '../layout-kit';

/**
 * The video is always a card on the look's background, also in full face.
 *   full     card y 72-1590, x 56-1024
 *   below    card y 72-955, panel y 1115
 *   above    panel y 120, card y 640-1590
 */
const scale = 968 / 1080;
// full face: the head stays at the height it has on a full screen, as far as the picture still fills the card
const full: Box = {left: 56, top: 72, width: 968, height: 1518, scale, shiftX: 0, shift: Math.min(-72, -HEAD_MIDDLE * (1 - scale))};

export const layout: Layout = states({
  video: {full, below: card(72, 955, 968, 0.52), above: card(640, 1590, 968, 0.57, 60)},
  captions: {
    full: chest(full, 1570),
    below: {y: 1092, anchor: 1, surface: 'panel', compact: true},
    above: {y: 676, anchor: 0, surface: 'video', compact: true},
  },
  panel: {below: {top: 1115, scale: 1}, above: {top: 120, scale: 1}},
  framed: true,
});
