"""Makes the channel's own sounds and the music beds under the show, from nothing but arithmetic. The opening theme is the one thing that isn't made here.
   python tools/sound.py history|bnb|money            needs numpy, scipy and ffmpeg"""
import os, subprocess, sys, tempfile, wave
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve
SR = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio', 'assets', 'sfx'); R = np.random.default_rng(1974); T = lambda d: np.arange(int(d * SR)) / SR; N = lambda d: R.standard_normal(int(d * SR))
def flt(x, f, k='low', o=2): b, a = butter(o, np.array(f) / (SR / 2), k); return lfilter(b, a, x)
def add(b, at, s, g=1.):
    i = int(at * SR); n = min(len(s), len(b) - i)
    if n > 0: b[i:i + n] += s[:n] * g
def fade(x, a=.004, r=.03): n, m = int(a * SR), int(r * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
IR = [flt(R.standard_normal(int(2.4 * SR)) * np.exp(-T(2.4) * 2.6), [180, 5200], 'band') for _ in 'LR']; IR = [i / np.sqrt(np.sum(i ** 2)) for i in IR]
def room(x, wet=.35): return np.stack([x * (1 - wet * .5) + wet * fftconvolve(x, i)[:len(x)] for i in IR], 1)
def save(n, x, peak=.8, q='112k'):
    x = x if x.ndim == 2 else np.stack([x, x], 1); x = x / np.abs(x).max() * peak
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as t: p = t.name
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-b:a', q, os.path.join(OUT, n + '.mp3')], check=True); os.remove(p)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def brass(f, d, v=1.):
    """A short brass stab: a bright wave that opens and closes."""
    t = T(d); vib = 1 + .0015 * np.sin(2 * np.pi * 5.2 * t); e = np.minimum(1, t / .025) * np.exp(-t * 1.6); return sum(np.sin(2 * np.pi * f * k * t * vib + k) / k * np.exp(-k * (.12 + .5 * np.exp(-t * 22) + t * .25)) for k in range(1, 12)) * e * v
def kick(d=.4): t = T(d); return np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 34)))) * np.exp(-t * 9) + flt(N(d), 3000) * np.exp(-t * 200) * .5
def snare(d=.3): t = T(d); return np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .6 + flt(N(d), [900, 9000], 'band') * np.exp(-t * 17)
def hat(d=.06): return flt(N(d), 7000, 'high') * np.exp(-T(d) * 80)
def sweep(d, lo, hi, p=1.):
    t = T(d); w = np.zeros(len(t)); n = N(d)
    for a in range(0, len(t), 1024): k = a / len(t); q = np.sin(np.pi * k) ** p; seg = flt(n[max(0, a - 2048):a + 1024], [lo * (1 + 6 * q), hi * (1 + 5 * q)], 'band')[-min(1024, len(t) - a):]; w[a:a + len(seg)] = seg
    return w * np.sin(np.pi * t / d) ** 2
