# 2ᵃ·3ᵇ export spec

The exact recipe for the exported videos, so they can be rebuilt or checked if anything ever goes wrong.
The source of truth is `src/template.html`. Give it to an AI together with this file and ask it to make
the export match this spec exactly. Every number here is taken from that code.

---

## 1. What one export makes

For one song, two files:

| File | Size | Frame rate | Length |
|---|---|---|---|
| `Title - 16x9.mp4` | 3840 × 2160 | 60 fps | song length + 2 s |
| `Title - 9x16.mp4` | 2160 × 3840 | 60 fps | song length + 2 s |

Frame `i` shows time `t = i / 60` seconds; frame 0 is t = 0. Number of frames = ceil((song length + 2) × 60).
The extra 2 s let the last notes fade out.

---

## 2. Frame layout

Each frame is designed in **page units** and scaled **× k** to 4K. All numbers below are page units unless
marked "4K px".

| | 16:9 | 9:16 |
|---|---|---|
| Frame (w × h) | 960 × 540 | 450 × 800 |
| Scale k | 4 | 4.8 |
| Graph box (gw × gh) | 800 × 370 | 350 × 448 |
| Graph box position (x0, y0) | 80, 69 | 25, 80 |
| Seconds in view (`view`) | 14 | 9 |

- **16:9** is centered: x0 = (w − gw) / 2, y0 = (h − gh − 32) / 2, so the graph plus the 32-unit caption
  block sits in the middle of the frame.
- **9:16** is the same design 20% bigger (k 4.8 instead of 4), placed clear of YouTube Shorts' top icons,
  right-side buttons and bottom title: everything is drawn between y 220 and 1332 and x 86 and 848 of a
  1080 × 1920 video.
- **Background:** the whole frame is `#070707`.
- **Caption:** `f(t) = Title`. Font **STIX Two Text 400**, 17 units. **f** and **t** are italic, the rest
  upright. Color `rgba(255,255,255,.5)`. Centered on the graph box (x0 + gw / 2); its vertical middle sits
  at y0 + gh + 19. Titles are never shrunk.
- In 4K px a position is (x0 + u) × k for a graph-box unit u. Frame sizes are rounded, the graph layer's
  size rounded up.

### Resulting positions (4K px)

| | 16:9 | 9:16 |
|---|---|---|
| Graph box | x 320–3520, y 276–1756 | x 120–1800, y 384–2534 |
| Hz axis (vertical line) | x 576 | x 370 |
| Time axis (horizontal line) | y 1596 | y 2342 |
| Time drawn from → to | x 592 → 3288 | x 389 → 1522 |
| "Now" dot (70% across, while scrolling) | x 2479 | x 1182 |
| 32 / 256 / 2048 Hz | y 1485 / 1022 / 559 | y 2190 / 1474 / 758 |
| One octave | 154 px | 239 px |
| Caption middle | y 1832 | y 2626 |
| Axis numbers / caption text | 60 px / 68 px | 72 px / 82 px |
| Line width / dot radius | 9.6 px / 18 px | 11.5 px / 21.6 px |

---

## 3. Inside the graph box (W = gw, H = gh)

```
left   = max(52, 0.08·W)     Hz axis x
base   = H − 40              time axis y
top    = 46                  highest frequency y
bottom = base − 14           lowest frequency y
right  = W − 58              end of time
start  = left + 4            where time 0 (or the left edge of the view) is drawn
```

**Time → x.** If the song is ≤ 1.15 × view long, the whole song fits: span = song length, v0 = 0.
Otherwise it scrolls: span = view, v0 = clamp(t − 0.7·span, 0, length − span).
`x(sec) = start + (sec − v0) / span · (right − start)`. The "now" position is x(min(t, length)).

**Frequency → y.** Pitch position `p(f) = 60 + 12·log2(f / 256)`. With lo = p(25 Hz) and hi = p(3200 Hz):
`y(f) = bottom − clamp((p(f) − lo) / (hi − lo), −0.02, 1.02) · (bottom − top)`.
So the axis is logarithmic: every octave has the same height.

---

## 4. Tuning (every frequency is 2ᵃ·3ᵇ)

C4 (MIDI 60) = **256 Hz**. For MIDI note m, with step p = m mod 12:

```
f(m) = 256 · 2^((m − p − 60) / 12) · R[p]
R = 1, 256/243, 9/8, 32/27, 81/64, 4/3, 729/512, 3/2, 128/81, 27/16, 16/9, 243/128
```

A4 = 432 Hz. Every C is a power of two: 32, 64, 128, 256, 512, 1024, 2048.

---

## 5. Colors

Each note's color comes from mapping hearing onto light:

```
u   = clamp(log2(f / 20) / log2(1000), 0, 1)        20 Hz → 0, 20 kHz → 1
nm  = 750 / (750/380)^u                            750 nm (red) → 380 nm (violet)
rgb = lightRGB(nm), then each channel → 255 · (v · 0.65 + 0.35)   (softened toward white)
```

`lightRGB(nm)`, with channels 0–1:
- nm < 440: r = (440 − nm)/60, b = 1
- 440–490: g = (nm − 440)/50, b = 1
- 490–510: g = 1, b = (510 − nm)/20
- 510–580: r = (nm − 510)/70, g = 1
- 580–645: r = 1, g = (645 − nm)/65
- ≥ 645: r = 1
- then edge = 0.3 + 0.7·(nm − 380)/40 below 420 nm, 0.3 + 0.7·(780 − nm)/80 above 700 nm, else 1;
  each channel = (c · edge)^0.8

