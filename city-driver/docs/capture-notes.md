# Capturing gameplay from the city-driver build

Notes from filming the Ashen Yard short (Jan 1). Written down because this keeps
getting lost with the sandbox. Everything here was verified by actually shooting
footage, not by reading docs.

## 1. The build host

- Host page: `https://files.instinct.com/e9xopapp2727-city-driver-a-game-you-can`
- The game itself runs inside an iframe. The iframe URL carries a short-lived
  token and looks like `.../preview=filerevision-<ULID>` (or a `?token=` query
  depending on how it was minted).
- **The token expires in about 60 seconds.** An expired one renders a page that
  says "Content lease expired or invalid" and nothing else. Symptom: black
  canvas, no frames captured, no error from the driver.
- So: re-derive the iframe URL from the host page immediately before every take,
  write it to a file, and have the driver read it from that file. Never reuse a
  URL from an earlier take.
- The revision you filmed is the `filerevision-...` id in that URL. Record it
  next to the footage; two builds can land inside one working session (this
  happened: 138 landed, then 139 twenty minutes later).

## 2. The driver

Local headless Chrome through `puppeteer-core`. No cloud browser needed for
capture, and the local one is faster to iterate on.

```
google-chrome --headless=new \
  --enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader \
  --no-sandbox --hide-scrollbars --mute-audio
```

- `--enable-unsafe-swiftshader` is required. Without a GL backend the WebGL
  canvas comes back empty and you get 60 identical black frames.
- Viewport: 720x1256 (portrait). The canvas is 720x1256; the page around it is
  not. Whatever viewport you pick, read the canvas size back and use it.
- Wait for the Play button, click it, wait for the canvas to appear, and give
  the scene a couple of seconds to settle before the first frame.

### Capture the canvas, not the screen

The HUD, title screen and inventory are DOM elements drawn over the canvas.
`Page.captureScreenshot` includes them; `canvas.toDataURL()` does not. For clean
gameplay frames, grab the canvas inside a `requestAnimationFrame` callback:

```js
await page.evaluate(() => new Promise(r => requestAnimationFrame(() => {
  r(document.querySelector('canvas').toDataURL('image/jpeg', 0.88));
})));
```

That is the whole trick for HUD-free footage. It also means the capture is
frame-locked to the game's own render, so no tearing.

## 3. Frame rate, and what it does to your edit

On a 2-core box with software GL this runs at **0.75-0.9 frames per second**.
One captured frame is roughly 0.1 s of game time, and a 60-frame take costs
about 75 seconds of wall clock.

Consequences for the edit:

- 60 frames is your practical take length. Plan shots in tens of frames.
- Playing 60 frames at 30 fps compresses ~75 s of game time into 2 s: motion
  reads as a speed-warp. Playing them at 3-6 fps gives 10-20 s of slow,
  deliberate movement, which is usually what a mood piece wants.
- Interpolate: `minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`
  turns a 3.6 fps sequence into smooth 30 fps. It is slow (500 output frames
  took ~110 s on this box) but it is the difference between "slow motion" and
  "slideshow".
- Budget accordingly: one 16 s interpolated segment is about two minutes of
  encode.

## 4. Input

The game listens for keyboard events on `window`, so synthetic events work:

```js
await page.evaluate(k => {
  window.dispatchEvent(new KeyboardEvent('keydown', {key: k, code: codeFor(k), bubbles: true}));
}, 'w');
```

- A keydown before the capture loop starts does move the knight, but **holding
  it through a capture loop does not**: a take captured with W held for 60
  frames came back almost static, the same as a take with no input at all.
  If you need continuous movement during a take, dispatch the keydown again
  inside each capture iteration (repeat=true) rather than once at the start.
- Verify movement before committing to a long take: capture 5 frames, measure
  the mean pixel difference between consecutive frames. A walking take sits
  around 8; a static one around 0.3. This check has saved more time than
  anything else in this file.
- The camera is locked behind the player. There is no orbit, no second angle,
  no dolly. Shots are made by walking, backing up, and turning. Frame the story
  as movement, not as coverage.
- The attack/swing only reads inside the combat state, and that state is built
  only when enemies are present in the yard. With no enemies there is no swing
  to film, no matter what you press.

## 5. Assembling footage

Per segment:

```
ffmpeg -framerate <rate> -start_number <n> -i frames/%04d.jpg \
  -vf "trim=end_frame=<inframes>,setpts=PTS-STARTPTS,\
minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,\
tpad=stop_mode=clone:stop_duration=1.0,trim=end_frame=<outframes>,setpts=N/30/TB" \
  -r 30 -c:v libx264 -crf 14 -preset veryfast seg.mp4
```

- `minterpolate` does not honour a fixed output frame count. Pad with `tpad`
  and cut with `trim=end_frame` to land on the exact frame you planned.
- Concat with the concat demuxer, then normalise: `setpts=N/30/TB,fps=30` on
  the concatenated stream and `-frames:v <total>` on the output.
- All segments must share dimensions. A 720x1256 base under a 1080x1920 title
  card fails at `concat` with "parameters do not match". Scale the footage up
  (`scale=-2:1920,crop=1080:1920`) in the same graph that concatenates.

## 6. Title cards and Hebrew

- Cards rendered with Pango + Cairo (`gi.repository Pango` / `PangoCairo`) over
  a blurred game frame. Noto Serif Hebrew renders Hebrew correctly, including
  niqqud-free text with final forms.
- Check one card frame at full size before exporting. Contact sheets are too
  small to catch tofu boxes, and a missing glyph shows up as a box at every
  size once you look.
- A `zoompan` on a looped image input multiplies frames: `-loop 1` gives N
  input frames and `zoompan d=N` gives N frames per input frame. The result is
  a video that is 100% title card. If you want a slow push on a still, feed a
  single frame (`-i card.png` without `-loop`) or skip the zoom.

## 7. Checklist before a take

1. Read the preview revision off the host page; write the fresh iframe URL.
2. Launch Chrome with swiftshader; open the URL; click Play.
3. Confirm the canvas is non-black (`toDataURL` length is a fine proxy).
4. Probe 5 frames and measure motion before committing to 60.
5. Record the `filerevision-...` id next to the frames directory.
