"""Run the reel's Remotion app (in .work/<reel>/app) without typing Node commands.

  uv run python core/scripts/app.py <reel> preview [--no-open]   start Remotion Studio (the preview) in the browser.
                                                                  Long-running: start it in the background.
  uv run python core/scripts/app.py <reel> typecheck              check the TypeScript before looking at frames
  uv run python core/scripts/app.py <reel> stills hook=1.5 story=1:01
                                                                  full-size frames at those moments -> .work/<reel>/stills/
                                                                  (<name>=<seconds or minutes:seconds>, as many as you like)
  uv run python core/scripts/app.py <reel> options                the cover and end-card option sheets ->
                                                                  .work/<reel>/options/cover_options.jpg, endcard_options.jpg
  uv run python core/scripts/app.py <reel> one .work/<reel>/one.json
                                                                  render single option specs (for adjusting one). The file
                                                                  holds [["Cover", {spec}, "../options/cover_A.jpg"], ...]
  uv run python core/scripts/app.py <reel> picks                  the creator's current picks (cover, end card, music)
  uv run python core/scripts/app.py look <key> [<key> ...] [--photo <picture>] [--clip]
                                                                  no reel needed: draw looks as pictures to choose from
                                                                  (see look_preview.py)
  uv run python core/scripts/app.py check-look <key>               no reel needed: check a look's folder, its code and what it draws
  uv run python core/scripts/app.py share-look <key>               no reel needed: put one of the creator's looks in the toolkit, ready
                                                                  for a pull request (both: see look_check.py)
  uv run python core/scripts/app.py study <recording> [--at 0:08]
                                                                  no reel needed: sheets of frames from a screen recording
                                                                  of a reel the creator likes (see look_study.py)

`stills` and `one` take plain words and a file, never a quoted list: shells disagree on quotes inside quotes
(older Windows PowerShell drops them), and a command must run the same on Mac and Windows. A list typed in
quotes ('[["hook", 1.5]]') still works where the shell passes it through.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NODE_MODULES, node, node_script, remotion, run, work_dir  # noqa: E402


def picks(app):
    src = open(os.path.join(app, 'src', 'Root.tsx'), encoding='utf-8').read()
    m = re.search(r'id="Reel".*?defaultProps=\{(\{.*?\})\}', src, re.S)
    if not m:
        sys.exit('could not find the Reel defaultProps in Root.tsx')
    return {k: v for k, v in re.findall(r"(\w+):\s*'([^']*)'", m.group(1))}


def seconds(s):
    """'61', '61.5' or '1:01.5' (minutes:seconds) -> seconds."""
    parts = s.split(':')
    if not 1 <= len(parts) <= 2 or not all(parts):
        raise ValueError(s)
    return round(sum(float(p) * 60 ** i for i, p in enumerate(reversed(parts))), 3)


def from_file(arg):
    """A list typed inline ('[[...]]') or kept in a .json file, as one JSON string for the Node script."""
    if arg.lstrip().startswith('['):
        text = arg
    elif os.path.isfile(arg):
        text = open(arg, encoding='utf-8-sig').read()
    else:
        sys.exit(f'no such file: {arg}')
    try:
        return json.dumps(json.loads(text))
    except ValueError as e:
        sys.exit(f'not valid JSON ({e}). If you typed the list in quotes, this shell changed it: use the plain form or a file.')


def shots(args):
    """The moments for `stills`: hook=1.5 story=1:01 (or a .json file / inline list of [name, seconds])."""
    if not args:
        sys.exit('give the moments to render, like: stills hook=1.5 story=1:01')
    if len(args) == 1 and '=' not in args[0] and (args[0].lstrip().startswith('[') or os.path.isfile(args[0])):
        return from_file(args[0])
    out = []
    for a in args:
        name, sep, t = a.partition('=')
        try:
            if not (sep and name.strip()):
                raise ValueError(a)
            out.append([name.strip(), seconds(t.strip())])
        except ValueError:
            sys.exit(f"can't read '{a}': write each moment as name=seconds, like hook=1.5 or story=1:01")
    return json.dumps(out)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if sys.argv[1] == 'look':
        import look_preview  # only here: it needs the picture packages
        look_preview.main(sys.argv[2:])
        return
    if sys.argv[1] in ('check-look', 'share-look'):
        import look_check
        (look_check.check_main if sys.argv[1] == 'check-look' else look_check.share_main)(sys.argv[2:])
        return
    if sys.argv[1] == 'study':
        import look_study
        look_study.main(sys.argv[2:])
        return
    W = work_dir(sys.argv[1]); cmd = sys.argv[2]; rest = sys.argv[3:]
    app = os.path.join(W, 'app')
    if not os.path.isdir(app):
        sys.exit(f'no app yet: run core/scripts/prepare_reel.py {os.path.basename(W)} first')
    if cmd == 'preview':
        args = ['studio', 'src/index.ts'] + (['--no-open'] if '--no-open' in rest else [])
        sys.exit(remotion(args, cwd=app).returncode)
    if cmd == 'typecheck':
        r = run([node(), os.path.join(NODE_MODULES, 'typescript', 'bin', 'tsc'), '--noEmit', '-p', '.'], cwd=app)
        print('typecheck OK' if r.returncode == 0 else 'typecheck: FIX the errors above')
        sys.exit(r.returncode)
    if cmd == 'stills':
        sys.exit(node_script(['stills.mjs', shots(rest)], cwd=app).returncode)
    if cmd == 'one':
        if not rest:
            sys.exit('give the file with the specs, like: one .work/<reel>/one.json')
        spec_file = rest[0] if rest[0].lstrip().startswith('[') else os.path.abspath(rest[0])
        sys.exit(node_script(['render_options.mjs', from_file(spec_file)], cwd=app).returncode)
    if cmd == 'options':
        os.makedirs(os.path.join(W, 'options'), exist_ok=True)
        for comp, out in (('Cover-options', 'cover_options.jpg'), ('EndCard-options', 'endcard_options.jpg')):
            r = remotion(['still', 'src/index.ts', comp, f'../options/{out}', '--image-format=jpeg', '--jpeg-quality=85', '--log=error']
                         , cwd=app)
            if r.returncode:
                sys.exit(r.returncode)
            print(f'.work/{os.path.basename(W)}/options/{out}')
        return
    if cmd == 'picks':
        print(json.dumps(picks(app)))
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
