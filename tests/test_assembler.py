"""Tests of the assembler."""
import unittest
from pathlib import Path
from src.assembler import parse

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = [(97, 823), (25, 662), (31, 697), (46, 299)]


class ParserTests(unittest.TestCase):
    """Verify intermediate representation."""

    def test_spec(self):
        """Check all reference fields."""
        text = (ROOT / 'examples/spec.asm').read_text()
        self.assertEqual(parse(text), EXPECTED)

    def test_comments(self):
        """Accept comments, whitespace and hexadecimal numbers."""
        self.assertEqual(parse('; comment\n PUSH 0x10 ; note'), [(97, 16)])

    def test_invalid(self):
        """Reject incorrect instructions and operands."""
        for text in ('unknown 1', 'push', 'push -1', 'push 8192', 'load x'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse(text)
