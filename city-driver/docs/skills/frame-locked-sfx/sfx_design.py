#!/usr/bin/env python3
"""Frame-locked sound design for a gameplay clip.

    python3 sfx_design.py analyze clip.mp4 --out beats.json
    python3 sfx_design.py render  beats.json --out sfx.wav --duration 12.0
    python3 sfx_design.py mix     clip.mp4 sfx.wav --out clip-sfx.mp4
    python3 sfx_design.py check   clip-sfx.mp4 beats.json

analyze  finds the frames where something happens and writes a beat sheet.
render   synthesises one layered hit per beat, at the beat's own time.
mix      puts the track on the clip without re-encoding the picture.
check    measures where the transients actually landed and fails if any beat
         drifted more than a tolerance (default two frames).

Requires ffmpeg on PATH, numpy. No network, no paid model.
"""
import argparse, json, math, os, shutil, struct, subprocess, sys, tempfile, wave
import numpy as np

SR = 48000


# ---------- helpers ----------

def run(cmd, stdin=None):
    p = subprocess.run(cmd, stdin=subprocess.PIPE if stdin else None,
                       stdout=subprocess.PIPE if stdin is None else None,
                       stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise SystemExit(f"ffmpeg failed: {' '.join(cmd[:6])}...\n{p.stderr.decode()[-800:]}")
    return p.stdout


def probe(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
               "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
               "-show_entries", "format=duration", "-of", "json", path])
    d = json.loads(out.decode())
    st = d["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    return {"width": int(st["width"]), "height": int(st["height"]),
            "fps": fps, "duration": float(d["format"]["duration"])}


def frames_gray(path, fps, size=64):
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-vf",
               f"fps={fps},scale={size}:{size}", "-pix_fmt", "gray",
               "-f", "rawvideo", "-"])
    n = len(raw) // (size * size)
    return np.frombuffer(raw[: n * size * size], dtype=np.uint8).reshape(n, size, size).astype(np.float32)


# ---------- analyze ----------

def analyze(args):
    meta = probe(args.video)
    fps = args.fps or meta["fps"]
    g = frames_gray(args.video, fps)
    if len(g) < 3:
        raise SystemExit("clip is too short to analyse")

    # motion: how much the picture changed since the previous frame
    diff = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)) / 255.0
    # flash: a hit often brightens the frame as well as moving it
    bright = np.clip(np.diff(g.mean(axis=(1, 2)) / 255.0), 0, None)

    motion = diff / (np.median(diff) + 1e-6)
    flash = bright / (np.median(bright) + 1e-6) if bright.max() > 0 else np.zeros_like(bright)
    score = 0.65 * np.clip(motion, 0, 12) + 0.35 * np.clip(flash, 0, 12)

    from scipy.signal import find_peaks

    med = float(np.median(score))
    mad = float(np.median(np.abs(score - med))) + 1e-6
    floor_gap = max(1, int(round(args.min_gap * fps)))
    # prominence is what separates a real hit from the steady swing of a walk cycle:
    # a footfall peak is barely above its neighbours, an impact towers over them
    idx, props = find_peaks(score, distance=floor_gap, prominence=args.sensitivity * mad)
    peaks = [int(i) for i in idx]
    thresh = float(np.min(score[peaks])) if len(peaks) else med + args.sensitivity * mad

    if peaks:
        strengths = np.array([score[p] for p in peaks])
        hi = np.percentile(strengths, 75)
        lo = np.percentile(strengths, 30)
        kind = lambda s: "impact" if s >= hi else ("whoosh" if s >= lo else "accent")
    else:
        kind = lambda s: "accent"

    # diff[i] is the change between frame i and frame i+1, so the event is at i+1
    beats = [{"frame": int(p) + 1, "time": round((p + 1) / fps, 4),
              "strength": round(float(score[p]), 3), "kind": kind(score[p])}
             for p in peaks]
    out = {"video": os.path.abspath(args.video), "fps": round(fps, 4),
           "duration": round(meta["duration"], 4), "frame_size": f"{meta['width']}x{meta['height']}",
           "threshold": round(thresh, 3), "beats": beats}
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print(f"{len(beats)} beats in {meta['duration']:.2f}s at {fps:g} fps -> {args.out}")
    for b in beats:
        print(f"  frame {b['frame']:4d}  {b['time']:6.2f}s  {b['kind']:7s}  {b['strength']:.2f}")
    return 0


