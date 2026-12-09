---
name: whiteboard-lecture-video
description: Turns lecture slides, a PDF chapter or notes into a narrated whiteboard explainer video (MP4 + subtitles) where a pen handwrites, underlines, circles and corrects like a teacher, with a free offline voice or ElevenLabs. Use when asked for a video that explains slides, a chapter, lecture notes or a topic.
license: MIT (skill code). Kokoro voice model Apache-2.0; Patrick Hand and Kalam fonts SIL OFL 1.1. See LICENSE.
compatibility: Needs a shell, python3 (numpy, pillow, scipy), node >= 22 with npm, and ffmpeg; about 1.5 GB disk and 4+ GB RAM. Network only for the one-time npm/pip install and for the optional ElevenLabs voice.
metadata:
  version: "1.4"
  standard: "agentskills.io"
---

# Whiteboard lecture video

Produces a 1080p/30fps MP4: off-white paper board, handwritten text revealed by a moving marker pen,
hand-drawn underlines / circles / boxes / arrows / highlights, strike-throughs and overwrites, payoff matrices
and tables drawn live, an eraser wipe between scenes, marker scratch sounds, narration (free offline Kokoro-82M
voice, or ElevenLabs) and synced subtitles (soft track + .srt, optional burn-in).
A ~45-slide chapter → ≈ 25–30 min video, ≈ 1 h of wall time on 2 CPU cores.

**Paths.** `SKILL_DIR` below = the folder containing this SKILL.md. Work in a fresh directory (`WORK`) that will hold
`lesson.py` and every output; run commands from there. Everything is plain python/node/ffmpeg run from a shell,
so it works the same in any agent. `README.md` is the human guide (example prompts, installing for each agent,
ElevenLabs key setup); point users to it when they ask how to use the skill.

**Long commands.** `tts` and `render` can take tens of minutes. If your agent's shell has a time limit, run them in
the background and poll, or run them in parts (`render 0 1 2`, `render 3 4 5`, ...). Every step resumes: finished
clips and scenes are kept.

## Workflow

### 0. Ask only what changes the build
If not stated: voice and whether they want background music (default **none**). Don't ask anything else; start.
- **Free voice (default, offline, unlimited, always available):** 8 voices, listed with grades in
  `references/voices.md`: `af_heart` (A), `af_bella` (A-, default), `af_sarah`, `af_sky`, `af_jessica`
  (American female), `am_fenrir`, `am_puck` (American male), `bm_fable` (British male). No other voices are offered.
  Blend them with `LV_VOICE="af_bella*0.6+af_heart*0.4"`; slow down with `LV_SPEED=0.9`.
- **ElevenLabs (optional, more human):** only when the user asks for it; see "ElevenLabs voice". Whenever
  ElevenLabs comes up, also mention that the free voice is available.

