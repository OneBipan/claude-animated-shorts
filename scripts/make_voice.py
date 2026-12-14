# Narration for the Bridge short: one script sentence per shot (15 sentences, 15 shots in story.ts).
# Kokoro TTS (Apache-2.0, offline, CPU). Each sentence starts 0.12 s after its shot starts; if it does not fit
# before the next sentence, it is re-synthesised faster (max 1.35x). Writes voice/voice.wav (48 kHz mono 16-bit)
# and voice/fit.json (per-sentence start, length, speed). Word timings come from words.py afterwards.
import json, os, re, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from kokoro import KPipeline

FPS, TOTAL, SR = 30, 2025, 48000
VOICE = os.environ.get("VOICE", "am_michael")
BASE = float(os.environ.get("SPEED", "1.05"))
txt = open("templates/SCRIPT_example.md", encoding="utf-8").read().split("\n\n", 1)[1]
lines = [l.strip() for l in txt.splitlines() if l.strip()]
starts = [int(x) for x in re.findall(r"\{ id: \d+, a: (\d+), b:", open("src/videos/bridge/story.ts").read())]
assert len(lines) == 15 and len(starts) == 15, (len(lines), len(starts))
pipe = KPipeline(lang_code="a")

def say(t, sp):
    a = np.concatenate([np.asarray(r.audio, dtype=np.float32) for r in pipe(t, voice=VOICE, speed=sp)])
    return resample_poly(a, 2, 1)  # 24 kHz -> 48 kHz

out = np.zeros(int(TOTAL / FPS * SR), np.float32); fit = []
for k, t in enumerate(lines):
    s0 = starts[k] / FPS + 0.12
    s1 = (starts[k + 1] / FPS + 0.05) if k + 1 < 15 else TOTAL / FPS - 0.6
    sp = BASE; a = say(t, sp)
    if len(a) / SR > s1 - s0:
        sp = min(1.35, BASE * (len(a) / SR) / (s1 - s0) * 1.02); a = say(t, sp)
    i = int(s0 * SR); a = a[: len(out) - i]
    out[i : i + len(a)] += a
    fit.append(dict(k=k + 1, text=t, start=round(s0, 3), len=round(len(a) / SR, 3), window=round(s1 - s0, 3), speed=round(sp, 3),
                    overflow=round(max(0, len(a) / SR - (s1 - s0)), 3)))
    print(fit[-1])
os.makedirs("voice", exist_ok=True)
out *= 0.5 / (np.abs(out).max() + 1e-9)
sf.write("voice/voice.wav", out, SR, subtype="PCM_16")
json.dump(fit, open("voice/fit.json", "w"), indent=1)
