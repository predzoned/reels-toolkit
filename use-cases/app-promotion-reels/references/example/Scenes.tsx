/** The sample ad's graphics: one per beat, in the order of the story. */
import type React from 'react';
import {useCurrentFrame} from 'remotion';
import {AppReveal, BeforeAfter, Callout, GetIt, HookTitle} from './AdGraphics';
import {T, clipEnd, clipStart} from './lib';

export const Scenes: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      {/* hook: the whole line can be read at once, also without sound */}
      <HookTitle f={f} a={0} b={clipEnd('01')} lines={['Milk', 'twice again?']} />
      {/* the turn */}
      <AppReveal f={f} a={T('03', 'called')} b={clipEnd('03')} />
      {/* how it works, next to the phone */}
      <Callout f={f} a={T('04', 'once') - 0.1} b={clipEnd('04')} n={1} text="Add it once" />
      <Callout f={f} a={T('05', 'ticks') - 0.1} b={clipEnd('05')} n={2} text="Tick it off" />
      {/* what changed */}
      <BeforeAfter f={f} a={clipStart('06') + 0.1} turn={T('06', 'one')} b={clipEnd('06')} before="Five chats" after="One list" />
      {/* the one ask, on the background: this part is only a voice */}
      <GetIt f={f} a={T('07', 'try')} b={clipEnd('07')} press={T('07', 'comments')} top={560} />
    </>
  );
};
