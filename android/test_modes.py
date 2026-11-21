"""Fast unit tests for chat-mode selection and source list serialization.

Does NOT test real Android hardware or llama.cpp inference.
"""
import unittest

from android.bridge import select_mode, source_cards


class ModeSelectionTests(unittest.TestCase):
    def test_all_three_modes(self):
        for mode in ("ai_only", "auto", "library"):
            self.assertEqual(select_mode(mode), mode)

    def test_invalid_modes(self):
        for invalid in ("cloud", "remote", "", None, 12, {"mode": "auto"}):
            with self.assertRaises(ValueError):
                select_mode(invalid)

    def test_source_cards(self):
        original = [{
            "id": "WATER_DEMO",
            "claim": "Chỉ là một thẻ tham khảo thử nghiệm.",
            "reference_url": "https://example.org/reference"
        }]
        self.assertEqual(source_cards(original), [{
            "id": "WATER_DEMO",
            "claim": "Chỉ là một thẻ tham khảo thử nghiệm.",
            "url": "https://example.org/reference"
        }])


if __name__ == "__main__":
    unittest.main()
