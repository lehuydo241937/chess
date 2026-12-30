# The Chess War server

One small program that brings two players together and runs their match. It uses the same rule
files as the game (`scripts/core`, `scripts/net`, `data`), without any pictures. A
restart ends the matches that are being played. It also takes in the reports of all matches and keeps
them as files.

## What protects it

Anybody on the internet may knock, and the code can be read by everybody, so nothing depends on a secret way in.

- **The gate** (`gate.conf`, container `chess-war-gate`) is the only door. It lets in WebSocket lines of the game, no
  web pages, 16 at a time and 1 new one per second for each address (20 at once are fine). It finds the address in the
  last part of `X-Forwarded-For`, which Tailscale and Cloudflare write themselves. It keeps no list of addresses.
- **The server** (`serve.gd`, `lobby.gd`, `archive.gd`) cuts off who sends more than 20 messages per second, tries 3 wrong
  room codes, sends 15 forbidden moves in a row, or does not go when told to. Reports get a tenth of the time.
- **The containers** have no rights, cannot write except for `matches`, and have limits for memory, processor and
  processes. `chess-war` hangs in a network without a way out: no internet, no other container, not the machine itself.
  The gate cannot reach the internet, the home network or other containers either, only the machine it runs on (SSH).
- **The luck** of a match comes from 128 secret bits that stand only in the log on the server.

What it cannot stop: somebody with very many addresses can still take all 300 places. Then nobody new can play until they
are gone, but nothing else at home is touched. `docker rm -f chess-war-gate` closes the door at once.

## Trying it on this PC

```
sh server/pack.sh
cd build/server/app
godot --headless --path . --import
godot --headless --path . -s serve.gd
```

Then start the game twice with `ChessWar.exe -- --server=ws://127.0.0.1:8798`.

## On the home server

It has been running there since 2026-12-25, in `~/chess-war`. `pack.sh` puts everything into
`build/server`. Copy what is in that folder to `~/chess-war` and run `sh run.sh` there: it builds the
image (3 minutes the first time) and (re)starts the containers `chess-war` and `chess-war-gate`. Only the gate listens,
on `127.0.0.1:8798`. Both come back by themselves after a reboot. `run.sh` also fetches the newest system files for
both, so run it once a month even if the game has not changed.

Tailscale brings it to the internet, with a certificate. This was done once and stays:

```
tailscale funnel --bg --https=10000 http://127.0.0.1:8798
```

The reports of the matches are in `~/chess-war/matches`, one file each. The container sees that folder as
`/matches`; nothing else of the server is writable for it. To read them on this PC: `python tools/matches.py`.
It needs `server/home.txt`, one line with the ssh command that reaches the server. That file is not in git.

On 2026-12-29 nobody could come in this way for two hours. That was an outage at Tailscale, not a fault here. When players
cannot get in, look at https://status.tailscale.com first ("Funnel"); from October to December 2026 it had trouble 7 times,
124 hours in all. If it is fine there, look for `TLS handshake error` in `journalctl -u tailscaled`. The first player
after a quiet time waits up to 6 seconds, the next ones half a second. A PC in the same Tailscale network cannot tell
whether strangers get in, because it takes the private way: turn Tailscale off there before trying.

A free quick tunnel of Cloudflare is a second way in for such times:

```
docker run -d --name chess-war-tunnel --restart unless-stopped --network host --memory 150m --cpus 0.5 \
  --cap-drop ALL --security-opt no-new-privileges --read-only --log-opt max-size=5m --log-opt max-file=2 \
  cloudflare/cloudflared:2026.12.2 tunnel --no-autoupdate --metrics 127.0.0.1:20241 --url http://127.0.0.1:8798
docker logs chess-war-tunnel 2>&1 | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | tail -1
```

The last line tells the address. It is a new one after every start of the tunnel, and it can take from some seconds to
20 minutes until the internet knows it; starting again only makes the wait longer. Players start the game with it:
`ChessWar.exe -- --server=wss://<address>`. To close the tunnel: `docker rm -f chess-war-tunnel`.

To close the port again: `tailscale funnel --https=10000 off`. To see whether all is well:
`docker logs chess-war`.

Funnel allows the ports 443, 8443 and 10000. The address the game uses is in `data/online.json`.

## After a change

The server and the game compare their rules when a player asks for a match. If `data/cards.json`,
`data/skills.json` or `scripts/piece_config.json` differ, the player is told to get the newest
game. So after a change to them: `pack.sh`, copy, `run.sh`, **and** give out a new build. After a
change to the messages of a match or to the rules in the scripts, raise `PROTOCOL` in `scripts/net/wire.gd`.
