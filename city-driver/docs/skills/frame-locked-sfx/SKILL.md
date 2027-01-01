---
name: frame-locked-sfx
description: "Design sound for a gameplay or VFX clip so every hit lands on its own picture frame. Covers finding the events in the picture without being told where they are, writing a beat sheet, synthesising one layered hit per beat, muxing without re-encoding the video, and measuring the rendered transients back against the beat sheet in milliseconds. Written for the city-driver captures and any other clip this box can open; ffmpeg and numpy, no paid model."
applies-to: "any h264 clip ffprobe can read; the Ashen Yard capture rig and the arachne motion loops are the reference inputs"
---

# Frame-locked sound design

The technique is one loop: read the picture, place the sound, then prove the sound
landed where the picture says it should. The last step is the one people skip, and it
is the only one that turns "sounds about right" into a number.

Technique observed from @lokio289's `/sfx-designer` promo (the paid Gumroad skill of
the same name). What follows is a rebuild from what the clip demonstrates - study the
picture frame by frame, write a beat sheet, pick and build layers, render, measure,
deliver - not a copy of that product.

## When to use

- A capture needs sound and the hits should land on the frames the hits happen on.
- Footsteps, impacts, gates, crowd swells, UI ticks: anything with a visible cause.
- A cut of the build is going out and the audio was laid by ear.
- Someone hands over a VFX or gameplay clip and asks for the sound of it.

## Invariants

1. **A frame is the unit, not a feeling.** At 30 fps one frame is 33.3 ms. "Close enough" is a measurement, and the measurement is milliseconds against the beat sheet.
2. **Every hit is reported, never averaged.** One late hit among ten good ones is a broken cut. The checker prints a line per beat and exits non-zero on the first failure; a mean drift would hide exactly the hit that matters.
3. **A missing transient is a failure, not a zero.** If nothing rises within 60 ms of the beat sheet time, the checker says MISSING and fails. Silence passing as alignment is the failure mode this tool exists to prevent.
4. **Onset is where the sound starts, not where it is loudest.** A whoosh peaks mid-sound, an impact peaks at the front. The checker finds the quiet point before the peak and takes the first crossing of 15 % of the local maximum, which reads both shapes the same way.
5. **Overlap hides timing.** A hit whose tail is still ringing when the next one starts makes the next onset unmeasurable. Shorten the tail or duck it; do not widen the tolerance until it passes.
6. **The picture decides the events, the designer decides the sound.** The analyser finds where something changed on screen. It does not know an impact from a door closing, so the beat sheet is a proposal that a human edits, not a verdict.
7. **No model, no network.** Everything here is ffmpeg and numpy. The layers are placeholders that sit in the right place; replacing them with recorded or generated sounds keeps the timing work intact.

## The loop

```
python3 sfx_design.py analyze clip.mp4 --out beats.json
python3 sfx_design.py render  beats.json --out sfx.wav --duration 12.0
python3 sfx_design.py mix     clip.mp4 sfx.wav --out clip-sfx.mp4
python3 sfx_design.py check   clip-sfx.mp4 beats.json
```

Requirements: `ffmpeg` and `ffprobe` on PATH, `numpy`, `scipy`. Nothing else.

### 1. analyze - find the events

Decodes the clip at its own frame rate, downscales each frame to 64x64 grey, and
builds a score per frame from two signals: how much the picture moved since the
previous frame, and how much it brightened. Peaks are picked with `scipy.signal.find_peaks`
using a distance floor and a prominence floor, both derived from the median absolute
deviation of the score, so a quiet clip and a busy clip are both handled without
hand-tuned numbers.

The prominence floor is what separates a hit from a walk cycle. A footfall sits barely
above its neighbours; an impact towers over them. On the repo's `walk_A_sway.mp4` a
3.0 sensitivity gives four events in six seconds; at 1.2 it gives fifteen, because it
starts counting every limb swing. If the sheet has a beat every few frames, the
sensitivity is too low for that clip.

Output is `beats.json`: fps, duration, and one entry per beat with `frame`, `time`,
`strength` and a `kind` of `impact`, `whoosh` or `accent`, assigned by strength
percentile. Times are `(frame)/fps` where the frame is the first frame that differs -
the off-by-one that puts a beat one frame early is real and was found by the ground
truth test below.

What it cannot see, and what that costs:

