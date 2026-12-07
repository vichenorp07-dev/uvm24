import unittest
from pathlib import Path
from assembler import encode, parse


class AssemblerTest(unittest.TestCase):
    def test_fields(self):
        source = Path('spec.asm').read_text()
        self.assertEqual(parse(source), [(97, 823), (25, 662),
                                        (31, 697), (46, 299)])

    def test_invalid(self):
        for source in ('push -1', 'push 8192', 'bad 0', 'load'):
            with self.assertRaises(ValueError):
                parse(source)

    def test_bytes(self):
        commands = parse(Path('spec.asm').read_text())
        expected = bytes.fromhex('e19b01 194b01 9f5c01 ae9500')
        self.assertEqual(b''.join(map(encode, commands)), expected)
