#!/bin/sh
set -e
cd "$(dirname "$0")/.."
OUT=build/server
rm -rf "$OUT"
mkdir -p "$OUT/app/scripts/core" "$OUT/app/scripts/net" "$OUT/app/data"
{
	sed '/^config\/name=/q' server/project.godot
	grep '^config/version=' project.godot
	sed '1,/^config\/name=/d' server/project.godot
} > "$OUT/app/project.godot"
cp server/serve.gd "$OUT/app/"
cp scripts/core/*.gd "$OUT/app/scripts/core/"
cp scripts/net/wire.gd scripts/net/lobby.gd scripts/net/archive.gd "$OUT/app/scripts/net/"
cp scripts/movements.gd scripts/piece_config.json "$OUT/app/scripts/"
cp data/cards.json data/skills.json "$OUT/app/data/"
cp server/Dockerfile server/run.sh server/gate.conf "$OUT/"
echo "$OUT is ready"
