import {describe, expect, it} from 'vitest';
import {C, CORNER, F, T, TOTAL_FRAMES, clipEnd, clipStart, corner, inWin, isLight, mixHex, norm, textOn, windowVis} from '../lib';
import data from './fixtures/data.json';

describe('colors', () => {
  it('mixes two colors', () => {
    expect(mixHex('#000000', '#FFFFFF', 0)).toBe('#000000');
    expect(mixHex('#000000', '#FFFFFF', 1)).toBe('#ffffff');
    expect(mixHex('#000000', '#FFFFFF', 0.5)).toBe('#808080');
  });

  it('tells light colors from dark ones', () => {
    expect(isLight('#F1E9D4')).toBe(true);
    expect(isLight('#0C0F17')).toBe(false);
  });

  it('puts dark text on light fills and white on dark ones', () => {
    expect(textOn('#FFD43B')).toBe(C.ink);
    expect(textOn('#14213D')).toBe('#FFFFFF');
  });
});

describe('corners', () => {
  it('keeps the radius of a round look', () => {
    expect(corner(24)).toBe(24); // the fixture is Big Word: round
  });
});

describe('time', () => {
  it('finds a spoken word, also the second time it is said', () => {
    expect(T('01', 'habit')).toBe(0.6);
    expect(T('01', 'habit', 1)).toBe(1.1);
    expect(T('01', 'habit', 1, 'e')).toBe(1.5);
  });

  it('says which word it could not find', () => {
    expect(() => T('02', 'missing')).toThrow('cue not found: 02 missing');
  });

  it('knows where each clip starts and ends', () => {
    expect(clipStart('02')).toBe(4);
    expect(clipEnd('01')).toBe(4);
  });

  it('turns seconds into frames, and adds the end card to the length', () => {
    expect(F(1)).toBe(30);
    expect(TOTAL_FRAMES).toBe(Math.ceil((data.duration + 2.2) * 30));
  });

  it('fades a window in and out', () => {
    expect(windowVis(F(1), 2, 4)).toBe(0);
    expect(windowVis(F(3), 2, 4)).toBe(1);
    expect(inWin(3, [[2, 4]])).toBe(true);
    expect(inWin(4, [[2, 4]])).toBe(false);
  });

  it('compares words without capitals or signs', () => {
    expect(norm('Habit.')).toBe('habit');
  });
});

describe('the corner crop', () => {
  it('comes from data.json when captions.py found the head', () => {
    expect(CORNER).toEqual(data.corner);
  });
});
