"""Mix timed music, narration and effects into a vertical master."""
import argparse
import json
import math
import subprocess
from pathlib import Path


def mix(project, picture, output):
    spec = json.loads(project.read_text())
    duration = sum(float(scene["seconds"]) for scene in spec["scenes"])
    tracks = spec.get("audio_tracks")
    if tracks is None:
        tracks = [{"file": spec["audio"]}] if spec.get("audio") else []
    args = ["ffmpeg", "-v", "error", "-y", "-i", str(picture)]
    filters = []
    for index, track in enumerate(tracks, 1):
        source = project.parent / track["file"]
        if not source.is_file():
            raise FileNotFoundError(source)
        start = float(track.get("start", 0))
        gain = float(track.get("gain_db", 0))
        if not math.isfinite(start) or not 0 <= start < duration:
            raise ValueError("Audio start must be inside the video")
        if not math.isfinite(gain):
            raise ValueError("Gain must be finite")
        args.extend(["-i", str(source)])
        filters.append(
            f"[{index}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"volume={gain}dB,adelay={round(start * 1000)}:all=1[a{index}]"
        )
    if tracks:
        inputs = "".join(f"[a{i}]" for i in range(1, len(tracks) + 1))
        filters.append(
            f"{inputs}amix=inputs={len(tracks)}:normalize=0,"
            f"apad,atrim=duration={duration},"
            f"alimiter=limit=0.84:level=false[out]"
        )
        args.extend(["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[out]"])
    else:
        args.extend(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                     "-map", "0:v", "-map", "1:a"])
    args.extend(["-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                 "-ar", "48000", "-t", str(duration), "-movflags", "+faststart", str(output)])
    subprocess.run(args, check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(output), "-f", "null", "-"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("story", type=Path)
    parser.add_argument("picture", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    mix(args.story.resolve(), args.picture, args.output)
