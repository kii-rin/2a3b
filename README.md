# 2ᵃ·3ᵇ

Songs drawn as math. Time runs across, frequency goes up, one line per part. A piano plays it,
tuned so every frequency is a power of 2 times a power of 3.

![f(t) = Stones](docs/screenshot.png)

**[▶ Live demo](https://kii-rin.github.io/2a3b/)**, or download `index.html` and open it in a browser. It's one file and works offline.
Load your own `.mid` file with **+ Load MIDI file**.

## The tuning

![One octave from C = 256](docs/tuning.svg)

C is 256 Hz, which is 2⁸, so every C is a power of two: 32, 64, 128 … 2048 (the graph's axis).
The other notes come from pure fifths (× 3/2), as Pythagoras tuned them. A lands on 432.

## The math

**Two moves make every note.** An octave doubles the frequency (× 2), and a fifth multiplies it by 3/2.
Built only from those, every frequency has the form

$$f = 2^a \cdot 3^b \qquad (a, b \text{ integers})$$

For example, A = 432 = 2⁴·3³, E = 324 = 2²·3⁴, and C = 256 = 2⁸.

**From a note number to Hz.** A note's number $n$ (MIDI, middle C = 60) has an octave and one of 12 steps $p = n \bmod 12$:

$$f(n) = 256 \cdot 2^{(n - p - 60)/12} \cdot R_p$$

$$R = 1,\ \tfrac{256}{243},\ \tfrac{9}{8},\ \tfrac{32}{27},\ \tfrac{81}{64},\ \tfrac{4}{3},\ \tfrac{729}{512},\ \tfrac{3}{2},\ \tfrac{128}{81},\ \tfrac{27}{16},\ \tfrac{16}{9},\ \tfrac{243}{128}$$

**The catch.** Twelve fifths almost equal seven octaves, but not quite:

$$\frac{(3/2)^{12}}{2^7} = \frac{531441}{524288} \approx 1.0136 \quad \text{(the Pythagorean comma, 23.5 cents)}$$

Powers of 3 never land exactly on a power of 2, so one fifth has to absorb the gap. Here it falls
between F♯ and D♭, the rarely used "wolf" fifth.

**Compared with a normal piano.** Equal temperament splits the octave into 12 equal steps of $2^{1/12}$,
so its fifth is $2^{7/12} \approx 1.4983$ instead of exactly 1.5. Every key works the same, but no interval
except the octave is a whole-number ratio.

**Cents** measure how far apart two frequencies are: $1200 \log_2(f_1/f_2)$. One octave is 1200 cents.
The ear notices differences of about 5.

## The graph

- **Height:** $\log_2 f$, so each octave is the same height and the axis reads 32, 64, 128 … 2048.
- **Color:** hearing spans about 10 octaves (20 Hz to 20 kHz), and visible light spans about one
  (750 nm to 380 nm). A note's position in hearing, $u = \log_2(f/20) / \log_2 1000$, picks the
  wavelength $\lambda = 750 \cdot (380/750)^u$ nm. Low notes are red, high notes are violet.
- **Short pause:** dotted line with a hollow dot.
- **Long pause:** the line fades out.

## Build

```
python3 src/build.py
```

The build packs `src/template.html`, `fonts/`, `piano/` and `songs/` into `index.html`.

## Credits

- Piano recordings: [tonejs-instruments](https://github.com/Makefully-Studios/tonejs-instruments) (MIT), retuned
- Fonts: STIX Two Text and Noto Sans (SIL Open Font License)
- Stones: from *Ultima Online*
