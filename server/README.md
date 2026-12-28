# The Chess War server

One small program that brings two players together and runs their match. It uses the same rule
files as the game (`scripts/core`, `scripts/net`, `data`), without any pictures. A
restart ends the matches that are being played. It also takes in the reports of all matches and keeps
them as files.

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
image (3 minutes the first time) and (re)starts the container `chess-war`, which only listens on
`127.0.0.1:8798`. The container comes back by itself after a reboot.

Tailscale brings it to the internet, with a certificate. This was done once and stays:

```
tailscale funnel --bg --https=10000 http://127.0.0.1:8798
```

The reports of the matches are in `~/chess-war/matches`, one file each. The container sees that folder as
`/matches`; nothing else of the server is writable for it. To read them on this PC: `python tools/matches.py`.
It needs `server/home.txt`, one line with the ssh command that reaches the server. That file is not in git.

To close the port again: `tailscale funnel --https=10000 off`. To see whether all is well:
`docker logs chess-war`.

Funnel allows the ports 443, 8443 and 10000. The address the game uses is in `data/online.json`.

## After a change

The server and the game compare their rules when a player asks for a match. If `data/cards.json`,
`data/skills.json` or `scripts/piece_config.json` differ, the player is told to get the newest
game. So after a change to them: `pack.sh`, copy, `run.sh`, **and** give out a new build. After a
change to the messages of a match or to the rules in the scripts, raise `PROTOCOL` in `scripts/net/wire.gd`.
