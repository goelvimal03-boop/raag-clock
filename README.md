# Adi Naad

An audio-only player that shuffles raags suited to this part of the day and moves to the next part by itself. With Shuffle off it goes down the list; with Loop on it stays with one song.

- `index.html` is the player.
- `songs.json` is the song list. The page reads it when it opens and every hour.
- `intro.json` is the spoken welcome: `title`, `audio` (an MP3 file in this folder, or empty) and `lines`, each with `text` and, if wanted, `at`, the second when it is spoken. It shows once per visitor, and again when `version` changes. With no lines there is no welcome. `lang` is the language of the words, such as `hi`; without it they count as English.
- `making.json` is the "Time in the making" shown on the page. After work on the project, run `python3 making.py STRETCHES.json START END` with the start and end in UTC. `STRETCHES.json` lists when people were at work, so it must stay outside the repository.
- `python3 add_songs.py batch.json --links audio-links.json` adds songs. The page lists every song but plays only those with `clearance` set to `cleared`. This repository is public, so `songs.json` has no `audio` link for the others, only an `id`. Their links go in `audio-links.json`, which must stay outside the repository.
- The clock is `PARTS` in `index.html`: the seven parts of the day in Chandogya Upanishad 2.9, following the sun, and two night watches the passage does not name. Each part plays the raags of one `slot`, so songs need no extra field. The passage names no raags and no lengths; both are this project's own step, and the page says so.
- When the page opens, ritu, time, raag, ras, mood, chakra and kind are set for the moment by `moment()`. If fewer than `ENOUGH` songs fit, the choices in `GIVE_WAY` open up in that order.
- A raag tied to another ritu does not play by itself. It plays only when a raag, an artist, a search or "Any ritu" asks for it (`waits()`).
- The site writes "Saam Ved". `add_songs.py` changes "Sama Veda" in new songs to match, and chants have `raag` set to `Saam Ved`.
- `ritu.py` says which raags belong to which of the six ritus, with sources.
- `raags.json` holds the definition shown for each raag: `origin`, `structure`, `texture`, `tradition` (what it is said to do), `tested` (what a listening study found, or empty) and `sources` (links). Four raags also have `face`, the face of Shiva they came from in the Sangita Darpana; it changes no hour or ritu. Write it in your own words and keep "tradition" apart from "tested". Small letters are flat notes, `m` is natural Ma and `M` is sharp Ma.
- `frequencies.json` is the frequency library. The browser makes each sound from `hz`, the left and right pitch. A pitch must make whole turns in 20 seconds, so use steps of 0.05 Hz.
- `ritus.json` holds the details of the six ritus, with sources. Their dates are `RITUS` in `index.html`.
- `hindi.json` gives the Hindi for each English text on the page, definitions included, keyed by the exact English. A new or changed text shows in English until its Hindi is added there. In it, a line under a swara means flat (रे॒) and a line above म means sharp (म॑). Keys that start with `artist:` are only for search. Song titles and artists stay as the source gives them.
- `rasas.json` holds the ten rasas (meaning, the mood words sorted under each, and the notes the Natyashastra ties to it) and, per raag, its `ras`, `sources`, an optional `note`, and `basis`: `named` when a source names the ras, `read` when a source only describes the feeling and the ras is our reading of it, `shared` for a raag of mixed ras explained by the site's owner (the reason goes in `note`), `none` when the sources agree on nothing. Never guess: a raag without a source gets an empty `ras` and `none`. Every raag in songs.json needs an entry here. `by`, if given, says for one ras who names it.
- Prakriti, the temperament of a raag, is kept apart from ras. It is in the raag's entry in `rasas.json` as `prakriti`: `is` (a name from `prakritis`, or empty), `basis` (`named` when the source uses the word, `read` when it only describes the raag so, `none`), `sources` and an optional `note`. It is a filter and a line on the page, and never narrows the opening choice.
- A song may have its own ras, which wins over the raag's: `ras` (a list of names) and `rasSign`, what told us. Use the first that applies: `words` (the title or first line says the feeling; add `rasNote`, one short sentence with its Hindi in `hindi.json`), `bhajan` (the source calls it a bhajan, stuti or nirgun song), `chant` (Vedic chant, filled in by `add_songs.py`), `hori`, `thumri` (or dadra), `tempo` (chooses only among the rasas the raag already has: Slow alone gives Karun, Medium alone Shringar or Hasya, Fast alone Veer, after the Natyashastra). `ear` marks a song Vimal Goel has judged; never change it. Leave all three out when nothing is clear, never take a ras from the raag alone, and leave tapes of several singers empty unless the whole tape is of one form.
- Listeners can mark a song's ras by ear in the ras card. That stays in their browser (`adinaad-ear`). The private copy has a button that copies the marks, one per line, ending in the song's id.
- `taals.json` holds each taal: `beats`, `division`, the beats clapped and waved (empty if no source gives them), a line about it and `sources`. A new taal name in songs.json needs an entry here. `tempo` in songs.json is the laya: Slow, Medium or Fast, joined with ", ". Taal and laya are filters only and never narrow the opening choice.
- `chakras.json` ties each raag to a chakra by its main note (`raags`: `vadi`, `chakra`, `source`, and `unsure` for a caution) and holds the chakra details and the hours after sunrise. Both the match and the hours are this project's own, and the page says so. A raag with no sourced main note stays out. Make no healing claims here.
- `python3 make_offline.py "Adi Naad.html"` builds the player as one file that opens without a server and plays what the website plays. Add the path of `audio-links.json` for a private test copy that plays every song. Do not publish that copy.

