"""Pista original para los Reels de Neuronda (sin samples de terceros).
Uso: python3 music.py salida.wav segundos [semilla] [estilo]
Estilo por defecto: silencio (Carolina pidió Reels sin música el 26/12/2026). Otros, solo si ella lo pide: energia, piano, minimal.
La semilla cambia la progresión de acordes para variar entre Reels."""
import sys, wave, numpy as np
out, dur = sys.argv[1], float(sys.argv[2])
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
style = sys.argv[4] if len(sys.argv) > 4 else "silencio"
rng = np.random.default_rng(seed)
sr = 44100; n = int(sr * dur); mix = np.zeros(n)
def note(m): return 440 * 2 ** ((m - 69) / 12)
def add(s, sig):
    if s >= n: return
    L = min(len(sig), n - s); mix[s:s+L] += sig[:L]
def piano(m, length, vol):
    t = np.arange(int(length*sr))/sr; f = note(m)
    w = np.sin(2*np.pi*f*t) + 0.45*np.sin(2*np.pi*2*f*t) + 0.18*np.sin(2*np.pi*3*f*t) + 0.08*np.sin(2*np.pi*4.01*f*t)
    e = np.exp(-t*2.8) * np.minimum(1, t/0.004)
    return vol*w*e
def pad(chord, length, vol):
    t = np.arange(int(length*sr))/sr; s = np.zeros(len(t))
    for m in chord:
        f = note(m); s += np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*f*1.004*t)
    a = int(0.6*sr); r = int(0.8*sr); e = np.ones(len(t)); e[:a] = np.linspace(0,1,a); e[-r:] *= np.linspace(1,0,r)
    return vol*s*e
def kick(vol):
    t = np.arange(int(0.25*sr))/sr
    return vol*np.sin(2*np.pi*(50+80*np.exp(-t*40))*t)*np.exp(-t*14)
def hat(vol):
    L = int(0.04*sr); return vol*rng.standard_normal(L)*np.exp(-np.arange(L)/sr*90)

if style == "silencio":
    pass
elif style == "piano":
    bpm = 78; beat = 60/bpm; bar = 4*beat
    prog = [[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]]  # Cmaj7 Am7 Fmaj7 G7
    for i in range(int(dur/bar)+1):
        ch = prog[i%4]; s = int(i*bar*sr)
        add(s, pad([m-12 for m in ch], bar+0.5, 0.025))
        add(s, piano(ch[0]-24, bar, 0.12))
        pat = [ch[1]+12, ch[2]+12, ch[3]+12, ch[2]+12, ch[1]+12, ch[0]+24, ch[3]+12, ch[2]+12]
        for k, m in enumerate(pat):
            add(s+int(k*beat/2*sr), piano(m, 1.6, 0.05 if k % 2 else 0.07))
elif style == "energia":
    bpm = 116; beat = 60/bpm; bar = 4*beat
    progs = [[[57,60,64],[53,57,60],[48,52,55],[55,59,62]],   # Am F C G
             [[48,52,55],[55,59,62],[57,60,64],[53,57,60]],   # C G Am F
             [[50,53,57],[55,59,62],[48,52,55],[57,60,64]]]   # Dm G C Am
    prog = progs[seed % len(progs)]
    for i in range(int(dur/bar)+1):
        ch = prog[i%4]; s = int(i*bar*sr)
        add(s, pad(ch, bar+0.3, 0.03))
        for b in range(4):
            add(s+int(b*beat*sr), kick(0.32))
            add(s+int((b+0.5)*beat*sr), hat(0.05))
            if b % 2:
                L = int(0.12*sr); add(s+int(b*beat*sr), 0.09*rng.standard_normal(L)*np.exp(-np.arange(L)/sr*30))
        for k in range(8):
            m = ch[[0,1,2,1,0,2,1,2][k]] + 12
            add(s+int(k*beat/2*sr), piano(m, 0.35, 0.06))
        fb = note(ch[0]-24); t = np.arange(int(beat*sr))/sr
        for b in range(4): add(s+int(b*beat*sr), 0.14*np.sign(np.sin(2*np.pi*fb*t))*0.5*np.exp(-t*5))
elif style == "minimal":
    bpm = 90; beat = 60/bpm; bar = 4*beat
    prog = [[50,57,62,65],[48,55,60,64],[46,53,58,62],[45,52,57,60]]
    for i in range(int(dur/bar)+1):
        ch = prog[i%4]; s = int(i*bar*sr)
        add(s, pad(ch, bar+0.8, 0.035))
        for b in range(4):
            add(s+int(b*beat*sr), kick(0.12))
        for k in range(4):
            add(s+int(k*beat*sr), piano(ch[(k % 3)+1]+12, 1.2, 0.035))
else:
    sys.exit("estilo desconocido")
fi = int(0.8*sr); fo = int(1.5*sr)
mix[:fi] *= np.linspace(0,1,fi); mix[-fo:] *= np.linspace(1,0,fo)
mix = mix/(np.max(np.abs(mix))+1e-9)*0.7 if np.max(np.abs(mix)) > 0 else mix
st = np.stack([mix, np.roll(mix, 220)], axis=1)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((st*32767).astype(np.int16).tobytes())
print(out)
