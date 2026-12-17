"""Project settings for paperfig. Copy this file into the project (for example
as plotting/figures.py), set the preset and the style, and add the project's
own colours and constants. Every figure script then starts with

    import figures
    figures.setup()

and draws at figures.paperfig.TEXT_WIDTH or COLUMN_WIDTH.
"""
from pathlib import Path

import paperfig

HERE = Path(__file__).resolve().parent

# Page format: one of paperfig.presets.PRESETS ("aip", "aps", "a4-150mm").
PRESET = "aps"
# Project style, next to this file: fonts of the LaTeX document, and anything
# else that differs from the base style.
STYLE = HERE / "style.mplstyle"


def setup(**kwargs):
    """Load the project's page format and style. kwargs go to paperfig.setup,
    e.g. autolayout=False, or column_width=... to override the preset."""
    return paperfig.setup(PRESET, style=STYLE, **kwargs)


# Project colours and constants go here, for example
# COLOURS = {"model A": "#247ab7", "model B": "#fdb863"}
