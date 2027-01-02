"""Takes our own compositions into the player.

python3 ours.py MUSIC_FOLDER

MUSIC_FOLDER holds the finished recordings and pieces.json, the list of those that go in. To add one, add an entry there and run this again:
 file      the recording in that folder
 title     and titleHindi
 raag      spelled as in raags.json; the hour and the ritu come from the songs of that raag already here
 form      such as Alap (an alap has no taal)
 mood      up to three words that the library already uses, such as "Calm, serene"
 sa        the Sa of the melody in Hz
 onlyPicked  true if it should never come up by itself, only when it is chosen
 note      and noteHindi: one or two lines on what one hears, without any claim of a cure
It writes ours.json, the Hindi of the texts, and small mp3 files in MUSIC_FOLDER/player. The recordings themselves are not kept in this
repository. make_offline.py and publish.py take them from that folder."""
import json, re, subprocess, sys
from collections import Counter
from pathlib import Path
HERE, music = Path(__file__).resolve().parent, Path(sys.argv[1])
RATE = "64k"  # the flute and the tanpura have next to nothing above 8 kHz
CREDIT = "Presented by Vimal Goel, flute and tanpura made by Claude AI"
read = lambda name: json.loads((HERE / name).read_text())
songs, raags, hindi = read("songs.json"), read("raags.json"), read("hindi.json")
known = {m.lower() for r in read("rasas.json")["rasas"] for m in r["moods"]} | {m.strip().lower() for s in songs for m in s["mood"].split(",")}
(music / "player").mkdir(exist_ok=True)
out = []
for p in json.loads((music / "pieces.json").read_text()):
    raag, same = p["raag"], [s for s in songs if s["raag"] == p["raag"]]
    assert raag in raags and same, f"No such raag in the library: {raag}"
    lost = [m for m in map(str.strip, p["mood"].lower().split(",")) if m not in known]
    assert not lost, f"Mood words the library does not use: {lost}"
    name = re.sub(r"[^a-z0-9]+", "-", p["title"].lower()).strip("-")
    small, whole = music / "player" / f"{name}.mp3", music / p["file"]
    if not small.exists() or small.stat().st_mtime < whole.stat().st_mtime:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", whole, "-map", "0:a", "-map_metadata", "-1", "-b:a", RATE, small], check=True)
    seconds = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", small], capture_output=True, text=True, check=True).stdout)
    most = lambda key: Counter(s[key] for s in same).most_common(1)[0][0]
    out.append({"id": f"ours-{name}", "ours": True, "title": p["title"], "raag": raag, "slot": most("slot"), "season": most("season"), "type": "Instrumental", "form": p["form"],
                "mood": p["mood"], "region": "National", "artist": p.get("artist", "Claude AI"), "credit": p.get("credit", CREDIT), "minutes": round(seconds / 60, 1), "sa": p["sa"],
                "note": p["note"], "onlyPicked": p.get("onlyPicked", False), "year": p["added"][:4], "added": p["added"], "clearance": "cleared", "audio": f"ours/{name}.mp3"})
    hindi["title:" + p["title"]], hindi[p["note"]] = p["titleHindi"], p["noteHindi"]
(HERE / "ours.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
(HERE / "hindi.json").write_text(json.dumps(hindi, ensure_ascii=False, indent=1) + "\n")
print(f"{len(out)} of our own, {sum(t['minutes'] for t in out):.0f} minutes")
