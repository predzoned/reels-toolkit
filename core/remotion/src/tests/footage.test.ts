import {describe, expect, it} from 'vitest';
import {F} from '../lib';
import {deviceRect, focusAt, sourceAt, stretches} from '../footage';

describe('how a recording plays', () => {
  it('plays at its own speed, and holds the last picture when it is too short', () => {
    const p = stretches(10, 15, 3);
    expect(p.map((x) => x.rate)).toEqual([1, 0]);
    expect(sourceAt(p, 11)).toBeCloseTo(1);
    expect(sourceAt(p, 14.9)).toBeCloseTo(3 - 2 / 30);
  });

  it('starts so that the first cue lands at its own speed', () => {
    const p = stretches(10, 14, 20, undefined, [[8, 12]]);
    expect(p[0]).toMatchObject({from: 10, src: 6, rate: 1});
    expect(sourceAt(p, 12)).toBeCloseTo(8);
  });

  it('speeds up a slow part, and waits instead of slowing down', () => {
    const p = stretches(0, 10, 20, 0, [
      [6, 2],
      [7, 6],
    ]);
    expect(p.map((x) => x.rate)).toEqual([3, 0, 1, 1]);
    for (const [s, at] of [
      [6, 2],
      [6, 4.9],
      [7, 6],
      [9, 8],
    ])
      expect(sourceAt(p, at)).toBeCloseTo(s);
  });

  it('has no gap and no overlap between its stretches', () => {
    const p = stretches(1.23, 9.87, 7, 0.4, [
      [2, 3.21],
      [5.5, 4.44],
    ]);
    expect(p[0].from).toBe(1.23);
    expect(p[p.length - 1].to).toBe(9.87);
    for (let i = 1; i < p.length; i++) expect(p[i].from).toBeCloseTo(p[i - 1].to);
  });

  it('says when a cue does not fit', () => {
    expect(() => stretches(0, 5, 10, 0, [[4, 6]])).toThrow('inside the shot');
    expect(() => stretches(0, 5, 10, 5, [[4, 2]])).toThrow('cues go forward');
    expect(() => stretches(0, 5, 100, 0, [[90, 2]])).toThrow('start later');
  });
});

describe('the frame around a screen', () => {
  const box = {left: 70, top: 120, width: 610, height: 1290};
  it.each([
    [886, 1920],
    [1080, 1920],
    [1920, 1080],
  ])('fits %i x %i in the box, in the middle', (w, h) => {
    const r = deviceRect(w, h, box);
    expect(r.width).toBeLessThanOrEqual(box.width + 0.01);
    expect(r.height).toBeLessThanOrEqual(box.height + 0.01);
    expect(r.left + r.width / 2).toBeCloseTo(box.left + box.width / 2);
  });
});

describe('a closer look', () => {
  it('never shows past the edge of the screen', () => {
    for (const [x, y] of [
      [0, 0],
      [0.5, 0.5],
      [1, 1],
    ])
      for (let f = 0; f < 90; f++) {
        const z = focusAt([{a: 0, b: 3, x, y, scale: 2}], f);
        expect(z.x).toBeLessThanOrEqual(0);
        expect(z.y).toBeLessThanOrEqual(0);
        expect(z.x + z.s).toBeGreaterThanOrEqual(1 - 1e-9);
        expect(z.y + z.s).toBeGreaterThanOrEqual(1 - 1e-9);
      }
    expect(focusAt([{a: 0, b: 3, x: 0.5, y: 0.5, scale: 2}], F(1.5)).s).toBeCloseTo(2);
  });
});
