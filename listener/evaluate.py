"""How often the listener is right: python3 evaluate.py

Each learned recording is matched against the others with every recording by the same artist hidden.
"""
import numpy as np

import identify

model = identify.load_model()
rankings = [identify.rank(row**2, model, use=model["artists"] != artist)
            for artist, row in zip(model["artists"], model["rows"])]
best = np.array([r[0][0] for r in rankings])
right = best == model["raags"]
sure = np.array([identify.is_sure(r) for r in rankings])
top3 = [raag in [name for name, _ in r[:3]] for raag, r in zip(model["raags"], rankings)]
# The same recordings with their own raag hidden: how often a raag it never learned gets a confident wrong name.
unlearned = [identify.is_sure([x for x in r if x[0] != raag]) for raag, r in zip(model["raags"], rankings)]
print(f"First choice right: {right.mean():.1%}")
print(f"Right raag in top three: {np.mean(top3):.1%}")
print(f"Sure of its answer: {sure.mean():.1%}, and right when sure: {right[sure].mean():.1%}")
print(f"Raag it never learned, wrongly named with confidence: {np.mean(unlearned):.1%}")
for raag in np.unique(model["raags"]):
    wrong = best[(model["raags"] == raag) & ~right]
    if len(wrong):
        print(f"  {raag} heard as: {', '.join(wrong)}")
