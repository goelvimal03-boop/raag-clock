"""Listen to a recording and suggest its raag: python3 identify.py song.mp3 [--sa 146.8]

Prints Sa, the swaras used, the closest raags, and the time slot, mood and ritu that follow from the raag.
It only suggests. It never changes songs.json.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

import features

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
from ritu import ritu  # noqa: E402

NEAREST = 3  # a raag's distance is the average of its closest recordings
# Set on the research recordings with the tested artist hidden; see README.md.
CLEAR_LEAD, CLOSE_ENOUGH = 0.01, 0.035
# The tonic finder can land on Ma or Pa instead of Sa, so also try Sa a fifth and a fourth above what it found.
OTHER_SA = (7, 5)  # semitones


def load_model():
    model = np.load(HERE / "model.npz")
    return {"raags": model["raags"], "artists": model["artists"], "names": model["names"],
            "rows": features.unpack(model["surfaces"])}


def rank(surface, model, use=None):
    """Raags from closest to furthest as (raag, distance). `use` masks the recordings compared with."""
    distance = features.distances(surface, model["rows"])
    use = np.ones(len(distance), bool) if use is None else use
    found = {str(raag): float(np.sort(distance[use & (model["raags"] == raag)])[:NEAREST].mean())
             for raag in np.unique(model["raags"][use])}
    return sorted(found.items(), key=lambda item: item[1])


def rank_any_sa(surface, model, use=None):
    """Like rank, also trying the other places for Sa. Returns (semitones Sa moved, ranking).

    Sa moves only when that brings the closest raag clearly nearer.
    """
    best, moved = rank(surface, model, use), 0
    for semitones in OTHER_SA:
        bins = -semitones * features.BINS // 12
        other = rank(np.roll(surface, (bins, bins), (0, 1)), model, use)
        if other[0][1] < best[0][1] - (0 if moved else CLEAR_LEAD):
            best, moved = other, semitones
    return moved, best


def is_sure(ranking):
    return ranking[1][1] - ranking[0][1] >= CLEAR_LEAD and ranking[0][1] <= CLOSE_ENOUGH


def tags(raag, songs):
    """Slot and mood the library already gives this raag, and its ritu."""
    same = [s for s in songs if s["raag"] == raag]
    if not same:
        return "not in the library yet"
    slot = Counter(s["slot"] for s in same).most_common(1)[0][0]
    mood = Counter(s["mood"] for s in same).most_common(1)[0][0]
    return f"{slot:02d}:00 to {(slot + 3) % 24:02d}:00, {mood}, {ritu(raag) or 'all seasons'}"


def listen(source, model, sa=None, start=0, seconds=600, use=None):
    """Returns Sa in Hz, the share of each swara, and the ranking of raags."""
    audio = features.decode(source, start, seconds)
    pitch, step = features.melody(audio)
    if sa:
        ranking = rank(features.surface(pitch, sa, step), model, use)
    else:
        sa = features.find_tonic(audio)
        moved, ranking = rank_any_sa(features.surface(pitch, sa, step), model, use)
        sa *= 2 ** (moved / 12)
    return sa, features.swara_shares(pitch, sa), ranking


def main():
    parser = argparse.ArgumentParser(description="Suggest the raag of a recording")
    parser.add_argument("song", help="file or web address")
    parser.add_argument("--sa", type=float, help="Sa in Hz, if you know it")
    parser.add_argument("--start", type=float, default=0, help="seconds to skip")
    parser.add_argument("--seconds", type=float, default=600, help="how much to listen to (default 600)")
    args = parser.parse_args()

    sa, shares, ranking = listen(args.song, load_model(), args.sa, args.start, args.seconds)
    songs = json.loads((HERE.parent / "songs.json").read_text(encoding="utf-8"))
    print(f"Sa: {sa:.1f} Hz")
    print("Swaras: " + ", ".join(f"{name} {share:.0%}" for name, share in zip(features.SWARAS, shares) if share >= 0.03))
    print("Raag: " + (ranking[0][0] if is_sure(ranking) else "not sure. The closest are below; it may also be a raag not learned yet"))
    for raag, distance in ranking[:3]:
        print(f"  {raag} (distance {distance:.3f}): {tags(raag, songs)}")


if __name__ == "__main__":
    main()
