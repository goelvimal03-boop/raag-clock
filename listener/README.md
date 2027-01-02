# Listener

Listens to a recording and suggests its raag, with the time slot, mood and ritu that follow from the raag. It only suggests: it never edits `songs.json`.

```
pip install numpy essentia        # ffmpeg is also needed
python3 identify.py song.mp3      # a file or a web address
python3 identify.py song.mp3 --sa 146.8 --start 60
```

## How it works

1. Follow the main melody and find Sa (Essentia).
2. Make a melody surface: how often the melody is at one pitch now and was at another 0.3 seconds earlier, measured from Sa. This is the time-delayed melody surface of [Gulati and others, 2016](https://compmusic.upf.edu/node/300).
3. Compare it with the surfaces of 300 recordings of 30 raags (`model.npz`). A raag's distance is the average of its three closest recordings.
4. Name a raag only when it is close and clearly ahead of the next one. Otherwise say "not sure" and list the closest three.

Because the finder sometimes lands on Ma or Pa, Sa is also tried a fifth and a fourth above, and moved only when the match gets clearly better.

## How often it is right

`python3 evaluate.py`, on the research recordings, with everything else by the same artist hidden and Sa known:

- first choice right 94.7%, right raag in the top three 99.0%
- sure of its answer for 68.0%, and all of those were right. The two limits in `identify.py` were picked on these same recordings, so expect less on new ones.
- a raag it never learned gets a confident wrong name 12.3% of the time

On 36 recordings from this library (first 10 minutes or 18 to 25 MB of each, Sa found by itself, the same artists hidden), compared with the raag in `songs.json`: first choice right for 26, in the top three for 29, and right for 13 of the 15 it was sure about. Trying other places for Sa was added after seeing the first 20 of these.

## Limits

- It knows 30 raags. Any other raag is matched to the nearest of the 30 or answered "not sure".
- One Sa is assumed. Tapes that join several singers, each with their own Sa, confuse it.
- Give it 5 to 10 minutes. On the research recordings, 1 minute drops the first choice to 74%.
- Close relatives get mixed up, mainly Hamsadhwani with Bhoopali, and Khamaj with Desh and Gaud Malhar.
- Mood, slot and ritu come from the raag. They are not heard in the sound.

## Rebuilding and licences

`python3 build.py RagaDataset/Hindustani` rebuilds `model.npz` from the [Indian Art Music Raga Recognition Dataset (features)](https://zenodo.org/records/7278506) by the CompMusic project, CC BY 4.0. Essentia is under the AGPL, so an app that ships it closed-source needs a commercial licence from its makers or a different melody follower.
