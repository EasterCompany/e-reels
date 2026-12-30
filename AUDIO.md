# Audio production for Easter Company shorts

## Generate
Use the Sound connector for original instrumental music and sound effects.
Match the duration and cue points to the storyboard. For narration, use the
Sound skill's voice casting and speech guidance, with an exact timed script.
Choose a voice from the existing catalog. New saved voices require approval.

## Deliver the generated files to this host
Prefer the connector's supported file downloader or node REPL pipe when
available. On this host, the tested fallback uses a private temporary receipt
and the unmodified Sound skill save_track.py helper.

1. Retain the completed resource links returned by Sound in the tool isolate.
2. Create a mode-0700 private inbox with install -d -m 700.
3. Use apply_patch directly to write the resource links as a JSON array in
   that inbox. Do not print them or interpolate them into shell commands.
4. Execute sound_import.py with the receipt path and destination directory.
   It pipes each resource link to the official helper via subprocess stdin
   and removes the temporary receipt after the attempt.
5. Keep the original WAV and matching DAT privately. Run the skill's
   check_wav.py on the WAV, and review playback if available.

The receipt format is the original resource_link array. Do not change its
metadata or URLs. If a previous attempt failed or URLs expired, follow the
Sound skill's single-recovery instructions. Never regenerate a clip just to
recover its files.

## Mix
Use the storyboard's audio_tracks list:

```json
"audio_tracks": [
  {"file":"assets/music.wav", "start":0, "gain_db":-12},
  {"file":"assets/narration.wav", "start":0.5, "gain_db":0},
  {"file":"assets/transition.wav", "start":4, "gain_db":-6}
]
```

The mixer resamples to stereo 48 kHz, applies independent timing and gain,
mixes stems, limits peaks and pads/trims to video duration. Narration should
be mixed above the music. A missing declared source raises an error. An empty
track list intentionally produces a silent draft. The original audio string
field is also accepted.

Run the complete renderer normally, or iterate the mix without rerendering
the picture:

```bash
python3 mix_audio.py campaign/story.json campaign/output/picture.mp4 campaign/output/master.mp4
```

Review the AAC result with FFmpeg volumedetect, and listen when the environment
supports it. A mix that has only been measured has not been heard: say which of
the two was done.

## Narration and captions

Generate narration per scene interval from the storyboard's exact timed script,
and mix it above the music. Check the result against the intended words - a
transcription of the master is the cheapest way - and carry a timed caption
sidecar (.srt) beside the master. Voice timbre and how it sounds remain
unverified until someone listens on a device that plays audio.
