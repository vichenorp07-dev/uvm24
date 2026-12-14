"""Stack machine with shared byte-addressed memory."""
import argparse
import csv
from pathlib import Path

WORD_BYTES = 4
COMMAND_BYTES = 3
MASK = (1 << 32) - 1


class Machine:
    """Execute instructions in shared code and data memory."""

    def __init__(self, code):
        self.memory = bytearray(code)
        self.code_size = len(code)
        self.stack = []

    def ensure(self, address, size):
        """Extend memory with zeros when necessary."""
        if address < 0:
            raise ValueError('Negative address')
        end = address + size
        if end > len(self.memory):
            self.memory.extend(bytes(end - len(self.memory)))

    def read(self, address):
        """Read a 32-bit unsigned word."""
        self.ensure(address, WORD_BYTES)
        data = self.memory[address:address + WORD_BYTES]
        return int.from_bytes(data, 'little')

    def write(self, address, value):
        """Write a 32-bit unsigned word."""
        self.ensure(address, WORD_BYTES)
        data = value.to_bytes(WORD_BYTES, 'little')
        self.memory[address:address + WORD_BYTES] = data

    def execute(self, opcode, operand):
        """Execute a single decoded instruction."""
        if opcode == 97:
            self.stack.append(operand)
        elif opcode == 25:
            self.stack.append(self.read(self.stack.pop() + operand))
        elif opcode == 31:
            value = self.stack.pop()
            self.write(self.stack.pop() + operand, value)
        elif opcode == 46:
            first = self.stack.pop()
            second = self.stack.pop()
            address = self.stack.pop() + operand
            value = (first << second) & MASK if second < 32 else 0
            self.write(address, value)
        else:
            raise ValueError(f'Unknown opcode {opcode}')

    def run(self):
        """Fetch, decode and execute until the program ends."""
        if self.code_size % COMMAND_BYTES:
            raise ValueError('Incomplete instruction')
        for pc in range(0, self.code_size, COMMAND_BYTES):
            word = int.from_bytes(self.memory[pc:pc+COMMAND_BYTES], 'little')
            self.execute(word & 127, (word >> 7) & 8191)


def main():
    """Execute binary and save a CSV word dump."""
    parser = argparse.ArgumentParser()
    parser.add_argument('binary', type=Path)
    parser.add_argument('dump', type=Path)
    parser.add_argument('start', type=int)
    parser.add_argument('end', type=int)
    args = parser.parse_args()
    machine = Machine(args.binary.read_bytes())
    machine.run()
    with args.dump.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['address', 'value'])
        for address in range(args.start, args.end + 1, WORD_BYTES):
            writer.writerow([address, machine.read(address)])


if __name__ == '__main__':
    main()
