#!/bin/sh
set -e
cd "$(dirname "$0")"
mkdir -p matches
docker build -q -t chess-war . >/dev/null
docker rm -f chess-war >/dev/null 2>&1 || true
docker run -d --name chess-war --restart unless-stopped --memory 300m --cpus 1 \
  --cap-drop ALL --security-opt no-new-privileges --read-only --tmpfs /tmp --tmpfs /home/player:uid=1000,gid=1000 \
  --log-opt max-size=5m --log-opt max-file=2 \
  -v "$PWD/matches:/matches" \
  -p 127.0.0.1:8798:8798 chess-war >/dev/null
sleep 3
docker logs chess-war 2>&1 | tail -3