# ---------- render ----------

def env(n, attack=0.004, decay=0.18, curve=2.4):
    a = max(1, int(attack * SR))
    e = np.ones(n, dtype=np.float32)
    e[:a] = np.linspace(0, 1, a, endpoint=False) ** 0.5
    tail = np.linspace(0, 1, max(1, n - a), endpoint=False)
    e[a:] = np.exp(-curve * 6.0 * tail)
    return e


def noise(n, rng):
    return rng.standard_normal(n).astype(np.float32)


def lp_fast(x, cutoff):
    # zero-phase-ish low pass through cumulative filtering, cheap and clean enough for hits
    k = max(1, int(SR / max(cutoff, 20) / 6))
    ker = np.hanning(k * 2 + 1)
    ker /= ker.sum()
    return np.convolve(x, ker, mode="same").astype(np.float32)


def make_impact(rng, dur=0.9, weight=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * math.pi * (58 * np.exp(-6 * t) + 42) * t).astype(np.float32)
    thump *= env(n, 0.002, 0.3, 1.9) * 0.9
    crack = lp_fast(noise(n, rng), 5200) * env(n, 0.001, 0.09, 4.2) * 0.55
    body = lp_fast(noise(n, rng), 900) * env(n, 0.003, 0.35, 2.2) * 0.35
    return ((thump + crack + body) * weight).astype(np.float32)


def make_whoosh(rng, dur=0.55, weight=1.0):
    # fast attack so the sound starts on the frame, decaying tail so it does not
    # smear the next hit's onset; the spectral sweep is a separate curve
    n = int(dur * SR)
    t = np.arange(n) / n
    src = noise(n, rng)
    lo = lp_fast(src, 1400)
    hi = src - lo
    xfade = np.clip(np.sin(np.pi * t) ** 1.2, 0, 1).astype(np.float32)
    amp = (np.exp(-3.2 * t) * (1 - np.exp(-160 * t))).astype(np.float32)
    return ((lo * (1 - xfade) + hi * xfade) * amp * weight * 0.9).astype(np.float32)


