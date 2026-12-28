"""Add songs to songs.json: python3 add_songs.py <batch.json> [more batches] --links <audio-links.json>

The batch is a JSON list of songs with the same fields as songs.json, each with its "audio" link and "clearance".
Songs already listed are skipped. New songs get today's date in India as "added" and their ritu, worked out from the raag,
as "season". Every song needs a raag and a slot, except a Nirgun song whose source names no raag: leave both out.

songs.json is public, so it carries the audio link only of songs that are cleared for public use. The link of any other song
goes in the links file, which is kept outside this repository, and songs.json keeps an "id" for it instead.
"""
import argparse, datetime, hashlib, json, pathlib, sys

from ritu import ritu

REQUIRED = ("slot", "raag", "title", "audio", "source", "licence", "page", "clearance")
ALLOWED = ("https://archive.org/", "https://upload.wikimedia.org/")


def song_id(audio):
    return hashlib.sha256(audio.encode()).hexdigest()[:12]


def main():
    args = argparse.ArgumentParser()
    args.add_argument("batches", nargs="*")
    args.add_argument("--links", required=True, type=pathlib.Path)
    args = args.parse_args()
    path = pathlib.Path(__file__).resolve().parent / "songs.json"
    songs = json.loads(path.read_text())
    links = json.loads(args.links.read_text()) if args.links.exists() else {}
    known = {s.get("id") or song_id(s["audio"]) for s in songs}
    added = 0
    india = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today = datetime.datetime.now(india).date().isoformat()
    for name in args.batches:
        for s in json.loads(pathlib.Path(name).read_text()):
            raagless = s.get("nirgun") is True and not s.get("raag")
            if raagless:  # its source names no raag, so it has no time of day either
                s["raag"] = ""
                s.pop("slot", None)
            missing = [k for k in REQUIRED if s.get(k) in (None, "") and not (raagless and k in ("raag", "slot"))]
            if missing:
                sys.exit(f"Nothing added. {s.get('title')} has no {', '.join(missing)}")
            if not raagless and s["slot"] not in range(0, 24, 3) or not s["audio"].startswith(ALLOWED):
                sys.exit(f"Nothing added. Check the slot and audio link of {s['title']}")
            for field in ("raag", "title"):  # the site's spelling
                s[field] = s[field].replace("Sama Veda", "Saam Ved")
            if song_id(s["audio"]) not in known:
                s.setdefault("added", today)
                s["season"] = ritu(s["raag"])
                songs.append(s)
                known.add(song_id(s["audio"]))
                added += 1
    # A song whose clearance changes moves its link to the other file.
    for s in songs:
        if s.get("clearance") == "cleared":
            if "audio" not in s:
                s["audio"] = links[s["id"]]
            links.pop(s.pop("id", None), None)
        elif "audio" in s:
            s["id"] = song_id(s["audio"])
            links[s["id"]] = s.pop("audio")
    args.links.write_text(json.dumps(links, indent=1) + "\n")
    path.write_text(json.dumps(songs, ensure_ascii=False, indent=1) + "\n")
    print(f"{added} added, {len(songs)} songs in all, {len(songs) - len(links)} of them cleared to play in public")


main()
