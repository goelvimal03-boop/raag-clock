"""Build the player as one file that opens without a web server:

python3 make_offline.py "Dhwani ki Yatra.html" [audio-links.json]

With the links file, which is kept outside this repository, the file plays every song. It is for private testing only.
Without it, the file plays what the website plays: the songs cleared for public use.
"""
import base64, json, pathlib, re, sys

here = pathlib.Path(__file__).resolve().parent
page = (here / "index.html").read_text()
songs = json.loads((here / "songs.json").read_text())
if len(sys.argv) > 2:
    links = json.loads(pathlib.Path(sys.argv[2]).read_text())
    for s in songs:
        if "audio" not in s:
            s["audio"] = links[s["id"]]
    assert page.count("clearedOnly:true") == 1
    page = page.replace("clearedOnly:true", "clearedOnly:false")
# Our own compositions go inside the file. Their recordings are kept outside this repository: in the folder "ours" beside this
# script, or in our-music/player next to the folder of the links file (see ours.py). One whose recording is missing is left out.
ours = json.loads((here / "ours.json").read_text())
places = [here / "ours"] + [pathlib.Path(p).resolve().parent.parent / "our-music" / "player" for p in sys.argv[2:3]]
for t in ours:
    f = next((f for f in (place / pathlib.Path(t["audio"]).name for place in places) if f.exists()), None)
    t["audio"] = f and "data:audio/mpeg;base64," + base64.b64encode(f.read_bytes()).decode()
    if not f:
        print(f"No recording of {t['title']}: it is left out.")
data = {"/*SONGS*/[]": json.dumps(songs, ensure_ascii=False), "/*OURS*/[]": json.dumps([t for t in ours if t["audio"]], ensure_ascii=False)}
intro = json.loads((here / "intro.json").read_text())
if intro["audio"]:
    intro["audio"] = "data:audio/mpeg;base64," + base64.b64encode((here / intro["audio"]).read_bytes()).decode()
# The words about bhavna, spoken. The files bhavna-en.mp3 and bhavna-hi.mp3 are kept outside this repository: beside this
# script, or in the folder "voice" next to the links file. Without them the page hides the button.
folders = [here] + [pathlib.Path(p).resolve().parent / "voice" for p in sys.argv[2:3]]
spoken = {}
for lang in ("en", "hi"):
    for f in (folder / f"bhavna-{lang}.mp3" for folder in folders):
        if f.exists():
            spoken[lang] = "data:audio/mpeg;base64," + base64.b64encode(f.read_bytes()).decode()
            break
    else:
        print(f"No bhavna-{lang}.mp3 found: the page will not speak the words about bhavna.")
data["/*BHAVNA*/{}"] = json.dumps(spoken)
# The narration of the Complete Journey, in the same way: journey-PART-LANG.mp3.
parts = {lang: {part: next(("data:audio/mpeg;base64," + base64.b64encode(f.read_bytes()).decode() for f in (folder / f"journey-{part}-{lang}.mp3" for folder in folders) if f.exists()), "")
                for part in ("open", "om", "omCalm", "mind", "mindCalm", "close")} for lang in ("en", "hi")}
if not all(all(p.values()) for p in parts.values()):
    print("Some journey-*.mp3 files were not found: the page will not read that narration aloud.")
data["/*JOURNEY*/{}"] = json.dumps(parts)
data["/*INTRO*/{}"] = json.dumps(intro, ensure_ascii=False)
for mark, name in (("/*RAAGS*/{}", "raags.json"), ("/*FREQUENCIES*/[]", "frequencies.json"), ("/*CHAKRAS*/{}", "chakras.json"), ("/*RASAS*/{}", "rasas.json"), ("/*TAALS*/{}", "taals.json"), ("/*MAKING*/{}", "making.json"), ("/*HINDI*/{}", "hindi.json"), ("/*RITUS*/{}", "ritus.json"), ("/*ARTISTS*/{}", "artists.json"), ("/*BODY*/{}", "body.json"), ("/*FILTERS*/{}", "filters.json"), ("/*SOURCES*/{}", "sources.json")):
    data[mark] = (here / name).read_text().strip()
for mark, text in data.items():
    assert page.count(mark) == 1, mark
    page = page.replace(mark, text.replace("<", "\\u003c"))


def embed(path, kind):
    return f"data:{kind};base64," + base64.b64encode((here / path).read_bytes()).decode()


page = re.sub(r"url\((fonts/[\w-]+\.woff2)\)", lambda m: f"url({embed(m[1], 'font/woff2')})", page)
page = page.replace('href="icon.svg"', f'href="{embed("icon.svg", "image/svg+xml")}"')
page = re.sub(r'<link rel="(manifest|apple-touch-icon|canonical)"[^>]*>\n', "", page)
pathlib.Path(sys.argv[1]).write_text(page)
