#!/usr/bin/env python3
"""Encode a Peekaboo capture directory into three synchronized silent clips."""
import argparse
import bisect
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, features

FFMPEG = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error"]
RESAMPLE = Image.Resampling.LANCZOS


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="directory containing Peekaboo metadata.json and frames")
    parser.add_argument("output", type=Path, help="new output stem, e.g. outputs/filter")
    parser.add_argument("--seconds", type=float, default=5, help="0.2 to 15 seconds, in tenths (default 5)")
    parser.add_argument("--start", type=float, default=0, help="seconds from first captured frame")
    parser.add_argument("--crop", type=int, nargs=4, metavar=("X", "Y", "W", "H"), help="in captured pixels")
    parser.add_argument("--click", type=float, nargs=3, action="append", default=[], metavar=("TIME", "X", "Y"),
                        help="add pointer and ring at clip second TIME, using uncropped frame pixels")
    parser.add_argument("--ring-only", action="store_true", help="omit pointer when a cursor is already visible")
    parser.add_argument("--compact", action="store_true", help="use smaller dimensions and fewer colors")
    args = parser.parse_args()
    if not (0.2 <= args.seconds <= 15 and math.isclose(args.seconds*10, round(args.seconds*10))):
        parser.error("--seconds must be 0.2 to 15 in tenths")
    if not math.isfinite(args.start) or args.start < 0:
        parser.error("--start must be nonnegative and finite")
    return args


def dimensions(size, cap):
    scale = min(1, cap / max(size))
    return tuple(max(2, 2 * round(n * scale / 2)) for n in size)


def cue(frame, t, x, y, ring_only):
    # Draw only the local patch at 3x for smooth edges.
    if not -0.65 <= t < 0.50:
        return
    layer = Image.new("RGBA", (384, 384))
    draw = ImageDraw.Draw(layer)
    if 0 <= t < .45:
        f = t / .45
        r = round(26 + 65 * (1 - (1 - f) ** 2))
        alpha = int(245 * (1 - f*f))
        for radius, color, width in [(r+4, (255,255,255,alpha), 15), (r, (0,99,255,alpha), 8)]:
            draw.ellipse((192-radius,192-radius,192+radius,192+radius), outline=color, width=width)
    if not ring_only:
        approach = (max(0, -t) / .65) ** 2
        alpha = round(255 * min(1, (t+.65)/.2, (.5-t)/.2))
        scale = 3 * (1 - .16 * max(0, 1-abs(t)/.13))
        points = [(0,0),(1,20),(6,15),(10,24),(14,22),(10,13),(17,13),(0,0)]
        path = [(192+round(dx*scale+64*approach), 192+round(dy*scale+91*approach)) for dx,dy in points]
        draw.line(path, fill=(255,255,255,alpha), width=10, joint="curve")
        draw.polygon(path, fill=(15,22,32,alpha))
    layer = layer.resize((128,128), RESAMPLE)
    frame.paste(layer, (round(x)-64,round(y)-64), layer)


def read_capture(folder):
    meta = json.loads((folder/"metadata.json").read_text())
    frames = meta["frames"]
    if len(frames) < 2:
        raise ValueError("Need at least two captured frames. Check the recording.")
    paths = []
    times = []
    for frame in frames:
        path = (folder/frame["file"]).resolve()
        if path.parent != folder.resolve() or not path.is_file():
            raise ValueError(f"Missing or untrusted capture frame {path.name}")
        paths.append(path)
        times.append(round(frame["timestampMs"] - frames[0]["timestampMs"]))
    if times != sorted(times) or not times[-1]:
        raise ValueError("Invalid frame timestamps")
    if meta.get("warnings"):
        print("Review Peekaboo warnings:", meta["warnings"], file=sys.stderr)
    return paths, times