### 1. One-time setup (≈ 1–2 min)
```bash
python3 SKILL_DIR/scripts/setup.py      # assets go to ~/lecture-video-assets (override with LV_ASSETS)
```
It npm-installs two handwriting fonts and the voice (`kokoro-q8-shards` + `kokoro-local-runtime`, unofficial npm
repackagings of the Apache-2.0 Kokoro model; **get the user's OK before the first install**), joins and checksums
the model, then **dequantizes it to float32** (`dequant.py`). Don't skip that step: the int8 model returns NaN
(silence) or noise for roughly 1 in 5 sentences.

### 2. Read the source completely
Extract all the text, then **look at** every page that has pictures, tables, matrices or charts, because those are
usually images:
```bash
python3 SKILL_DIR/scripts/pdf_pages.py slides.pdf all pages/   # PNG per page + text length (low = picture page)
```
Open the PNGs with your image-viewing tool. For .pptx/.docx, convert to PDF first
(`soffice --headless --convert-to pdf file.pptx`) if LibreOffice is available. Transcribe numbers exactly, and
**verify any worked answer yourself** (e.g. recompute Nash equilibria from best responses) before it goes on the board.

### 3. Write `WORK/lesson.py`
Format and every action: `references/dsl_reference.md`. Full worked example (36 scenes, oligopoly chapter):
`references/example_lesson_oligopoly.py`; copy its patterns.
- One scene per slide idea, **every** slide covered in order, then a recap scene.
- Don't just read the slides: add one concrete everyday example per concept (local to the user if known), a worked
  numeric example for every formula, and a real-world application.
- Make the teacher act human: underline/circle exactly when the word is said (`at=`), one deliberate arithmetic slip
  that gets crossed out and corrected, an "overwrite" moment (strike old values, write new ones, show what changes),
  arrows from notes to what they explain, check marks on the recap.
- Narration is conversational and spelled for speech (numbers in words, "H H I", phonetic names); set
  `CAPTION_FIX` so subtitles show the real spelling.

### 4. Check the layout before any audio or rendering
```bash
python3 SKILL_DIR/scripts/build.py check
```
Fix every `OVERLAP` / `OUT OF BOUNDS` warning, then **look at** `check/sheet*.png` (4 final boards per image): fix
text colliding with circles, matrices or labels, oversized circles, crowded corners. Iterate until clean.
`build.py snap N` saves full-size mid-animation frames of scene N (pen, wipe) to `check/`.

### 5. Narration
```bash
LV_VOICE=af_bella python3 SKILL_DIR/scripts/build.py tts
```
Each sentence chunk is validated (finite, sane loudness, not mostly silent, plausible duration) and retried with
small variations; `FAIL` lines name any chunk that couldn't be made. The final report lists missing or silent clips:
delete those wavs and rerun `tts` to redo only them. Changing a beat's text = delete its wav and rerun.
Changing the voice = delete `audio/` and `scenes/` (timing changes).

### ElevenLabs voice (optional)
`scripts/el_say.py` replaces the free voice when `LV_TTS=elevenlabs`. Each beat is sent with its neighbours as
`previous_text`/`next_text`, and ElevenLabs' character timestamps drive the subtitles.
1. The key is read from `ELEVENLABS_API_KEY` or the first line of `~/.elevenlabs_api_key` (user setup: README
   section 3). Never ask the user to paste the key into chat, and never print, echo, `cat` or log it. If they give it
   as a file, copy it into place without reading it out (`install -m 600 <file> ~/.elevenlabs_api_key`). If they paste
   it into chat anyway, suggest rotating it afterwards.
2. `LV_TTS=elevenlabs LV_EL_VOICE=Brian LV_EL_MODEL=eleven_flash_v2_5 python3 SKILL_DIR/scripts/build.py tts`
   checks the key, network access and remaining credits, prints the estimate, and stops. Tell the user both numbers;
   continue only after they agree, by re-running with `LV_EL_OK=1`. If the key, network or credits are missing it
   **falls back to the free voice automatically** and says why (`LV_EL_STRICT=1` makes it stop instead). Tell the
   user which voice was used. One video never mixes the two engines (`audio/.engine` guards this).
3. Free plan: 10,000 credits/month ≈ 20,000 characters (≈ 20 min) with Flash v2.5 / v4 Turbo, or ≈ 10,000 characters
   (≈ 10 min) with Multilingual v2 / v3 / v4; non-commercial, attribution required. A full chapter (~22,000 characters)
   doesn't fit one free month: suggest a shorter script, splitting across months, a paid plan, or the free voice.
4. Narration voices (`LV_EL_VOICE`, name or raw voice_id): Brian, George, Liam, Bill, Matilda, Lily, Sarah, Alice.
   Models: `eleven_flash_v2_5` (default, cheapest), `eleven_multilingual_v2` (steadiest long-form), `eleven_v3` /
   `eleven_v4` (most expressive). ElevenLabs' help center says default voices expire 31 Dec 2026; if a voice_id
   stops working, use one from the user's "My Voices" or the Voice Library.

### 6. Preview, render, mix
```bash
python3 SKILL_DIR/scripts/build.py preview 0 1   # first two scenes -> preview.mp4; send it early for feedback
python3 SKILL_DIR/scripts/build.py render        # all scenes -> scenes/sXX.mp4 (≈ 2x real time, 2 processes)
python3 SKILL_DIR/scripts/build.py audio         # mix.wav: narration + marker/eraser sounds (+ LV_MUSIC bed)
python3 SKILL_DIR/scripts/build.py final "Topic Explained.mp4"
```
Render only after `tts` finished (scene timing comes from the narration). Rendered scenes are reused; to redo one
after editing it, delete `scenes/sXX.mp4` **and** the next scene's file (its eraser wipe shows this scene's board).
Optional music: `python3 SKILL_DIR/scripts/music_synth.py bed.wav` (procedural lo-fi) or any wav, then
`LV_MUSIC=bed.wav` for the `audio` step. `LV_HEADER="Ch. 14 | Oligopoly"` adds a small corner tag.

### Subtitles
Built from the real narration timing. `final` embeds a soft English subtitle track (viewers can toggle it) **and**
writes `<video name>.srt` next to the MP4. `LV_BURN=1 ... build.py final out.mp4` burns them into the picture
instead (re-encodes; needs ffmpeg with libass); keep important board content above y ≈ 900 then.
`build.py subs` writes only `subs.srt`. Per-beat custom caption: `S("spoken...", ..., cap="caption text")`.

### 7. Verify, then deliver
Check scene durations equal planned frames, audio level is steady minute by minute (no silent stretches), and look
at a few frames of the final file. Deliver the MP4 and `.srt` with a short summary of what's covered and which
examples were added.

## Gotchas learned the hard way
- Int8 Kokoro gives NaN/garbage on many inputs; the float32 dequantized model fixes it (and is faster).
- `af_heart` gave near-silence with the int8 model; with the float32 model it works and is the top-graded voice.
- British voices need British phonemes (`say.mjs` picks them from the `bf_`/`bm_` prefix); with American phonemes their accent comes out mixed.
- Sandboxed agents often block arbitrary hosts (hosted music files, api.elevenlabs.io); the procedural music bed and
  the free voice are the fallbacks.
- 30 min of 48 kHz float64 audio plus rendering ran out of memory at 8 GB; `build.py` uses float32 mono.
- Payoff-matrix labels need ≈ 140 px above and ≈ 250 px to the left; put notes below or to the right.
- No photos of real people, logos or copyrighted characters on the board; write names instead.
