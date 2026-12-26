---
name: tiktok-subtitles
description: Add TikTok-style burned-in subtitles or a fixed tagline to video. Use for creator clips, split-screen gameplay, short ads and portrait edits that need word highlights, single-word pops, font selection or a centered 4:5 safe area. Deliver a captioned MP4 and retain editable timings. Use a transcript workflow alone for plain transcription requests.
---

# TikTok subtitles

Preserve the complete picture and the original speech. Use the script in this skill directory. Resolve the video, timing and output paths from the user's working directory.

## Protect the center crop

- On every 1080 × 1920 portrait video, reserve the centered **1080 × 1350** rectangle. This covers x = 0 through 1079 and y = 285 through 1634. Leave 285 rows at each end free of added text. Apply this to taglines, subtitles, strokes, shadows and every animation frame.
- For other 9:16 resolutions, scale the same 4:5 crop with the displayed width. For 720 × 1280 the allowed rows are 190 through 1089. Use the displayed dimensions after rotation. Never crop the source to create a safe area.
- Choose **top**, **center** or **bottom** within that rectangle. Default to bottom. Check the first shot, layout changes and end card. If the user leaves placement open, choose the clear position that avoids faces, hands, important gameplay and interface labels. Keep the position steady. Existing text outside the crop requires separate source editing. Flag it before claiming the whole frame is safe.
- Exclude guides from every export. When the copy is too long, split a spoken phrase or balance a tagline across two lines. Keep the user's copy intact. The renderer fails on text that cannot fit. Never move it outside the safe area.

## Select the treatment

| Style | Motion | Default font |
|---|---|---|
| A | Hold two to four words in place. Highlight the current word in yellow. | Proxima Nova Black |
| B | Pop one colored word at a time. Pair very short words and keep names together. | Fredoka One |

Use A unless requested otherwise. The font keys are `nova`, `fredoka`, `condensed` for Sofia Sans Condensed Black and `italic` for Poppins Black Italic. Use a matching installed font or supply `--font-file` with an accessible TTF or OTF. Check glyphs visually. Fonts are not bundled. On another machine, disclose substitutions.

## Get the words

1. Inspect the video and check for existing baked-in subtitles. Prefer a clean master when one exists. Preserve framing unless the user requests changes.
2. For a fixed tagline, use the exact supplied text with `--tagline`. No speech analysis is needed.
3. For speech, use the supplied timed words when available. Otherwise listen to the clip and create a word-timed JSON file. Use an available local speech recognizer with word timestamps or the available audio understanding tools. For example, with an already installed Whisper CLI and cached model, run `whisper input.mp4 --model tiny --word_timestamps True --output_format json --output_dir work --threads 1`. Check names, numbers, contractions and timing against the voice. For short clips without a recognizer, inspect the audio in small overlapping windows and align the spoken words manually. Respect local resource limits. If speech cannot be accessed, request the transcript or source audio. Do not invent speech.
4. Save the editable cues. Prefer UTF-8 JSON with one word per item. Times are milliseconds from the start of the video. The end is exclusive. A space before a word is optional. The renderer also accepts Whisper JSON with second-based word times and SRT. It estimates times within multiword cues. Disclose estimates.
5. For precise grouping, set `pageBreakAfter` on each group's last word. Leave it out for automatic grouping. A has a four-word limit and B has a two-word limit. A gap of at least 250 ms forces a break. B accepts optional colors `white`, `yellow`, `cyan` and `lime`. Keep the spoken line faithful. Add marketing copy only when requested.

```json
[
  {"text":"Watch","startMs":0,"endMs":330,"color":"cyan"},
  {"text":"this","startMs":330,"endMs":620,"pageBreakAfter":true}
]
```

## Render and verify

Use Python 3.10+, Pillow 10+, FFmpeg with libx264, and ffprobe. Use a new MP4 output path. The renderer uses one encoder thread. It maps the first video and optional first audio track, encodes H.264 and AAC, and converts variable frame rates to a constant average rate. Check synchronization on variable-rate sources.

```sh
python3 scripts/subtitles.py input.mp4 highlighted.mp4 --cues words.json --style A --font nova --position bottom
python3 scripts/subtitles.py input.mp4 pop.mp4 --cues words.json --style B --font fredoka --position top
python3 scripts/subtitles.py input.mp4 tagline.mp4 --tagline "One more round" --position center --font italic
```

Probe the output duration, audio and displayed dimensions. Check the first cue, longest phrase, pop overshoot, an important shot change and final cue. For a 1080 × 1920 clip, inspect a temporary frame with `crop=1080:1350:0:285:exact=1`. The script reports its safe and occupied bands with exclusive end rows. Verify that every caption fits in that crop. Keep the full-height MP4. Return the MP4 and timing file with the chosen style, position and font. Report any estimated timing or missing assets.
