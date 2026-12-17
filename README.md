# paperfig

Matplotlib helpers for publication figures in scientific journals and PhD theses: page formats, a base style, axis limits, legends outside the axes, contour lines, and a colour-vision-deficiency check.

## Install

```bash
pip install "git+https://github.com/EliaStocco/paperfig@v0.2.0"
```

or, from a local clone, `pip install -e .`.
Pin a tag, so that a later reinstall does not change existing figures.

## Use

Each project keeps its settings locally: copy `templates/figures.py` and `templates/style.mplstyle` into the project, choose the preset, and set the fonts of the LaTeX document in the style.
A figure script then does

```python
import figures            # the project file copied from templates/
figures.setup()
fig, ax = plt.subplots(figsize=(figures.paperfig.COLUMN_WIDTH, 2.4))
```

Draw figures at `TEXT_WIDTH` or `COLUMN_WIDTH` and include them in LaTeX at natural size (no `width=`), so the font sizes of the style are the printed sizes.

## Presets

| Name | Column or half width | Text width | Maximum height | Source |
| --- | --- | --- | --- | --- |
| `aip` | 8.5 cm | 17 cm | 21.1 cm | AIP Publishing figure guidelines |
| `aps` | 246 pt (8.65 cm) | 510 pt (17.9 cm) | 85 % of 672 pt | REVTeX 4.2 `reprint,aps,prb`, measured; APS asks for 8.6 cm |
| `a4-150mm` | 72.5 mm | 150 mm | 85 % of 247 mm | A4, 150 mm text block, 25 mm top and bottom margins |

Sizes passed to `setup()` override the preset.

## Helpers

- `common_limits(*limits)`, `symmetric_limits(*limits)`: one range for several axes.
- `legend_outside(ax)`, `legends_outside(ax, groups)`: legends to the right of the axes, top edge aligned with the axes.
- `level_curves(ax, x, y, z, levels)`: contour lines in dark grey at the minimum line width.
- `cvd_delta_e(c1, c2)`: smallest colour difference under normal vision and simulated colour-vision deficiencies (Machado et al. 2009, OKLab); values of 13 or more are clearly distinguishable.
- `MIN_FONT_SIZE` (8 pt) and `MIN_LINE_WIDTH` (0.5 pt).

## History

- 0.2.0: page formats as presets and project styles via `setup()`; project-specific colours removed from the package.
- 0.1.0: first version, inside the Piezo manuscript (folder `python/`).

## Licence

MIT, see `LICENSE`.

## Test

```bash
python tests/test_basic.py
```
