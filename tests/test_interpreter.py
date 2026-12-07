"""Tests of the interpreter and unified memory."""
import csv
import tempfile
import unittest
from pathlib import Path
from src.assembler import assemble, parse
from src.interpreter import Machine, decode

ROOT = Path(__file__).resolve().parents[1]
VALUES = [12, 34, 0, 8191, 7]


def machine_for(text):
    """Create a machine from assembly source."""
    return Machine(assemble(parse(text)))


class MachineTests(unittest.TestCase):
    """Verify execution, memory and diagnostics."""

    def test_copy(self):
        """Copy the entire reference array and preserve its source."""
        machine = machine_for((ROOT / 'examples/copy.asm').read_text())
        machine.run()
        for base in (100, 200):
            self.assertEqual([machine.read(base+i) for i in range(5)],
                             VALUES)
        self.assertEqual(machine.stack, [])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'dump.csv'
            machine.dump(path, 200, 204)
            with path.open(newline='') as file:
                rows = list(csv.DictReader(file))
            self.assertEqual([int(row['value']) for row in rows], VALUES)
            self.assertEqual([int(row['address']) for row in rows],
                             list(range(200, 205)))

    def test_unified_memory(self):
        """Read an instruction word through the data access mechanism."""
        machine = machine_for('push 0\nload 0')
        machine.run()
        self.assertEqual(machine.stack, [97])

    def test_self_modifying(self):
        """Change a future instruction through STORE before fetching it."""
        machine = machine_for('push 3\npush 97\nstore 0\npush 123')
        machine.run()
        self.assertEqual(machine.stack, [0])

    def test_shift(self):
        machine = machine_for((ROOT / 'alu.asm').read_text())
        machine.run()
        self.assertEqual(machine.read(1002), 40)
        self.assertEqual(machine.stack, [])

    def test_shift_overflow(self):
        for count, expected in ((31, 1 << 31), (32, 0), (8191, 0)):
            with self.subTest(count=count):
                machine = machine_for(f'push 1000\npush {count}\npush 3\nshl 2')
                machine.run()
                self.assertEqual(machine.read(1002), expected)

    def test_vectors(self):
        cases = (
            ([1, 4, 12, 32, 80, 192, 448, 1024, 2304], list(range(9))),
            ([0, 2, 8, 32, 128, 512, 2048, 8192, 32768], [3, *range(8)]),
            ([2147483648, 0, 2, 6, 16, 40, 96, 224, 512], [31, 32, *range(7)]),
        )
        for index, (expected, shift_counts) in enumerate(cases, 1):
            with self.subTest(vector=index):
                machine = machine_for((ROOT / f'vector{index}.asm').read_text())
                machine.run()
                self.assertEqual([machine.read(i) for i in range(1000, 1009)], expected)
                self.assertEqual([machine.read(i) for i in range(2000, 2009)], shift_counts)
                self.assertEqual(machine.stack, [])

    def test_errors(self):
        """Reject truncated binaries, bad opcodes and stack underflow."""
        with self.assertRaises(ValueError):
            Machine(b'\x00')
        with self.assertRaises(ValueError):
            decode(0)
        with self.assertRaises(ValueError):
            machine_for('load 0').run()
        with self.assertRaises(ValueError):
            machine_for('shl 0').run()
