# докстринг
"""Объединённая память команд и данных учебной виртуальной машины."""

import csv  # импорт csv
import io  # импорт io

from .errors import VMError  # импорт VMError из .errors

MEMORY_SIZE = 1 << 18  # константа MEMORY_SIZE
WORD_SIZE = 4  # константа WORD_SIZE
VALUE_LIMIT = 1 << (WORD_SIZE * 8)  # константа VALUE_LIMIT


class Memory:  # класс Memory
    """Байтовая память: команды и данные лежат в одном пространстве.

    Команда занимает пять байт, значение — четыре байта в порядке
    little-endian.
    """

    def __init__(self, size=MEMORY_SIZE):  # метод __init__
        # докстринг
        """Выделить память заданного размера, заполненную нулями."""
        self.size = size  # поле size
        self.data = bytearray(size)  # поле data

    def check(self, address, length=1):  # метод check
        # докстринг
        """Проверить, что диапазон адресов попадает в память."""
        if address < 0 or address + length > self.size:  # если address < 0 or…
            # ошибка VMError
            raise VMError(f"адрес {address} вне памяти (0..{self.size - 1})")

    def load(self, data, address=0):  # метод load
        """Загрузить блок байтов по заданному адресу."""  # докстринг
        self.check(address, len(data))  # вызов check
        self.data[address:address + len(data)] = data  # запись по индексу
        return address + len(data)  # вернуть address + len(data)

    def read_block(self, address, length):  # метод read_block
        """Прочитать блок байтов заданной длины."""  # докстринг
        self.check(address, length)  # вызов check
        # вернуть bytes(self.data[address:address + length])
        return bytes(self.data[address:address + length])

    # Значения хранятся словами по четыре байта: команда занимает
    # пять байт, поэтому команды и данные разложены по разным адресам.
    def read_word(self, address):  # метод read_word
        # докстринг
        """Прочитать значение: четыре байта little-endian."""
        block = self.read_block(address, WORD_SIZE)  # присваивание block
        return int.from_bytes(block, "little")  # вернуть int.from_bytes(block,…

    def write_word(self, address, value):  # метод write_word
        # докстринг
        """Записать значение: четыре байта little-endian."""
        if value < 0 or value >= VALUE_LIMIT:  # если value < 0 or value >= VAL…
            # ошибка VMError
            raise VMError(f"значение {value} не помещается в слово")
        self.check(address, WORD_SIZE)  # вызов check
        block = value.to_bytes(WORD_SIZE, "little")  # присваивание block
        self.data[address:address + WORD_SIZE] = block  # запись по индексу

    def dump(self, start, end):  # метод dump
        # докстринг
        """Вернуть дамп диапазона [start, end] по словам в формате CSV."""
        if start < 0 or end < start:  # если start < 0 or end < start
            # ошибка VMError
            raise VMError(f"некорректный диапазон дампа: {start}..{end}")
        if start % WORD_SIZE:  # если start % WORD_SIZE
            # ошибка VMError
            raise VMError(f"начало диапазона не кратно {WORD_SIZE}: {start}")
        self.check(start, end - start + 1)  # вызов check
        output = io.StringIO()  # присваивание output
        writer = csv.writer(output, lineterminator="\n")  # присваивание writer
        writer.writerow(["address", "value"])  # вызов writer
        # цикл: address in range(start, end - WORD_SIZE + 2, WO…
        for address in range(start, end - WORD_SIZE + 2, WORD_SIZE):
            # вызов writer
            writer.writerow([address, self.read_word(address)])
        return output.getvalue()  # вернуть output.getvalue()
