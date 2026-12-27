"""Learn raags: python3 build.py DATASET_FOLDER

DATASET_FOLDER is RagaDataset/Hindustani from the "Indian Art Music Raga Recognition Dataset (features)",
https://zenodo.org/records/7278506 (CC BY 4.0). Writes model.npz: one melody surface per recording,
stored as the square root (what the comparison uses) in 8 bits to keep the file small.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import features

# Dataset spelling -> the spelling used in songs.json
NAMES = {
    "Alahaiyā bilāval": "Alhaiya Bilawal", "Ahira bhairav": "Ahir Bhairav", "Bhairav": "Bhairav",
    "Bairāgi": "Bairagi", "Basant": "Basant", "Bhūp": "Bhoopali", "Bihāg": "Bihag",
    "Bilāsakhānī tōḍī": "Bilaskhani Todi", "Bāgēśrī": "Bageshri", "Darbāri": "Darbari Kanada", "Dēś": "Desh",
    "Gauḍ malhār": "Gaud Malhar", "Hamsadhvāni": "Hamsadhwani", "Jōg": "Jog", "Khamāj": "Khamaj",
    "Kēdār": "Kedar", "Lalit": "Lalit", "Madhukauns": "Madhukauns", "Madhuvanti": "Madhuvanti",
    "Miyān malhār": "Miyan Malhar", "Mārvā": "Marwa", "Mālkauns": "Malkauns", "Mārūbihāg": "Maru Bihag",
    "Puriyā dhanaśrī": "Puriya Dhanashri", "Rāgēśrī": "Rageshri", "Tōḍī": "Todi", "Yaman kalyāṇ": "Yaman Kalyan",
    "Śrī": "Shree", "Śuddh sāraṅg": "Shuddh Sarang", "Abhōgī": "Abhogi", "Ābhōgī": "Abhogi",
}


def learn(job):
    pitch_file, raag, artist, name = job
    times, pitch = np.loadtxt(pitch_file, unpack=True)
    tonic = float(pitch_file.with_suffix(".tonicFine").read_text())
    return raag, artist, name, features.pack(features.surface(pitch, tonic, times[1] - times[0]))


def jobs(root):
    names = json.loads((root / "_info_/ragaId_to_ragaName_mapping.json").read_text(encoding="utf-8"))
    recordings = json.loads((root / "_info_/path_mbid_ragaid.json").read_text(encoding="utf-8"))
    # Some characters in the listed paths differ from the real file names, so match on the id at the end.
    for pitch_file in sorted((root / "features").rglob("*.pitch")):
        raag = names[recordings[pitch_file.stem[-36:]]["ragaid"]]
        yield pitch_file, NAMES.get(raag, raag), pitch_file.parts[-3], pitch_file.stem


if __name__ == "__main__":
    with Pool() as pool:
        raags, artists, names, surfaces = zip(*pool.imap(learn, jobs(Path(sys.argv[1]))))
    np.savez_compressed(Path(__file__).with_name("model.npz"), raags=np.array(raags), artists=np.array(artists),
                        names=np.array(names), surfaces=np.array(surfaces))
    print(f"Learned {len(raags)} recordings of {len(set(raags))} raags")
