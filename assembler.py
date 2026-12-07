"""Ассемблер стековой УВМ."""
import argparse
from pathlib import Path

OPCODES = {'push': 97, 'load': 25, 'store': 31, 'shl': 46}
COMMAND_SIZE = 3
OPCODE_BITS = 7
OPERAND_LIMIT = 1 << 13


def parse(source):
    """Преобразовать текст в список пар (A, B)."""
    result = []
    for number, line in enumerate(source.splitlines(), 1):
        parts = line.split(';', 1)[0].split()
        if not parts:
            continue
        try:
            name, operand = parts
            value = int(operand, 0)
            if not 0 <= value < OPERAND_LIMIT:
                raise ValueError('operand out of range')
            result.append((OPCODES[name.lower()], value))
        except (ValueError, KeyError) as error:
            raise ValueError(f'Строка {number}: {line}') from error
    return result


def encode(command):
    """Упаковать поля в три байта little-endian."""
    a, b = command
    return (a | (b << OPCODE_BITS)).to_bytes(COMMAND_SIZE, "little")


def main():
    """Обработать аргументы CLI."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--test', action='store_true')
    args = cli.parse_args()
    commands = parse(args.source.read_text(encoding='utf-8'))
    args.output.write_bytes(b"".join(map(encode, commands)))
    print(f"Команд: {len(commands)}")
    if args.test:
        for command in commands:
            print(", ".join(f"0x{x:02X}" for x in encode(command)))


if __name__ == '__main__':
    main()
