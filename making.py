"""Count the time spent making the site, for the "Time in the making" line.

python3 making.py STRETCHES.json START END [START END ...]

START and END are times in UTC, such as 2026-12-27T21:52:31Z. A stretch is a spell in which the owner or Claude was at work.
Overlapping stretches count once, and a pause of up to 30 minutes counts as part of the work.
STRETCHES.json keeps every stretch. It shows when people were at work, so it stays outside this repository.
The total goes to making.json, which the page reads.
"""
import datetime, json, pathlib, sys

PAUSE = datetime.timedelta(minutes=30)
INDIA = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
time = datetime.datetime.fromisoformat

log = pathlib.Path(sys.argv[1])
times = sys.argv[2:]
if len(times) % 2:
    sys.exit("Every START needs an END.")
stretches = json.loads(log.read_text()) if log.exists() else []
stretches += [list(pair) for pair in zip(times[::2], times[1::2])]
if not stretches:
    sys.exit("There are no stretches to count.")
now = datetime.datetime.now(datetime.timezone.utc)
merged = []
for start, end in sorted(stretches, key=lambda s: time(s[0])):
    if not time(start) <= time(end) <= now:
        sys.exit(f"{start} to {end} is not a stretch that has ended.")
    if merged and time(start) - time(merged[-1][1]) <= PAUSE:
        merged[-1][1] = max(merged[-1][1], end, key=time)
    else:
        merged.append([start, end])
total = sum((time(end) - time(start) for start, end in merged), datetime.timedelta())
making = {"minutes": round(total.total_seconds() / 60), "asOf": time(merged[-1][1]).astimezone(INDIA).date().isoformat()}
log.write_text(json.dumps(merged, indent=1) + "\n")
(pathlib.Path(__file__).resolve().parent / "making.json").write_text(json.dumps(making) + "\n")
print(f"{making['minutes'] // 60} h {making['minutes'] % 60} min, as of {making['asOf']}")
