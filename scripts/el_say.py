"""ElevenLabs narration backend (alternative to the offline Kokoro voice).

Usage: python3 el_say.py jobs.json            (jobs: [{text, out, prev?, next?}], same as say.mjs)
Key:   ELEVENLABS_API_KEY env var, or the first line of ~/.elevenlabs_api_key  (the user sets it; never paste keys into chat)
       LV_EL_VOICE          voice name from VOICES below or a raw voice_id   (default: Brian)
       LV_EL_MODEL          eleven_flash_v2_5 (default, half the credits) | eleven_multilingual_v2 | eleven_v3 | eleven_v4
       LV_EL_STABILITY      0..1 (default 0.5)   LV_EL_SIMILARITY 0..1 (default 0.75)   LV_EL_STYLE 0..1 (default 0.15)
Writes out.wav (24 kHz mono) and out.json (per-sentence timings for subtitles, from ElevenLabs' character alignment).
Needs ffmpeg and network access to api.elevenlabs.io.
"""
import base64, json, os, re, subprocess, sys, time, urllib.request, urllib.error, wave

# ElevenLabs default ("premade") voices that suit narration. Full list: GET /v1/voices or elevenlabs.io/docs/voices/default-voices
VOICES = {
    "Brian": "nPczCjzI2devNBz1zQrb",    # male, middle-aged, American, deep narration
    "George": "JBFqnCBsd6RMkjVDRZzb",   # male, middle-aged, British, warm narration
    "Liam": "TX3LPaxmHKxFdv7VOQHJ",     # male, young, American, articulate narration
    "Bill": "pqHfZKP75CvOlQylNhV4",     # male, old, American, trustworthy narration
    "Eric": "cjVigY5qzO86Huf0OWal",     # male, middle-aged, American, friendly
    "Matilda": "XrExE9yKIg1WjnnlVkGX",  # female, middle-aged, American, friendly narration
    "Lily": "pFZP5JQG7iQjIQuC4Bku",     # female, middle-aged, British, warm narration
    "Sarah": "EXAVITQu4vr4xnSDxMaL",    # female, young, American, soft
    "Alice": "Xb7hH8MSUJpSbSDYk0k2",    # female, middle-aged, British, confident
    "Jessica": "cgSgspJ2msm6clMCkdW9",  # female, young, American, expressive
}
API = "https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128"


def synth(text, prev, nxt, key, vid, model):
    body = {"text": text, "model_id": model,
            "voice_settings": {"stability": float(os.environ.get("LV_EL_STABILITY", 0.5)),
                               "similarity_boost": float(os.environ.get("LV_EL_SIMILARITY", 0.75)),
                               "style": float(os.environ.get("LV_EL_STYLE", 0.15)), "use_speaker_boost": True}}
    if prev and model != "eleven_v3":
        body["previous_text"] = prev[-300:]
    if nxt and model != "eleven_v3":
        body["next_text"] = nxt[:300]
    req = urllib.request.Request(API.format(vid=vid), data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "application/json"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            if e.code in (429, 500, 502, 503) and attempt < 5:
                time.sleep(2 + 4 * attempt); continue
            raise SystemExit(f"ElevenLabs HTTP {e.code}: {msg}")
        except urllib.error.URLError as e:
            if attempt < 5:
                time.sleep(3); continue
            raise SystemExit(f"Cannot reach api.elevenlabs.io: {e}")


def segments(al):
    """Sentence-level timings from character alignment."""
    ch = al["characters"]; st = al["character_start_times_seconds"]; en = al["character_end_times_seconds"]
    segs, i0 = [], None
    for i, c in enumerate(ch):
        if i0 is None and not c.isspace():
            i0 = i
        end_here = c in ".!?" and (i + 1 == len(ch) or ch[i + 1].isspace())
        if i0 is not None and (end_here or i + 1 == len(ch)):
            segs.append({"text": "".join(ch[i0:i + 1]).strip(), "start": st[i0], "end": en[i]})
            i0 = None
    return segs


def get_key():
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not k:
        p = os.path.expanduser("~/.elevenlabs_api_key")
        if os.path.exists(p):
            k = open(p).read().strip().splitlines()[0].strip() if open(p).read().strip() else ""
    return k or None


def remaining_credits(key):
    """(remaining, limit) from /v1/user/subscription, or raises SystemExit with the reason."""
    req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"key rejected or no access (HTTP {e.code})")
    except Exception as e:
        raise SystemExit(f"cannot reach api.elevenlabs.io ({e.__class__.__name__})")
    return int(d.get("character_limit", 0)) - int(d.get("character_count", 0)), int(d.get("character_limit", 0))


def main():
    key = get_key()
    if not key:
        raise SystemExit("No ElevenLabs key: set ELEVENLABS_API_KEY or put it in ~/.elevenlabs_api_key.")
    v = os.environ.get("LV_EL_VOICE", "Brian")
    vid = VOICES.get(v, v)
    model = os.environ.get("LV_EL_MODEL", "eleven_flash_v2_5")
    jobs = json.load(open(sys.argv[1]))
    for j in jobs:
        res = synth(j["text"], j.get("prev"), j.get("next"), key, vid, model)
        mp3 = j["out"][:-4] + ".mp3"
        open(mp3, "wb").write(base64.b64decode(res["audio_base64"]))
        tmp = j["out"][:-4] + ".tmp.wav"
        subprocess.check_call(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "24000", "-sample_fmt", "s16", tmp])
        os.remove(mp3)
        al = res.get("alignment") or res.get("normalized_alignment")
        segs = segments(al) if al else [{"text": j["text"], "start": 0.0, "end": wave.open(tmp).getnframes() / 24000}]
        json.dump(segs, open(j["out"][:-4] + ".json", "w"))
        os.replace(tmp, j["out"])
        print(j["out"], round(wave.open(j["out"]).getnframes() / 24000, 2), flush=True)


if __name__ == "__main__":
    main()
