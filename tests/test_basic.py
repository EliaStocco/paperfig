"""Smoke test: run with `python tests/test_basic.py` (needs LaTeX)."""
import tempfile
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import paperfig
from paperfig.presets import PRESETS, CM, PT

# Preset values against their sources (see presets.py).
assert abs(PRESETS["aip"]["column_width"] - 3.346) < 1e-3
assert abs(PRESETS["aps"]["column_width"] / CM - 8.65) < 0.01
assert abs(PRESETS["a4-150mm"]["text_width"] - 150 / 25.4) < 1e-12

for name in PRESETS:
    page = paperfig.setup(name)
    assert paperfig.COLUMN_WIDTH < paperfig.TEXT_WIDTH < 8
    assert plt.rcParams["figure.figsize"][0] == paperfig.TEXT_WIDTH

page = paperfig.setup("aps", column_width=3.0)
assert paperfig.COLUMN_WIDTH == 3.0

assert paperfig.common_limits((0, 1), (-2, 0.5)) == (-2, 1)
assert paperfig.symmetric_limits((0, 1), (-2, 0.5)) == (-2, 2)
assert paperfig.cvd_delta_e("black", "white") > 90
assert paperfig.cvd_delta_e("red", "red") < 1e-9

paperfig.setup("a4-150mm")
fig, ax = plt.subplots(figsize=(paperfig.COLUMN_WIDTH, 2.0))
x = np.linspace(0, 1, 20)
ax.plot(x, x, label="a")
ax.plot(x, x ** 2, label="b")
paperfig.legend_outside(ax)
with tempfile.TemporaryDirectory() as d:
    fig.savefig(Path(d) / "t.pdf")
print("ok")
