# Easter Company short-form production

Read WORKFLOW.md, then create a campaign directory with a story.json and its assets, and run
`python3 render.py campaign/story.json`.

## Installation

Install it from the marketplace of the e-server you administer: Marketplace, e-reels, Install
for the agent. It supports Delta, Diana and Dakota (`manifest.json`), and its entry point is
WORKFLOW.md.

Its icon is `icon.png`, named by `icon` in the manifest: a packaged marketplace entry may
carry one image of its own, drawn beside its name.

What the host needs is in `requirements.json`: Python 3 with Pillow, and FFmpeg (which provides
FFprobe). An Inter family font renders the type; the renderer looks in the usual system font
directories and `E_REELS_FONT` names one explicitly. `capture.mjs` takes product screenshots
when Playwright is available (`PLAYWRIGHT_MODULE`, `CHROMIUM_PATH`) and says so when it is not.
Rendering uses two encoder threads.

## What is not in this repository

Campaigns are work, not package: storyboards, source assets, generated sound, rendered masters,
review frames, validation reports. Keep them in the campaign directory, never in this tree -
`demo/`, `campaign/` and `output/` are gitignored for that reason.

## Current limits

The image generator delivers assets to disk. Sound generation and import have been demonstrated
using an original 15-second soundtrack. The audio mixer accepts music, narration and sound
effects with independent timing and gain. See AUDIO.md for the automated import and mix workflow.

Dedicated text-to-video generation has not been established. The current renderer animates
stills and screen captures. No external publishing is performed.
