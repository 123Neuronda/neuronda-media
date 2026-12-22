"""Pista original lo-fi/corporativa para los Reels de Neuronda (sin samples de terceros).
Uso: python3 music.py salida.wav segundos [semilla]"""
import sys, wave, numpy as np
out, dur = sys.argv[1], float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
rng = np.random.default_rng(seed)
sr = 44100; bpm = 96; beat = 60 / bpm; n = int(sr * dur)
t = np.arange(n) / sr
mix = np.zeros(n)
def note(f): return 440 * 2 ** ((f - 69) / 12)
# progresiones (acordes en MIDI), elegidas según la semilla
progs = [[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]],
         [[50,53,57,60],[55,59,62,65],[48,52,55,59],[45,48,52,55]],
         [[52,55,59,62],[48,52,55,59],[53,57,60,64],[55,59,62,65]]]
prog = progs[seed % len(progs)]
bar = beat * 4
def env(length, a=0.02, r=0.4):
    k = np.ones(length); ai = int(a*sr); ri = int(r*sr)
    k[:ai] = np.linspace(0, 1, ai); k[-ri:] *= np.linspace(1, 0, ri); return k
# pads (acordes suaves)
for i in range(int(dur / bar) + 1):
    s = int(i * bar * sr); L = min(int(bar * sr), n - s)
    if L <= 0: break
    ch = prog[i % 4]; tt = np.arange(L) / sr; seg = np.zeros(L)
    for m in ch:
        f = note(m)
        seg += 0.6*np.sin(2*np.pi*f*tt) + 0.2*np.sin(2*np.pi*2*f*tt+0.3) + 0.1*np.sin(2*np.pi*f*1.003*tt)
    mix[s:s+L] += 0.05 * seg * env(L, 0.3, 0.6)
    # bajo
    fb = note(ch[0] - 12)
    for b in (0, 2):
        bs = s + int(b*beat*sr); bl = min(int(beat*1.6*sr), n - bs)
        if bl > 0:
            bt = np.arange(bl)/sr
            mix[bs:bs+bl] += 0.16*np.sin(2*np.pi*fb*bt)*np.exp(-bt*2.5)
    # arpegio
    for k in range(8):
        as_ = s + int(k*beat/2*sr); al = min(int(beat/2*sr), n - as_)
        if al <= 0: continue
        m = ch[[0,2,1,3,2,1,3,2][k]] + 12; at = np.arange(al)/sr
        mix[as_:as_+al] += 0.045*np.sin(2*np.pi*note(m)*at)*np.exp(-at*6)
# batería suave
for i in range(int(dur / beat) + 1):
    s = int(i*beat*sr)
    if s >= n: break
    L = min(int(0.25*sr), n - s); tt = np.arange(L)/sr
    if i % 2 == 0:  # bombo
        mix[s:s+L] += 0.35*np.sin(2*np.pi*(55+90*np.exp(-tt*40))*tt)*np.exp(-tt*12)
    else:           # aplauso suave
        mix[s:s+L] += 0.06*rng.standard_normal(L)*np.exp(-tt*25)
    hs = s + int(beat/2*sr); hl = min(int(0.05*sr), n - hs)
    if hl > 0: mix[hs:hs+hl] += 0.025*rng.standard_normal(hl)*np.exp(-np.arange(hl)/sr*80)
# fade in/out y normalización
fi = int(0.8*sr); fo = int(1.5*sr)
mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.7
st = np.stack([mix, np.roll(mix, 220)], axis=1)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print(out)