def loop(M, n): M = M.copy(); k = len(M) - n; M[:k] += M[n:]; return M[:n]
def tone(f, d, ks=(1,), dec=0., a=.004, r=.04): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 * np.exp(-t * dec * (1 + .35 * k)) for k in ks), a, r)
def bells(f, d, g=1., parts=((1, 1, 1.6), (2.76, .5, 2.6), (5.4, .25, 4.5), (8.9, .12, 7.))): t = T(d); return fade(sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * k) for r, a, k in parts), .001, .05) * g
def pluck(f, d=.9, b=1.): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t * (1 + .0002 * k * k)) / k ** (1.1 / b) * np.exp(-t * (3 + 2.2 * k)) for k in range(1, 10)), .002, .05)
def vibes(f, d=1.6): t = T(d); return fade((np.sin(2 * np.pi * f * t) + .22 * np.sin(8 * np.pi * f * t) * np.exp(-t * 7)) * np.exp(-t * 1.9) * (1 + .28 * np.sin(2 * np.pi * 5.4 * t)), .002, .1)
def organ(f, d): t = T(d); v = t + .00035 * np.sin(2 * np.pi * 6.1 * t) / 1; return fade(sum(np.sin(2 * np.pi * f * k * v) * g for k, g in ((.5, .5), (1, 1), (1.5, .35), (2, .5), (3, .22), (4, .16))), .02, .06)
def piano(f, d=1.2): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t * (1 + .00035 * k * k)) * .8 ** k * np.exp(-t * (1.6 + .7 * k)) for k in range(1, 9)) + flt(N(d), 2400) * np.exp(-t * 120) * .06, .002, .08)
def upright(f, d): t = T(d); return fade((np.sin(2 * np.pi * f * t) + .55 * np.sin(4 * np.pi * f * t) * np.exp(-t * 4) + .25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 8)) * np.exp(-t * 2.1) + flt(N(d), 900) * np.exp(-t * 90) * .12, .004, .05)
def strings(f, d, a=.8): t = T(d); e = np.clip(np.minimum(t / a, (d - t) / a), 0, 1) ** .8; return sum(flt(2 * ((f * (1 + x) * t + p) % 1) - 1, min(2600, f * 5)) for x, p in ((-.0022, .1), (.0005, .43), (.0026, .77))) / 3 * e
def snap(): return flt(N(.09), [1500, 5200], 'band') * np.exp(-T(.09) * 70)
def brush(d=.22): return flt(N(d), [2200, 9000], 'band') * np.sin(np.pi * np.clip(T(d) / d, 0, 1)) ** .6
def ride(d=.5): t = T(d); return flt(N(d), 5500, 'high') * np.exp(-t * 14) * .6 + sum(np.sin(2 * np.pi * f * t) for f in (3170, 4210, 5430)) * np.exp(-t * 9) * .05
class Mix:
    def __init__(s, L, tail=2.): s.L = L; s.M = np.zeros((int((L + tail) * SR), 2))
    def lay(s, at, x, g=1., pan=0.):
        i = max(0, int(at * SR)); n = min(len(x), len(s.M) - i)
        if n > 0: s.M[i:i + n, 0] += x[:n] * g * (1 - pan) / 1.4; s.M[i:i + n, 1] += x[:n] * g * (1 + pan) / 1.4
    def out(s, name, wet=.2, peak=.6, q='128k'): m = s.M.mean(1); w = np.stack([fftconvolve(m, i)[:len(s.M)] for i in IR], 1); save(name, loop(s.M + w * wet, int(s.L * SR)), peak, q)
def common(tail=170):
    save('whoosh', room(sweep(.8, 180, 900), .25), .6); t = T(.12); save('tick', room(fade(np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 60) + .5 * np.sin(2 * np.pi * 2850 * t) * np.exp(-t * 80), .001, .03), .2), .5)
    d = 20; b = np.stack([flt(N(d), tail) * .5 + flt(N(d), [200, 1200], 'band') * .03 for _ in 'LR'], 1); x = int(1.5 * SR); r = np.linspace(0, 1, x)[:, None]; b[:x] = b[:x] * r + b[-x:] * (1 - r); save('room', b[:-x], .5, '96k')
def boom(): t = T(2.6); return fade(np.sin(2 * np.pi * (38 * t + 5 * (1 - np.exp(-t * 14)))) * np.exp(-t * 1.9) + flt(N(2.6), 240) * np.exp(-t * 6) * 1.6, .002, .5)

