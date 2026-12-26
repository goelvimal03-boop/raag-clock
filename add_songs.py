"""Add songs to songs.json: python3 add_songs.py <batch.json>

The batch is a JSON list of songs with the same fields as songs.json.
Songs whose audio link is already listed are skipped.
"""
import json, pathlib, sys

REQUIRED = ("slot", "raag", "title", "audio", "source", "licence", "page")
ALLOWED = ("https://archive.org/", "https://upload.wikimedia.org/")

path = pathlib.Path(__file__).resolve().parent / "songs.json"
songs = json.loads(path.read_text())
known = {s["audio"] for s in songs}
added = 0
for name in sys.argv[1:]:
    for s in json.loads(pathlib.Path(name).read_text()):
        missing = [k for k in REQUIRED if s.get(k) in (None, "")]
        if missing:
            sys.exit(f"Nothing added. {s.get('title')} has no {', '.join(missing)}")
        if s["slot"] not in range(0, 24, 3) or not s["audio"].startswith(ALLOWED):
            sys.exit(f"Nothing added. Check the slot and audio link of {s['title']}")
        if s["audio"] not in known:
            songs.append(s)
            known.add(s["audio"])
            added += 1
path.write_text(json.dumps(songs, ensure_ascii=False, indent=1) + "\n")
print(f"{added} added, {len(songs)} songs in all")
