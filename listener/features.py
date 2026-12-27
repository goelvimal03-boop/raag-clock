"""Turn a recording into numbers that can be compared: tonic (Sa), swaras used, melody surface.

The melody surface is the "time-delayed melody surface" of Gulati et al., ISMIR 2016:
how often the melody is at pitch A now and was at pitch B a moment ago, measured from Sa
and folded into one octave. It captures both the swaras and the way the singer moves between them.
"""
import shutil
import subprocess
import tempfile
import urllib.request

import numpy as np

RATE = 44100
HOP = 128
BINS = 120  # 10 cents each
DELAY = 0.3  # seconds
SWARAS = ["Sa", "komal Re", "Re", "komal Ga", "Ga", "Ma", "tivra Ma", "Pa", "komal Dha", "Dha", "komal Ni", "Ni"]


def decode(source, start=0, seconds=600):
    """Mono samples from a file or web address, through ffmpeg."""
    if str(source).startswith(("https://", "http://")):
        # Fetched here because ffmpeg does not use the system's proxy settings for https.
        with tempfile.NamedTemporaryFile() as file, urllib.request.urlopen(source, timeout=60) as response:
            shutil.copyfileobj(response, file)
            file.flush()
            return decode(file.name, start, seconds)
    command = ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(seconds), "-i", str(source),
               "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"]
    result = subprocess.run(command, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace").strip())
    audio = np.frombuffer(result.stdout, dtype=np.float32)
    if len(audio) < 20 * RATE:
        raise ValueError("Less than 20 seconds of audio: too short to judge a raag")
    return audio


def melody(audio):
    """Pitch in Hz of the main melody, 0 where there is none, and seconds per value."""
    import essentia.standard as es

    pitch, _ = es.PredominantPitchMelodia(frameSize=2048, hopSize=HOP, sampleRate=RATE)(
        es.EqualLoudness(sampleRate=RATE)(audio))
    return np.asarray(pitch), HOP / RATE


def find_tonic(audio):
    """Sa in Hz."""
    import essentia.standard as es

    return float(es.TonicIndianArtMusic()(audio))


def pitch_bins(pitch, tonic):
    """Bin 0..119 above Sa for each value, -1 where there is no melody."""
    pitch = np.asarray(pitch, dtype=float)
    bins = np.full(len(pitch), -1)
    voiced = pitch > 0
    bins[voiced] = np.round(BINS * np.log2(pitch[voiced] / tonic)).astype(int) % BINS
    return bins


def blur(surface, width=2):
    """Gaussian blur that wraps round the octave."""
    distance = np.minimum(np.arange(BINS), BINS - np.arange(BINS))
    spectrum = np.fft.rfft2(np.outer(*[np.exp(-0.5 * (distance / width) ** 2)] * 2))
    return np.maximum(np.fft.irfft2(np.fft.rfft2(surface) * spectrum, s=surface.shape), 0)


def surface(pitch, tonic, step):
    bins = pitch_bins(pitch, tonic)
    lag = max(1, round(DELAY / step))
    before, now = bins[:-lag], bins[lag:]
    both = (before >= 0) & (now >= 0)
    if both.sum() * step < 10:
        raise ValueError("Less than 10 seconds of clear melody found")
    counts = np.bincount(now[both] * BINS + before[both], minlength=BINS * BINS).reshape(BINS, BINS)
    result = blur((counts / counts.max()) ** 0.75)
    return result / result.sum()


def swara_shares(pitch, tonic):
    """Share of melody time nearest each of the 12 swaras."""
    bins = pitch_bins(pitch, tonic)
    nearest = ((bins[bins >= 0] + 5) // 10) % 12
    return np.bincount(nearest, minlength=12) / max(1, len(nearest))


def pack(surface):
    """Square root of a surface in 8 bits."""
    root = np.sqrt(surface)
    return np.round(255 * root / root.max()).astype(np.uint8)


def unpack(packed):
    """Packed surfaces as rows of unit length, ready for distances()."""
    rows = packed.reshape(len(packed), -1).astype(np.float32)
    return rows / np.linalg.norm(rows, axis=1, keepdims=True)


def distances(surface, rows):
    """Bhattacharyya distance from one surface to each unpacked row (0 = identical)."""
    return -np.log(np.clip(rows @ np.sqrt(surface.ravel()).astype(np.float32), 1e-12, 1))
