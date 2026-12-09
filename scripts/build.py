"""Whiteboard lecture video pipeline.

Run from the WORK directory that contains lesson.py (or set LV_WORK):
  python3 build.py check            # plan every scene, print layout warnings, write check/sheetNN.png contact sheets
  python3 build.py snap 8           # full-size mid-animation frames of scene 8 -> check/anim_*.png
  python3 build.py tts              # synthesize narration (2 parallel workers) -> audio/sXX_bYY.wav, then verify
  python3 build.py render           # render every scene -> scenes/sXX.mp4 (2 processes)
  python3 build.py audio            # narration + marker/eraser sfx (+ optional music) -> mix.wav
  python3 build.py subs             # subtitles from narration timing -> subs.srt
  python3 build.py final out.mp4    # join scenes + mix + subtitles (soft track + out.srt), -16 LUFS. LV_BURN=1 burns them in
  python3 build.py all out.mp4      # tts -> render -> audio -> final
  python3 build.py preview 0 1      # quick preview of chosen scenes -> preview.mp4
Env: LV_VOICE is one of 8 voices or a blend, e.g. "af_bella*0.6+af_heart*0.4" (see references/voices.md); LV_TTS=elevenlabs (+ ELEVENLABS_API_KEY, LV_EL_VOICE, LV_EL_MODEL, LV_EL_OK=1), LV_BURN=1 (burn subtitles into the picture), LV_VOICE (default af_bella), LV_SPEED (1.0), LV_MUSIC=/path/loop.wav (optional bed, ducked), LV_HEADER (corner tag text),
     LV_ASSETS (default ~/lecture-video-assets).
"""
import os, sys, wave, json, subprocess, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.abspath(os.environ.get("LV_WORK", os.getcwd()))
sys.path[:0] = [HERE, WORK]  # skill scripts win over same-named files in WORK; lesson.py comes from WORK
import engine  # noqa: E402
import lesson  # noqa: E402  (WORK/lesson.py)

FPS = 30
ASSETS = engine.ASSETS
os.makedirs(f"{WORK}/scenes", exist_ok=True)
os.makedirs(f"{WORK}/audio", exist_ok=True)
os.makedirs(f"{WORK}/check", exist_ok=True)
N_SC = len(lesson.SCENES)


def apath(si, bi):
    return f"{WORK}/audio/s{si:02d}_b{bi:02d}.wav"


def adur(si, bi, text):
    p = apath(si, bi)
    if os.path.exists(p):
        w = wave.open(p)
        return w.getnframes() / w.getframerate()
    return len(text.split()) / 2.5  # estimate (~150 wpm) before narration exists


def plan(si):
    sc = lesson.SCENES[si]
    return engine.plan_scene(si, sc, [adur(si, bi, b["say"]) for bi, b in enumerate(sc)])


