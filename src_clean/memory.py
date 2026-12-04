"""Объединённая память команд и данных учебной виртуальной машины."""

import csv
import io

from .errors import VMError

MEMORY_SIZE = 1 << 18
WORD_SIZE = 4
VALUE_LIMIT = 1 << (WORD_SIZE * 8)


class Memory:
    """Байтовая память: команды и данные лежат в одном пространстве.

    Команда занимает пять байт, значение — четыре байта в порядке
    little-endian.
    """

    def __init__(self, size=MEMORY_SIZE):
        """Выделить память заданного размера, заполненную нулями."""
        self.size = size
        self.data = bytearray(size)

    def check(self, address, length=1):
        """Проверить, что диапазон адресов попадает в память."""
        if address < 0 or address + length > self.size:
            raise VMError(f"адрес {address} вне памяти (0..{self.size - 1})")

    def load(self, data, address=0):
        """Загрузить блок байтов по заданному адресу."""
        self.check(address, len(data))
        self.data[address:address + len(data)] = data
        return address + len(data)

    def read_block(self, address, length):
        """Прочитать блок байтов заданной длины."""
        self.check(address, length)
        return bytes(self.data[address:address + length])

    def read_word(self, address):
        """Прочитать значение: четыре байта little-endian."""
        block = self.read_block(address, WORD_SIZE)
        return int.from_bytes(block, "little")

    def write_word(self, address, value):
        """Записать значение: четыре байта little-endian."""
        if value < 0 or value >= VALUE_LIMIT:
            raise VMError(f"значение {value} не помещается в слово")
        self.check(address, WORD_SIZE)
        block = value.to_bytes(WORD_SIZE, "little")
        self.data[address:address + WORD_SIZE] = block

    def dump(self, start, end):
        """Вернуть дамп диапазона [start, end] по словам в формате CSV."""
        if start < 0 or end < start:
            raise VMError(f"некорректный диапазон дампа: {start}..{end}")
        if start % WORD_SIZE:
            raise VMError(f"начало диапазона не кратно {WORD_SIZE}: {start}")
        self.check(start, end - start + 1)
        output = io.StringIO()
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["address", "value"])
        for address in range(start, end - WORD_SIZE + 2, WORD_SIZE):
            writer.writerow([address, self.read_word(address)])
        return output.getvalue()
