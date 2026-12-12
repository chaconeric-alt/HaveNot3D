"""chatterpillar_sounds.py - the Chatterpillar's sounds, made here (Eric, 12 Dec: "The sound of its many legs on a tile
floor sounds like someone frantically typing on an old mechanical typewriter!"; the bestiary: "Chatterpillars make
noise like someone 'typing' ... as their armored plates clack together"). Each key strike is three things at once:
the click of the key (a burst of hiss, high and short), the type bar hitting the platen (a cluster of metal tones that
dies in a few hundredths of a second), and the thump of the machine's body (a low tone); strikes come 35 to 90 ms
apart, now and then two together (two legs). Written into the game's sounds folder, where they play in place of any
synthesised sound of the same name (SoundBank, SPEC 3.5):
    chatter_1 ... chatter_4   a quarter-second burst of typing: its legs, a footfall of its walk and run clips
    chatter_alert             a frantic burst that ends on the carriage bell: it has noticed you
    chatter_die               typing that slows and stops, the carriage dragged back, a last thump
    python3 tools/sounds/chatterpillar_sounds.py"""
import os, wave
import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'games', 'havenot', 'sounds')


def decay(n, ms):
    return np.exp(-np.arange(n) / (RATE * ms / 1000.0))


def strike(rng, loud=1.0, low=1.0):
    """One key: the click, the type bar on the platen, the machine's body."""
    n = int(RATE * 0.09)
    t = np.arange(n) / RATE
    click = rng.uniform(-1, 1, n)
    click = np.diff(click, prepend=0) * decay(n, rng.uniform(2.5, 4.5))           # hiss, made thin and high
    bar = np.zeros(n)
    for _ in range(4):
        f = rng.uniform(1700, 3600)
        bar += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * rng.uniform(0.3, 1.0)
    bar *= decay(n, rng.uniform(9, 16)) * 0.5
    body = np.sin(2 * np.pi * rng.uniform(110, 190) * low * t) * decay(n, rng.uniform(18, 30)) * 0.55
    return (click * 1.1 + bar + body) * loud


def burst(rng, seconds, gap=(0.035, 0.09), slow=0.0):
    """Strikes one after another for `seconds`; `slow`: how much longer the gaps get toward the end."""
    n = int(RATE * seconds)
    out = np.zeros(n + int(RATE * 0.1))
    at = rng.uniform(0.0, 0.01)
    while at < seconds:
        i = int(at * RATE)
        s = strike(rng, rng.uniform(0.6, 1.0))
        out[i:i + len(s)] += s
        if rng.random() < 0.25:                                    # two legs at once
            j = i + int(RATE * rng.uniform(0.008, 0.016))
            s2 = strike(rng, rng.uniform(0.4, 0.7))
            out[j:j + len(s2)] += s2
        frac = at / seconds
        at += rng.uniform(*gap) * (1 + slow * frac * frac)
    return out


def bell(seconds=0.9):
    n = int(RATE * seconds)
    t = np.arange(n) / RATE
    tone = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((2490, 1.0), (4980, 0.35), (6130, 0.25), (8250, 0.12)))
    return tone * decay(n, 260) * 0.5


def ratchet(rng, seconds=0.35):
    """The carriage dragged back: a fast ratchet of small clicks."""
    n = int(RATE * seconds)
    out = np.zeros(n + int(RATE * 0.05))
    at = 0.0
    while at < seconds:
        i = int(at * RATE)
        k = rng.uniform(-1, 1, 200) * decay(200, 0.6) * 0.5
        out[i:i + 200] += k
        at += 0.006 + 0.004 * (at / seconds)
    return out


def write(name, x):
    x = x / max(1e-6, np.max(np.abs(x))) * 0.7
    data = (np.clip(x, -1, 1) * 32000).astype('<i2')
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())


def main():
    os.makedirs(OUT, exist_ok=True)
    for k in range(1, 5):
        write('chatter_%d' % k, burst(np.random.default_rng(100 + k), 0.22))
    rng = np.random.default_rng(7)
    a = burst(rng, 1.1, gap=(0.028, 0.06))
    b = bell()
    alert = np.zeros(len(a) + len(b))
    alert[:len(a)] += a
    alert[int(RATE * 1.05):int(RATE * 1.05) + len(b)] += b * 1.4
    write('chatter_alert', alert)
    rng = np.random.default_rng(11)
    d = burst(rng, 1.0, gap=(0.04, 0.08), slow=4.0)
    r = ratchet(rng)
    s = strike(rng, 1.2, low=0.6)
    die = np.zeros(len(d) + len(r) + len(s))
    die[:len(d)] += d
    die[int(RATE * 1.05):int(RATE * 1.05) + len(r)] += r
    die[int(RATE * 1.45):int(RATE * 1.45) + len(s)] += s
    write('chatter_die', die)
    print('wrote the Chatterpillar\'s sounds to games/havenot/sounds')


if __name__ == '__main__':
    main()
