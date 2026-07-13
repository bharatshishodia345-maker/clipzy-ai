import librosa
import numpy as np


def audio_peaks(video_audio):

    y, sr = librosa.load(video_audio)

    rms = librosa.feature.rms(y=y)[0]

    peaks = np.where(rms > np.mean(rms))[0]

    return peaks