"""Build the player as one file that opens without a web server: python3 make_offline.py "Raag Clock.html" """
import base64, pathlib, re, sys

here = pathlib.Path(__file__).resolve().parent
page = (here / "index.html").read_text()
for mark, name in (("/*SONGS*/[]", "songs.json"), ("/*RAAGS*/{}", "raags.json"), ("/*FREQUENCIES*/[]", "frequencies.json"), ("/*CHAKRAS*/{}", "chakras.json")):
    assert page.count(mark) == 1, mark
    page = page.replace(mark, (here / name).read_text().strip().replace("<", "\\u003c"))


def embed(path, kind):
    return f"data:{kind};base64," + base64.b64encode((here / path).read_bytes()).decode()


page = re.sub(r"url\((fonts/[\w-]+\.woff2)\)", lambda m: f"url({embed(m[1], 'font/woff2')})", page)
page = page.replace('href="icon.svg"', f'href="{embed("icon.svg", "image/svg+xml")}"')
page = re.sub(r'<link rel="(manifest|apple-touch-icon|canonical)"[^>]*>\n', "", page)
pathlib.Path(sys.argv[1]).write_text(page)
