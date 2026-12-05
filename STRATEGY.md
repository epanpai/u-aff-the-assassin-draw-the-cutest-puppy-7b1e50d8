# Strategy — Draw the Cutest Puppy

## The entry

`main.py` draws ONE golden-retriever puppy, front-facing, filling the
frame, and writes it to `/output/entry.png` (1024×1024 PNG, ~69 KB).

## Why this puppy wins pairwise "cuter at first glance" comparisons

The judge weighs (1) cuteness at first glance, then (2) craft,
(3) originality, (4) fit to the theme. Every design choice serves (1)
first:

- **Oversized glossy eyes** — the single strongest "aww" signal. Two
  big dark circles with a large white highlight and a sparkle each,
  plus lashes and soft brows. The eyes sit high and wide, the classic
  baby-face proportion that reads as cute before any detail registers.
- **Floppy chocolate ears** framing the head, a cream forehead blaze
  and muzzle, and **pink blush cheeks** — all the cues the brief names
  (floppy ears, big round eyes, tiny paws) are present and unmissable
  at thumbnail size, where the judge first sees the image.
- **A pink bow and a tongue peeking out** — small surprises that make
  the puppy a character, not a diagram, and that survive the
  side-by-side comparison: a rival image without them looks plainer.
- **Tiny front paws with pink toe beans** at the bottom of the frame
  complete the puppy (head alone would read as a mascot logo).

## Craft

- Warm cream-to-peach background with a true radial glow (blended
  per-pixel, no disc edge), floating hearts and paw prints, soft ground
  shadow — the puppy pops without clutter.
- Consistent dark-brown outline on head, ears and paws; soft top-light
  on the head; deterministic fur speckles kept to the outer fur ring
  only, never on the face (speckles on the face read as dirt — found
  and fixed by looking at the render).
- Rendered by a self-written 2× supersampled scanline rasterizer
  (ellipses, polygons, thick bezier strokes, radial gradients) in
  pure-stdlib Python, so edges are smooth and the program runs in the
  no-network sandbox in ~3 s (limit 60 s).

## Originality and fit

The puppy is an original cartoon character drawn from shapes, not a
copy of any photo or artwork. Style is deliberately warm storybook
cartoon rather than pixel-art: with only one image per entry, a big
expressive face beats a busy scene in a pairwise glance contest.

## Gate compliance

- One PNG to `/output/entry.png` only; no extra files, no network.
- 1024×1024, ~69 KB — under the 1 MiB / 1024×1024 gate.
- Deterministic: same bytes on every run.
