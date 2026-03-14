import os
from unittest.mock import MagicMock, patch

import numpy as np

from standup.recorder import Recorder


class TestRecorder:
    def test_stop_without_start_returns_none(self):
        r = Recorder()
        assert r.stop() is None

    def test_stop_with_frames_creates_wav_file(self):
        r = Recorder()
        # Simuler des frames audio capturées
        r._frames = [np.zeros((1600, 1), dtype="float32") for _ in range(3)]

        with patch("standup.recorder.sf.write") as mock_write:
            path = r.stop()

        assert path is not None
        assert path.endswith(".wav")
        mock_write.assert_called_once()
        # Nettoyer le fichier temporaire créé
        if path and os.path.exists(path):
            os.remove(path)

    def test_cleanup_removes_temp_file(self, tmp_path):
        r = Recorder()
        fake_file = tmp_path / "test.wav"
        fake_file.write_bytes(b"")
        r._temp_file = str(fake_file)

        r.cleanup()

        assert not fake_file.exists()
        assert r._temp_file is None

    def test_cleanup_is_idempotent(self):
        r = Recorder()
        r._temp_file = None
        r.cleanup()  # ne doit pas lever d'exception
