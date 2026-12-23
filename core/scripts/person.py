"""Finds the creator in a video frame: the face, the head, and a soft cut-out from the room.
Used by prep_aroll.py and frames.py (where to crop a wide or square clip), captions.py (how the reel is framed)
and effects.py (words and light around the creator).
The two models are in core/models (sources and licenses in its NOTICE.md).
"""
import os
import subprocess

import cv2
import numpy as np

from common import MODELS, SIDES_KEPT, SOFT, ffmpeg, footage_color, kept_width, probe, stretch


class Person:
    """Finds the creator in a frame: the face (YuNet) and a soft cut-out from the room (selfie segmenter)."""

    def __init__(self):
        self.finder = None
        self.cutter = cv2.dnn.readNetFromTFLite(os.path.join(MODELS, 'selfie_segmenter.tflite'))
        self.last = None

    def face(self, frame):
        """(centre x, centre y, width, height) of the biggest face in frame pixels, or None."""
        h, w = frame.shape[:2]
        k = 960 / h
        small = cv2.cvtColor(cv2.resize(frame, (round(w * k), 960), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR)
        size = (small.shape[1], small.shape[0])
        if self.finder is None:
            self.finder = cv2.FaceDetectorYN.create(os.path.join(MODELS, 'yunet.onnx'), '', size, 0.6, 0.3, 20)
        self.finder.setInputSize(size)
        _, found = self.finder.detect(small)
        if found is None or not len(found):
            return None
        x, y, fw, fh = max(found, key=lambda r: r[2] * r[3])[:4]
        return (x + fw / 2) / k, (y + fh / 2) / k, fw / k, fh / k

    def cutout(self, frame, steady=True):
        """How much of each pixel is the creator: 0 (room) to 1 (creator), float32, same size as the frame.
        The model answers at 256x256; its edges are then fitted to the edges in the picture (a guided filter).
        steady=True blends in the previous frame's answer, so edges don't flicker in a video."""
        h, w = frame.shape[:2]
        self.cutter.setInput(cv2.dnn.blobFromImage(frame, 1 / 255.0, (256, 256)))
        rough = self.cutter.forward().reshape(256, 256)
        sw, sh = w // 4, h // 4
        box = (13, 13)
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        g = cv2.resize(gray, (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        p = cv2.resize(rough, (sw, sh), interpolation=cv2.INTER_LINEAR)
        mean_g, mean_p = cv2.blur(g, box), cv2.blur(p, box)
        a = (cv2.blur(g * p, box) - mean_g * mean_p) / (cv2.blur(g * g, box) - mean_g * mean_g + 2e-3)
        b = mean_p - a * mean_g
        a = cv2.resize(cv2.blur(a, box), (w, h), interpolation=cv2.INTER_LINEAR)
        b = cv2.resize(cv2.blur(b, box), (w, h), interpolation=cv2.INTER_LINEAR)
        m = a * (gray.astype(np.float32) / 255) + b
        m = np.clip((m - 0.5) / 0.4, 0, 1)  # firm up: "probably the creator" becomes "the creator"
        if steady and self.last is not None and self.last.shape == m.shape:
            m = 0.65 * m + 0.35 * self.last
        self.last = m if steady else None
        return m

    def forget(self):
        self.last = None

    def head(self, frame):
        """Where the head is, in frame pixels: centre x and y and width of the face, the hair top and the chin.
        None when no face is found."""
        face = self.face(frame)
        if face is None:
            return None
        cx, cy, fw, fh = face
        m = self.cutout(frame, steady=False)
        band = (m[:, max(0, int(cx - 0.25 * fw)):max(1, int(cx + 0.25 * fw))] > 0.5).any(1)
        y = min(len(band) - 1, max(0, int(cy)))
        room = np.where(~band[:y])[0]  # going up from the face, the hair ends at the first row that is all room
        return {'cx': cx, 'cy': cy, 'fw': fw, 'hair': float(room[-1] + 1 if len(room) else 0), 'chin': cy + fh / 2}


def face_spots(path, w, h, seconds, n=12):
    """(centre x, width) of the creator's face in n frames spread over a clip, in clip pixels; frames without a face are left out."""
    person, sh = Person(), 960
    sw = round(w * sh / h / 2) * 2
    lut = footage_color(path)[0]  # a flat log picture hides faces: look at it in normal colors
    spots = []
    for i in range(n):
        raw = subprocess.run([ffmpeg(), '-v', 'error', '-ss', f'{seconds * (i + 0.5) / n:.2f}', '-i', path, '-frames:v', '1',
                              '-vf', f'scale={sw}:{sh}' + (f',{lut}' if lut else ''), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(raw) != sw * sh * 3:
            continue
        face = person.face(np.frombuffer(raw, np.uint8).reshape(sh, sw, 3))
        if face:
            spots.append((face[0] * w / sw, face[2] * w / sw))
    return spots


def crop_916(path):
    """(ffmpeg crop filter, tag for file names) that makes a clip 9:16.
    Wide, square and other clips that lose over a fifth of their width are cropped around the creator's face: one
    fixed spot per clip (the middle of where the face was seen), so the picture never slides. Clips that are
    nearly 9:16 keep the plain centre crop, and so does a clip where no face is found.
    Says so when the part that is left is small and gets stretched to fill the reel (it looks soft)."""
    p = probe(path)
    w, h, name = p['width'], p['height'], os.path.basename(path)
    if not (w and h):
        raise SystemExit(f'{name}: could not read the size of this video. Is it a video file?')
    if stretch(w, h) > SOFT:
        print(f'{name}: {w}x{h} leaves {kept_width(w, h)} px of width as 9:16, stretched {stretch(w, h):.1f}x to fill the reel. '
              'It will look soft.', flush=True)
    if w / h <= 9 / 16:
        ch = int(w * 16 / 9) // 2 * 2
        return f'crop={w}:{ch}:0:{(h - ch) // 2}', ''
    cw = kept_width(w, h)
    centre = f'crop={cw}:{h}:{(w - cw) // 2}:0', ''
    if cw / w >= SIDES_KEPT:
        return centre
    n = 12
    spots = face_spots(path, w, h, p['duration'], n)
    if len(spots) < n / 4:  # a face in one or two frames can be a poster or a mistake
        print(f'{name}: no clear face found, so the crop is the middle of the frame. Check the framing.', flush=True)
        return centre
    cx = sorted(x for x, _ in spots)[len(spots) // 2]
    x = int(min(max(0, cx - cw / 2), w - cw)) // 2 * 2
    out = sum(c - fw / 2 < x or c + fw / 2 > x + cw for c, fw in spots)
    print(f'{name}: {w}x{h} cropped around the face (keeps {cw / w:.0%} of the width, from x {x})', flush=True)
    if out:
        print(f'{name}: the face leaves the crop in {out} of {len(spots)} checked frames (the creator moves, or someone '
              'else is in the shot). Check the framing.', flush=True)
    return f'crop={cw}:{h}:{x}:0', f'_crop{x}'
