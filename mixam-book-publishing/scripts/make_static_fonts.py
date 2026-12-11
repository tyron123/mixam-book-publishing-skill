#!/usr/bin/env python3
"""Turn variable fonts into static TrueType instances so Chromium embeds real TrueType, not Type 3.
Usage: python3 make_static_fonts.py VariableFont.ttf out_Regular.ttf wght=400 [opsz=14 ...]
Then load with @font-face (url(data:font/ttf;base64,...)) using the family name you want."""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
src, out, *axes = sys.argv[1:]
loc = {k: float(v) for k, v in (a.split('=') for a in axes)}
instancer.instantiateVariableFont(TTFont(src), loc).save(out); print('wrote', out, loc)
