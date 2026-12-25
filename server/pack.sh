#!/bin/sh
# Puts together what the server needs, in build/server: the rules, the data and the files of this folder.
set -e
cd "$(dirname "$0")/.."
OUT=build/server
rm -rf "$OUT"
mkdir -p "$OUT/app/scripts/core" "$OUT/app/scripts/net" "$OUT/app/data"
cp server/project.godot server/serve.gd "$OUT/app/"
cp scripts/core/*.gd "$OUT/app/scripts/core/"
cp scripts/net/wire.gd scripts/net/lobby.gd "$OUT/app/scripts/net/"
cp scripts/movements.gd scripts/piece_config.json "$OUT/app/scripts/"
cp data/cards.json data/skills.json "$OUT/app/data/"
cp server/Dockerfile server/run.sh "$OUT/"
echo "$OUT is ready"
