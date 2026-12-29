"""Add songs to songs.json: python3 add_songs.py <batch.json> [more batches] --links <audio-links.json>

The batch is a JSON list of songs with the same fields as songs.json, each with its "audio" link and "clearance".
Songs already listed are skipped. New songs get today's date in India as "added" and their ritu, worked out from the raag,
as "season". A song may carry its own "ras" with a "rasSign" (see README.md); the raag needs an entry with a prakriti in rasas.json. Every song needs a raag and a slot, except a Nirgun song whose source names no raag: leave both out.

songs.json is public, so it carries the audio link only of songs that are cleared for public use. The link of any other song
goes in the links file, which is kept outside this repository, and songs.json keeps an "id" for it instead.
"""
import argparse, datetime, hashlib, json, pathlib, re, sys

from ritu import ritu

REQUIRED = ("slot", "raag", "title", "audio", "source", "licence", "page", "clearance")
ALLOWED = ("https://archive.org/", "https://upload.wikimedia.org/")


def song_id(audio):
    return hashlib.sha256(audio.encode()).hexdigest()[:12]


def check_ras(s, rasas, hindi):
    """Says what is wrong with the song's own ras, or with its raag's entry in rasas.json."""
    if s["raag"] and "prakriti" not in rasas["raags"].get(s["raag"], {}):
        return f"rasas.json has no entry with a prakriti for {s['raag']}"
    if s.get("type") == "Vedic chant" and "ras" not in s:
        s["ras"], s["rasSign"] = ["Bhakti"], "chant"
    names, sign, note = s.get("ras"), s.get("rasSign"), s.get("rasNote")
    if not names and not sign and not note:
        return ""
    known = [r["name"] for r in rasas["rasas"]]
    if not isinstance(names, list) or not names or any(n not in known for n in names):
        return "ras must be a list of names from rasas.json"
    if sign not in rasas["labels"]["signs"]:
        return "rasSign must be one of " + ", ".join(rasas["labels"]["signs"])
    if sign == "words" and not note:
        return "rasSign words needs a rasNote that says what the words mean"
    if note and note not in hindi:
        return "rasNote needs its Hindi in hindi.json"
    if sign == "tempo" and any(n not in rasas["raags"][s["raag"]]["ras"] for n in names):
        return "tempo only chooses among the rasas the raag already has"
    return ""


def people(text):
    """The separate singers and players in a line of the source, without their titles, as index.html reads them."""
    text = re.sub(r"\s*\([^)]*\)", "", text or "")
    parts = re.split(r",|\sand\s+(?=(?:Pandit|Ustad|Vidushi|Smt|Begum|Dr)\b)", text)
    return [n for n in (re.sub(r"^((Pandit|Padit|Ustad|Vidushi|Smt|Shri|Janab|Ms|Dr)\b\.?\s*)+", "", p.strip()).strip() for p in parts) if n and n != "Not named"]


def in_hindi(title, words):
    """The song's title in Devanagari, from title_words.json, and the words that file does not have."""
    known = sorted(words, key=len, reverse=True)
    low = {k.lower(): v for k, v in words.items()}
    out = re.sub(r"(?<![A-Za-z])(" + "|".join(map(re.escape, known)) + r")(?![A-Za-z])", lambda m: low[m[0].lower()], title, flags=re.I)
    return re.sub(r"\s+,", ",", out), re.findall(r"[A-Za-z]+", out)


def name_in_hindi(songs, hindi, words):
    """Gives every title its Devanagari in hindi.json, and stops at a title or an artist that has none."""
    for s in songs:
        if "title:" + s["title"] not in hindi:
            text, unknown = in_hindi(s["title"], words)
            if unknown:
                sys.exit(f"Nothing added. Put these words of a title in title_words.json: {', '.join(unknown)} ({s['title']})")
            hindi["title:" + s["title"]] = text
        for line in (s.get("artist"), s.get("with")):
            for name in people(line):
                if line not in hindi and "artist:" + name not in hindi:
                    sys.exit(f"Nothing added. hindi.json needs \"artist:{name}\" in Devanagari")


def main():
    args = argparse.ArgumentParser()
    args.add_argument("batches", nargs="*")
    args.add_argument("--links", required=True, type=pathlib.Path)
    args = args.parse_args()
    path = pathlib.Path(__file__).resolve().parent / "songs.json"
    songs = json.loads(path.read_text())
    rasas = json.loads((path.parent / "rasas.json").read_text())
    hindi = json.loads((path.parent / "hindi.json").read_text())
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
            wrong = check_ras(s, rasas, hindi)
            if wrong:
                sys.exit(f"Nothing added. {s['title']}: {wrong}")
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
    name_in_hindi(songs, hindi, json.loads((path.parent / "title_words.json").read_text()))
    (path.parent / "hindi.json").write_text(json.dumps(hindi, ensure_ascii=False, indent=1))
    args.links.write_text(json.dumps(links, indent=1) + "\n")
    path.write_text(json.dumps(songs, ensure_ascii=False, indent=1) + "\n")
    print(f"{added} added, {len(songs)} songs in all, {len(songs) - len(links)} of them cleared to play in public")


main()
