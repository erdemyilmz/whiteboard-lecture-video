# Free voices (Kokoro-82M)

28 voices ship with the free offline model. Pick one with `LV_VOICE=<id>`. Grades are the model authors' own
(hexgrad/Kokoro-82M VOICES.md); higher grades sound more natural and make fewer mistakes. British voices (`bf_`, `bm_`)
automatically use British pronunciation.

## Recommended

| Voice id | Who | Grade | Good for |
|---|---|---|---|
| `af_heart` | American female, warm | **A** | best overall; friendly lectures |
| `af_bella` | American female, energetic | **A-** | default; lively explainers |
| `bf_emma` | British female | **B-** | best British voice; calm, clear |
| `af_nicole` | American female, soft and whispery | B- | quiet, ASMR-like study videos (can sound breathy) |
| `am_fenrir` | American male | C+ | best male options (with michael and puck) |
| `am_michael` | American male | C+ | steady, neutral narration |
| `am_puck` | American male, upbeat | C+ | lighter, more playful tone |
| `af_aoede`, `af_kore`, `af_sarah` | American female | C+ | alternatives to heart/bella |
| `bm_george`, `bm_fable` | British male | C | best British male voices |
| `bf_isabella` | British female | C | alternative to emma |

## The rest (usable, but weaker)
`af_alloy` (C), `af_nova` (C), `af_sky` (C-), `bm_lewis` (D+), `af_jessica`, `af_river`, `am_echo`, `am_eric`, `am_liam`,
`am_onyx`, `bf_alice`, `bf_lily`, `bm_daniel` (all D), `am_santa` (D-, a novelty Santa voice), `am_adam` (F+).

## Blends: make your own voice
Mix voices by averaging their style vectors: `LV_VOICE="af_bella*0.6+bf_emma*0.4"` (weights are optional;
`"am_michael+bm_george"` means 50/50). The first voice decides the accent (pronunciation rules).
Tested blends (both generate clean audio):
- `af_bella*0.5+bf_emma*0.5`: halfway between Bella and Emma (American pronunciation)
- `am_michael*0.5+bm_george*0.5`: halfway between Michael and George (American pronunciation)
Any combination works; make a short preview to hear it before a full video.

## Speed
`LV_SPEED=0.9` slows the narration down (good for dense, formula-heavy chapters); `1.1` speeds it up for review
videos. The board animation always follows the narration timing.

## Hearing the voices
To hear any voice before a long render, make a two-scene preview: `LV_VOICE=bf_emma python3 scripts/build.py preview 0 1`
(delete `audio/` and `scenes/` first if you already rendered with another voice).
