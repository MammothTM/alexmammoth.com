#!/usr/bin/env python3
"""Inline the traced geometry into index.html (the live page). Run after editing index.src.html."""
import pathlib
d = pathlib.Path(__file__).resolve().parent.parent
src = (d / 'index.src.html').read_text()
geom = (d / 'tools' / 'blueprint-geom.json').read_text().strip()
(d / 'index.html').write_text(src.replace('__GEOM__', geom))
print('wrote index.html')
