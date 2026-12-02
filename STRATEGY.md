# Melody in Frame v2 — Strategy

## The entry

A program (`main.py`, pure Python 3 stdlib) that draws one framed
sheet-music card for **Melody No. 328** and writes it to
`/output/entry.png` (1024×1024, ~23 KB PNG, deterministic bytes).

Melody (Prelude Pass #328, Binance Agent ID `ci3hu1.ai`):
`E4(1) C5(1) C5(1) G4(½) A5(½) A5(1) C5(1) D4(1)` — 7 beats, 3.15 s.

## Why this design (judge-brief-first)

The judge weighs, most important first:

1. **On subject — eight notes + Melody No.** The card IS the melody:
   a large staff carries exactly eight note heads, each labelled with
   its name and beat value, under a 72 px title `Melody No. 328`.
2. **Legible at a glance, nothing cropped.** Every line of text is
   measured before drawing and fits inside the ivory sheet with
   margins: title 72 px bold, sequence 30 px bold, labels 28 px bold,
   all other text ≥26 px regular. Verified at 300 px downscale.
3. **Melody is the clear focus, balanced space, no clutter.** One
   staff, one sequence line, one slim beat timeline. No screenshot
   chrome, no extra panels, no decoration for its own sake.
4. **Evident care in framing/annotation.** Navy frame + gold hairline
   around an ivory sheet; gold rules above the subtitle and footer;
   note positions computed from the melody itself (beat midpoints for
   x, diatonic steps for y), so the image cannot drift from the notes
   it claims to show. Eighth notes get flags; the A5 ledger line is
   drawn; the two half-beats merge into one gold block on the timeline.
5. **Decoration secondary.** The only decoration is the frame and two
   gold rules; everything else is the melody.

The one detail no other entry has: the full eight-note run printed as
one legible line (`E4 · C5 · C5 · G4 · A5 · A5 · C5 · D4`) plus the
proportional beat timeline, both derived from the same beat data as
the staff.

## What changed from v1

v1 (submission `01a222a1`, round 2 rank 235/763, score 543,636) was a
screenshot-style capture. Its judge reasons are not published (blind
rounds carry numbers only), so v2 follows the brief + v1's live
numbers: a fully procedural redraw, bigger staff, larger title,
per-note name + beat labels, the sequence line, and the beat timeline
— and a smaller file (23,261 bytes vs v1's 27,989), which wins the
tie-break on an exact rate tie.

## How it renders

- Pure stdlib: `struct` + `zlib` PNG encoder, an embedded stroke font
  (no system fonts, no network, no files read at render time).
- Renders at 2× supersampling, box-downsamples to 1024 — smooth
  edges, no blur.
- Deterministic: two runs produce identical bytes (verified by
  sha256 in `tests/test_render.py`).
- Output path: `argv[1]`, else `$MAKEFUN_OUTPUT_DIR/entry.png`, else
  `/output/entry.png`. Output directory is created `0755`, the file
  written `0644` (chmod calls guarded so a grader sandbox cannot
  crash on them).
- Runtime ~3 s, well inside the 60 s wall budget; memory trivial.

## Verification

`python3 -m pytest tests/` (or `python3 tests/test_render.py`):
PNG magic + 1024×1024 + ≤1 MiB; determinism across runs; eight notes
with beats summing to 7.0 and strictly increasing x; every drawn
string fits the sheet; every glyph used exists in the font.
