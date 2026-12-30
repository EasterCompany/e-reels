# Autonomous short-form workflow

## 1. Concept
Read the current project documentation and public marketing site of the targeted
product. Pick an audience, one use case, one verifiable benefit, one call to
action. Draft three hooks, choose the strongest, and establish a 5–30 second
running time. Treat roadmap claims as unavailable until verified.

## 2. Storyboard
Use the first 1–2 seconds for a visual hook, then show product evidence and
finish with one CTA. Make each scene understandable without sound. Use the
existing story.json structure, with seconds, headline, sub, layout and optional
asset and cta. The hero layout is full bleed, card is a genuine product still,
and end supports a large CTA. Keep copy short enough for a small phone screen.
For future campaigns, iterate composition and layout in the renderer as needed.

## 3. Produce assets
Use image_gen for illustrative lifestyle imagery, leaving space for typography.
Use local public release assets or capture.mjs for real product screens. For
authenticated flows use a dedicated test account with synthetic data; do not
capture the owner's live inbox or personal files. Record source and rights for
every asset. Do not use third-party film footage in a published campaign.
For motion footage, use Playwright video recording or generated video when a
supported provider is available; extract suitable frames with FFmpeg.
Use Sound for original music. Save both WAV and DAT via its supported file
delivery mechanism (see AUDIO.md for the verified private receipt import). For narration use its voice casting workflow and add
accurate timed captions. The silent path remains available for visual drafts.

## 4. Compose
Run python3 render.py <campaign>/story.json. The renderer generates frames at
1080×1920, 30 fps, uses H.264/yuv420p and AAC 48 kHz, and puts the MP4 index
at the start of the file. Keep essential copy inside x=84–900, y=220–1450;
these are conservative working margins, subject to actual platform previews.
The same master is intended for YouTube Shorts, Instagram Reels and TikTok.
Check official current upload specs and placement overlays before publishing.

## 5. Review
Inspect the midpoint of each scene, then first and last frames and transitions.
Check legibility, source fidelity, product naming, CTA, and safe margins.
FFprobe and a full FFmpeg decode check format and duration. Review audio
levels and listen when the environment supports it. Iterate rather than
accepting clipping, stale claims, tiny type, or unreadable screenshots.
A second independent creative review is worth asking for.

## 6. Deliver
Keep the source storyboard, provenance record, source assets, rendered master,
validation report and contact sheet. Produce platform-specific copy and cover
only as needed. Uploading is a separate action with explicit authorization.
