#!/usr/bin/env python3
"""Import completed Sound resource links from a private, temporary receipt."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

#: The Sound skill's save_track.py. It ships with the agent runtime that produced the audio, so
#: its path belongs to the machine rather than to this repository: E_REELS_SAVE_TRACK names it,
#: and the one path it has been run from is the fallback. See AUDIO.md.
HELPER = Path(os.environ.get("E_REELS_SAVE_TRACK") or
              "/root/.codex/plugins/cache/openai-curated-remote/audiogen/1.0.19/skills/"
              "generate-audio/scripts/save_track.py")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("receipt", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if not HELPER.is_file():
        raise SystemExit("e-reels: the Sound save_track.py helper is not at " + str(HELPER) +
                         ". Set E_REELS_SAVE_TRACK to it, or deliver the files another way "
                         "(AUDIO.md).")
    destination = args.destination.resolve()
    destination.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        links = json.loads(args.receipt.read_text())
        for link in links:
            target = destination / Path(link["name"]).name
            if target.is_file() and target.stat().st_size == link["size"]:
                print(f"Already saved: {target.name}")
                continue
            result = subprocess.run(
                ["python3", "-I", str(HELPER)], input=json.dumps(link), text=True,
                cwd=destination, capture_output=True,
            )
            if result.returncode:
                raise RuntimeError("Sound export failed")
            print(f"Saved: {target.name}")
    finally:
        args.receipt.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
