import os
import tempfile

import numpy as np
import sounddevice as sd
import soundfile as sf

from standup.config import AUDIO_CHANNELS, AUDIO_SAMPLERATE


class Recorder:
    def __init__(self):
        self._frames = []
        self._stream = None
        self._temp_file = None

    def _callback(self, indata, frames, time, status):
        self._frames.append(indata.copy())

    def start(self):
        self._frames = []
        self._stream = sd.InputStream(
            samplerate=AUDIO_SAMPLERATE,
            channels=AUDIO_CHANNELS,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()

    def stop(self):
        """Stop recording and return the path to a temporary WAV file."""
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        if not self._frames:
            return None

        audio_data = np.concatenate(self._frames, axis=0)

        fd, path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        sf.write(path, audio_data, AUDIO_SAMPLERATE)
        self._temp_file = path
        return path

    def cleanup(self):
        """Delete the temporary audio file."""
        if self._temp_file and os.path.exists(self._temp_file):
            os.remove(self._temp_file)
            self._temp_file = None
