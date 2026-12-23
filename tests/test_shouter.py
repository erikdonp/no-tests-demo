import unittest

from shouter import shout, whisper


class ShoutTests(unittest.TestCase):
    def test_adds_exclamation_mark(self):
        self.assertEqual(shout("hi"), "HI!")

    def test_empty_text(self):
        self.assertEqual(shout(""), "!")

    def test_whisper(self):
        self.assertEqual(whisper("HI"), "hi...")
