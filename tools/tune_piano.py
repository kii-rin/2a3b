# Retunes the piano recordings to Pythagorean tuning from C4 = 256 Hz, once, ahead of time.
# For each recording: measure the pitch it was actually played at, then resample it so its
# fundamental lands exactly on the Pythagorean frequency. The page then only ever moves
# between notes by Pythagorean ratios.
import pathlib, subprocess, sys
import numpy as np
from scipy.signal import resample

RATE = 44100
PYTHAGOREAN = [1, 256/243, 9/8, 32/27, 81/64, 4/3, 729/512, 3/2, 128/81, 27/16, 16/9, 243/128]
def note_hz(m):                       # same formula as noteHz() in the page
    pc = m % 12
    return 256 * 2 ** ((m - pc - 60) / 12) * PYTHAGOREAN[pc]

def midi_of(name):                    # 'Fs3' -> 54
    sharp = name[1] == 's'
    return (int(name[1 + sharp:]) + 1) * 12 + 'C D EF G A B'.index(name[0]) + sharp

def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(RATE),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def measure(x, guess):
    """Fundamental near `guess`: peak of a long, zero-padded spectrum within ±60 cents."""
    seg = x[int(.05 * RATE):int(2.5 * RATE)]
    seg = seg * np.hanning(len(seg))
    n = 1 << 22
    spec = np.abs(np.fft.rfft(seg, n)); freqs = np.fft.rfftfreq(n, 1 / RATE)
    band = (freqs > guess * 2 ** (-60 / 1200)) & (freqs < guess * 2 ** (60 / 1200))
    i = np.flatnonzero(band)[np.argmax(spec[band])]
    a, b, c = np.log(spec[i - 1:i + 2] + 1e-12)   # parabolic peak refinement
    return freqs[i] + (a - c) / (2 * (a - 2 * b + c)) * (freqs[1] - freqs[0])

def pitch(x, guess):
    found = measure(x, guess)
    from_overtone = measure(x, 2 * guess) / 2    # deep bass strings have a weak fundamental:
    weak = guess < 100 and abs(1200 * np.log2(found / from_overtone)) > 20
    return from_overtone if weak else found         # trust the 2nd overtone then

src, dst = map(pathlib.Path, sys.argv[1:3]); dst.mkdir(exist_ok=True)
for f in sorted(src.glob('*.mp3')):
    m = midi_of(f.stem)
    x = decode(f)
    played = pitch(x, 440 * 2 ** ((m - 69) / 12))   # where to look: the pitch it was recorded at
    target = note_hz(m)
    y = resample(x, round(len(x) * played / target)).astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-',
                    '-b:a', '56k', str(dst / f.name)], input=y.tobytes(), check=True)
    check = pitch(decode(dst / f.name), target)
    print(f'{f.stem:4} played {played:9.3f} Hz -> {target:9.3f} Hz   (now measures {check:9.3f})')