def history():
    common(); save('boom', room(boom(), .45), .85)
    w = np.zeros(int(2.4 * SR)); add(w, 0, boom()[:len(w)], .5)
    for i, m in enumerate((50, 57, 62, 69)): add(w, i * .075, pluck(hz(m), 1.6), .5); add(w, .05, strings(hz(m), 2.2, .5), .16)
    add(w, .30, bells(hz(86), 1.8), .16); save('sting', room(w, .38), .7)
    p = np.zeros(int(1.0 * SR)); add(p, 0, sweep(.42, 900, 3200, .7), 1.); add(p, .34, flt(N(.16), [300, 2600], 'band') * np.exp(-T(.16) * 34), 1.6); save('page', room(p, .15), .55)
    d = np.zeros(int(2.1 * SR))
    for at in (0, .68, 1.36): add(d, at, flt(N(.34), [700, 5200], 'band') * np.linspace(.2, 1, len(T(.34))) ** 2 * np.exp(-np.maximum(0, T(.34) - .22) * 30), .8); add(d, at + .24, flt(N(.3), [90, 700], 'band') * np.exp(-T(.3) * 22), 1.5); add(d, at + .23, np.sin(2 * np.pi * 2140 * T(.1)) * np.exp(-T(.1) * 60), .08)
    save('dig', room(d, .16), .6); c = np.zeros(int(3.2 * SR))
    for i, m in enumerate((74, 78, 81, 86)): add(c, i * .11, bells(hz(m), 2.6), .4 - .05 * i)
    save('chime', room(c, .4), .5); k = np.zeros(int(4 * SR))
    for i in range(4):
        for at, f in ((i, 1180), (i + .5, 900)): add(k, at, flt(N(.05), [f * .8, f * 2.4], 'band') * np.exp(-T(.05) * 110) + .5 * np.sin(2 * np.pi * f * T(.05)) * np.exp(-T(.05) * 90), 1.)
    save('clock', room(k, .3), .55); t = T(6); g = .35 + .65 * np.sin(np.pi * t / 6) ** 2 * (1 + .4 * np.sin(2 * np.pi * .7 * t)); save('wind', room(fade((flt(N(6), [220, 620], 'band') + .5 * flt(N(6), [700, 1300], 'band', 3) * (.5 + .5 * np.sin(2 * np.pi * .43 * t))) * g, .9, 1.4), .3), .5)
    q = np.zeros(int(2.4 * SR)); at = .05
    while at < 2.1: e = R.uniform(.05, .16); add(q, at, flt(N(e), [2600, 8200], 'band') * np.sin(np.pi * T(e) / e), R.uniform(.4, 1.)); at += e + R.uniform(.015, .09)
    save('quill', room(q, .12), .4)
    # the bed: harp, low strings and a frame drum, going somewhere at walking pace
    b = 76; q = 60 / b; X = Mix(16 * 3 * q); CH = [(50, (62, 65, 69, 74)), (50, (62, 65, 69, 76)), (46, (62, 65, 70, 74)), (48, (60, 64, 67, 72)), (50, (62, 65, 69, 74)), (53, (60, 65, 69, 72)), (43, (58, 62, 67, 70)), (45, (57, 61, 64, 69))] * 2
    for i, (r, n) in enumerate(CH):
        o = i * 3 * q; X.lay(o, strings(hz(r), 3 * q + .9, .7), .16); X.lay(o, strings(hz(n[0]), 3 * q + .9, .9), .06, -.3); X.lay(o, strings(hz(n[2]), 3 * q + .9, .9), .05, .3)
        for j, k in enumerate((0, 2, 1, 3, 2, 1) if i % 2 else (0, 1, 2, 3, 2, 1)): X.lay(o + j * q / 2, pluck(hz(n[k])), .15 if j else .2, (-.35, .35)[j % 2])
        for e, g in ((0, 1.), (2, .5), (2.5, .35)): X.lay(o + e * q, flt(N(.3), [70, 900], 'band') * np.exp(-T(.3) * 22) + np.sin(2 * np.pi * 84 * T(.3)) * np.exp(-T(.3) * 16), .10 * g)
        if i % 4 == 3: X.lay(o + q, vibes(hz(n[3] + 12)), .035, .4)
    X.out('bed', .26)
    # dark: for the mysteries. Low strings that won't settle, and something in the distance
    X = Mix(32)
    for i, n in enumerate(((38, 45, 50, 53), (38, 46, 50, 53), (36, 43, 51, 55), (37, 45, 49, 52))):
        for j, m in enumerate(n): X.lay(i * 8, strings(hz(m), 9.6, 2.4), .13 / (1 + .3 * j), (-.3, .3, -.1, .1)[j])
        for at, m in ((1.5, 74), (2.2, 77), (5.2, 73)): X.lay(i * 8 + at, vibes(hz(m), 2.4), .035, .35 * (-1) ** i)
        X.lay(i * 8 + 4, boom(), .10)
    X.out('dark', .45, .55, '112k')
    X = Mix(16 * .5)                                                                           # sixty seconds: a clock with somewhere to be
    for e in range(32): X.lay(e * .25, tone(hz(50 if e % 16 < 12 else 53), .2, (1, 2, 3), 9), .34 if e % 4 == 0 else .2, .2 * (-1) ** e)
    for e in range(16): X.lay(e * .5, flt(N(.05), [1400, 4200], 'band') * np.exp(-T(.05) * 90), .22 if e % 2 == 0 else .12); e % 2 or X.lay(e * .5, kick(), .16)
    for i, m in enumerate((74, 77, 81, 77)): X.lay(i * 2 + 1.75, pluck(hz(m)), .10, .3)
    X.out('pulse', .15, .55, '112k')

