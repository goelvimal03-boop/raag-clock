# Raag Clock

An audio-only player that shuffles raags suited to the current three-hour slot and moves to the next slot by itself.

- `index.html` is the player.
- `songs.json` is the song list. The page reads it when it opens and every hour.
- `python3 add_songs.py batch.json` adds songs.
- The seven Chandogya Upanishad 2.9 parts of the day are worked out in `index.html` from each song's `slot`, so songs need no extra field. The match to raags is this project's own.
- `ritu.py` says which raags belong to which of the six ritus, with sources.
- `raags.json` holds the definition shown for each raag: `origin`, `structure`, `texture`, `tradition` (what it is said to do), `tested` (what a listening study found, or empty) and `sources` (links). Write it in your own words and keep "tradition" apart from "tested". Small letters are flat notes, `m` is natural Ma and `M` is sharp Ma.
- `frequencies.json` is the frequency library. The browser makes each sound from `hz`, the left and right pitch. A pitch must make whole turns in 20 seconds, so use steps of 0.05 Hz.
- `chakras.json` ties each raag to a chakra by its main note (`raags`: `vadi`, `chakra`, `source`, and `unsure` for a caution) and holds the chakra details and the hours after sunrise. Both the match and the hours are this project's own, and the page says so. A raag with no sourced main note stays out. Make no healing claims here.
- `python3 make_offline.py "Raag Clock.html"` builds the player as one file that opens without a server.

Optional song fields: `year` (of the recording), `form`, `taal` (list of names), `tempo`, `rights` (holder named by the source), `with` (accompanists), `clearance` (`cleared`, `doubtful` or `not allowed`), `clearanceNote` and `nonCommercial` (`true` or `false`). Leave out what the source does not give.

## Before going public

The settings are in `SITE`, near the top of the script in `index.html`.

1. Set `clearedOnly` to `true`, so that only songs marked `cleared` play.
2. For a visitor count, make a free account at goatcounter.com, turn on "Allow adding visitor counts on your website" there, and put its code in `counter`.
3. Check the owner, email and Beta label.
4. Turn on GitHub Pages: Settings, Pages, branch `main`, folder `/ (root)`, Save.
5. If the address changes, update the links that start with `https://goelvimal03-boop.github.io` in the head of `index.html`.
6. Before adding adverts or charging, remove every song where `nonCommercial` is `true` or the licence contains `NC`.

The recordings stream from the Internet Archive and Wikimedia Commons. Each belongs to its rights holders, and its licence is listed in `songs.json` and shown in the player. Many are licensed for non-commercial use only (CC BY-NC).
