# Free voices (Kokoro-82M)

This skill offers 8 voices from the free offline model. Pick one with `LV_VOICE=<id>`. Grades are the model authors'
own (hexgrad/Kokoro-82M VOICES.md); higher grades sound more natural and make fewer mistakes. The British voice
(`bm_fable`) automatically uses British pronunciation.

| Voice id | Who | Grade | Notes |
|---|---|---|---|
| `af_heart` | American female, warm | **A** | best overall |
| `af_bella` | American female, energetic | **A-** | default |
| `af_sarah` | American female | C+ | |
| `af_sky` | American female | C- | |
| `af_jessica` | American female | D | |
| `am_fenrir` | American male | C+ | |
| `am_puck` | American male, upbeat | C+ | |
| `bm_fable` | British male | C | |

Any other voice name is refused (`say.mjs` checks this list), and `setup.py` deletes the other bundled voice files.

## Blends: make your own voice
Mix any of the 8 by averaging their style vectors: `LV_VOICE="af_bella*0.6+af_heart*0.4"` (weights are optional;
`"am_fenrir+am_puck"` means 50/50). The first voice decides the accent (pronunciation rules).
Make a short preview to hear a blend before a full video.

## Speed
`LV_SPEED=0.9` slows the narration down (good for dense, formula-heavy chapters); `1.1` speeds it up for review
videos. The board animation always follows the narration timing.

## Hearing the voices
To hear a voice before a long render, make a two-scene preview: `LV_VOICE=af_heart python3 scripts/build.py preview 0 1`
(delete `audio/` and `scenes/` first if you already rendered with another voice).