| Situation | What happens | What to do |
| --- | --- | --- |
| Clip cuts between text cards | Every cut reads as a hit (35 beats in 27 s on a promo clip) | Do not analyse a slideshow; analyse the gameplay inside it |
| Steady cycle, no events | Limb swings read as hits | Raise sensitivity, or hand-edit the sheet to the contacts you want |
| Event with no pixel change | Nothing is found | Add the beat by hand; the sheet is editable JSON |
| Camera shake over a whole shot | One long high-score region, few peaks | Mark the section as a swell in the render stage, not as a hit |

### 2. render - build one layer per beat

Three synthesised families, chosen by `kind`:

- `impact`: pitch-dropping sine thump (58 Hz falling to 42 Hz), a bright noise crack, and a low noise body. 0.9 s.
- `whoosh`: noise split into a low and a high band, crossfaded across the sound, with a fast attack (1 ms) and a decaying tail (0.55 s).
- `accent`: three inharmonic partials (1180, 1790, 2610 Hz) with a short noise transient. 0.5 s.

Each hit is summed at `round(time * 48000)`, so placement is exact to the sample.
The mix is soft-clipped through `tanh` and normalised to -1 dBFS. Seeded, so two runs
produce the same file.

The fast attack and the short tail are not taste: they are what makes the onset
measurable when hits sit close together. The first version of this file had a
swell-in whoosh and a 0.7 s tail, and the checker read a 60 ms error that was really
the sound's own shape.

### 3. mix - put it on the clip

`-c:v copy`, so the picture is untouched and the operation is fast. Audio is AAC 192k
through `loudnorm=I=-16:TP=-1.5:LRA=11`. Verified on this box: AAC and loudnorm add
no measurable offset - the drift before and after muxing is identical to 0.1 ms.

### 4. check - prove it

Extracts the audio, builds a 2 ms RMS envelope, and for each beat takes the quiet
point before the local peak, then the first crossing of 15 % of that peak. Prints
beat time, measured onset, drift in milliseconds and kind, then the worst drift, the
peak and RMS, and a verdict.

```
   beat   onset  drift ms  kind
   1.17    1.17      -0.8  accent
   2.08    2.08       0.7  whoosh
   2.67    2.67       0.6  whoosh
   4.21    4.21      -0.6  impact
worst drift 0.8 ms (tolerance 2.0 frames = 83 ms)
peak -1.6 dBFS, rms -22.7 dBFS
PASS: every hit is within tolerance of its frame
```

## How this was verified

**Ground truth.** A synthetic clip, 5 s at 30 fps, black with single-frame white
flashes at exactly 1.00, 2.50 and 4.00 s. The analyser, told nothing, returns those
three times to the frame, and the full chain renders, muxes and measures them at
-0.5, -0.6 and -0.5 ms. This is the test to run after touching the detector.

**A clip we own.** `workspace/2026-09-15_arachne-character/motion/walk_A_sway.mp4`,
6.04 s at 24 fps: four beats at 1.17, 2.08, 2.67 and 4.21 s, kinds accent, whoosh,
whoosh, impact. The full chain then measures 0.8 ms worst drift on the delivered mp4.

**The failure path.** The same render shifted 100 ms late must fail, and does:
`FAIL: 3 of 4 beats have no transient within 60 ms of the beat sheet time`, exit 1.

## Tuning, in the order that matters

| Knob | Default | Raise it when | Lower it when |
| --- | --- | --- | --- |
| `--sensitivity` | 3.0 | a steady cycle is over-detected | real hits are being missed |
| `--min-gap` | 0.18 s | hits come in bursts and you want them all | two beats are the same event |
| `--tolerance-frames` | 2.0 | never for delivery | the pipeline genuinely runs at a lower frame rate |
| `--onset-ratio` | 0.15 | the sound has a soft attack by design | a loud tail is stealing the onset |

## Where this stops

- The layers are synthesised placeholders. They prove timing, not taste. A delivered cut wants recorded or designed sounds dropped onto the same beat sheet.
- It does not mix music, dialogue or ambience, and it does not duck one against the other.
- It does not decide what a sound should be. A gate opening and a sword hit both read as "something moved"; the `kind` is a guess from strength.
- It is not a substitute for watching the result. Play the muxed clip once, end to end, before anyone else sees it.
