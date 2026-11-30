"""Tests for default and user-defined menu labels."""

import unittest
from unittest.mock import patch

from catwiz.menu_labels import translate_text, record_display, get_display_history


class MenuLabelTests(unittest.TestCase):
    def test_translation_preserves_indentation(self):
        with patch("catwiz.menu_labels.load_layout", return_value={"Audio (.mp3)": "Music"}):
            self.assertEqual(translate_text("  1. Audio (.mp3)"), "  1. Music")

    def test_translation_supports_chained_renames(self):
        with patch(
            "catwiz.menu_labels.load_layout",
            return_value={"Audio": "Music", "Music": "Songs"}
        ):
            self.assertEqual(translate_text("Audio"), "Songs")

    def test_translation_handles_multiple_lines(self):
        with patch("catwiz.menu_labels.load_layout", return_value={"Back": "Return"}):
            self.assertEqual(translate_text("Settings\n  Back"), "Settings\n  Return")


if __name__ == "__main__":
    unittest.main()
