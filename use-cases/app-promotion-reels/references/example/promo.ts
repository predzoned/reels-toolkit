/** The app this ad is about, in the creator's own words (a made-up one, for the sample). */
export type Promo = {name: string; line: string; button: string; where: string; disclosure: string};

export const APP: Promo = {
  name: 'Basket',
  line: 'One grocery list for the whole house',
  button: 'Try it free',
  where: 'Link in the comments',
  disclosure: 'I made this app',
};
