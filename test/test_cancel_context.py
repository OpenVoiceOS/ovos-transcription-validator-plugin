"""A rejected transcription returns the cancel signal in both key forms."""
import unittest
from unittest.mock import patch

from ovos_transcription_validator import TranscriptionValidatorPlugin

REJECTED = {"canceled": True, "cancel_reason": "transcription_invalid",
            "cancel_word": "[MISTRANSCRIPTION]"}


class TestCancelContext(unittest.TestCase):
    def _transform(self, verdict, mode):
        plugin = TranscriptionValidatorPlugin()
        plugin.config["mode"] = mode
        with patch.object(plugin, "validate_transcriptions_llm", return_value=verdict):
            return plugin.transform(["garbled words"], {"lang": "en-US"})

    def test_rejected_in_ignore_mode(self):
        self.assertEqual(self._transform(False, "ignore"), ([], REJECTED))

    def test_rejected_in_reprompt_mode_without_a_bus(self):
        self.assertEqual(self._transform(False, "reprompt"), ([], REJECTED))

    def test_valid_utterance_passes_with_no_context(self):
        self.assertEqual(self._transform(True, "ignore"), (["garbled words"], {}))
