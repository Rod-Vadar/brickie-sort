# Film Strip Explorer

Film Strip Explorer is a standalone desktop visualisation of square boundaries and difference-of-squares factorisation. It is a research and educational tool, separate from the published Brickie Sort v3 implementation.

Run with Python 3.14 and Tkinter installed:

```console
python research-v4/film_strip_explorer.py
```

Set the offsets independently, drag the canvas to pan, and use the mouse wheel to zoom. Enter a position to jump to it; hover over an odd strip to inspect its blocks, or select a green alignment to see the corresponding arithmetic. Both strips start at their own offsets and extend to the right. Only the visible section is generated.

For example, set A to 0 and B to 87, then go to position 256. The alignment shows `16² − 13² = 87` and `3 × 29 = 87`. Equal offsets align corresponding squares and are not a factorisation.

To run the mathematical tests:

```console
python research-v4/test_film_strip_explorer.py -v
```

The visualisation demonstrates the mathematical relationship; it does not establish a faster general factorisation algorithm. See [Film Strip Sort](film-strip-sort.md) for the underlying research concept and its limitations.
