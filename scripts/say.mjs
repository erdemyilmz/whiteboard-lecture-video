// Usage: node say.mjs <jobs.json>   jobs: [{text, out, voice?, speed?}]
// Must live in $LV_ASSETS/tts/ (next to node_modules). setup.sh copies it there.
import fs from "node:fs";
import os from "node:os";
import * as ort from "onnxruntime-node";
import { phonemize } from "./node_modules/kokoro-local-runtime/dist/phonemize.js";

const VOCAB = {";":1,":":2,",":3,".":4,"!":5,"?":6,"—":9,"…":10,"\"":11,"(":12,")":13,"“":14,"”":15," ":16,"̃":17,"ʣ":18,"ʥ":19,"ʦ":20,"ʨ":21,"ᵝ":22,"ꭧ":23,"A":24,"I":25,"O":31,"Q":33,"S":35,"T":36,"W":39,"Y":41,"ᵊ":42,"a":43,"b":44,"c":45,"d":46,"e":47,"f":48,"h":50,"i":51,"j":52,"k":53,"l":54,"m":55,"n":56,"o":57,"p":58,"q":59,"r":60,"s":61,"t":62,"u":63,"v":64,"w":65,"x":66,"y":67,"z":68,"ɑ":69,"ɐ":70,"ɒ":71,"æ":72,"β":75,"ɔ":76,"ɕ":77,"ç":78,"ɖ":80,"ð":81,"ʤ":82,"ə":83,"ɚ":85,"ɛ":86,"ɜ":87,"ɟ":90,"ɡ":92,"ɥ":99,"ɨ":101,"ɪ":102,"ʝ":103,"ɯ":110,"ɰ":111,"ŋ":112,"ɳ":113,"ɲ":114,"ɴ":115,"ø":116,"ɸ":118,"θ":119,"œ":120,"ɹ":123,"ɾ":125,"ɻ":126,"ʁ":128,"ɽ":129,"ʂ":130,"ʃ":131,"ʈ":132,"ʧ":133,"ʊ":135,"ʋ":136,"ʌ":138,"ɣ":139,"ɤ":140,"χ":142,"ʎ":143,"ʒ":147,"ʔ":148,"ˈ":156,"ˌ":157,"ː":158,"ʰ":162,"ʲ":164,"↓":169,"→":171,"↗":172,"↘":173,"ᵻ":177};

const ASSETS = (process.env.LV_ASSETS || (os.homedir() + "/lecture-video-assets")).replace(/^~/, os.homedir());
const VOICES = ASSETS + "/tts/node_modules/kokoro-local-runtime/voices/";
const MODEL = ASSETS + "/kokoro/model_deq.onnx";
const sessA = await ort.InferenceSession.create(MODEL, { intraOpNumThreads: Number(process.env.T || 2) });
const sessB = await ort.InferenceSession.create(MODEL, { intraOpNumThreads: 1 });
const VARIANTS = [];
for (const [sess, sp, off] of [[sessA,1.0,0],[sessB,1.0,0],[sessA,1.0,1],[sessB,1.0,1],[sessA,0.97,0],[sessB,0.97,-1],[sessA,1.03,2],[sessB,1.03,0],[sessA,0.95,-1],[sessB,0.95,2],[sessA,1.0,3],[sessB,1.0,-2]]) VARIANTS.push({sess, sp, off});
function score(w, nch) {
  let e = 0, pk = 0;
  for (const v of w) { if (!Number.isFinite(v)) return { ok: false, why: "nan" }; e += v * v; pk = Math.max(pk, Math.abs(v)); }
  const rms = Math.sqrt(e / w.length);
  const hop = 2400; let sil = 0, nf = 0;
  for (let i = 0; i + hop <= w.length; i += hop) { let ee = 0; for (let k = i; k < i + hop; k++) ee += w[k] * w[k]; nf++; if (Math.sqrt(ee / hop) < 0.004) sil++; }
  const secPerChar = w.length / 24000 / Math.max(1, nch);
  const silFrac = nf ? sil / nf : 1;
  const ok = rms > 0.02 && rms < 0.2 && pk < 1.2 && silFrac < 0.45 && secPerChar > 0.035 && secPerChar < 0.11;
  return { ok, rms, pk, silFrac, secPerChar, why: ok ? "" : `rms=${rms.toFixed(3)} pk=${pk.toFixed(2)} sil=${silFrac.toFixed(2)} spc=${secPerChar.toFixed(3)}` };
}
async function synth(ids, style_data, nch, speed0) {
  let last = null; let fallback = null;
  for (const v of VARIANTS) {
    const n = Math.min(Math.max(ids.length - 2 + v.off, 0), 509);
    const out = await v.sess.run({
      input_ids: new ort.Tensor("int64", BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
      style: new ort.Tensor("float32", style_data.slice(n * 256, n * 256 + 256), [1, 256]),
      speed: new ort.Tensor("float32", [speed0 * v.sp], [1]),
    });
    const sc = score(out.waveform.data, nch);
    if (sc.ok) return { w: out.waveform.data, tries: VARIANTS.indexOf(v) + 1 };
    last = sc.why;
    if (sc.rms !== undefined && sc.rms > 0.02 && sc.rms < 0.25 && sc.pk < 1.5 && sc.silFrac < 0.7 && !fallback) fallback = out.waveform.data;
  }
  if (fallback) return { w: fallback, tries: 99 };
  return { w: null, why: last };
}

function wav(samples, sr = 24000) {
  const b = Buffer.alloc(44 + samples.length * 2);
  b.write("RIFF", 0); b.writeUInt32LE(36 + samples.length * 2, 4); b.write("WAVE", 8);
  b.write("fmt ", 12); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(sr, 24); b.writeUInt32LE(sr * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34);
  b.write("data", 36); b.writeUInt32LE(samples.length * 2, 40);
  for (let i = 0; i < samples.length; i++) b.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(samples[i] * 32767))), 44 + i * 2);
  return b;
}

