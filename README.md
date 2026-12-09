# Whiteboard Lecture Video skill

An [Agent Skills](https://agentskills.io) skill (the open `SKILL.md` format), so it works with **Claude**
(Claude Code and the Claude apps), **OpenAI Codex**, **GitHub Copilot**, **Gemini CLI**, **Cursor** and other
agents that support the standard.

Turns your slides, a PDF chapter or your notes into a narrated **whiteboard explainer video**:

- a marker pen handwrites everything on a paper board, then underlines, circles, boxes, highlights, draws arrows,
  crosses things out and writes corrections, like a real teacher (it even makes a small mistake and fixes it)
- tables, graphs and game-theory payoff matrices are drawn live
- an eraser wipes the board between topics, with soft marker and eraser sounds
- extra everyday examples and worked number examples beyond what the slides say
- **subtitles**: a track you can switch on/off inside the MP4, plus a separate `.srt` file (or burned into the picture)
- narration by a **free offline voice** (always available), or by **ElevenLabs** if you want and have a key

Output: a 1080p MP4 + `.srt`. A ~45-slide chapter makes roughly a 25–30 minute video and takes about an hour to build.

## What it looks like

Screenshots from a real video made with this skill (Chapter 14, *Oligopoly*, 29 minutes).

| | |
|---|---|
| ![Intro: title, everyday examples boxed](screenshots/01_intro.jpg) | ![The narrator makes a mistake, crosses it out and corrects it](screenshots/02_hhi_mistake_fixed.jpg) |
| **Intro:** title underlined twice, everyday examples written and boxed | **Human touch:** "2,590… oops!" gets crossed out and corrected to 2,950 |
| ![Pen circling cells of a payoff matrix](screenshots/03_pen_circling_payoff_matrix.jpg) | ![Pen drawing a price graph](screenshots/04_drawing_a_graph.jpg) |
| **Live drawing:** the pen circles cells of the prisoners' dilemma matrix as they're explained | **Graphs:** the oil-price jump is drawn while the narrator talks about the 1970s |
| ![3x3 price game with best responses underlined](screenshots/05_price_competition_game.jpg) | ![Overwriting a row changes the equilibrium](screenshots/06_overwrite_changes_equilibrium.jpg) |
| **Worked games:** best responses underlined, the Nash equilibrium circled | **Overwrites:** old payoffs struck out, new ones written in, the answer updated |
| ![Recap with check marks](screenshots/07_recap.jpg) | ![Subtitles burned into the picture](screenshots/08_burned_in_subtitles.jpg) |
| **Recap:** every key point gets a check mark | **Subtitles:** optional burned-in style (switchable subtitles are the default) |

---

## 0. Install it for your agent

**Easiest: run the installer** from inside the unzipped `whiteboard-lecture-video` folder:

```bash
bash install.sh                                        # macOS / Linux: every agent on this computer
bash install.sh --project                              # only for the project folder you're in
powershell -ExecutionPolicy Bypass -File install.ps1   # Windows
```

It puts the skill in the shared `~/.agents/skills/` folder (read by Codex, Gemini CLI, GitHub Copilot, Cursor and
others) and adds a link or copy for Claude Code (`~/.claude/skills/`) and Cursor (`~/.cursor/skills/`) if you have them.
Then restart your agent or open a new session.

**Or copy the folder by hand** to where your agent looks:

| Agent | Personal (all projects) | One project only |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Claude app (claude.ai / desktop / mobile) | upload `whiteboard-lecture-video.skill` (or the zipped folder) in the app's Skills settings | — |
| OpenAI Codex (CLI / IDE) | `~/.agents/skills/` | `.agents/skills/` |
| GitHub Copilot (CLI, VS Code agent mode, coding agent) | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/`, `.agents/skills/` or `.claude/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` or `.agents/skills/` |

The folder must keep its name, `whiteboard-lecture-video`. Folder locations differ a little between tool versions;
if your agent doesn't list the skill, check its docs for "skills" and use the folder it names.
With the cross-agent CLI you can also run `npx skills add <path-or-git-url-of-this-folder>` and pick your agents.

**Requirements on the machine that runs it:** python 3 (with numpy, pillow, scipy), Node.js 22+, and ffmpeg.
The first run installs the fonts and the free voice (~1.5 GB including the converted model) into `~/lecture-video-assets`.
Cloud agents (Claude app, Codex cloud, Copilot coding agent) usually have these tools already.

---

## 1. How to ask for a video

Attach your file (PDF, slides, notes) and say what you want. The simplest prompt works:

> Make a whiteboard video explaining the attached slides.

Everything else has sensible defaults: free voice **Bella**, **no** background music, subtitles as a switchable track,
every slide covered with added examples.

### Prompt template (copy, fill in what you care about, delete the rest)

```
Use the whiteboard-lecture-video skill to make a video from the attached <slides / chapter / notes>.
- Audience: <e.g. 2nd-year economics students / high school / beginners>
- Length: <full coverage / about 10 minutes / only slides 12-25>
- Voice: <free voice: Heart, Bella, Emma (British), Nicole, Fenrir, Michael, Puck, George (British)... or a blend
          OR ElevenLabs: Brian / George / Liam / Bill / Matilda / Lily / Sarah / Alice>
- Speed: <normal / a bit slower / a bit faster>
- Examples: <e.g. use examples from Turkey / from sports / from tech companies>
- Subtitles: <switchable (default) / burned into the video / none>
- Music: <none (default) / soft lo-fi in the background>
- Language: <English (default)>
```

### Example prompts

| You want | Say |
|---|---|
| The default | "Use the whiteboard-lecture-video skill on the attached PDF." |
| A different free voice | "Make the video with the Heart voice." or "...with the British Emma voice." |
| Your own voice mix | "Use a 50/50 blend of Michael and George, a little slower." |
| A short version | "Only cover slides 13 to 35 (the game theory part), about 10 minutes." |
| Local examples | "Add examples from Turkey and from student life wherever it helps." |
| Burned-in subtitles | "Burn the subtitles into the video (for Instagram/TikTok)." |
| ElevenLabs | "Use ElevenLabs with the George voice. My key is already set up." |
| Cheapest ElevenLabs | "Use ElevenLabs Flash with Brian, and tell me the credit cost before you start." |
| Fix one part afterwards | "In the HHI scene, slow down and add another numeric example." (only that scene is rebuilt) |
| Change the voice afterwards | "Redo the narration with the Emma voice." (narration and video are rebuilt; the script stays) |

**Tips for better videos**
- Attach the **original file**, not screenshots; scanned or picture-only pages are fine too (the agent looks at them as images).
- Say who the video is for, since it changes the pace and the examples.
- Ask for a **preview first** if you want to check the style: "Send me a preview of the first two scenes before the full render."
- If your teacher uses specific notation or terms, say so ("call it 'best response', underline best responses in red").

---

## 2. Voices

### Free voice (always available, the default)
Kokoro-82M runs offline on the machine your agent uses: no account, no key, no limits, no usage restrictions.
The first time, the agent asks your OK to install it (two npm packages, about 90 MB).

**28 voices**, American and British, female and male. The best ones, by the model authors' own quality grades:

| Voice | Who | Grade |
|---|---|---|
| **Heart** (`af_heart`) | American female, warm | A |
| **Bella** (`af_bella`) | American female, energetic (default) | A- |
| **Emma** (`bf_emma`) | British female | B- |
| **Nicole** (`af_nicole`) | American female, soft and whispery | B- |
| **Fenrir**, **Michael**, **Puck** | American male | C+ |
| **Aoede**, **Kore**, **Sarah** | American female | C+ |
| **George**, **Fable** (`bm_`) | British male | C |

Full list, blends and speed: [`references/voices.md`](references/voices.md).

- **Blend two voices** into a new one: *"use a 60/40 blend of Bella and Emma"* (`af_bella*0.6+bf_emma*0.4`).
- **Change the speed**: *"make the narration a bit slower"* (speed 0.9) for dense, formula-heavy chapters.
- **Try before you commit**: *"send me a preview of the first two scenes with the Emma voice"*.

### ElevenLabs (optional, more human-sounding)
Use it only if you want to. You need your own ElevenLabs account and API key. Before spending anything, the agent shows
you how many credits the video needs and how many you have left, and waits for your OK.

**If ElevenLabs can't be used** (no key, no network access, not enough credits), the skill automatically switches
to the free voice and tells you. You always get a video.

**Free ElevenLabs plan (December 2026):** 10,000 credits a month, which is about **20 minutes** of speech with Flash v2.5
(the skill's default ElevenLabs model, half price per character) or about **10 minutes** with Multilingual v2 / v3 / v4.
It's for personal, non-commercial use, and ElevenLabs requires attribution if you publish it. A full chapter
(~22,000 characters) doesn't fit in one free month: make a shorter video, split it over months, upgrade to Starter, or use the free voice.

| ElevenLabs model | Free minutes / month | Good for |
|---|---|---|
| `eleven_flash_v2_5` (default) | ~20 | lectures on a budget, fast |
| `eleven_multilingual_v2` | ~10 | most stable long narration, reads numbers well |
| `eleven_v3`, `eleven_v4` | ~10 | most expressive and emotional |

Narration voices: Brian (deep US male), George (warm British male), Liam (young US male), Bill (older US male),
Matilda (friendly US female), Lily (warm British female), Sarah (soft US female), Alice (confident British female).
You can also use any voice from your ElevenLabs "My Voices" list by giving its voice ID.
*ElevenLabs' help center says its default voices expire on 31 December 2026. If one stops working, pick a voice from your
own list or the Voice Library and give the agent its voice ID.*

---

## 3. Setting up your ElevenLabs API key (only if you want ElevenLabs)

### Step 1: create the key
1. Sign in at **elevenlabs.io** (a free account is enough).
2. Go to **Developers → API keys** (or your profile menu → API keys) and click **Create API key**.
3. Give it a name like `lecture-videos`. If it asks for permissions, allow **Text to Speech** and **User → Read**
   (the skill reads your remaining credits). Optionally set a credit limit on the key.
4. Copy the key. It starts with `sk_` and is shown only once.

> ⚠️ **Never paste your API key into the chat** or into a file you share. Your agent doesn't need to see it; the skill
> reads it directly from your computer. If a key ever leaks, delete it on elevenlabs.io and make a new one.

### Step 2: put the key where the skill can read it

The skill looks for the key in this order:
1. the environment variable **`ELEVENLABS_API_KEY`**
2. the first line of the file **`~/.elevenlabs_api_key`** (in your home folder)

Pick **one** of these, depending on where your agent runs:

**A) An agent running on your own computer (recommended for ElevenLabs)**

Claude Code, Codex CLI, Gemini CLI, Copilot CLI / VS Code and Cursor all inherit your environment variables.

- *macOS / Linux, environment variable* (add to `~/.zshrc` or `~/.bashrc`, then open a new terminal):
  ```bash
  export ELEVENLABS_API_KEY="sk_your_key_here"
  ```
- *Windows* (PowerShell, then open a new terminal):
  ```powershell
  setx ELEVENLABS_API_KEY "sk_your_key_here"
  ```
- *Or a key file*, which works on every OS:
  ```bash
  echo "sk_your_key_here" > ~/.elevenlabs_api_key && chmod 600 ~/.elevenlabs_api_key
  ```
- *Claude Code only, alternative*: in `~/.claude/settings.json` add
  `"env": { "ELEVENLABS_API_KEY": "sk_your_key_here" }`
  (keep this file private; don't commit it to git).

**B) A cloud agent (Claude app, Codex cloud, GitHub Copilot coding agent, ...)**

Cloud workspaces usually block unknown websites and start fresh each time. Two things are needed:
1. **Network access to `api.elevenlabs.io`.** Add it to the agent's allowed domains:
   - Claude app: claude.ai → **Settings → Capabilities** → allowed domains (Team/Enterprise: your admin; not
     available on the Free plan).
   - Codex cloud: the environment's **internet access** settings → allow `api.elevenlabs.io`.
   - Copilot coding agent: the repository's Copilot **firewall / allowlist** settings.
2. **The key as a secret, not in the chat.** Use the agent's secrets / environment-variable settings and name it
   `ELEVENLABS_API_KEY`. In the Claude desktop app you can instead put a text file `elevenlabs_api_key.txt`
   (containing only the key) in a folder connected with **+ → Add folder**, and say: *"Use ElevenLabs. My key is in
   elevenlabs_api_key.txt in my connected folder; install it as ~/.elevenlabs_api_key without printing it."*

If either step isn't possible, simply don't mention ElevenLabs. The free voice works everywhere.

### Step 3: ask for it
> Use ElevenLabs with the Brian voice for the narration.

The agent will reply with something like *"about 11,200 credits needed, you have 9,800 left"* and wait. Answer *yes*, choose
a shorter video, or say *use the free voice instead*.

---

## 4. What you get back
- `Your Topic Explained.mp4`: 1080p video, normalized loudness, switchable English subtitle track
- `Your Topic Explained.srt`: the same subtitles as a file (upload it to YouTube, or open it in VLC)
- an early `preview.mp4` of the first scenes, if you asked for it

## 5. Troubleshooting
| Problem | What to do |
|---|---|
| "ElevenLabs not used: no API key" | The key isn't where the skill looks (section 3). The video was made with the free voice. |
| "cannot reach api.elevenlabs.io" | The workspace has no network access to ElevenLabs. Allow the domain (3B) or run the agent on your own computer (3A). |
| "needs N credits but only M are left" | Shorter video, wait for next month's credits, upgrade, or use the free voice. |
| A word is pronounced wrong (free voice) | Ask the agent to respell it phonetically in the narration (e.g. "Oh-peck" for OPEC); subtitles still show the real word. |
| Text overlaps on the board | Tell the agent which scene; only that scene is re-rendered. |
| Want music after all | "Add a soft lo-fi background track." (only the audio is remixed) |

## 6. What's inside the skill
```
SKILL.md                          instructions the agent follows (Agent Skills format)
LICENSE                           MIT for the skill; third-party licenses listed
install.sh / install.ps1          installs the skill for every agent on your computer
README.md                         this file
screenshots/                      example frames shown above
scripts/setup.py (setup.sh)       one-time install of fonts + free voice (macOS / Linux / Windows)
scripts/pdf_pages.py              renders PDF pages to images so the agent can read tables and charts
scripts/build.py                  the pipeline: check, tts, render, audio, subtitles, final
scripts/engine.py, dsl.py         whiteboard animation engine and lesson-script format
scripts/say.mjs, dequant.py       free voice (Kokoro) with output checks
scripts/el_say.py                 ElevenLabs voice
scripts/music_synth.py            optional procedural lo-fi music
references/dsl_reference.md       lesson-script format reference
references/example_lesson_oligopoly.py   complete worked example (Chapter 14, Oligopoly)
```