Optional song fields: `year` (of the recording), `form`, `taal` (list of names), `tempo`, `rights` (holder named by the source), `with` (accompanists), `clearance` (`cleared`, `doubtful` or `not allowed`), `clearanceNote`, `nonCommercial` (`true` or `false`) `sargam` (`true` when the source says the note names are sung) and `nirgun` (`true` when the source, or a reference you can cite, calls the song nirgun; keep `type` as it is). A Nirgun song whose source names no raag has `raag` "" and no `slot`: it plays only when Nirgun, its artist, all times or a search asks for it. Leave out what the source does not give.

## Before going public

The settings are in `SITE`, near the top of the script in `index.html`. To change the name, edit `name` and `tagline` there, the `title` and `og:` lines in the head, and `manifest.webmanifest`.

1. Check that `clearedOnly` is `true`, so that only songs marked `cleared` play. The others stay in the list with a note.
2. For a visitor count, make a free account at goatcounter.com, turn on "Allow adding visitor counts on your website" there, and put its code in `counter`.
3. Check the owner and email, and raise `version` with each release. It is shown by the name.
4. Check the name. An "Adi Naad Academy" (adinaadgong.org) has taught gong and sound healing since 2012.
5. Older versions in this repository's history still hold the audio links of uncleared songs. Starting the public site in a new repository leaves them behind.
6. Turn on GitHub Pages: Settings, Pages, branch `main`, folder `/ (root)`, Save.
7. If the address changes, update the links that start with `https://goelvimal03-boop.github.io` in the head of `index.html`.
8. Before adding adverts or charging, remove every song where `nonCommercial` is `true` or the licence contains `NC`.

The recordings stream from the Internet Archive and Wikimedia Commons. Each belongs to its rights holders, and its licence is listed in `songs.json` and shown in the player. Many are licensed for non-commercial use only (CC BY-NC).

## Moon, muhurat and breath

The line under the clock shows the side now running (Ida or Pingala), the muhurat and the tithi. The tithi at sunrise sets the first side, by threes, and the side changes 24 times from sunrise to sunrise. When Shuffle picks the next song, one whose mood suits that side is twice as likely as another. The part of the day, by the sun, still picks the raags. Settings, "Moon and breath", turns it all off. A new mood word needs a place in `SIDES` in `index.html`, or the song suits both sides.
