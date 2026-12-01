# Retunes piano recordings to Pythagorean tuning from C4 = 256 Hz, once, ahead of time.
# For each recording: measure the pitch it was actually played at, then resample it so its
# fundamental lands exactly on the Pythagorean frequency. The page then only ever moves
# between notes by Pythagorean ratios.
#
#   python3 tools/tune_piano.py SOURCE_DIR OUT_DIR flac          lossless, full length (export)
#   python3 tools/tune_piano.py SOURCE_DIR OUT_DIR mp3 SECONDS   small, trimmed (playing in the page)
#
# Source files are named by note and octave, e.g. C4.flac, Ds4.flac, Fs4.flac, A4.flac.
import pathlib, subprocess, sys
import numpy as np
from scipy.signal import resample

RATE = 48000
PYTHAGOREAN = [1, 256/243, 9/8, 32/27, 81/64, 4/3, 729/512, 3/2, 128/81, 27/16, 16/9, 243/128]

def note_hz(m):                        # same formula as noteHz() in the page
    pc = m % 12
    return 256 * 2 ** ((m - pc - 60) / 12) * PYTHAGOREAN[pc]

def midi_of(name):                     # 'Fs3' -> 54
    sharp = name[1] == 's'
    return (int(name[1 + sharp:]) + 1) * 12 + 'C D EF G A B'.index(name[0]) + sharp

def decode(path):                      # -> array of shape (samples, 2)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '2', '-ar', str(RATE),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def measure(x, guess):
    """Fundamental near `guess`: peak of a long, zero-padded spectrum within ±60 cents."""
    seg = x[int(.05 * RATE):int(2.5 * RATE)].mean(axis=1)
    seg = seg * np.hanning(len(seg))
    spec = np.abs(np.fft.rfft(seg, 1 << 22)); freqs = np.fft.rfftfreq(1 << 22, 1 / RATE)
    band = (freqs > guess * 2 ** (-60 / 1200)) & (freqs < guess * 2 ** (60 / 1200))
    i = np.flatnonzero(band)[np.argmax(spec[band])]
    a, b, c = np.log(spec[i - 1:i + 2] + 1e-12)          # parabolic peak refinement
    return freqs[i] + (a - c) / (2 * (a - 2 * b + c)) * (freqs[1] - freqs[0])

def pitch(x, guess):
    """Each key has 2-3 strings, slightly apart, so one peak can mislead. Below 1 kHz, read the
    pitch from the first four overtones (n x f) and take the middle value; above, the overtones
    drift sharp (stiff short strings), so read the fundamental alone."""
    if guess > 1000: return measure(x, guess)
    return float(np.median([measure(x, n * guess) / n for n in (1, 2, 3, 4)]))

def encode(y, path, fmt, seconds):
    if seconds:                                          # trim, with a short fade at the cut
        y = y[:int(seconds * RATE)].copy(); fade = int(.4 * RATE)
        y[-fade:] *= np.linspace(1, 0, fade)[:, None]
    codec = ['-c:a', 'flac', '-sample_fmt', 's32', '-bits_per_raw_sample', '24'] if fmt == 'flac' \
        else ['-c:a', 'libmp3lame', '-b:a', '128k']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-',
                    *codec, str(path)], input=y.astype(np.float32).tobytes(), check=True)

src, dst, fmt = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
seconds = float(sys.argv[4]) if len(sys.argv) > 4 else None
dst.mkdir(exist_ok=True)
for f in sorted(src.iterdir()):
    m = midi_of(f.stem)
    x = decode(f)
    played = pitch(x, 440 * 2 ** ((m - 69) / 12))       # where to look: the pitch it was recorded at
    target = note_hz(m)
    y = resample(x, round(len(x) * played / target), axis=0)
    out = dst / f'{f.stem}.{fmt}'
    encode(y, out, fmt, seconds)
    check = pitch(decode(out), target)
    print(f'{f.stem:4} played {played:9.3f} Hz -> {target:9.3f} Hz   off {1200 * np.log2(check / target):+.2f} cents')
