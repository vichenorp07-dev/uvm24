import unittest
from pathlib import Path
from assembler import encode, parse
from interpreter import Machine


def run_example(name):
    source = Path(name + '.asm').read_text()
    machine = Machine(b''.join(map(encode, parse(source))))
    machine.run()
    return machine


class MachineTest(unittest.TestCase):
    def test_copy(self):
        machine = run_example('copy')
        self.assertEqual([machine.read(i) for i in range(2000, 2003)],
                         [12, 34, 56])
        self.assertEqual(machine.stack, [])

    def test_alu(self):
        machine = run_example('alu')
        self.assertEqual(machine.read(1002), 40)
        self.assertEqual(machine.stack, [])

    def test_vectors(self):
        expected = ([1, 4, 12, 32, 80, 192, 448, 1024, 2304],
                    [0, 2, 8, 32, 128, 512, 2048, 8192, 32768],
                    [2147483648, 0, 2, 6, 16, 40, 96, 224, 512])
        for index, vector in enumerate(expected, 1):
            machine = run_example(f'vector{index}')
            self.assertEqual([machine.read(i) for i in range(1000, 1009)],
                             vector)
            self.assertEqual(machine.stack, [])
