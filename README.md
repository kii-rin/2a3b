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

## The graph

- **Height:** frequency on a log scale, so each octave is the same height.
- **Color:** the range of hearing mapped onto the range of light. Low notes are red, high notes are violet.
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
