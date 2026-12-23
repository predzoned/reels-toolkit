/**
 * The app this ad is about, in the creator's own words (raw/<reel>/script.md). The end card, the cover and the graphics
 * read it from here, so every place says the same.
 */
export type Promo = {
  name: string; // as the maker writes it
  line: string; // what it does for the viewer, in a few words
  button: string; // the one thing to do, e.g. "Try it free". Only what is true
  where: string; // where to do that, e.g. "Link in the comments"
  disclosure: string; // who is talking: "I made this app", "Paid partnership with ...", "Free access from ...". Empty: nothing to say
};

export const APP: Promo = {
  name: 'App name',
  line: 'What it does for you',
  button: 'Try it',
  where: 'Link in the comments',
  disclosure: '',
};
