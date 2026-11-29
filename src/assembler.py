"""Assembler for UVM variant 24."""
import argparse
from pathlib import Path

OPCODES = {'push': 97, 'load': 25, 'store': 31, 'shl': 46}
OPCODE_BITS = 7
OPERAND_BITS = 13
MAX_OPERAND = (1 << OPERAND_BITS) - 1
COMMAND_SIZE = 3


def parse(text):
    """Translate mnemonic lines into (A, B) tuples."""
    program = []
    for number, line in enumerate(text.splitlines(), 1):
        parts = line.split(';', 1)[0].lower().split()
        if not parts:
            continue
        try:
            name, operand = parts
            value = int(operand, 0)
            if not 0 <= value <= MAX_OPERAND:
                raise ValueError('operand outside 13-bit range')
            program.append((OPCODES[name], value))
        except (ValueError, KeyError) as exc:
            raise ValueError(f'Line {number}: {line}') from exc
    return program


def encode(command):
    """Pack a validated instruction into three little-endian bytes."""
    a, b = command
    if a not in OPCODES.values() or not 0 <= b <= MAX_OPERAND:
        raise ValueError("Invalid instruction fields")
    return (a | (b << OPCODE_BITS)).to_bytes(COMMAND_SIZE, "little")


def assemble(program):
    """Translate a sequence of instructions into machine code."""
    return b"".join(map(encode, program))


def main():
    """Run the assembler CLI."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--test', action='store_true')
    args = cli.parse_args()
    try:
        program = parse(args.source.read_text(encoding='utf-8'))
        args.output.write_bytes(assemble(program))
        print(f"Commands: {len(program)}")
        if args.test:
            for command in program:
                print(", ".join(f"0x{x:02X}" for x in encode(command)))
    except (OSError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == '__main__':
    main()
