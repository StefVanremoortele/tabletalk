import json
import time
import unittest
from unittest.mock import patch

from tabletalk.recognition.engine import VoiceEngine


class DummyRecognizer:
    def __init__(self, model, sample_rate, grammar_json):
        self.partial_result = json.dumps({"partial": ""})
        self.final_result = json.dumps({"text": ""})
        self.reset_calls = 0

    def SetWords(self, enabled):
        return None

    def PartialResult(self):
        return self.partial_result

    def Result(self):
        return self.final_result

    def AcceptWaveform(self, data):
        return False

    def Reset(self):
        self.reset_calls += 1


class VoiceEngineTests(unittest.TestCase):
    def make_engine(
        self, recognition_overrides=None, on_command=None, confidence_threshold=0.7
    ):
        recognition = {
            "post_trigger_suppress_ms": 0,
        }
        if recognition_overrides:
            recognition.update(recognition_overrides)

        settings = {
            "recognition": recognition,
            "hum_detector": {"enabled": False},
        }
        voice_commands = {
            "fold": ["fold", "pa", "pass"],
            "call": ["call"],
            "raise": ["raise", "raise to"],
            "next": ["next"],
        }

        with patch("tabletalk.recognition.engine.Model", return_value=object()), patch(
            "tabletalk.recognition.engine.KaldiRecognizer", DummyRecognizer
        ):
            return VoiceEngine(
                model_path="model",
                voice_commands=voice_commands,
                confidence_threshold=confidence_threshold,
                on_command=on_command,
                settings=settings,
            )

    def test_parse_command_uses_word_boundaries(self):
        engine = self.make_engine()

        self.assertIsNone(engine._parse_command("pasta"))
        self.assertEqual(engine._parse_command("pa").action, "fold")
        self.assertEqual(engine._parse_command("please pass").action, "fold")

    def test_parse_command_supports_multiword_and_amount(self):
        engine = self.make_engine()

        cmd = engine._parse_command("raise to 50")
        self.assertIsNotNone(cmd)
        self.assertEqual(cmd.action, "raise")
        self.assertEqual(cmd.amount, 50)

    def test_partial_confirmation_required_1_fires_immediately(self):
        received = []
        engine = self.make_engine(
            recognition_overrides={"partial_confirmations_required": 1},
            on_command=received.append,
        )
        engine._recognizer.partial_result = json.dumps({"partial": "fold"})

        fired = engine._check_partial_result(time.monotonic())

        self.assertTrue(fired)
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].action, "fold")
        self.assertEqual(engine._recognizer.reset_calls, 1)

    def test_partial_confirmation_required_2_matches_current_behavior(self):
        received = []
        engine = self.make_engine(
            recognition_overrides={"partial_confirmations_required": 2},
            on_command=received.append,
        )
        engine._recognizer.partial_result = json.dumps({"partial": "call"})

        fired_first = engine._check_partial_result(time.monotonic())
        fired_second = engine._check_partial_result(time.monotonic())

        self.assertFalse(fired_first)
        self.assertTrue(fired_second)
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].action, "call")

    def test_partial_min_chars_blocks_short_alias(self):
        received = []
        engine = self.make_engine(
            recognition_overrides={
                "partial_confirmations_required": 1,
                "partial_min_chars": 3,
            },
            on_command=received.append,
        )
        engine._recognizer.partial_result = json.dumps({"partial": "pa"})

        fired = engine._check_partial_result(time.monotonic())

        self.assertFalse(fired)
        self.assertEqual(len(received), 0)

    def test_low_confidence_final_result_is_ignored(self):
        received = []
        engine = self.make_engine(on_command=received.append, confidence_threshold=0.8)
        engine._recognizer.final_result = json.dumps(
            {
                "text": "fold",
                "result": [
                    {"word": "fold", "conf": 0.55},
                ],
            }
        )

        engine._process_result(engine._recognizer.Result(), time.monotonic())

        self.assertEqual(len(received), 0)

    def test_high_confidence_final_result_fires(self):
        received = []
        engine = self.make_engine(on_command=received.append, confidence_threshold=0.8)
        engine._recognizer.final_result = json.dumps(
            {
                "text": "fold",
                "result": [
                    {"word": "fold", "conf": 0.95},
                ],
            }
        )

        engine._process_result(engine._recognizer.Result(), time.monotonic())

        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].action, "fold")

    def test_audio_queue_drops_oldest_when_full(self):
        engine = self.make_engine(
            recognition_overrides={
                "queue_max_blocks": 2,
                "drop_oldest_on_overflow": True,
            }
        )

        engine._audio_callback(b"\x01\x00", 1, None, None)
        engine._audio_callback(b"\x02\x00", 1, None, None)
        engine._audio_callback(b"\x03\x00", 1, None, None)

        self.assertEqual(engine._audio_queue.qsize(), 2)
        first_data, _ = engine._audio_queue.get_nowait()
        second_data, _ = engine._audio_queue.get_nowait()
        self.assertEqual(first_data, b"\x02\x00")
        self.assertEqual(second_data, b"\x03\x00")
        self.assertEqual(engine._dropped_audio_blocks, 1)


if __name__ == "__main__":
    unittest.main()
