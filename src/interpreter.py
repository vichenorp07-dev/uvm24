"""Stack-based interpreter with unified word-addressed memory."""
import argparse
import csv
from pathlib import Path
from src.assembler import COMMAND_SIZE, MAX_OPERAND, OPCODE_BITS, OPCODES

OPCODE_MASK = (1 << OPCODE_BITS) - 1
INSTRUCTION_BITS = OPCODE_BITS + 13
DATA_BITS = 32
DATA_MASK = (1 << DATA_BITS) - 1


def decode(word):
    """Decode a machine word into its opcode and operand."""
    if not 0 <= word < (1 << INSTRUCTION_BITS):
        raise ValueError('Invalid instruction word')
    a, b = word & OPCODE_MASK, (word >> OPCODE_BITS) & MAX_OPERAND
    if a not in OPCODES.values():
        raise ValueError(f'Unknown opcode: {a}')
    return a, b


class Machine:
    """Store code and data in one sparse word-addressed memory."""

    def __init__(self, binary):
        """Load instructions at addresses starting with zero."""
        if len(binary) % COMMAND_SIZE:
            raise ValueError('Incomplete instruction')
        self.memory = {
            i // COMMAND_SIZE: int.from_bytes(binary[i:i+COMMAND_SIZE],
                                               'little')
            for i in range(0, len(binary), COMMAND_SIZE)
        }
        self.program_size = len(self.memory)
        self.stack = []
        self.pc = 0

    def pop(self):
        """Remove the top element, rejecting stack underflow."""
        if not self.stack:
            raise ValueError('Stack underflow')
        return self.stack.pop()

    def read(self, address):
        """Read a word; uninitialized addresses contain zero."""
        return self.memory.get(address, 0)

    def execute(self, a, b):
        """Execute one decoded instruction."""
        if a == OPCODES['push']:
            self.stack.append(b)
        elif a == OPCODES['load']:
            self.stack.append(self.read(self.pop() + b))
        elif a == OPCODES['store']:
            value = self.pop()
            self.memory[self.pop() + b] = value
        elif a == OPCODES['shl']:
            value = self.pop()
            count = self.pop()
            address = self.pop() + b
            self.memory[address] = (
                (value << count) & DATA_MASK if count < DATA_BITS else 0
            )
        else:
            raise ValueError(f'Unknown opcode: {a}')

    def run(self):
        """Fetch, decode and execute until the loaded program ends."""
        while self.pc < self.program_size:
            command = decode(self.read(self.pc))
            self.pc += 1
            self.execute(*command)

    def dump(self, path, start, end):
        """Write an inclusive address range as CSV."""
        if not 0 <= start <= end:
            raise ValueError('Invalid memory range')
        with path.open('w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(('address', 'value'))
            for address in range(start, end + 1):
                writer.writerow((address, self.read(address)))


def main():
    """Run the interpreter CLI and save a memory dump."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('binary', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('start', type=int)
    cli.add_argument('end', type=int)
    args = cli.parse_args()
    try:
        machine = Machine(args.binary.read_bytes())
        machine.run()
        machine.dump(args.output, args.start, args.end)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == '__main__':
    main()
