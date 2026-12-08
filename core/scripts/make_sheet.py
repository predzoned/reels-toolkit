"""Side-by-side option sheet with big labels.
Usage: uv run python core/scripts/make_sheet.py <out.jpg> <label>=<image> [<label>=<image> ...] [--crop x,y,w,h]
"""
import os
import sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import imread, imwrite  # noqa: E402
out = sys.argv[1]; crop = None; items = []
args = sys.argv[2:]
if '--crop' in args:
    i = args.index('--crop'); crop = [int(v) for v in args[i + 1].split(',')]; args = args[:i] + args[i + 2:]
for a in args:
    l, p = a.split('=', 1); items.append((l, p))
tiles = []
for l, p in items:
    im = imread(p)
    if crop: x, y, w, h = crop; im = im[y:y + h, x:x + w]
    th = 768; tw = int(im.shape[1] * th / im.shape[0]); im = cv2.resize(im, (tw, th))
    pad = np.full((70, tw, 3), (23, 15, 12), np.uint8)
    (wt, _), _ = cv2.getTextSize(l, cv2.FONT_HERSHEY_DUPLEX, 1.6, 3)
    cv2.putText(pad, l, ((tw - wt) // 2, 52), cv2.FONT_HERSHEY_DUPLEX, 1.6, (59, 212, 255), 3)
    tiles.append(np.vstack([pad, im]))
gap = np.full((tiles[0].shape[0], 16, 3), (23, 15, 12), np.uint8)
row = tiles[0]
for t in tiles[1:]: row = np.hstack([row, gap, t])
imwrite(out, row, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out)
