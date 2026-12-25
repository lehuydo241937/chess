"""Compresses the music for the game: build/music/*.wav -> scr/audio/music/*.ogg. Blender can do that:
blender --background --factory-startup --python tools/audio/encode.py [-- folder ogg|mp3 bits]"""
import glob
import os
import sys

import aud

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
more = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
to = more[0] if more else os.path.join(ROOT, "scr", "audio", "music")
kind = more[1] if len(more) > 1 else "ogg"
bits = int(more[2]) if len(more) > 2 else 144000
os.makedirs(to, exist_ok=True)
box, code = {"ogg": (aud.CONTAINER_OGG, aud.CODEC_VORBIS), "mp3": (aud.CONTAINER_MP3, aud.CODEC_MP3)}[kind]
for path in sorted(glob.glob(os.path.join(ROOT, "build", "music", "*.wav"))):
    song = aud.Sound(path)
    out = os.path.join(to, os.path.basename(path)[:-3] + kind)
    song.write(out, 44100, aud.CHANNELS_STEREO, aud.FORMAT_FLOAT32, box, code, bits)
    print("music", os.path.basename(out), song.length, aud.Sound(out).length, os.path.getsize(out) // 1024, "KB")
