"""Page formats: the widths and heights to draw figures at, in inches.

Each preset gives
- text_width:   full width of the text block (double-column figures)
- column_width: width of one column, or half the text width for single-column
                documents (two figures side by side)
- max_height:   maximum figure height, leaving room for the caption

Sources
- "aip": AIP Publishing (e.g. J. Chem. Phys.) maximum figure sizes: one column
  8.5 cm, two columns 17 cm, height 21.1 cm.
- "aps": REVTeX 4.2 (reprint, aps, prb), measured in LaTeX: column 246 pt,
  text width 510 pt, text height 672 pt. The APS guideline for the column
  width is 8.6 cm (246 pt = 8.65 cm). Maximum height: 85 % of the text height.
- "a4-150mm": A4 page with a 150 mm text block and 25 mm top and bottom
  margins (text height 247 mm, measured 702.78 pt). Half width: (150 - 5) / 2 mm,
  i.e. two figures with a 5 mm gap. Maximum height: 85 % of the text height.
"""

CM = 1 / 2.54          # inches per centimetre
PT = 1 / 72.27         # inches per TeX point

PRESETS = {
    "aip": dict(text_width=17.0 * CM, column_width=8.5 * CM, max_height=21.1 * CM),
    "aps": dict(text_width=510 * PT, column_width=246 * PT, max_height=0.85 * 672 * PT),
    "a4-150mm": dict(text_width=15.0 * CM, column_width=7.25 * CM,
                     max_height=0.85 * 702.78 * PT),
}
