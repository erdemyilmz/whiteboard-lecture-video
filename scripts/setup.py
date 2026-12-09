"""One-time setup (macOS / Linux / Windows): fonts + offline neural voice (Kokoro-82M) into LV_ASSETS.
Safe to re-run: skips steps already done.
Needs: node >= 22 + npm, ffmpeg, python3 with numpy + pillow + scipy. Installs the `onnx` pip package if missing.
The npm voice packages (kokoro-q8-shards, kokoro-local-runtime) are unofficial repackagings of the Apache-2.0
Kokoro model: get the user's OK before the first install.
"""
import hashlib, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.expanduser(os.environ.get("LV_ASSETS", "~/lecture-video-assets"))
SHA = "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478"
WIN = os.name == "nt"


def run(cmd, cwd):
    print("+", " ".join(cmd), flush=True)
    subprocess.check_call(cmd, cwd=cwd, shell=WIN)


def need(tool):
    if not shutil.which(tool):
        raise SystemExit(f"Missing `{tool}`. Install it first (node/npm: nodejs.org, ffmpeg: ffmpeg.org).")


def main():
    for t in ("node", "npm", "ffmpeg"):
        need(t)
    major = int(subprocess.check_output(["node", "-v"], shell=WIN).decode().strip().lstrip("v").split(".")[0])
    if major < 22:
        raise SystemExit(f"node {major} found; need node >= 22.")
    fonts, tts, kok = (os.path.join(A, d) for d in ("fonts", "tts", "kokoro"))
    for d in (fonts, tts, kok):
        os.makedirs(d, exist_ok=True)
    if not os.path.exists(os.path.join(fonts, "node_modules/@fontsource/kalam/files/kalam-latin-700-normal.woff")):
        if not os.path.exists(os.path.join(fonts, "package.json")):
            run(["npm", "init", "-y"], fonts)
        run(["npm", "i", "@fontsource/patrick-hand", "@fontsource/kalam", "--no-audit", "--no-fund"], fonts)
    if not os.path.isdir(os.path.join(tts, "node_modules/kokoro-local-runtime/voices")):
        if not os.path.exists(os.path.join(tts, "package.json")):
            run(["npm", "init", "-y"], tts)
        run(["npm", "i", "kokoro-q8-shards", "kokoro-local-runtime", "--no-audit", "--no-fund"], tts)
    shutil.copy(os.path.join(HERE, "say.mjs"), os.path.join(tts, "say.mjs"))
    keep = {"af_heart", "af_bella", "af_sarah", "af_sky", "af_jessica", "am_fenrir", "am_puck", "bm_fable"}
    vdir = os.path.join(tts, "node_modules/kokoro-local-runtime/voices")
    for f in os.listdir(vdir):  # only the voices this skill offers are kept
        if f.endswith(".bin") and f[:-4] not in keep:
            os.remove(os.path.join(vdir, f))
    q8 = os.path.join(kok, "model_q8.onnx")
    if not os.path.exists(q8):
        sd = os.path.join(tts, "node_modules/kokoro-q8-shards")
        h = hashlib.sha256()
        with open(q8 + ".part", "wb") as out:
            for i in range(6):
                b = open(os.path.join(sd, f"kokoro-q8.part{i}.bin"), "rb").read()
                out.write(b); h.update(b)
        if h.hexdigest() != SHA:
            os.remove(q8 + ".part")
            raise SystemExit("Model checksum mismatch; delete LV_ASSETS/tts and re-run.")
        os.replace(q8 + ".part", q8)
    deq = os.path.join(kok, "model_deq.onnx")
    if not os.path.exists(deq):  # int8 model gives NaN/silence on many sentences; float32 fixes it
        try:
            import onnx  # noqa: F401
        except ImportError:
            pip = [sys.executable, "-m", "pip", "install", "-q", "onnx"]
            try:
                subprocess.check_call(pip)
            except subprocess.CalledProcessError:
                subprocess.check_call(pip + ["--break-system-packages"])
        subprocess.check_call([sys.executable, os.path.join(HERE, "dequant.py"), q8, deq])
    print("SETUP OK ->", A)


if __name__ == "__main__":
    main()
