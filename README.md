# Launch video from a reference

A Claude Code skill that watches a launch video you like, works out its structure, pacing and motion style, and rebuilds it as a launch film for your own product. The film is one HTML page with a GSAP timeline, with music generated in code, rendered for free on Kaggle in landscape and vertical.

The `example/` folder is a real, working film: the 66-second launch video for [Synthetic](https://synthetic.aryaman.club), where 100 AI customers tell you if they'd buy your product idea.

## Install

```
git clone https://github.com/AryamanSi17/launch-video-from-reference ~/.claude/skills/launch-video-from-reference
```

Then ask Claude Code something like: "Make a launch video for my product like this one: <link>".

## What you need
- Claude Code
- Python 3 with numpy, for the soundtrack
- Node with puppeteer-core and Chrome, for preview frames (optional)
- A free Kaggle account and the `kaggle` command-line tool, for the render
- yt-dlp and ffmpeg, to watch the reference video

## Licence
MIT for the skill and example code. GSAP is included under its own free licence, and Fraunces under the SIL Open Font License.

Made by [AryamanSi17](https://github.com/AryamanSi17).
