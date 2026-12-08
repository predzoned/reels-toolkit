import {describe, expect, it} from 'vitest';
import {HEAD, HEAD_MIDDLE, SCREEN, card, chest, cornerBox, states} from '../layout-kit';
import {layout as corner} from '../../../parts/layout/corner';
import {layout as floatingCard} from '../../../parts/layout/floating-card';

const fills = (b: {left: number; top: number; width: number; height: number; scale: number; shift: number; shiftX: number}) => {
  const x = (v: number) => 540 + (v - 540) * b.scale + b.shiftX - b.left;
  const y = (v: number) => HEAD_MIDDLE + (v - HEAD_MIDDLE) * b.scale + b.shift;
  return x(0) <= 0.5 && x(1080) >= b.width - 0.5 && y(0) <= 0.5 && y(1920) >= b.height - 0.5;
};

describe('the head', () => {
  it('comes from data.json', () => {
    expect(HEAD).toEqual({hair: 440, chin: 1080});
    expect(HEAD_MIDDLE).toBe(760);
  });
});

describe('helpers for layouts', () => {
  it('makes a card the picture fills, with the whole head in it', () => {
    const b = card(72, 955, 968, 0.52);
    expect(fills(b)).toBe(true);
    expect(b.width).toBeLessThanOrEqual(968);
    const top = HEAD_MIDDLE + (HEAD.hair - HEAD_MIDDLE) * b.scale + b.shift;
    const bottom = HEAD_MIDDLE + (HEAD.chin - HEAD_MIDDLE) * b.scale + b.shift;
    expect(top).toBeGreaterThanOrEqual(0);
    expect(bottom).toBeLessThanOrEqual(b.height);
  });

  it('makes a 3:4 box with head and shoulders', () => {
    const b = cornerBox(480, 90, 480);
    expect(b.height).toBe(640);
    expect(fills(b)).toBe(true);
  });

  it('puts full-face captions under the chin', () => {
    const c = chest(SCREEN, 1600);
    expect(c.y).toBeGreaterThan(HEAD.chin);
    expect(c.y).toBeLessThan(1600);
  });
});

describe('states()', () => {
  const two = {left: 0, top: 0, width: 1080, height: 1920, scale: 1, shiftX: 0, shift: 0};
  const L = states({
    video: {full: two, below: {...two, height: 1000}, above: {...two, top: 600, height: 1320}},
    captions: {full: {y: 1300, anchor: 0.5}, below: {y: 1050, anchor: 1}, above: {y: 650, anchor: 0}},
    panel: {below: {top: 1100, scale: 1}, above: {top: 100, scale: 1}},
  });

  it('is at the given positions when it stands still', () => {
    expect(L.video({below: 0, above: 0}).height).toBe(1920);
    expect(L.video({below: 1, above: 0}).height).toBe(1000);
    expect(L.captions({below: 0, above: 1}).y).toBe(650);
  });

  it('moves halfway in between', () => {
    expect(L.video({below: 0.5, above: 0}).height).toBe(1460);
    expect(L.captions({below: 0.5, above: 0}).y).toBe(1175);
  });

  it('never goes further than one split when two follow each other', () => {
    const v = L.video({below: 1, above: 1});
    expect(v.height).toBe((1000 + 1320) / 2);
  });

  it('rounds the window only in a split, unless it is framed', () => {
    expect(L.video({below: 0, above: 0}).round).toEqual([0, 0]);
    expect(L.video({below: 1, above: 0}).round).toEqual([1, 1]);
  });
});

describe('the layouts in parts/', () => {
  for (const [name, L] of Object.entries({corner, 'floating-card': floatingCard})) {
    it(`${name}: the picture fills its window in every state`, () => {
      for (const s of [
        {below: 0, above: 0},
        {below: 1, above: 0},
        {below: 0, above: 1},
        {below: 0.5, above: 0},
      ]) {
        expect(fills(L.video(s))).toBe(true);
      }
    });

    it(`${name}: the panel is 500 px of room above the platform's buttons`, () => {
      for (const p of Object.values(L.panel)) expect(p.top + 500 * p.scale).toBeLessThanOrEqual(1625);
    });
  }
});
