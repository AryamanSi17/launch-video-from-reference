---
name: launch-video-from-reference
description: Make a polished product launch film by reverse-engineering a reference video someone links (an X post, YouTube, or any video URL) and rebuilding its structure, pacing and motion style for your own product. Short text on plain backgrounds, product cards, blur and zoom transitions, synthesized music, no voice-over. Built as one HTML page with a GSAP timeline, rendered for free on Kaggle. Use when someone says "make a launch video like this one", "reverse engineer this video for my product", "product video in this style", or "use the launch video from reference skill".
---

# Launch video from a reference

`example/` in this skill's folder is a complete, working film: the 66-second launch video for Synthetic (synthetic.aryaman.club). Copy it to a new project folder and change the content. Don't start from nothing.

What `example/` holds:
- `index.html` is the whole film. It is one page with one paused GSAP timeline (GSAP is a JavaScript animation library). It defines `TOTAL`, the length in seconds, and `seek(t)`, which draws any moment of the film. Adding `?tall=1` gives a vertical 1080x1920 layout, so both sizes come from one file.
- `make-soundtrack.py` makes the music and sound effects from sine waves, saw waves and noise with numpy. Because it's all generated, there are no licence problems. It writes `assets/audio/soundtrack.wav`.
- `shot.js` takes quick low-resolution preview frames on your own computer. It needs puppeteer-core and Chrome.
- `kaggle/run.py` and `kaggle/kernel-metadata.json` are the render job. Headless Chromium calls `seek()` for every frame at 30 frames per second, and ffmpeg joins the frames with the soundtrack.
- `assets/` holds GSAP and the Fraunces font. Put your own brand fonts in `assets/fonts/`. The example also uses Satoshi, which is free from fontshare.com and isn't included here; without it, the page falls back to a system font.

## Steps

1. **Watch the reference.** Use any video-watching skill, such as `watch`, which downloads the video with yt-dlp, pulls frames and gets the transcript. Write `reference-breakdown.md` covering:
   - length and aspect ratio;
   - every scene with timestamps;
   - the text on screen and how it looks;
   - colours;
   - movement and scene changes (count hard cuts against blur, wipe and zoom transitions);
   - music tempo, and whether there is a voice-over;
   - what hooks you in the first 2 seconds.

   Copy only the structure, pacing and visual style. Never reuse the reference's footage, logo, music or brand.

2. **Plan the story in the reference's shape.** A common shape:
   - a teaser title;
   - one tagline;
   - each feature as "a short phrase on a plain background, then the product doing it";
   - a proof section;
   - the free try and the prices;
   - the website address typed out, and an end card.

3. **Use real content.** Rebuild product screens as clean cards filled with the live product's real numbers, answers and prices. Raw screenshots usually look worse, because sticky headers cut across them. Never invent numbers, quotes or customers.

4. **Build `index.html`.**
   - Use the product's own colours, fonts and logo.
   - Keep things moving: something should change every second or so.
   - Useful moves: text typing in with a cursor, numbers counting up, camera pushes, and cards that grow until they fill the screen as a wipe.
   - Keep `TOTAL` and `seek(t)` working, because the renderer depends on them.

5. **Make the soundtrack.** Set `DUR` (length) and `BPM` (tempo) in `make-soundtrack.py` to match the film, and place the hits on scene changes. Then run `python3 make-soundtrack.py`.

6. **Preview locally.** For example: `node shot.js /tmp/frames 0 0.5 1 8 20 33 45 60`, which writes wide frames at half size. Use `1` instead of `0` for the vertical version. Fix any text that is cut off, overlapping, or hidden in the vertical layout.

7. **Render on Kaggle,** which is free.
   1. Set your Kaggle username in `kaggle/kernel-metadata.json`.
   2. Upload `index.html` and `assets/` as a private Kaggle dataset: `kaggle datasets create`, or `kaggle datasets version` for later updates.
   3. Start the job with `kaggle kernels push -p kaggle/`.
   4. Check progress with `kaggle kernels status`, then download the videos with `kaggle kernels output`.

   Use a normal processor run (`enable_gpu: false`). The slow part is taking screenshots, which uses the processor, and the GPU queue can sit for more than 30 minutes. `run.py` still uses the GPU video encoder if a GPU happens to be there. A 66-second film renders in both sizes in about 5 minutes.

8. **Check the result.** Pull about 24 frames from each MP4 with ffmpeg and look at them for spelling mistakes, cut-off text and timing. Check the size and length with ffprobe.

## Rules
- Don't post or upload the video anywhere without the owner's approval.
- Keep Kaggle notebooks and datasets private unless the owner says otherwise.
- Never claim what the product can't back up. Proof numbers on screen must come from real tests.
- Use plain words on screen: no hype words and no em dashes.
- If you use the HyperFrames check, it gives warnings for a one-file project, and its "no motion" test can be a false alarm. Trust the frames you actually looked at.
