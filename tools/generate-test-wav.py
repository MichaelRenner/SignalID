#!/usr/bin/env python3
"""Generate synthetic audio smoke tests, NOT valid encoded amateur-radio modes."""
import math
import random
import struct
import wave
from pathlib import Path

out = Path("test-wav")
out.mkdir(exist_ok=True)
rate = 12000
rng = random.Random(42)
for name in ("silence", "tone-1500Hz", "noise", "four-tone-pattern"):
    with wave.open(str(out / (name + ".wav")), "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        phase = 0.0
        data = bytearray()
        for i in range(rate * 15):
            f = 1500 if name != "four-tone-pattern" else 1500 + 6.25 * ((i // 1920) % 4)
            phase += 2 * math.pi * f / rate
            v = 0 if name == "silence" else rng.gauss(0, 0.05) if name == "noise" else 0.4 * math.sin(phase)
            data.extend(struct.pack("<h", max(-32768, min(32767, round(v * 32767)))))
        w.writeframes(data)
