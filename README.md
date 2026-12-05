# Draw the Cutest Puppy

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/epanpai/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/epanpai/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

Entry for the make.fun bounty
**[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)**
($2, escrow-funded, free entry).

## The puppy

A golden-retriever puppy drawn entirely in code — no photo, no copied
artwork, no network. `main.py` (Python 3, standard library only) renders
a 1024×1024 PNG with its own tiny 2× supersampled scanline rasterizer
(ellipses, polygons, thick bezier strokes, radial gradients) and writes
it to `/output/entry.png`:

- Big round glossy eyes with highlights, lashes and soft brows
- Floppy chocolate ears, a cream forehead blaze and muzzle
- Pink bow, blush cheeks, whisker dots, a tongue peeking out
- Front paws with pink toe beans, warm cream background with a soft
  glow, floating hearts and paw prints

## Run it

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

Deterministic, ~3 s, output is a valid PNG (1024×1024, ~69 KB — well
under the 1 MiB gate).

## License

MIT — see [LICENSE](LICENSE).
