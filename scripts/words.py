# Word timings for voice/voice.wav with faster-whisper (word_timestamps) -> voice/words.json [{w,s,e}],
# plus a check that the heard words match the script (prints word error count).
import json, re
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe("voice/voice.wav", word_timestamps=True, language="en", beam_size=5)
W = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words]
json.dump(W, open("voice/words.json", "w"), indent=0)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
txt = open("templates/SCRIPT_example.md", encoding="utf-8").read().split("\n\n", 1)[1]
ref, hyp = norm(txt), norm(" ".join(w["w"] for w in W))
import difflib
sm = difflib.SequenceMatcher(None, ref, hyp)
bad = [(op, " ".join(ref[a:b]), " ".join(hyp[c:d])) for op, a, b, c, d in sm.get_opcodes() if op != "equal"]
print("words heard", len(hyp), "script", len(ref), "mismatches", len(bad)); [print(b) for b in bad]
