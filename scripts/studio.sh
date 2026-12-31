#!/bin/bash
# scripts/studio.sh <folder of the car> [views]: pictures into <folder>/pics, and one small sheet.jpg to look at. Settings: see studio.py
S="$(cd "$(dirname "$0")" && pwd)"; D="$(cd "$1" 2>/dev/null && pwd)"; [ -f "$D/car.py" ] || { echo "no car.py in '$1'"; exit 1; }
B="${BLENDER:-$(command -v blender || true)}"; [ -x "$B" ] || B=/Applications/Blender.app/Contents/MacOS/Blender; [ -x "$B" ] || { echo "Blender not found. Set BLENDER=/path/to/blender"; exit 1; }
rm -f "$D/pics/sheet.jpg" # never leave an old picture behind when a run fails
CAR="$D/car.py" VIEWS="${2:-front,rear}" "$B" -b -P "$S/studio.py" 2>&1 | grep -E "^(SIZE|WARNING|EXPORTED|PICTURES|!)|Error|, line [0-9]+" | tail -25