def render(args, paths, times, work, compact):
    start = round(args.start*1000)
    # Sample elapsed time, not frame numbers. Live sessions can change sampling rate.
    ticks = min(round(args.seconds*10), (times[-1]+100-start)//100)
    if ticks < 2:
        raise ValueError("Too little footage for animation. Select at least 0.2 s.")
    with Image.open(paths[0]) as first:
        original = first.size
    x,y,w,h = args.crop or (0,0,*original)
    if min(x,y)<0 or min(w,h)<2 or x+w>original[0] or y+h>original[1]:
        raise ValueError(f"Crop exceeds capture bounds {original}")
    size = dimensions((w,h), 768 if compact else 1080)
    websize = dimensions(size, 600 if compact else 840)
    gifsize = dimensions(size, 480 if compact else 680)
    marks = []
    for t,cx,cy in args.click:
        if not (0 <= t < ticks/10 and x <= cx < x+w and y <= cy < y+h):
            raise ValueError(f"Click {t,cx,cy} outside crop or actual clip ({ticks/10}s)")
        marks.append((t,(cx-x)*size[0]/w,(cy-y)*size[1]/h))
    mp4, webp, gif = [work/f"clip.{ext}" for ext in ("mp4","webp","gif")]
    cmd = FFMPEG + ["-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{size[0]}x{size[1]}",
                    "-r","20","-i","pipe:0","-an","-c:v","libx264","-preset","medium",
                    "-crf","25" if compact else "21","-pix_fmt","yuv420p","-movflags","+faststart",str(mp4)]
    images = []
    last = -1
    changed = False
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(ticks*2):
            idx = bisect.bisect_right(times, start+i*50)-1
            if idx != last:
                with Image.open(paths[idx]) as source:
                    if source.size != original:
                        raise ValueError("Window size changed. Recapture it with a fixed size.")
                    base = source.convert("RGB").crop((x,y,x+w,y+h)).resize(size, RESAMPLE)
                if last == -1:
                    initial = base.tobytes()
                elif not changed and base.tobytes() != initial:
                    changed = True
                last = idx
            frame = base.copy()
            for t,cx,cy in marks:
                cue(frame, i/20-t, cx, cy, args.ring_only)
            encoder.stdin.write(frame.tobytes())
            if i%2 == 0:
                images.append(frame.resize(websize, RESAMPLE))
    if encoder.returncode:
        raise ValueError("MP4 encoder failed")
    if not changed:
        raise ValueError("The captured area did not change. Check the action and trim.")
    images[0].save(webp, save_all=True, append_images=images[1:], duration=100, loop=0,
                   quality=65 if compact else 80, method=4)
    colors = 96 if compact else 192
    # Feed the exact same 10 Hz timeline to the palette and GIF encoders.
    graph = (f"scale={gifsize[0]}:{gifsize[1]}:flags=lanczos,split[a][b];"
             f"[a]palettegen=max_colors={colors}:reserve_transparent=1[p];"
             "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
    cmd = FFMPEG + ["-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{websize[0]}x{websize[1]}",
                    "-r","10","-i","pipe:0","-filter_complex",graph,"-loop","0",str(gif)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for image in images:
            encoder.stdin.write(image.tobytes())
    if encoder.returncode:
        raise ValueError("GIF encoder failed")
    return (mp4,webp,gif), ticks


def verify(files, ticks):
    probe = subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(files[0])])
    streams = json.loads(probe)["streams"]
    if len(streams)!=1 or streams[0]["codec_name"]!="h264" or abs(float(streams[0]["duration"])-ticks/10)>.001:
        raise ValueError("Unexpected MP4 codec, stream count or length")
    for path in files[1:]:
        with Image.open(path) as image:
            if image.n_frames<2 or image.info.get("loop")!=0:
                raise ValueError(f"{path.suffix} has no looping animation. Check the source motion.")
            ms = 0
            for i in range(image.n_frames):
                image.seek(i)
                image.load()
                ms += image.info["duration"]
            if ms != ticks*100:
                raise ValueError(f"Unexpected {path.suffix} duration of {ms} ms")


def main():
    args = arguments()
    if not features.check("webp"):
        raise ValueError("Use a Pillow build with animated WebP support.")
    paths,times = read_capture(args.capture)
    dest = [Path(str(args.output)+"."+ext) for ext in ("mp4","webp","gif")]
    if any(p.exists() or p.is_symlink() for p in dest):
        raise ValueError("Choose a new output stem. An output already exists.")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        for compact in ([True] if args.compact else [False, True]):
            files,ticks = render(args, paths, times, Path(temp), compact)
            sizes = [p.stat().st_size for p in files]
            heavy = any(n>limit for n,limit in zip(sizes,(1000000,1000000,2000000)))
            if compact or not heavy:
                break
        verify(files,ticks)
        print(f"{ticks/10:.1f} s, {'compact' if compact else 'standard'}")
        if ticks/10 < args.seconds:
            print("Shortened to available footage.", file=sys.stderr)
        if heavy:
            print("Above size targets. Try a tighter crop or shorter edit.",file=sys.stderr)
        for src,target,n in zip(files,dest,sizes):
            target.hardlink_to(src)
            print(f"{target}  {n/1000:.1f} kB")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"Export failed: {exc}")
