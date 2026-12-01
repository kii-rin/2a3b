# 2ᵃ·3ᵇ

**Listen to music in pure ratios, and watch the harmony as it plays.**

Two notes sound good together when their frequencies form a simple fraction: 2 : 1, 3 : 2, 4 : 3.
A modern piano rounds these slightly so every key works the same. 2ᵃ·3ᵇ keeps them exact.
It plays songs in Pythagorean tuning and draws each one as a function of time, f(t).

**[▶ Live demo](https://kii-rin.github.io/2a3b/)**

![f(t) = Stones](docs/screenshot.png)

## Harmony is a ratio

![Waves lining up for the octave, fifth and fourth](docs/waves.svg)

When two frequencies form a simple fraction, their waves keep meeting at the same points.
Two waves of C fit exactly three waves of G. The ear hears that repeating pattern as harmony.

## The tuning

![One octave from C = 256](docs/tuning.svg)

Everything starts at C = 256 Hz, which is 2⁸. Each new note is a pure fifth (× 3/2) above the last,
halved whenever it leaves the octave. So every frequency is a power of 2 times a power of 3,
which gives the app its name. A lands on 432 = 2⁴·3³, and every C is a power of two: 32, 64, 128 …

There is one small catch. Twelve fifths overshoot seven octaves by about 1.4%, so one rarely used fifth
(F♯ to D♭) is left slightly narrow. That's the trade Pythagoras made for pure intervals everywhere else.

## Color is a ratio too

![Hearing range mapped onto the visible spectrum](docs/color.svg)

Hearing covers about 10 octaves, from 20 Hz to 20,000 Hz. Visible light covers almost exactly one,
from 750 nm to 380 nm. Each note takes the same relative position in light as it has in hearing,
measured on a log scale like the graph. Low notes are red and high notes are violet.
A note always gets the same color, in every song.

## Reading the graph

- **Across:** time. **Up:** frequency, where each octave is the same height.
- **One line per part:** melody, bass, and any other voices.
- **Dotted line with a hollow dot:** a short pause before the next note.
- **Fading line:** a long pause, or the end of a part.

Load any `.mid` file with **+ Load MIDI file**. The app is one file and also works offline:
download `index.html` and open it.

## Build

```
python3 src/build.py
```

The build packs `src/template.html`, `fonts/`, `piano/` and `songs/` into `index.html`.
The piano recordings were retuned to their exact frequencies with `tools/tune_piano.py`.

## Credits

- Piano recordings: [tonejs-instruments](https://github.com/Makefully-Studios/tonejs-instruments) (MIT), retuned
- Fonts: STIX Two Text and Noto Sans (SIL Open Font License)
- Stones: from *Ultima Online*
