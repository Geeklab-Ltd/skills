---
name: product-clip
description: Capture a short product experience, feature demo, or click tutorial with Peekaboo. Use for lightweight MP4, animated WebP, and GIF clips from a product interaction or an existing screen recording. Default to 5 seconds and limit each clip to 15 seconds.
---

# Product Clip

Show one user action and its visible result. Deliver a silent H.264 MP4, a looping animated WebP, and a looping GIF with the same edit unless the user requests a subset. Keep outputs local unless the user requests delivery elsewhere.

## Plan the shot

- Start with the control in view. Allow about one second to find it. Show the real action at normal speed. Hold the result for at least a second. Return to the start only if it makes sense for the flow.
- Aim for 5 seconds. Use up to 15 when the result needs more time. Split longer tutorials at meaningful results. Keep each clip understandable on its own.
- For a tutorial, point to the exact control. For a feature preview, let the motion speak for itself when the action is clear.
- Keep the control and outcome legible at GIF size. Use a fixed viewport and a tight crop. Use demo data. Exclude credentials, private records, unrelated tabs, notifications and debug overlays. Check the entire sequence.
- Use the real product or supplied recording. If the target is missing, ask for the app, URL, or recording. Label any requested mockup as such.

## Capture with Peekaboo

Use the installed `$peekaboo` skill. Read its SKILL.md and check `peekaboo --version` and the selected leaf command's help. The examples use Peekaboo 4.9. Preserve the selected Bridge host and socket. Run `mkdir -p work` in the project directory. Use a fresh private work directory for each capture. Never broaden a failed window capture to the entire desktop.

### Headless sessions and existing recordings

Use this route under headless instructions. A background desktop window still counts as a visible app. For a web flow, use an isolated headless browser with a fixed viewport. Record the page with Playwright's `recordVideo` option at viewport size. Wait for the starting state, run the interaction, verify the result and close the browser context to finalize the recording. Note the control bounds and time of each click. For a native-only flow with no permitted headless source, explain the dependency and ask for a recording.

Use FFmpeg to select a short section and convert WebM or other incompatible inputs to H.264. For a compatible, trimmed video, pass its path directly to Peekaboo and skip FFmpeg. Set SOURCE, START and LENGTH for this shot. Keep LENGTH at most 15 seconds.

```sh
take=$(mktemp -d "$PWD/work/take.XXXXXX")
ffmpeg -v error -ss "$START" -i "$SOURCE" -t "$LENGTH" -map 0:v:0 -an \
  -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2' -c:v libx264 -crf 14 -pix_fmt yuv420p "$take/source.mp4"
peekaboo capture video "$take/source.mp4" --sample-fps 20 --no-diff \
  --resolution-cap 1600 --path "$take/frames" --json > "$take/capture.json"
```

If macOS reports no decodable frames on a valid H.264 file, check sandbox access to the video decoder. Retry the file operation with the required permission. This mode needs no desktop recording.

### Live macOS capture

Use only when desktop interaction is permitted. Verify the app and unique window with `peekaboo app list`, `peekaboo window list` and a fresh `peekaboo see --window-id "$WINDOW_ID" --json`. Read the elements. Set APP, TITLE, WINDOW_ID, SNAPSHOT and ELEMENT from this observation. Target the same window for the capture and action. Check `peekaboo capture action --help` and `peekaboo click --help` first.

```sh
take=$(mktemp -d "$PWD/work/take.XXXXXX")
peekaboo capture action --mode window --app "$APP" --window-title "$TITLE" \
  --capture-focus background --idle-fps 5 --active-fps 15 --threshold 0 \
  --pre-roll 1200ms --post-roll 3800ms --duration-limit 8s --resolution-cap 1600 \
  --path "$take/frames" --json -- peekaboo click --window-id "$WINDOW_ID" \
  --snapshot "$SNAPSHOT" --on "$ELEMENT" --json > "$take/capture.json"
```

For motion that runs on its own, use `peekaboo capture live` with the same window and sampling options, `--duration 5s`, and no action or roll options. Verify the result with a fresh observation. Check for a completed action before any retry. Stay within the user's authorization for actions that change data or send anything.

## Edit and export

Use Python 3.10+, Pillow with animated WebP, FFmpeg with libx264 and ffprobe. Set SKILL to this skill's absolute folder. Check the capture JSON for success, warnings and the actual directory containing `metadata.json`. Inspect the contact sheet and original frames around each action.

```sh
python3 "$SKILL/scripts/export.py" "$take/frames" outputs/filter-tasks \
  --start 0 --seconds 5 --click 1.3 692 76
```

- Use a new output stem. The script refuses overwrites. It reads Peekaboo frame timestamps and shortens the edit if footage runs out.
- Set `--start` in seconds from the first captured frame. Use seconds for `--seconds` in 0.1 s increments. Use `--crop X Y WIDTH HEIGHT` in original captured PNG pixels.
- Replace the example cue with `--click SECONDS X Y` for each verified click. Time is relative to the **trimmed clip**. Coordinates are relative to the top left of the **uncropped capture PNG**. Account for Retina scaling, recording size and capture resolution. Place the pointer just inside the control, clear of its label. Use `--ring-only` if a cursor is already visible. Omit cues when unnecessary.
- The script tries a smaller preset above 1 MB for MP4 or WebP, or 2 MB for GIF. These are soft targets. Use `--compact` for smaller files. If still heavy, trim idle time or crop more tightly. Preserve text clarity.

## Check the result

Check the first frame, the instant of each click, the result, and the loop boundary. Check the smallest version at delivery size. Verify that every cue matches the action and that the end state is readable. Recut if needed. The script checks the MP4 stream, animation frames, loop flags and durations. Report the duration and size of each format with links. Keep raw captures and metadata out of the deliverables.

## Example

The [five-second checklist demo](assets/checklist.gif) shows two clicks in a sample interface. Use it as a reference for timing and pointer placement.

For Codex, copy [the optional display settings](assets/agents/openai.yaml) to `agents/openai.yaml` inside the installed skill folder.