Other colors: axes `#7d7d7d`, axis text `rgba(255,255,255,.5)`, grid `rgba(255,255,255,.06)`.

---

## 6. What is drawn (page units)

**Axes.** Line width 1.5, color `#7d7d7d`. The vertical axis runs from y = top − 22 to base, and the
horizontal one from left to right + 16. Each ends in a filled arrow 12 long and 11 wide.
- Italic **t** (15 units STIX) at x = right + 32 on the time axis.
- Italic **Hz** right-aligned at x = left − 12, y = top − 28.
- Labels **32 … 2048** (15 units STIX) right-aligned at x = left − 12, each at its frequency's height,
  with a grid line (width 1) from left to right drawn **behind** everything.

**Parts.** One line per part, drawn up to "now" only. Parts are drawn from last to first, so the first
(highest) part is on top. Width 2.4, round caps and joins.
- **Note:** a flat line at its height, at least 4 units long. A step to a different height is a vertical
  line blending the two notes' colors. A note played again gets a tick (width 1.2, ±5 units tall).
- **Short pause** (≤ 5 s): a line at the last note's height, opacity 0.45, dashed `[3, 7]`, or plain if
  narrower than 20 units.
- **Long pause** (> 5 s), and after a part's last note: a dashed line that fades out over 1.5 s of time.
- **Entering** (first note, or the first after a long pause): a dashed line that fades in over the
  0.75 s before the note.

**Fade toward the past.** After the parts are drawn, the area from `start` to "now" is partly erased with
a left-to-right gradient. It erases 95% at `start`, 35% at 75% of the way, and 0% at "now". Older notes
fade toward the Hz axis; the newest stay bright.

**Dots at "now."** Radius 4.5 on each part. Solid in the note's color on a note. During a short pause at
least 20 units wide, a hollow ring instead (line 2, opacity 0.6). None during a long pause.

---

## 7. From a MIDI file to parts

- **Read:** standard MIDI, any tempo changes. Drums (channel 10) are skipped. Note loudness =
  velocity/127 × volume(CC7)/127 × expression(CC11)/127, minimum 0.05. Notes are shifted so the first one
  starts at 0, and loudness is scaled so the loudest = 0.9.
- **Parts:** each track × channel is a part. Above 10 parts, the smallest folds into the nearest by
  average pitch.
- **Copies:** a part matching an earlier one (lengths within 5%, ≥ 90% same notes within 0.2 s) is
  dropped, for both drawing and sound. This removes doubled instruments and echo tracks.
- **One key per note:** the same note started by two parts within 0.03 s plays once, longest and loudest.
- **Line per part:** follows the newest note. A note holds until the part's next note. Notes within
  0.03 s count as a chord, shown by its highest note. A gap under 0.06 s isn't a pause.
- **Shared lines:** parts within 12 semitones in average pitch that clash less than 3% of their sounding
  time share one line.
- **One-track pieces:** a single resulting line is split into notes ≥ middle C (highest shown) and below
  (lowest shown).
- **Trimming:** each line starts at its first note and ends at its last.

---

## 8. Sound

- **Piano:** Salamander Grand Piano (Alexander Holm, CC BY 3.0), velocity layer 10. Recordings of every
  C, D♯, F♯ and A, from octave 1 to 7.
- **Retuning:** each recording is retuned ahead of time to exactly f(m) above (`tools/tune_piano.py`).
  Its pitch is measured as the median of overtones 1–4 / n (the fundamental alone above 1 kHz), then it's
  resampled. Every recording is within 0.25 cent.
- **Other notes:** a note without a recording plays the nearest one, at speed f(m) / f(recording), which
  is a Pythagorean ratio.
- **Envelope:** gain rises from 0 to the note's loudness in 3 ms, holds to the note's end, then falls
  linearly to 0.0001 over 0.35 s.
- **Output:** everything goes through a gain of 0.9, then a default `DynamicsCompressor`.
- **Exports:** rendered offline at 48 kHz stereo, for song length + 2 s, with the lossless studio copy
  (`piano-hq/`, 24-bit FLAC).

---

## 9. Encoding

- **Video:** H.264 High (`avc1.640034`), 40 Mbps, a keyframe every 120 frames (2 s). Timestamps are
  i × 1,000,000 / 60 µs. Fallbacks if unavailable: HEVC, then VP9, then AV1.
- **Audio:** AAC-LC (`mp4a.40.2`), 320 kbps, 48 kHz stereo, fed in 1-second blocks. Fallback: Opus.
- **Container:** MP4 with the index at the start (mp4-muxer, `fastStart: 'in-memory'`).
- **Safari fix:** the AAC description must be the plain 2 bytes `11 90`. Safari wraps it in a full
  descriptor, which has to be unwrapped, or players stay silent.

---

## 10. Checking an export

1. **Files:** both files exist, 3840 × 2160 and 2160 × 3840, at 60 fps, length = song + 2 s.
2. **Frames:** grab frames at 5 s and 61.3 s of Stones. The axis lines, labels, caption and "now" dot
   are at the 4K positions in section 2, within 1 px.
3. **Audio:** 48 kHz, 2 channels, plays in VLC and QuickTime, and peaks below 0 dB.
4. **Pitch:** a single held A plays at 432 Hz, and C4 at 256 Hz.
