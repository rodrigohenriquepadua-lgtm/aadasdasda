#!/bin/bash
# scripts/new.sh cars/mine [starter]: a new car to work on, copied from a finished one (default: dusk). Everything in it may be changed
S="$(cd "$(dirname "$0")/.." && pwd)"; K="${2:-dusk}"; [ -f "$S/starters/$K/car.py" ] || { echo "no starter '$K'. There are: $(ls "$S/starters" | tr '\n' ' ')"; exit 1; }
[ -n "$1" ] || { echo "say where: scripts/new.sh cars/mine [$(ls "$S/starters" | tr '\n' '|' | sed 's/|$//')]"; exit 1; }
[ -e "$1/car.py" ] && { echo "$1/car.py exists already, nothing was changed"; exit 1; }
mkdir -p "$1" && cp "$S/starters/$K/car.py" "$1/car.py" && echo "made $1/car.py from the starter '$K'. Next: python3 $S/scripts/measure.py $1 && $S/scripts/studio.sh $1 all"
