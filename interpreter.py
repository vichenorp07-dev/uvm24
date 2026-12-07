"""Интерпретатор с общей адресуемой памятью команд и данных."""
import argparse
import csv
from pathlib import Path
from assembler import COMMAND_SIZE, OPCODE_BITS, OPERAND_LIMIT, OPCODES

WORD_BITS = 32
WORD_MASK = (1 << WORD_BITS) - 1
OPCODE_MASK = (1 << OPCODE_BITS) - 1


def decode(raw):
    """Извлечь поля машинной команды."""
    word = int.from_bytes(raw, 'little')
    a, b = word & OPCODE_MASK, word >> OPCODE_BITS
    if len(raw) != COMMAND_SIZE or b >= OPERAND_LIMIT:
        raise ValueError('Некорректная команда')
    if a not in OPCODES.values():
        raise ValueError(f'Неизвестный код: {a}')
    return a, b


class Machine:
    """Разреженная общая память, стек и счетчик команд."""

    def __init__(self, binary):
        if len(binary) % COMMAND_SIZE:
            raise ValueError('Неполная команда')
        self.memory = dict(enumerate(binary))
        self.end = len(binary)
        self.stack = []

    def read(self, address):
        """Прочитать ячейку, по умолчанию ноль."""
        return self.memory.get(address, 0)

    def execute(self, a, b):
        """Выполнить одну команду."""
        if a == OPCODES['push']:
            self.stack.append(b)
        elif a == OPCODES['load']:
            self.stack.append(self.read(self.stack.pop() + b))
        elif a == OPCODES['store']:
            value = self.stack.pop()
            self.memory[self.stack.pop() + b] = value
        elif a == OPCODES['shl']:
            value = self.stack.pop()
            count = self.stack.pop()
            address = self.stack.pop() + b
            result = 0 if count >= WORD_BITS else value << count
            self.memory[address] = result & WORD_MASK
        else:
            raise ValueError('Неизвестная команда')

    def run(self):
        """Читать команды из общей памяти до конца программы."""
        for pc in range(0, self.end, COMMAND_SIZE):
            raw = bytes(self.read(pc + i) for i in range(COMMAND_SIZE))
            self.execute(*decode(raw))

    def dump(self, path, start, end):
        """Записать включительный диапазон адресов в CSV."""
        if not 0 <= start <= end:
            raise ValueError('Некорректный диапазон')
        with path.open('w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(('address', 'value'))
            for address in range(start, end + 1):
                writer.writerow((address, self.read(address)))


def main():
    """Запустить бинарную программу и сохранить дамп."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('binary', type=Path)
    cli.add_argument('dump', type=Path)
    cli.add_argument('start', type=int)
    cli.add_argument('end', type=int)
    args = cli.parse_args()
    machine = Machine(args.binary.read_bytes())
    machine.run()
    machine.dump(args.dump, args.start, args.end)


if __name__ == '__main__':
    main()
