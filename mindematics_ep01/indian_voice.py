"""Indian-English narration: English pronunciation (espeak-ng) remapped onto the
sound inventory of an Indian Piper voice, then spoken by that voice."""
import wave
import numpy as np
from piper import PiperVoice, SynthesisConfig

# English phoneme -> Indian-English realisation (tokens the Indian voices know)
MAP = {
    "t": ["ʈ"], "d": ["ɖ"], "ɾ": ["ʈ"],                 # retroflex alveolars, no flap
    "θ": ["t", "̪", "ʰ"], "ð": ["d", "̪"],               # dental stops for th
    "w": ["ʋ"], "v": ["ʋ"],
    "ɹ": ["ɾ"], "ɚ": ["ə", "ɾ"], "ɝ": ["ə", "ɾ"],         # tapped, rhotic r
    "æ": ["ɛ"], "ɒ": ["ɔ"], "ɑ": ["a"], "ʌ": ["ə"], "ɜ": ["ə"], "ɐ": ["ə"], "ᵻ": ["ɪ"],
    "oʊ": ["o", "ː"], "eɪ": ["e", "ː"], "əʊ": ["o", "ː"],
}

class IndianVoice:
    def __init__(self, model, base="en-us", length_scale=1.1):
        self.v = PiperVoice.load(model)
        self.v.config.espeak_voice = base
        self.cfg = SynthesisConfig(length_scale=length_scale)
        self.known = set(self.v.config.phoneme_id_map.keys())

    def remap(self, ph):
        out = []
        for i, p in enumerate(ph):
            if p == "ɹ" and i and ph[i - 1] in ("ɚ", "ɝ"): continue
            for q in MAP.get(p, [p]):
                if q in self.known: out.append(q)
        return out

    def audio(self, text):
        parts = []
        sr = self.v.config.sample_rate
        for sent in self.v.phonemize(text):
            ids = self.v.phonemes_to_ids(self.remap(sent))
            parts.append(self.v.phoneme_ids_to_audio(ids, self.cfg))
            parts.append(np.zeros(int(0.32 * sr), np.float32))
        return np.concatenate(parts), sr

    def to_wav(self, text, path):
        a, sr = self.audio(text)
        a = np.clip(a / max(1e-6, np.abs(a).max()) * 0.9, -1, 1)
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    import sys, os
    text = ("Imagine waking up tomorrow in a world without businesses. No supermarkets. No restaurants. No banks. "
            "For much of human history, survival depended on what individuals and their communities could produce. "
            "But somewhere along the way, humanity discovered something extraordinary.")
    here = os.path.dirname(os.path.abspath(__file__))
    for name in sys.argv[1:]:
        IndianVoice(os.path.join(here, "voices", name + ".onnx")).to_wav(text, os.path.join(here, "build_tmp", f"sample_{name}.wav"))
        print("ok", name)
