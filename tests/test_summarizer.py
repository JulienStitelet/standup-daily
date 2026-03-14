from unittest.mock import MagicMock, patch

import pytest
import requests

from standup.summarizer import check_ollama, summarize


class TestCheckOllama:
    def test_returns_true_when_ollama_responds(self):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        with patch("standup.summarizer.requests.get", return_value=mock_resp):
            assert check_ollama() is True

    def test_returns_false_on_connection_error(self):
        with patch(
            "standup.summarizer.requests.get",
            side_effect=requests.exceptions.ConnectionError,
        ):
            assert check_ollama() is False

    def test_returns_false_on_timeout(self):
        with patch(
            "standup.summarizer.requests.get",
            side_effect=requests.exceptions.Timeout,
        ):
            assert check_ollama() is False


class TestSummarize:
    def test_returns_summary_text(self):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"response": "  Summary text.  "}
        mock_resp.raise_for_status = MagicMock()

        with patch("standup.summarizer.requests.post", return_value=mock_resp):
            result = summarize("some transcribed text")

        assert result == "Summary text."

    def test_exits_on_connection_error(self):
        with patch(
            "standup.summarizer.requests.post",
            side_effect=requests.exceptions.ConnectionError,
        ):
            with pytest.raises(SystemExit):
                summarize("text")
