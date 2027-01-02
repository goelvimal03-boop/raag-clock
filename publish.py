"""Copies this workshop into the repository of the website.

python3 publish.py SITE_FOLDER            everything, for a new version
python3 publish.py SITE_FOLDER --songs    only the song list and its texts, for the daily songs

SITE_FOLDER is a clone of goelvimal03-boop/dhwanikiyatra (called dhwani-ki-yatra until it is renamed). The script commits nothing. It stops when
a song that is not cleared has an audio link."""
import json,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD,NEW="https://goelvimal03-boop.github.io/raag-clock/","https://goelvimal03-boop.github.io/dhwanikiyatra/"
SONGS=["songs.json","artists.json","raags.json","rasas.json","chakras.json","taals.json","hindi.json"]
PAGE=["body.json","filters.json","sources.json","ours.json","frequencies.json","ritus.json","intro.json","making.json","manifest.webmanifest","icon.svg","icon-192.png","icon-512.png",".nojekyll"]

site=Path(sys.argv[1]).resolve()
if site==HERE or not (site/".git").exists():sys.exit("Give the folder of the website's repository.")
songs=json.loads((HERE/"songs.json").read_text())
open_links=[s["title"] for s in songs if s.get("audio") and s.get("clearance")!="cleared"]
if open_links:sys.exit(f"Not cleared, but with an audio link: {open_links}")
names=SONGS if "--songs" in sys.argv else SONGS+PAGE
for name in names:shutil.copyfile(HERE/name,site/name)
if "--songs" not in sys.argv:
    page=(HERE/"index.html").read_text()
    if "clearedOnly:true" not in page:sys.exit("Set clearedOnly to true first.")
    (site/"index.html").write_text(page.replace(OLD,NEW))
    # Listed by hand in search consoles: search engines do not look for it in a folder of github.io.
    (site/"sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n <url><loc>{NEW}</loc></url>\n</urlset>\n')
    shutil.copytree(HERE/"fonts",site/"fonts",dirs_exist_ok=True)
    # Our own compositions: python3 publish.py SITE_FOLDER --ours FOLDER brings their recordings from our-music/player.
    if "--ours" in sys.argv:
        (site/"ours").mkdir(exist_ok=True)
        for t in json.loads((HERE/"ours.json").read_text()):shutil.copyfile(Path(sys.argv[sys.argv.index("--ours")+1])/Path(t["audio"]).name,site/t["audio"])
    lost=[t["audio"] for t in json.loads((HERE/"ours.json").read_text()) if not (site/t["audio"]).exists()]
    if lost:sys.exit(f"Our own recordings are missing in the site: {lost}")
    # The recordings of Claude's voice live only in the website's repository.
    voices={}
    for f in sorted((site/"voice").glob("*.mp3")):
        what,*part,lang=f.stem.split("-")
        group=voices.setdefault(what,{})
        if part:group.setdefault(lang,{})[part[0]]=f"voice/{f.name}"
        else:group[lang]=f"voice/{f.name}"
    (site/"voices.json").write_text(json.dumps(voices,indent=1)+"\n")
print(f"{len(songs)} songs, {sum(s.get('clearance')=='cleared' for s in songs)} playable, {len(names)} files")
