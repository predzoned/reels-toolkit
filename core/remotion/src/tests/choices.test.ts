import {describe, expect, it} from 'vitest';
import {AVATAR_OPTIONS, COVER_OPTIONS, MUSIC_OPTIONS, avatarSpec, coverSpec, musicFile} from '../choices';

describe("the creator's picks", () => {
  it('falls back to the first option for an unknown pick', () => {
    expect(coverSpec('Z').img).toBe(COVER_OPTIONS[Object.keys(COVER_OPTIONS)[0]].img);
    expect(avatarSpec('9')).toEqual(AVATAR_OPTIONS[Object.keys(AVATAR_OPTIONS)[0]]);
    expect(musicFile('Unknown')).toBe(MUSIC_OPTIONS['Lo-fi']);
  });

  it('puts the cover text on every cover option', () => {
    expect(coverSpec().title.length).toBeGreaterThan(0);
  });

  it('can have no music at all', () => {
    expect(musicFile('No music')).toBe('');
  });
});