def make_accent(rng, dur=0.5, weight=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    parts = [1180, 1790, 2610]
    s = sum(np.sin(2 * math.pi * f * t) * (0.9 ** i) for i, f in enumerate(parts)).astype(np.float32)
    s = s / max(1, len(parts))
    s += lp_fast(noise(n, rng), 7000) * 0.12
    return (s * env(n, 0.001, 0.2, 3.0) * weight).astype(np.float32)


def render(args):
    sheet = json.load(open(args.beats))
    dur = args.duration or sheet["duration"] + 0.5
    n = int(dur * SR)
    mix = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(args.seed)
    makers = {"impact": make_impact, "whoosh": make_whoosh, "accent": make_accent}
    for b in sheet["beats"]:
        start = int(round(b["time"] * SR))
        if start >= n:
            continue
        weight = min(1.0, 0.55 + b["strength"] / 6.0)
        clip = makers.get(b["kind"], make_accent)(rng, weight=weight)
        end = min(n, start + len(clip))
        mix[start:end] += clip[: end - start]
    peak = float(np.max(np.abs(mix))) or 1.0
    mix = np.tanh(mix / peak * 1.6) / math.tanh(1.6) * 0.89
    data = (mix * 32767).astype(np.int16)
    with wave.open(args.out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print(f"wrote {args.out}: {dur:.2f}s, {len(sheet['beats'])} hits, peak -1.0 dBFS")
    return 0


# ---------- mix ----------

def mix(args):
    run(["ffmpeg", "-v", "error", "-y", "-i", args.video, "-i", args.audio,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
         "-shortest", args.out])
    print(f"wrote {args.out}")
    return 0


# ---------- check ----------

def wav_from(path, tmpdir):
    out = os.path.join(tmpdir, "a.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), out])
    with wave.open(out, "rb") as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def check(args):
    sheet = json.load(open(args.beats))
    tmp = tempfile.mkdtemp()
    try:
        y = wav_from(args.media, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    win = max(1, int(0.002 * SR))
    envl = np.sqrt(np.convolve(y ** 2, np.ones(win) / win, mode="same"))
    fps = sheet["fps"]
    tol = args.tolerance_frames / fps
    rows, worst, missing = [], 0.0, 0
    for b in sheet["beats"]:
        lo = max(0, int((b["time"] - 0.06) * SR))
        hi = min(len(envl), int((b["time"] + 0.06) * SR))
        if hi <= lo:
            continue
        local = envl[lo:hi]
        top = float(local.max())
        if top <= 1e-6:
            rows.append((b["time"], None, None, b["kind"]))
            missing += 1
            continue
        # onset is where the sound actually starts, not where it is loudest:
        # a whoosh peaks in the middle and an impact peaks at the front
        k = int(np.argmax(local))
        m = int(np.argmin(local[: k + 1])) if k > 0 else 0
        after = np.nonzero(local[m:] >= args.onset_ratio * top)[0]
        if not len(after):
            rows.append((b["time"], None, None, b["kind"]))
            missing += 1
            continue
        onset = (lo + m + int(after[0])) / SR
        drift = onset - b["time"]
        worst = max(worst, abs(drift))
        rows.append((b["time"], onset, drift, b["kind"]))

    peak = float(np.max(np.abs(y))) or 1e-9
    rms = float(np.sqrt(np.mean(y ** 2))) or 1e-9
    print(f"{'beat':>7} {'onset':>7} {'drift ms':>9}  kind")
    for t, o, dr, k in rows:
        if o is None:
            print(f"{t:7.2f} {'-':>7} {'MISSING':>9}  {k}")
        else:
            print(f"{t:7.2f} {o:7.2f} {dr * 1000:9.1f}  {k}")
    print(f"worst drift {worst * 1000:.1f} ms (tolerance {args.tolerance_frames} frames = {tol * 1000:.0f} ms)")
    print(f"peak {20 * math.log10(peak):.1f} dBFS, rms {20 * math.log10(rms):.1f} dBFS")
    if missing:
        print(f"FAIL: {missing} of {len(rows)} beats have no transient within 60 ms of the beat sheet time")
        return 1
    if worst > tol:
        print("FAIL: a hit is not on its frame")
        return 1
    print("PASS: every hit is within tolerance of its frame")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze")
    a.add_argument("video")
    a.add_argument("--out", default="beats.json")
    a.add_argument("--fps", type=float, default=0.0)
    a.add_argument("--sensitivity", type=float, default=3.0)
    a.add_argument("--min-gap", type=float, default=0.18)
    a.set_defaults(func=analyze)

    r = sub.add_parser("render")
    r.add_argument("beats")
    r.add_argument("--out", default="sfx.wav")
    r.add_argument("--duration", type=float, default=0.0)
    r.add_argument("--seed", type=int, default=7)
    r.set_defaults(func=render)

    m = sub.add_parser("mix")
    m.add_argument("video")
    m.add_argument("audio")
    m.add_argument("--out", default="clip-sfx.mp4")
    m.set_defaults(func=mix)

    c = sub.add_parser("check")
    c.add_argument("media")
    c.add_argument("beats")
    c.add_argument("--tolerance-frames", type=float, default=2.0)
    c.add_argument("--onset-ratio", type=float, default=0.15)
    c.set_defaults(func=check)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
