"""The footage a reel shows while the voice goes on: screen recordings, filmed scenes and an app's icon.
prepare_reel.py runs this; footage.tsx draws what it makes.

raw/<reel>/screens/<name>.*   screen recordings, or screenshots (a picture becomes a still video)
raw/<reel>/scenes/<name>.*    filmed moments without talking, or photos
raw/<reel>/icon.*             the icon of the app the reel is about

They become app/public/screens/<name>.mp4 and scenes/<name>.mp4 (30 fps, a size the video code can use) and
app/public/icon.png. app/src/footage.json tells the video code what there is: every name with its size and length,
and which clips are only a voice.
A screen recording keeps its own colors. A scene is filmed like the clips, so it gets the same camera conversion
(--lut) and the same video_grade as the clips. Nothing here changes the files in raw/.
"""
import os

import creator_profile
from common import IMAGE_EXT, SOFT, VIDEO_EXT, ffmpeg, footage_color, link_or_copy, load_json, probe, run, save_json, stretch

FPS = 30
STILL = 12  # seconds a picture lasts as a video
KINDS = ('screens', 'scenes')


def voice_clip(src, dst):
    """A voice recording as a clip with a black picture: every script after this can treat it like a filmed one."""
    if os.path.exists(dst):
        return
    tmp = dst.replace('.mov', '.tmp.mov')
    run([ffmpeg(), '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=black:s=1080x1920:r={FPS}', '-i', src, '-map', '0:v', '-map', '1:a', '-shortest',
         '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', '48000', tmp], check=True)
    os.replace(tmp, dst)


def filters(kind, path):
    """The ffmpeg filters for one file. A screen is at most 1920 on its long side; a scene covers 1080 x 1920."""
    if kind == 'screens':
        return f"fps={FPS},scale='min(iw,if(gt(iw,ih),1920,-2))':'if(gt(iw,ih),-2,min(ih,1920))':flags=lanczos,scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1"
    more = [f for f in (footage_color(path)[0], creator_profile.video_filter()) if f]
    size = "scale='if(gt(a,9/16),-2,1080)':'if(gt(a,9/16),1920,-2)':flags=lanczos"
    return ','.join([f'fps={FPS}', size, *more, 'setsar=1'])


def encode(kind, src, dst):
    still = os.path.splitext(src)[1].lower() in IMAGE_EXT
    tmp = dst.replace('.mp4', '.tmp.mp4')
    run([ffmpeg(), '-v', 'error', '-y', *(['-loop', '1', '-t', str(STILL)] if still else []), '-i', src, '-map', '0:v:0', '-map', '0:a:0?', '-vf', filters(kind, src),
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS),
         *(['-c:a', 'aac', '-b:a', '160k'] if kind == 'scenes' else ['-an']), tmp], check=True)
    os.replace(tmp, dst)


def prepare(raw, W, voice=()):
    """Get a reel's footage ready. Only what changed is made again."""
    pub, linked = os.path.join(W, 'app', 'public'), os.path.join(W, 'footage')
    done_file = os.path.join(W, 'footage.json')
    done = load_json(done_file) if os.path.exists(done_file) else {}
    out, now = {'screens': {}, 'scenes': {}, 'voice': list(voice), 'icon': None}, {}
    for kind in KINDS:
        d = os.path.join(raw, kind)
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            name, ext = os.path.splitext(f)
            if ext.lower() not in VIDEO_EXT + IMAGE_EXT or f.startswith('.'):
                continue
            os.makedirs(os.path.join(pub, kind), exist_ok=True)
            os.makedirs(linked, exist_ok=True)
            # next to the reel's lut folder, where footage_color looks for the camera conversion
            src = os.path.join(linked, f'{kind}-{f}')
            if os.path.exists(src):  # the file in raw/ can be a new one by the same name
                os.remove(src)
            link_or_copy(os.path.join(d, f), src)
            dst, st = os.path.join(pub, kind, name + '.mp4'), os.stat(os.path.join(d, f))
            now[f'{kind}/{name}'] = f'{st.st_size}:{st.st_mtime_ns}:{filters(kind, src)}'
            if done.get(f'{kind}/{name}') != now[f'{kind}/{name}'] or not os.path.exists(dst):
                encode(kind, src, dst)
            p, original = probe(dst), probe(src)
            out[kind][name] = {'w': p['width'], 'h': p['height'], 'seconds': round(p['duration'], 2), 'sound': p['audio']}
            soft = kind == 'scenes' and stretch(original['width'], original['height']) > SOFT
            print(f"{kind[:-1]} ready: {name} ({p['duration']:.1f} s, {p['width']}x{p['height']})" + (' | it will look soft: the file is small for a full screen' if soft else ''))
        for f in os.listdir(os.path.join(pub, kind)) if os.path.isdir(os.path.join(pub, kind)) else []:
            if os.path.splitext(f)[0] not in out[kind]:  # taken out of the reel's folder
                os.remove(os.path.join(pub, kind, f))
    icon = next((f for f in sorted(os.listdir(raw)) if os.path.splitext(f)[0] == 'icon' and os.path.splitext(f)[1].lower() in IMAGE_EXT), None)
    if icon:
        run([ffmpeg(), '-v', 'error', '-y', '-i', os.path.join(raw, icon), '-vf', "scale='min(512,iw)':-2:flags=lanczos", '-frames:v', '1', os.path.join(pub, 'icon.png')], check=True)
        out['icon'] = 'icon.png'
    if voice:
        print('voice only, no picture: ' + ', '.join(voice) + '. Every second of it needs a screen, a scene or a card on top.')
    save_json(now, done_file)
    save_json(out, os.path.join(W, 'app', 'src', 'footage.json'))
    return out


def load(W):
    """What a reel has (footage.json), or nothing for a reel made before this."""
    path = os.path.join(W, 'app', 'src', 'footage.json')
    if not os.path.exists(path):
        return {'screens': {}, 'scenes': {}, 'voice': [], 'icon': None}
    return load_json(path)
