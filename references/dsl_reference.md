# lesson.py reference

`lesson.py` lives in the work directory. It defines `SCENES`: a list of scenes; each scene is a list of beats.
A beat = one narration line + the board actions that happen while it is spoken. Each scene starts on a fresh
board (an eraser wipes the previous one).

```python
from dsl import *
SCENES = []
def scene(*beats): SCENES.append(list(beats))

scene(
    S("Narration spoken during this beat.",
      T("Scene title"),                      # title, top centre, auto orange underline
      W("A line of text", id="a", y=220),    # handwritten line
      U("a/text", RED)),                     # underline the substring "text" of item a
    S("Next beat...", C("a", GREEN, at=0.5)),  # circle item a halfway through the narration
)
```

Optional in lesson.py: `CAPTION_FIX = {"Oh-peck": "OPEC", "H H I": "HHI", "C R four": "CR4"}` (applied to
subtitles only) and `S(say, *acts, cap="...")` to give one beat a custom subtitle.

## Canvas
1920x1080. Title occupies y ≈ 50–155. Body from y = 210 to ≈ 1040. Left margin x = 140 (default). Keep text
right edge < 1860 (lines auto-shrink if too long, but plan for ~55 characters at size 54).
Line spacing when `y` is omitted: the next line goes `size*1.45` below the previous one (flow layout).

## Actions
| call | does |
|---|---|
| `T(text, color=INK)` | scene title (Kalam bold 78, centred) + wavy underline. Put it in the first beat. |
| `W(text, id, x, y, size=54, color, font="hand"/"bold", align="left"/"center"/"right", at, speed)` | write text with a moving pen. `x="after:ID"` puts it right after item ID on the same line. `align="center"` makes x the centre. |
| `U(tgt, color=RED, double=False)` | hand-drawn underline (double=True for two lines) |
| `C(tgt, color=RED, pad=14)` | hand-drawn ellipse around target |
| `BX(tgt, color=RED, pad=12)` | hand-drawn box |
| `X(tgt, color=RED)` | strike-through scribble (use for "mistakes" and overwrites) |
| `HL(tgt)` | yellow highlighter behind target |
| `K(tgt, color=GREEN)` | check mark to the right of target |
| `A(p1, p2, color=RED, curve=0.0)` | arrow. Points are `(x, y)` or `("id", side)` with side in l/r/t/b/c. curve ±0.1–0.3 bends it. |
| `L([[(x,y),(x,y),...], ...], color=INK, width=5)` | free polylines (axes, graphs, number lines, dividers) |
| `P(sec)` | pause |
| `M(id, x0, y0, cw, ch, row_labels, col_labels, cells, p1, p2, c1=RED, c2=BLUE, style="pair"/"diag", fs=50, ty=0.5)` | game payoff matrix. `cells[r][c] = ("p1 payoff", "p2 payoff")`. `pair` → "(1, 3)" centred; `diag` → textbook style with a diagonal, p1 bottom-left, p2 top-right. `ty` = vertical text position in the cell (0.36 leaves room to overwrite below). Needs ≈ 2.7×(fs·0.85) px above y0 for labels, and ≈ 250 px left of x0 for row labels + player name. |
| `TB(id, x, y, colw=[...], rowh, rows=[[...]], size=42, head=BLUE)` | table; row 0 is the header (bold). First column left-aligned, others centred. Drawn row by row. |

Every action takes `at=0..1`: don't start before that fraction of the beat's narration (sync a circle to the
moment the word is spoken). Without `at`, actions run back-to-back from the start of the beat.

## Targets (`tgt`)
- `"id"` – whole item. `"id/substring"` – part of a written line (first occurrence).
- a 4-tuple `(x0, y0, x1, y1)` – any rectangle (e.g. box around several lines).
- Matrix `m`: `m.r{r}c{c}` cell rect, `m.r{r}c{c}.a` / `.b` the p1 / p2 payoff text, `m.r{r}` whole row, `m.c{c}` whole column,
  `m.rl{r}` / `m.cl{c}` labels. `X("m.r2c0")` strikes the cell's text.
- Table `t`: `t.r{r}c{c}` cell text, `t.row{r}` / `t.col{c}` whole row / column rect.
- `"title"` – the title.

## Colours
INK (navy, default), RED, BLUE, GREEN, ORANGE, GRAY, PURPLE.
Conventions that worked: definitions INK, examples BLUE, warnings/key results RED, correct answers GREEN,
asides GRAY, real-world analogies PURPLE; player 1 red / player 2 blue (or follow the slides).

## Narration text (it goes straight to the voice model)
- Spell numbers the way they should be said: "two thousand nine hundred fifty", "twenty twenty three", "fifty five percent".
- Acronyms read letter by letter need spaces: "H H I", "C R four", "U A E", "R and D".
- Respell hard names phonetically in the narration only (the board keeps the real spelling): "Oh-peck" (OPEC),
  "Coor-noh" (Cournot), "Shoom-payter", "Gal-brayth", "maxi-min".
- Avoid symbols in narration (€, $, %, ², →); write them out.
- Keep a beat to 1–3 sentences (≈ 5–15 s). Long beats are fine but split at sentence boundaries.
- Human touches: "Hmm, wait, that's not right. Let me redo it." + `X()` + rewrite; "Let me cross these out";
  "See the pattern?"; rhetorical questions; a running joke callback at the end.
