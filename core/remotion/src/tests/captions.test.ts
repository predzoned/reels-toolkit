import {describe, expect, it} from 'vitest';
import {joinLines} from '../captions';

const cap = (s: number, text: string, clip = '01') => {
  const words = text.split(' ').map((w, i) => ({text: w, s: s + i * 0.2, e: s + i * 0.2 + 0.15, clip}));
  return {s, e: words[words.length - 1].e, words};
};
const text = (c: any) => c.words.map((w: any) => w.text).join(' ');

describe('joining short captions into lines', () => {
  it('joins captions that follow each other', () => {
    expect(joinLines([cap(0, 'one small'), cap(0.6, 'change')], 24, []).map(text)).toEqual(['one small change']);
  });

  it('starts a new line at the end of a sentence, a new clip, a pause, a stop, or when the line is full', () => {
    expect(joinLines([cap(0, 'it works.'), cap(0.6, 'Then')], 24, [])).toHaveLength(2);
    expect(joinLines([cap(0, 'one'), cap(0.4, 'two', '02')], 24, [])).toHaveLength(2);
    expect(joinLines([cap(0, 'one'), cap(1.5, 'two')], 24, [])).toHaveLength(2);
    expect(joinLines([cap(0, 'one'), cap(0.4, 'two')], 24, [0.4])).toHaveLength(2);
    expect(joinLines([cap(0, 'a long first line'), cap(0.9, 'and more words')], 20, [])).toHaveLength(2);
  });
});
