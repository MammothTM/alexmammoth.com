#!/usr/bin/env python3
"""Inline the traced geometry into blueprint.html. Run after editing blueprint.src.html."""
import pathlib
d = pathlib.Path(__file__).resolve().parent.parent
src = (d / 'blueprint.src.html').read_text()
geom = (d / 'tools' / 'blueprint-geom.json').read_text().strip()
(d / 'blueprint.html').write_text(src.replace('__GEOM__', geom))
print('wrote blueprint.html')
