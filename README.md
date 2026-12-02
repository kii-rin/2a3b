# 2ᵃ·3ᵇ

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

## Color is a ratio too

![Hearing range mapped onto the visible spectrum](docs/color.svg)

Hearing covers about 10 octaves, from 20 Hz to 20,000 Hz. Visible light covers almost exactly one,
from 750 nm to 380 nm. Each note takes the same relative position in light as it has in hearing,
measured on a log scale like the graph. Low notes are red and high notes are violet.
A note always gets the same color, in every song.

The ⛶ button in the graph's corner plays it full screen, like the videos: tall on a phone held upright,
wide otherwise. Tap to play.

## Export

**This song** saves it as two 4K videos, 16:9 and 9:16. Every frame is drawn and every sample is
computed, so nothing is dropped. The sound uses the full studio piano. Works in Chrome, Edge or Safari
on a computer.

**Folder…** (Chrome or Edge) exports every MIDI file in a folder as both videos, saved next to each file,
and keeps watching the folder for new ones while the page is open.

Export from the [website](https://kii-rin.github.io/2a3b/) for the studio piano. A downloaded `index.html`
exports with the built-in piano, since a page opened from your computer can't load the studio files.

To upload exports to YouTube from the command line, see [docs/youtube-upload.md](docs/youtube-upload.md).

## Build

```
python3 src/build.py
```

The build packs `src/template.html`, `fonts/`, `piano/`, `songs/` and `vendor/` into `index.html`.
`python3 src/build.py studio` makes `2a3b-studio.html`, with the lossless piano inside.
The piano recordings were retuned to their exact frequencies with `tools/tune_piano.py`:
`piano/` is a light copy for playing, and `piano-hq/` is lossless (48 kHz, 24-bit) for export.

## Credits

- Piano: [Salamander Grand Piano](https://github.com/sfzinstruments/SalamanderGrandPiano) by Alexander Holm (CC BY 3.0), retuned
- MP4 packing: [mp4-muxer](https://github.com/Vanilagy/mp4-muxer) (MIT)
- Fonts: STIX Two Text and Noto Sans (SIL Open Font License)
- Stones: from *Ultima Online*
