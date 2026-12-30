#!/bin/sh
set -e
cd "$(dirname "$0")"
GATE=nginxinc/nginx-unprivileged:stable-alpine-slim
LOCKED="--restart unless-stopped --cap-drop ALL --security-opt no-new-privileges --read-only --pids-limit 64 --log-opt max-size=5m --log-opt max-file=2"
mkdir -p matches
docker build --pull -q -t chess-war . >/dev/null
docker pull -q "$GATE" >/dev/null
docker network inspect chess-war-inside >/dev/null 2>&1 || docker network create --internal \
  -o com.docker.network.bridge.gateway_mode_ipv4=isolated chess-war-inside >/dev/null
docker network inspect chess-war-outside >/dev/null 2>&1 || docker network create \
  -o com.docker.network.bridge.enable_ip_masquerade=false chess-war-outside >/dev/null
docker run --rm --network none --read-only --tmpfs /tmp -v "$PWD/gate.conf:/etc/nginx/nginx.conf:ro" --entrypoint nginx "$GATE" -t -q
docker rm -f chess-war chess-war-gate >/dev/null 2>&1 || true
docker run -d --name chess-war $LOCKED --memory 300m --cpus 1 \
  --tmpfs /tmp --tmpfs /home/player:uid=1000,gid=1000 \
  -v "$PWD/matches:/matches" \
  --network chess-war-inside chess-war >/dev/null
docker run -d --name chess-war-gate $LOCKED --memory 64m --cpus 0.5 \
  --tmpfs /tmp -v "$PWD/gate.conf:/etc/nginx/nginx.conf:ro" \
  --network chess-war-outside --network chess-war-inside \
  -p 127.0.0.1:8798:8798 "$GATE" >/dev/null
sleep 3
docker logs chess-war 2>&1 | tail -3
docker ps --filter name=chess-war --format '{{.Names}} {{.Status}}'
