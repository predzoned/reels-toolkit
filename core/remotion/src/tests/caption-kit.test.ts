import {describe, expect, it} from 'vitest';
import {keyWord, tint} from '../caption-kit';

const words = (text: string) => text.split(' ').map((w) => ({text: w}));

describe('the key word of a caption', () => {
  it('takes the longest word that says something', () => {
    expect(keyWord(words('this makes everything easier'), {}, {})).toBe(2);
  });

  it('never takes a filler, in English or Tagalog', () => {
    expect(keyWord(words('because there with'), {}, {})).toBe(-1);
    expect(keyWord(words('kasi naman talaga'), {}, {})).toBe(2);
  });

  it('counts an abbreviation in capitals as a long word', () => {
    expect(keyWord(words('use AI here'), {}, {})).toBe(1);
  });

  it('prefers a keyword, and a word the plan forces over both', () => {
    expect(keyWord(words('the cue starts everything'), {cue: '#4F6D8A'}, {})).toBe(1);
    expect(keyWord(words('the cue starts everything'), {cue: '#4F6D8A'}, {starts: true})).toBe(2);
    expect(keyWord(words('the cue starts everything'), {}, {everything: false})).toBe(2);
  });
});

describe('tint', () => {
  it('lightens a concept color, and leaves anything else alone', () => {
    expect(tint('#000000')).toBe('#8c8c8c');
    expect(tint('rgba(0,0,0,0.5)')).toBe('rgba(0,0,0,0.5)');
  });
});
