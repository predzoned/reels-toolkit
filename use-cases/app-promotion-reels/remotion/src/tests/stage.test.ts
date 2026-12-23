import {describe, expect, it} from 'vitest';
import {SCENE_CAPTIONS, SCREEN_CAPTIONS, SIDE, ME_BOTTOM, captionPlace, goesOn, planProblems, screenBox, shotAt, type Shot} from '../stage';
import {deviceRect} from '../footage';

const screen = (a: number, b: number, more: Partial<Shot> = {}): Shot => ({a, b, screen: 'home', ...more});

describe('what is on screen', () => {
  const shots: Shot[] = [screen(2, 4), screen(4, 6), {a: 8, b: 9, scene: 'desk'}];

  it('finds the shot, or the creator', () => {
    expect(shotAt(shots, 1.9)).toBeUndefined();
    expect(shotAt(shots, 4)).toBe(shots[1]);
    expect(shotAt(shots, 9)).toBeUndefined();
  });

  it('lets the phone stay when one recording follows another', () => {
    expect(goesOn(shots, shots[0])).toBe(false);
    expect(goesOn(shots, shots[1])).toBe(true);
    expect(goesOn(shots, shots[2])).toBe(false);
  });

  it('moves the captions with the picture', () => {
    const at = captionPlace(shots);
    expect(at(30).surface).toBe('video');
    expect(at(90)).toBe(SCREEN_CAPTIONS);
    expect(at(250)).toBe(SCENE_CAPTIONS);
  });
});

describe('where things go', () => {
  it.each([
    [886, 1920],
    [1080, 1920],
    [1080, 2400],
  ])('a %i x %i phone leaves room for the callout, the creator and the captions', (w, h) => {
    const r = deviceRect(w, h, screenBox(false, true));
    expect(r.left + r.width).toBeLessThan(SIDE.left);
    expect(r.top + r.height).toBeLessThanOrEqual(ME_BOTTOM);
    expect(SCREEN_CAPTIONS.y - ME_BOTTOM).toBeGreaterThan(80);
  });
});

describe('mistakes in a plan', () => {
  it('says nothing about a good one', () => {
    expect(planProblems([screen(1, 3, {taps: [{at: 2, x: 0.5, y: 0.5}]}), screen(3, 5)])).toEqual([]);
  });

  it.each<[string, Shot[]]>([
    ['same time', [screen(1, 3), screen(2.5, 5)]],
    ['too short', [screen(1, 1.2)]],
    ['outside it', [screen(1, 3, {taps: [{at: 4, x: 0, y: 0}]})]],
    ['a screen or a scene', [{a: 1, b: 3}]],
    ['a screen or a scene', [screen(1, 3, {scene: 'desk'})]],
  ])('finds "%s"', (says, shots) => {
    expect(planProblems(shots).join()).toContain(says);
  });
});