const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const voiceCache = {};
// Voice spec: a single id ("af_bella") or a blend ("af_bella*0.6+bf_emma*0.4"; weights default to equal).
function parseVoice(spec) {
  return spec.split("+").map(p => { const [id, w] = p.trim().split("*"); return { id: id.trim(), w: w === undefined ? 1 : Number(w) }; });
}
// The voices this skill offers (the rest of the bundled Kokoro voices are not used).
const ALLOWED = ["af_heart", "af_bella", "af_sarah", "af_sky", "af_jessica", "am_fenrir", "am_puck", "bm_fable"];
function loadVoice(spec) {
  const parts = parseVoice(spec);
  let out = null, tot = 0;
  for (const { id, w } of parts) {
    if (!ALLOWED.includes(id) || !fs.existsSync(VOICES + id + ".bin"))
      throw new Error(`Voice "${id}" is not offered. Use one of: ${ALLOWED.join(", ")} (see references/voices.md).`);
    const buf = fs.readFileSync(VOICES + id + ".bin");
    const v = new Float32Array(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
    if (!out) out = new Float32Array(v.length);
    for (let i = 0; i < v.length; i++) out[i] += w * v[i];
    tot += w;
  }
  for (let i = 0; i < out.length; i++) out[i] /= tot;
  return out;
}
// British voices (bf_/bm_) need British-English phonemes; everything else uses American English.
function voiceLang(spec) { return parseVoice(spec)[0].id.startsWith("b") ? "b" : "a"; }
for (const j of jobs) {  // check every voice up front, with a clear message
  try { loadVoice(j.voice || "af_bella"); } catch (e) { console.error("ERROR: " + e.message); process.exit(2); }
}
for (const j of jobs) {
  const voice = j.voice || "af_bella";
  if (!voiceCache[voice]) voiceCache[voice] = loadVoice(voice);
  // split long text into sentences to stay under 510 tokens
  const sentences = j.text.match(/[^.!?]+[.!?]+["”]?\s*|[^.!?]+$/g).map(s => s.trim()).filter(Boolean);
  const chunks = []; let cur = "";
  for (const s of sentences) { if ((cur + " " + s).length > 180 && cur) { chunks.push(cur); cur = s; } else cur = cur ? cur + " " + s : s; }
  if (cur) chunks.push(cur);
  const parts = []; const segs = []; let pos = 0;
  for (const c of chunks) {
    const ph = await phonemize(c, voiceLang(voice));
    const ids = [0]; for (const ch of ph) if (VOCAB[ch] !== undefined) ids.push(VOCAB[ch]); ids.push(0);
    const r = await synth(ids, voiceCache[voice], c.length, j.speed || 1.0);
    if (!r.w) { console.log("FAIL", j.out, JSON.stringify(c), r.why); continue; }
    if (r.tries > 1) console.log("retry", r.tries, j.out);
    segs.push({ text: c, start: pos / 24000, end: (pos + r.w.length) / 24000 });
    parts.push(r.w); pos += r.w.length;
    parts.push(new Float32Array(Math.round(24000 * 0.12))); pos += Math.round(24000 * 0.12);
    if (j.debug) console.error(ph);
  }
  if (parts.length) parts.pop();
  const total = parts.reduce((a, p) => a + p.length, 0);
  const all = new Float32Array(total); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
  fs.writeFileSync(j.out, wav(all));
  fs.writeFileSync(j.out.replace(/\.wav$/, ".json"), JSON.stringify(segs));
  console.log(j.out, (total / 24000).toFixed(2));
}
