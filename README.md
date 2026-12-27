# Raag Clock

An audio-only player that shuffles raags suited to the current three-hour slot and moves to the next slot by itself.

- `index.html` is the player.
- `songs.json` is the song list. The page reads it when it opens and every hour.
- `python3 add_songs.py batch.json` adds songs.
- The seven Chandogya Upanishad 2.9 parts of the day are worked out in `index.html` from each song's `slot`, so songs need no extra field. The match to raags is this project's own.
- `listener/` listens to a recording and suggests its raag. See its README.
- `ritu.py` says which raags belong to which of the six ritus, with sources.

The recordings stream from the Internet Archive and Wikimedia Commons. Each belongs to its rights holders, and its licence is listed in `songs.json` and shown in the player. Many are licensed for non-commercial use only (CC BY-NC).
