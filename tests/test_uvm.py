"""Specification tests."""
import unittest
from src.assembler import parse, encode


class AssemblerTests(unittest.TestCase):
    """Check the four reference encodings."""

    def test_spec(self):
        """Match all bytes from the assignment."""
        source = 'PUSH 823\nLOAD 662\nSTORE 697\nSHL 299'
        self.assertEqual(encode(parse(source)), bytes.fromhex(
            'E1 9B 01 19 4B 01 9F 5C 01 AE 95 00'))


class MachineTests(unittest.TestCase):
    """Check execution and memory."""

    def test_copy(self):
        """Copy three words to a new address."""
        from src.interpreter import Machine
        lines = []
        for i, value in enumerate([7, 11, 19]):
            lines += [f'PUSH {1024 + i*4}', f'PUSH {value}', 'STORE 0',
                      f'PUSH {2048 + i*4}', f'PUSH {1024 + i*4}',
                      'LOAD 0', 'STORE 0']
        vm = Machine(encode(parse('\n'.join(lines))))
        vm.run()
        self.assertEqual([vm.read(2048+i*4) for i in range(3)],
                         [7, 11, 19])

    def test_shift(self):
        """Shift first popped operand by second popped operand."""
        from src.interpreter import Machine
        vm = Machine(encode(parse('PUSH 1024\nPUSH 3\nPUSH 5\nSHL 0')))
        vm.run()
        self.assertEqual(vm.read(1024), 40)

    def test_vectors(self):
        """Check all nine results for each of three input pairs."""
        from pathlib import Path
        from src.interpreter import Machine
        for j in range(1, 4):
            source = Path(f'tests/vector{j}.asm').read_text()
            vm = Machine(encode(parse(source)))
            vm.run()
            expected = [(i+1)*j << ((i+j)%5) for i in range(9)]
            self.assertEqual([vm.read(1024+i*4) for i in range(9)], expected)