def bnb():
    common(150); t = T(5); cr = np.zeros(len(t))
    for _ in range(420): add(cr, R.uniform(0, 4.9), flt(N(.012), 2500, 'high') * np.exp(-T(.012) * 320), R.uniform(.3, 2.4))
    s = flt(N(5), [2600, 9500], 'band') * .35 * (.75 + .25 * np.sin(2 * np.pi * .6 * t + 1)) + cr; x = int(.6 * SR); r = np.linspace(0, 1, x); s[:x] = s[:x] * r + s[-x:] * (1 - r); save('sizzle', s[:-x], .45, '112k')
    a = np.zeros(int(1.6 * SR)); add(a, 0, flt(N(1.5), [1800, 9000], 'band') * np.exp(-T(1.5) * 2.2) * np.minimum(1, T(1.5) / .03), 1.); save('sear', room(a, .1), .6)
    c = np.zeros(int(.8 * SR)); add(c, .02, flt(N(.05), [1200, 7000], 'band') * np.exp(-T(.05) * 120), 1.6); add(c, .09, flt(N(.07), [900, 5200], 'band') * np.exp(-T(.07) * 80), 1.1); t = T(.25); add(c, .3, np.sin(2 * np.pi * (260 * t - 260 * t * t)) * np.exp(-t * 18), .9); save('egg', room(c, .1), .65)
    w = np.zeros(int(2.2 * SR))
    for i in range(12): add(w, i * .17, flt(N(.14), [1900, 6800], 'band') * np.sin(np.pi * T(.14) / .14) + bells(3300 + 180 * (i % 3), .14, .25), .8)
    save('whisk', room(w, .12), .45); t = T(1.7); p = fade(flt(N(1.7), [500, 2400], 'band') * .7, .08, .25)
    for _ in range(60): u = R.uniform(.05, 1.5); f = R.uniform(420, 1150); d = T(.05); add(p, u, np.sin(2 * np.pi * (f * d + f * 4 * d * d)) * np.exp(-d * 70), .5)
    save('pour', room(p, .1), .5); ring = np.zeros(int(2.6 * SR))
    for at in (0, .95):
        for i in range(19): add(ring, at + i * .034, bells(1320 if i % 2 else 1580, .5, 1., ((1, 1, 9), (2.4, .5, 14), (4.1, .25, 22))), .5)
    save('ring', room(ring, .25), .55); k = np.zeros(int(.6 * SR)); add(k, .02, flt(N(.06), [400, 3800], 'band') * np.exp(-T(.06) * 90), 1.4); add(k, .11, flt(N(.05), [700, 4600], 'band') * np.exp(-T(.05) * 110), .9); add(k, .12, bells(1480, .4, .12), 1.); save('pickup', room(k, .12), .6); save('hangup', room(k[::-1].copy(), .12), .6)
    t = T(.5); s = np.zeros(int(1. * SR)); add(s, 0, np.sin(2 * np.pi * (150 * t - 120 * t * t)) * np.exp(-t * 16) + flt(N(.5), [200, 1800], 'band') * np.exp(-t * 20) * 1.8, 1.); add(s, .1, flt(N(.3), [500, 2400], 'band') * np.exp(-T(.3) * 12) * .4); save('splat', room(s, .14), .75)
    t = T(.55); save('flip', room(fade(np.sin(2 * np.pi * (240 * t + 620 * t * t)) * np.sin(np.pi * t / .55) * .8 + sweep(.55, 500, 2000) * .6, .02, .05), .15), .5); d = np.zeros(int(1.5 * SR)); add(d, 0, bells(1960, 1.4), 1.); save('ding', room(d, .3), .5)
    t = T(.32); save('kiss', room(fade(flt(N(.32), [1500, 5200], 'band') * (np.exp(-((t - .06) / .035) ** 2) * .5 + np.exp(-((t - .17) / .012) ** 2) * 1.6) + np.sin(2 * np.pi * (700 * t + 1900 * t * t)) * np.exp(-((t - .12) / .05) ** 2) * .35, .01, .05), .18), .5)
    def horns(ns, d): return sum(brass(hz(n), d) for n in ns)
    w = np.zeros(int(1.7 * SR)); add(w, 0, fade(horns((60, 64, 69, 74), .2), .003, .05), .3); add(w, .2, fade(horns((62, 65, 70, 76), .9), .003, .3), .32); add(w, .2, kick(), .8); add(w, 0, snap(), .9); add(w, .2, snare(.2), .3); add(w, .55, vibes(hz(86), 1.), .3); save('sting', room(w, .25), .7)
    sad = np.zeros(int(2.8 * SR))
    for i, (m, d) in enumerate(((65, .42), (64, .42), (63, .42), (62, 1.3))): t = T(d); f = hz(m); ph = 2 * np.pi * np.cumsum(f * (1 + (.018 * np.sin(2 * np.pi * 6 * t) if i == 3 else 0) - (.05 * t / d if i == 3 else .01 * t / d))) / SR; add(sad, i * .46, fade(sum(np.sin(ph * k) / k ** 1.3 for k in range(1, 9)) * (.65 + .35 * np.sin(2 * np.pi * 3 * t)), .03, .12), .5)
    save('wah', room(flt(sad, 1900), .25), .6)
    def groove(name, bpm, CH, lead, peak, drums=1., swing=.64):
        q = 60 / bpm; X = Mix(len(CH) * 4 * q)
        for i, (r, n) in enumerate(CH):
            o = i * 4 * q; nx = CH[(i + 1) % len(CH)][0]
            for at, m, d in ((0, r, 1.1), (1, r + 7, .7), (2, r + 12, .8), (2 + swing, r + 10, .35), (3, nx + (2 if nx < r else -1), .8)): X.lay(o + at * q, upright(hz(m), d * q + .1), .36)
            for at in (swing, 2 + swing): X.lay(o + at * q, sum(organ(hz(x), .22) for x in n), .030, -.35)
            for at in (1, 3): X.lay(o + at * q, snap(), .20 * drums, .3); X.lay(o + at * q, brush(), .05 * drums, .1)
            for at in (0, 1, 1 + swing, 2, 3, 3 + swing): X.lay(o + at * q, ride(), .045 * drums, -.2)
            X.lay(o, kick(), .16 * drums); X.lay(o + (2 + swing) * q, kick(), .10 * drums)
            for at, k in lead[i % len(lead)]: X.lay(o + at * q, vibes(hz(n[k % 4] + 12 * (k // 4))), .085, .3)
        X.out(name, .22, peak)
    groove('bed', 104, [(41, (60, 63, 67, 70)), (41, (60, 63, 68, 70)), (46, (58, 62, 65, 69)), (46, (58, 62, 67, 69)), (43, (58, 62, 65, 70)), (36, (58, 64, 67, 70)), (41, (57, 60, 64, 69)), (36, (58, 62, 64, 69))], [[(0, 3), (.64, 2), (2, 1)], [(1, 2), (1.64, 3), (3, 4)], [(0, 5), (2.64, 3)], [(1.64, 2), (2, 3), (3, 1)]], .6)
    groove('soft', 66, [(41, (60, 64, 67, 69)), (38, (60, 65, 69, 72)), (43, (58, 62, 65, 69)), (36, (58, 64, 67, 70))] * 2, [[(0, 3), (2, 2)], [(1, 4)], [(0, 2), (2.64, 3)], [(1, 5)]], .5, .45)

def money():
    common(130); c = np.zeros(int(1.5 * SR))
    for i in range(5): add(c, i * .035, flt(N(.05), [900, 5200], 'band') * np.exp(-T(.05) * 90), .9)
    add(c, .22, bells(2350, 1.2, 1., ((1, 1, 4), (2.1, .5, 6), (3.3, .3, 9))), .7); add(c, .24, flt(N(.25), [150, 1600], 'band') * np.exp(-T(.25) * 18), 1.1); save('register', room(c, .2), .65)
    b = np.zeros(int(4.2 * SR))
    for i in range(22): add(b, i * .085, bells(880, 1.4, 1., ((1, 1, 3.5), (2.4, .7, 5), (3.9, .5, 8), (5.6, .3, 12))), .35)
    save('bell', room(b, .3), .65); t = T(.9); p = np.zeros(int(2.6 * SR)); add(p, .02, np.sin(2 * np.pi * (420 * T(.12) - 1300 * T(.12) ** 2)) * np.exp(-T(.12) * 40) + flt(N(.12), [300, 3000], 'band') * np.exp(-T(.12) * 70) * 2, 1.3); add(p, .10, flt(N(2.4), [3500, 12000], 'band') * np.exp(-T(2.4) * 1.9), .35); save('pop', room(p, .18), .65)
    k = np.zeros(int(1.6 * SR)); add(k, 0, bells(2637, 1.5, 1., ((1, 1, 3), (1.51, .6, 4), (2.9, .3, 7))), 1.); save('clink', room(k, .25), .4); co = np.zeros(int(1.6 * SR))
    for _ in range(26): add(co, R.uniform(0, 1.1) ** 1.2, bells(R.uniform(3200, 5600), .35, R.uniform(.2, .8), ((1, 1, 14), (1.47, .7, 18), (2.2, .4, 26))), .6)
    save('coins', room(co, .15), .45); tk = np.zeros(int(3 * SR)); at = 0.
    while at < 2.8: add(tk, at, flt(N(.03), [1500, 7000], 'band') * np.exp(-T(.03) * 160) + .3 * np.sin(2 * np.pi * 640 * T(.03)) * np.exp(-T(.03) * 120), R.uniform(.5, 1.)); at += R.choice((.055, .055, .07, .16))
    save('tape', room(tk, .15), .4); t = T(1.6); save('drop', room(fade(np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 1.5) + 60 + 14 * np.sin(2 * np.pi * 7 * t)) / SR) * np.minimum(1, (1.6 - t) * 4) * .7, .02, .1), .2), .45)
    def horns(ns, d, v=1.): return sum(brass(hz(n), d, v) for n in ns)
    sad = np.zeros(int(3 * SR))
    for i, (m, d) in enumerate(((58, .45), (57, .45), (56, .45), (55, 1.5))): t = T(d); ph = 2 * np.pi * np.cumsum(hz(m) * (1 + (.022 * np.sin(2 * np.pi * 5.5 * t) - .04 * t / d if i == 3 else 0) * np.ones(len(t)))) / SR; add(sad, i * .5, fade(sum(np.sin(ph * k) / k ** 1.05 for k in range(1, 12)), .03, .12), .5)
    save('wah', room(flt(sad, 2300), .25), .6); w = np.zeros(int(1.8 * SR))
    for at, ns, d in ((0, (58, 62, 65, 70), .16), (.17, (58, 62, 67, 70), .16), (.34, (60, 64, 69, 74), 1.1)): add(w, at, fade(horns(ns, d), .003, .05 if d < .5 else .3), .3); add(w, at, snare(.15), .25)
    add(w, .34, kick(), 1.); add(w, .34, ride(1.2), .6); save('sting', room(w, .28), .75); rim = np.zeros(int(1.4 * SR)); add(rim, 0, snare(.14), .8); add(rim, .16, snare(.14), .8); add(rim, .34, kick(), 1.); add(rim, .36, flt(N(1.), 4200, 'high') * np.exp(-T(1.) * 5), .5); save('rimshot', room(rim, .2), .6)
    def swing(name, bpm, CH, peak, kit=1., comp=((.64, 2.64), (1.64, 3)), tune=(), q_='128k'):
        q = 60 / bpm; X = Mix(len(CH) * 4 * q)
        for i, (r, n) in enumerate(CH):
            o = i * 4 * q; nx = CH[(i + 1) % len(CH)][0]
            for at, m in enumerate((r, r + 4 if n[0] - r == 16 else r + 3, r + 7, nx + (1 if nx <= r else -1))): X.lay(o + at * q, upright(hz(m), q + .12), .36)
            for at in comp[i % len(comp)]: X.lay(o + at * q, sum(piano(hz(x), .5) for x in n), .040, -.3)
            for at in (0, 1, 1.66, 2, 3, 3.66): X.lay(o + at * q, ride(), .065 * kit, .25)
            for at in (1, 3): X.lay(o + at * q, hat(), .07 * kit, -.1)
            X.lay(o, kick(), .10 * kit); i % 4 == 3 and X.lay(o + 3.66 * q, snare(.15), .07 * kit)
            for at, k, d in (tune[i % len(tune)] if tune else ()): X.lay(o + at * q, fade(flt(brass(hz(n[k % 4] + 12 * (k // 4) - 12), d * q), 1500), .01, .05), .055, .15)
        X.out(name, .2, peak, q_)
    swing('bed', 132, [(34, (56, 62, 65, 67)), (43, (59, 65, 69, 71)), (36, (58, 63, 65, 70)), (41, (57, 63, 65, 69)), (34, (56, 62, 65, 67)), (39, (55, 61, 65, 67)), (36, (58, 63, 65, 70)), (41, (57, 63, 65, 69))], .6, 1., tune=([(0, 3, .6), (.66, 4, .3), (2, 5, .9)], [], [(1, 4, .5), (1.66, 3, .3), (3, 2, .8)], []))
    swing('soft', 72, [(39, (58, 62, 65, 67)), (36, (58, 63, 67, 70)), (41, (57, 63, 67, 68)), (34, (56, 62, 65, 68))] * 2, .5, .5, ((.64,), (2,)), ([(0, 4, 1.6)], [(1, 3, 1.2)], [], [(2, 5, 1.4)]), '112k')
    X = Mix(16 * .46875)                                                                      # pulse: numbers going by
    for e in range(32): m = (46, 46, 53, 46, 49, 46, 53, 51)[e % 8]; X.lay(e * .234375, tone(hz(m), .17, (1, 2, 3), 9), .34 if e % 8 == 0 else .2, .15 * (-1) ** e); X.lay(e * .234375, hat(), .05 if e % 2 else .03, .3)
    for e in range(16): e % 2 == 0 and X.lay(e * .46875, kick(), .2)
    for i, m in enumerate((70, 73, 75, 77)): X.lay(i * 1.875 + .7, vibes(hz(m)), .06, .35)
    X.out('pulse', .15, .55, '112k')
if __name__ == '__main__': os.makedirs(OUT, exist_ok=True); globals()[sys.argv[1]](); print(sorted(os.listdir(OUT)))