# ───────────────────────── check ─────────────────────────
def cmd_check():
    from PIL import Image
    paper = engine.make_paper()
    total = 0
    for si in range(N_SC):
        p = plan(si)
        total += p["total"]
        for w in p["warn"]:
            print(f"scene {si}: {w}")
        engine.final_board(p, paper).resize((960, 540)).save(f"{WORK}/check/s{si:02d}.png")
    fs = sorted(glob.glob(f"{WORK}/check/s??.png"))
    for k in range(0, len(fs), 4):
        sheet = Image.new("RGB", (1920, 1080), "white")
        for i, f in enumerate(fs[k:k + 4]):
            sheet.paste(Image.open(f), ((i % 2) * 960, (i // 2) * 540))
        sheet.save(f"{WORK}/check/sheet{k // 4:02d}.png")
    print(f"{N_SC} scenes, est. length {total / FPS / 60:.1f} min. Contact sheets in {WORK}/check/sheet*.png")


def cmd_snap(si):
    paper = engine.make_paper()
    p = plan(si)
    prev = engine.final_board(plan(si - 1), paper) if si > 0 else None
    items = p["items"]
    fs = {12} | {(it[2] + it[3]) // 2 for it in items[:: max(1, len(items) // 5)]}
    snaps, _ = engine.render_scene(si, p, prev, paper, None, only_frames=fs)
    for i, f in enumerate(sorted(snaps)):
        snaps[f].save(f"{WORK}/check/anim_{si:02d}_{i}.png")
    print("frames", sorted(snaps))


# ───────────────────────── tts ─────────────────────────
def cmd_tts():
    if os.environ.get("LV_TTS", "kokoro") == "elevenlabs":
        return cmd_tts_elevenlabs()
    _engine_guard("kokoro")
    voice = os.environ.get("LV_VOICE", "af_bella")
    speed = float(os.environ.get("LV_SPEED", "1.0"))
    jobs = []
    for si, sc in enumerate(lesson.SCENES):
        for bi, b in enumerate(sc):
            if not os.path.exists(apath(si, bi)):
                jobs.append(dict(text=b["say"], out=apath(si, bi), voice=voice, speed=speed))
    print(len(jobs), "clips to synthesize with", voice)
    procs = []
    for k in range(2):
        jf = f"{WORK}/tts_{k}.json"
        json.dump(jobs[k::2], open(jf, "w"))
        log = open(f"{WORK}/tts_{k}.log", "w")
        procs.append(subprocess.Popen(["node", f"{ASSETS}/tts/say.mjs", jf], env={**os.environ, "T": "1"}, stdout=log, stderr=subprocess.STDOUT))
    for p in procs:
        p.wait()
    for lf in glob.glob(f"{WORK}/tts_*.log"):
        for line in open(lf, errors="replace"):
            if line.startswith("FAIL"):
                print(line.rstrip())
    verify_audio()


def _engine_guard(name):
    """Don't mix two voices in one video."""
    f = f"{WORK}/audio/.engine"
    have = open(f).read().strip() if os.path.exists(f) else None
    clips = glob.glob(f"{WORK}/audio/*.wav")
    if have and have != name and clips:
        raise SystemExit(f"audio/ already holds {have} narration. Delete audio/ and scenes/ to switch to {name}.")
    open(f, "w").write(name)


def cmd_tts_elevenlabs():
    """ElevenLabs voice. Falls back to the free offline voice when the key, network or credits aren't there
    (unless LV_EL_STRICT=1). Prints the credit estimate and stops unless LV_EL_OK=1 (confirm with the user first)."""
    sys.path.insert(0, HERE)
    import el_say
    model = os.environ.get("LV_EL_MODEL", "eleven_flash_v2_5")
    flat = [(si, bi, b["say"]) for si, sc in enumerate(lesson.SCENES) for bi, b in enumerate(sc)]
    jobs = []
    for k, (si, bi, t) in enumerate(flat):
        if not os.path.exists(apath(si, bi)):
            jobs.append(dict(text=t, out=apath(si, bi), prev=flat[k - 1][2] if k else None, next=flat[k + 1][2] if k + 1 < len(flat) else None))
    chars = sum(len(j["text"]) for j in jobs)
    rate = 0.5 if ("flash" in model or "turbo" in model) else 1.0
    need = int(chars * rate)

    def fallback(why):
        msg = f"ElevenLabs not used: {why}."
        if os.environ.get("LV_EL_STRICT") == "1":
            raise SystemExit(msg)
        print(msg, "Falling back to the free offline voice (Kokoro).", flush=True)
        os.environ["LV_TTS"] = "kokoro"
        cmd_tts()

    key = el_say.get_key()
    if not key:
        return fallback("no API key (set ELEVENLABS_API_KEY or ~/.elevenlabs_api_key)")
    try:
        left, limit = el_say.remaining_credits(key)
    except SystemExit as ex:
        return fallback(str(ex))
    print(f"ElevenLabs {model}, voice {os.environ.get('LV_EL_VOICE', 'Brian')}: {len(jobs)} clips, {chars:,} characters "
          f"= about {need:,} credits. Account has {left:,} of {limit:,} left this month.", flush=True)
    if need > left:
        return fallback(f"needs about {need:,} credits but only {left:,} are left")
    if os.environ.get("LV_EL_OK") != "1":
        print("Not started. Re-run with LV_EL_OK=1 once the user has agreed to spend these credits "
              "(or run without LV_TTS for the free voice).")
        return
    _engine_guard("elevenlabs")
    jf = f"{WORK}/tts_el.json"
    json.dump(jobs, open(jf, "w"))
    subprocess.check_call([sys.executable, f"{HERE}/el_say.py", jf])
    verify_audio()


def verify_audio():
    bad, tot = [], 0
    for si, sc in enumerate(lesson.SCENES):
        for bi in range(len(sc)):
            p = apath(si, bi)
            if not os.path.exists(p):
                bad.append((p, "missing")); continue
            w = wave.open(p)
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
            tot += len(x) / 24000
            fr = x[: len(x) // 2400 * 2400].reshape(-1, 2400)
            e = np.sqrt((fr ** 2).mean(1))
            if (e < 0.004).mean() > 0.4 or np.sqrt((x ** 2).mean()) < 0.03:
                bad.append((p, "mostly silent"))
    print(f"narration: {tot / 60:.1f} min; problems: {bad or 'none'}")
    print("(delete a bad clip and rerun `build.py tts` to redo just that one)")


# ───────────────────────── render ─────────────────────────
def render_one(si):
    out = f"{WORK}/scenes/s{si:02d}.mp4"
    if os.path.exists(out):
        return si, "exists"
    paper = engine.make_paper()
    prev = engine.final_board(plan(si - 1), paper) if si > 0 else None
    p = plan(si)
    engine.render_scene(si, p, prev, paper, out)
    return si, p["total"]


def cmd_render(which=None):
    from multiprocessing import Pool
    todo = [si for si in (which or range(N_SC)) if not os.path.exists(f"{WORK}/scenes/s{si:02d}.mp4")]
    print("rendering", todo, flush=True)
    with Pool(2) as pool:
        for si, r in pool.imap_unordered(render_one, todo):
            print("done", si, r, flush=True)


# ───────────────────────── audio ─────────────────────────
def bandnoise(n, lo, hi, sr, rng):
    x = rng.normal(0, 1, n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / sr)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


def cmd_audio(only=None, outname="mix.wav"):
    from scipy.signal import resample_poly
    SR = 48000
    ids = list(only if only is not None else range(N_SC))
    plans = [plan(si) for si in ids]
    total_f = sum(p["total"] for p in plans)
    total_s = total_f / FPS
    N = int(total_s * SR) + SR
    voice = np.zeros(N, np.float32)
    sfx = np.zeros(N, np.float32)
    rng = np.random.default_rng(11)
    off = 0
    for si, p in zip(ids, plans):
        base = off / FPS
        for bi, bf in enumerate(p["beat_frames"]):
            w = wave.open(apath(si, bi))
            x = resample_poly(np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0, 2, 1).astype(np.float32)
            i = int((base + bf / FPS) * SR)
            voice[i:i + len(x)] += x[: N - i]
        for prim, fl, fs, fe in p["items"]:  # marker scratch while drawing
            if prim.kind not in ("write", "stroke", "hl"):
                continue
            d = (fe - fs) / FPS
            n = int(d * SR)
            if n < 200:
                continue
            t = np.arange(n) / SR
            env = (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * rng.uniform(5, 7) * t))) if prim.kind == "write" else (0.7 + 0.3 * np.sin(2 * np.pi * 2.5 * t))
            fade = np.minimum(1, np.minimum(t / 0.03, (d - t) / 0.05))
            i = int((base + fs / FPS) * SR)
            sfx[i:i + n] += (bandnoise(n, 1800, 7000, SR, rng) * env * fade * (0.018 if prim.kind != "hl" else 0.012))[: N - i]
        if si > 0:  # eraser wipe (every scene file after the first opens with one)
            n = int(engine.WIPE * SR)
            t = np.arange(n) / SR
            env = np.sin(np.pi * t / engine.WIPE) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3 * t)))
            i = int(base * SR)
            sfx[i:i + n] += bandnoise(n, 250, 2500, SR, rng) * env * 0.05
        off += p["total"]
    voice *= 0.9 / (np.abs(voice).max() + 1e-9)
    mix = voice + sfx
    music = os.environ.get("LV_MUSIC")
    if music:  # optional bed, ducked under speech
        w = wave.open(music)
        m = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768.0
        if w.getframerate() != SR:
            m = resample_poly(m, SR, w.getframerate())
        m = np.tile(m.astype(np.float32), N // len(m) + 1)[:N]
        hop = SR // 10
        fr = len(voice) // hop
        rms = np.sqrt((voice[: fr * hop] ** 2).reshape(fr, hop).mean(1))
        act = np.convolve((rms > 0.01).astype(float), np.ones(8) / 8, "same")
        g = np.interp(np.arange(N), np.arange(fr) * hop + hop / 2, 0.20 - 0.09 * act).astype(np.float32)
        t = np.arange(N) / SR
        g *= np.clip(t / 3, 0, 1) * np.clip((total_s - t) / 4, 0, 1)
        mix += m * g
    mix = mix[: int(total_s * SR)]
    mix /= max(1.0, float(np.abs(mix).max()) / 0.98)
    out = wave.open(f"{WORK}/{outname}", "wb")
    out.setnchannels(1); out.setsampwidth(2); out.setframerate(SR)
    out.writeframes((mix * 32767).astype(np.int16).tobytes())
    out.close()
    print("audio seconds", round(total_s, 2), "->", outname)


# ───────────────────────── subtitles ─────────────────────────
def _cues(text, t0, t1, maxc=84):
    """Split text into cues of <= maxc chars (2 lines of ~42), timed by character share of [t0, t1]."""
    import re
    words, cues, cur = text.split(), [], ""
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    for snt in sents:
        for w in snt.split():
            if cur and len(cur) + 1 + len(w) > maxc:
                cues.append(cur); cur = w
            else:
                cur = f"{cur} {w}".strip()
        if cur and len(cur) > maxc * 0.45:
            cues.append(cur); cur = ""
    if cur:
        cues.append(cur)
    tot = sum(len(c) for c in cues) or 1
    out, t = [], t0
    for c in cues:
        d = (t1 - t0) * len(c) / tot
        out.append((t, t + d, c)); t += d
    return out


def _wrap2(c, width=42):
    if len(c) <= width:
        return c
    words, best = c.split(), None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        sc = max(len(a), len(b))
        if best is None or sc < best[0]:
            best = (sc, a + "\n" + b)
    return best[1]


def cmd_subs(only=None, outname="subs.srt"):
    fix = getattr(lesson, "CAPTION_FIX", {})
    ids = list(only if only is not None else range(N_SC))
    cues, off = [], 0
    for si in ids:
        p = plan(si)
        base = off / FPS
        for bi, bf in enumerate(p["beat_frames"]):
            beat = lesson.SCENES[si][bi]
            b0 = base + bf / FPS
            jp = apath(si, bi)[:-4] + ".json"
            segs = json.load(open(jp)) if os.path.exists(jp) else [dict(text=beat["say"], start=0, end=adur(si, bi, beat["say"]))]
            if beat.get("cap"):
                segs = [dict(text=beat["cap"], start=segs[0]["start"], end=segs[-1]["end"])]
            for sg in segs:
                txt = sg["text"]
                for k, v in fix.items():
                    txt = txt.replace(k, v)
                cues += _cues(txt, b0 + sg["start"], b0 + sg["end"])
        off += p["total"]

    def ts(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    with open(f"{WORK}/{outname}", "w") as f:
        for i, (a, b, c) in enumerate(cues, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{_wrap2(c)}\n\n")
    print(len(cues), "subtitle cues ->", outname)
    return f"{WORK}/{outname}"


def mux(ids, wav, out, srt=None):
    lst = f"{WORK}/concat.txt"
    open(lst, "w").write("".join(f"file '{WORK}/scenes/s{si:02d}.mp4'\n" for si in ids))
    burn = os.environ.get("LV_BURN") == "1" and srt
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", f"{WORK}/{wav}"]
    if srt:
        cmd += ["-i", srt]
    cmd += ["-map", "0:v", "-map", "1:a"]
    if burn:  # subtitles drawn into the picture (needs ffmpeg with libass)
        style = ("FontName=DejaVu Sans,FontSize=14,PrimaryColour=&H00FFFFFF,BackColour=&H80000000,"
                 "BorderStyle=4,Outline=0,Shadow=0,MarginV=14")
        esc = srt.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        cmd += ["-vf", f"subtitles='{esc}':force_style='{style}'", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-c:v", "copy"]
    if srt:  # soft subtitle track too (viewer can switch it on/off)
        cmd += ["-map", "2:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
    cmd += ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    subprocess.check_call(cmd)
    if srt:
        import shutil
        dst = os.path.splitext(out)[0] + ".srt"
        if os.path.abspath(dst) != os.path.abspath(srt):
            shutil.copy(srt, dst)
    d = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).decode().strip()
    print("wrote", out, d, "s")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "check":
        cmd_check()
    elif c == "snap":
        cmd_snap(int(sys.argv[2]))
    elif c == "tts":
        cmd_tts()
    elif c == "render":
        cmd_render([int(a) for a in sys.argv[2:]] or None)
    elif c == "audio":
        cmd_audio()
    elif c == "subs":
        cmd_subs()
    elif c == "final":
        mux(range(N_SC), "mix.wav", sys.argv[2], cmd_subs())
    elif c == "preview":
        ids = [int(a) for a in sys.argv[2:]]
        cmd_render(ids)
        cmd_audio(ids, "preview.wav")
        mux(ids, "preview.wav", f"{WORK}/preview.mp4", cmd_subs(ids, "preview.srt"))
    elif c == "all":
        cmd_tts(); cmd_render(); cmd_audio(); mux(range(N_SC), "mix.wav", sys.argv[2], cmd_subs())
    else:
        print(__doc__)
