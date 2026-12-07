"""Assembler for UVM variant 24."""
import argparse
from pathlib import Path

OPCODES = {'PUSH': 97, 'LOAD': 25, 'STORE': 31, 'SHL': 46}
FIELD_LIMIT = 1 << 13


def parse(source):
    """Convert mnemonic lines to pairs of fields A and B."""
    result = []
    for number, line in enumerate(source.splitlines(), 1):
        parts = line.split(';', 1)[0].split()
        if not parts:
            continue
        if len(parts) != 2 or parts[0].upper() not in OPCODES:
            raise ValueError(f'Invalid instruction on line {number}')
        value = int(parts[1], 0)
        if not 0 <= value < FIELD_LIMIT:
            raise ValueError(f'Invalid operand on line {number}')
        result.append((OPCODES[parts[0].upper()], value))
    return result


def encode(fields):
    """Pack fields into three little-endian bytes."""
    return b"".join((a | (b << 7)).to_bytes(3, "little")
                    for a, b in fields)


def main():
    """Read source and print intermediate fields in test mode."""
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    fields = parse(args.source.read_text())
    data = encode(fields)
    args.output.write_bytes(data)
    print(f"Commands: {len(fields)}")
    if args.test:
        for i in range(0, len(data), 3):
            print(", ".join(f"0x{x:02X}" for x in data[i:i+3]))


if __name__ == '__main__':
    main()
