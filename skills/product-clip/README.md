# Create a short product demo

[![Repository installs on skills.sh](https://skills.sh/b/Geeklab-Ltd/skills)](https://skills.sh/Geeklab-Ltd/skills)

Use `product-clip` to show one action and its result. Start with a Mac app, a website, or a screen recording. The skill creates a silent MP4, a looping WebP, and a looping GIF. Clips last five seconds by default. Each clip can run for up to 15 seconds.

![A pointer selects Open to show two remaining tasks, then selects All tasks to restore the full checklist.](assets/checklist.gif)

> Use product-clip to show how to filter this checklist to open tasks. Highlight the click. Hold the result for two seconds, then return to all tasks.

The example uses a sample checklist. The five-second MP4 was 52 KB, the WebP was 114 KB, and the GIF was 149 KB. File sizes depend on the scene and how much it changes.

## Installation

You need Node.js, npm, and internet access. Run this command in your project.

```sh
npx skills add Geeklab-Ltd/skills --skill product-clip
```

Follow the [skills.sh CLI](https://skills.sh/docs/cli) prompts to select a supported AI app and installation location. See the [installer documentation](https://github.com/vercel-labs/skills) for options. You do not need a Geeklab account, MCP connection, or private catalog token. The badge shows installs for the whole repository.

## What you need to run it

Install these tools separately. Use an AI app that can run local commands and inspect images.

- **Capture** requires macOS and the [Peekaboo](https://github.com/openclaw/Peekaboo) CLI and skill. The commands in [SKILL.md](SKILL.md) use Peekaboo 4.9. Live capture can require Screen Recording and Accessibility permissions for the process or Bridge host that performs the action.
- **Headless web recording** uses Playwright and a browser. You can also supply a recording. Peekaboo can read the video without recording the desktop.
- **Export** requires Python 3.10 or later, Pillow with animated WebP support, FFmpeg with libx264, and ffprobe. The [export script](scripts/export.py) runs locally and needs no API key.

Keep the package together. If you use Codex, you can copy [the optional display settings](assets/agents/openai.yaml) to `agents/openai.yaml` in the installed skill folder.

## Record a feature

Give the agent the app, URL, or recording. Identify the control and the result you want viewers to see. Specify a duration or format if you need a different output.

> Use product-clip with the attached recording. Start just before the user opens the date selector. Show the selected date on the chart. Crop out the sidebar and export all three formats.

Use demo data. Live clicks can change real records. A sign-in may be necessary for the target app. If desktop control is unavailable, supply a recording of the native app. Review the entire clip for private data before sharing it.

## Check the result

- If the pointer covers a label, move the cue inside the control. Use `--ring-only` if the recording already shows a pointer.
- If a file is too large, trim idle time or crop the scene. The exporter tries a smaller preset above 1 MB for MP4 or WebP and 2 MB for GIF. These are size targets. Use `--compact` to start with the smaller preset.
- If the exporter reports no change, check that the crop includes the result. Check the start time against the captured frames.
- Choose a new output name for each edit. The exporter refuses to overwrite an existing clip.

For longer tutorials, split the recording into separate clips at each visible result.
