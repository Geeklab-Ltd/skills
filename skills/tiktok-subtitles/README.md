# TikTok Subtitles

[![Repository installs on skills.sh](https://skills.sh/b/Geeklab-Ltd/skills)](https://skills.sh/Geeklab-Ltd/skills)

Use `tiktok-subtitles` to highlight each spoken word, animate short captions, or add a fixed tagline. The full portrait video stays intact. The text fits inside the centered 4:5 crop, including its outline, shadow, and animation.

> Caption this vertical gameplay video. Highlight each spoken word in yellow. Keep the captions near the bottom of the centered 4:5 crop, clear of the game controls. Give me the MP4 and the editable timing file.

## Installation

You need Node.js, npm, and internet access. Run this command in your project.

```sh
npx skills add Geeklab-Ltd/skills --skill tiktok-subtitles
```

Follow the [skills.sh CLI](https://skills.sh/docs/cli) prompts to choose a supported AI app and installation location. See the [installer documentation](https://github.com/vercel-labs/skills) for options. You do not need a Geeklab account, Geeklab MCP connection, or private catalog token. The badge counts installs across the repository.

## Choose a caption style

| Style | What appears on screen | Default font |
| --- | --- | --- |
| A · Word highlight | A short phrase stays in place. The current word turns yellow. | Proxima Nova Black |
| B · Single words | One word or a short pair pops into view in color. | Fredoka One |

Choose **top**, **center**, or **bottom**. The default is bottom. On a 1080 × 1920 clip, the skill keeps new text within the central 1080 × 1350 pixels. This leaves 285 pixels clear of added text at both ends. Check the position against faces, gameplay, and controls. Existing text in the source stays visible.

For a fixed tagline, give the agent the exact wording and position.

> Add “One more round” at the top of the safe area for the entire clip. Use Poppins Black Italic.

## What you need to run it

The installer provides the instructions and renderer. Set up these requirements separately.

- Use an AI app that can run local commands and inspect the video.
- Install Python 3.10 or later, Pillow 10 or later, FFmpeg with libx264, and ffprobe.
- Supply a local font. The four presets use Proxima Nova Black, Fredoka One, Sofia Sans Condensed Black, and Poppins Black Italic. Fonts are not bundled. You can also pass a TTF or OTF path with `--font-file`.
- For speech, supply timed JSON or SRT, or give the agent access to the audio and a way to transcribe it. The [renderer](scripts/subtitles.py) takes timed words or a tagline. Local rendering needs no API key. Check privacy and cost before using a separate transcription service.

## Output and checks

The agent returns an MP4 with embedded text. For spoken captions, ask it to keep the separate timing file so you can revise the words later. The renderer estimates word timing within multiword cues. Use word-level timestamps for more precise highlights.

The export uses the first video track and the first audio track, if present. Check audio sync on variable-frame-rate clips. Choose a new output filename on a drive that supports hard links. If a phrase is too long, split the cue and render again.

See [SKILL.md](SKILL.md) for the timing format, font keys, and command examples.
