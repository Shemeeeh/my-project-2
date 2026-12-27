#!/usr/bin/env python3
"""Puts screenshots on one sheet: tools/sheet.py out.png in1.png in2.png ... [--cols 3] [--width 640]"""
import sys, os
from PIL import Image, ImageDraw
a = sys.argv[1:]; cols, width = 3, 640
if '--cols' in a: i = a.index('--cols'); cols = int(a[i + 1]); del a[i:i + 2]
if '--width' in a: i = a.index('--width'); width = int(a[i + 1]); del a[i:i + 2]
out, files = a[0], a[1:]
ims = []
for f in files:
    im = Image.open(f).convert('RGB'); im = im.resize((width, im.height * width // im.width), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), os.path.basename(f)[:-4], fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); ims.append(im)
h = max(i.height for i in ims); rows = (len(ims) + cols - 1) // cols; s = Image.new('RGB', (cols * width, rows * h))
for k, im in enumerate(ims): s.paste(im, (k % cols * width, k // cols * h))
s.save(out)
