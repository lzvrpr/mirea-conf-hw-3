"""Объединённая память команд и данных учебной виртуальной машины.

Память этапа интерпретации: main.py грузит в неё байты и сохраняет дамп, vm.py
читает и пишет слова через её методы.
"""

import csv
import io

from .errors import VMError

MEMORY_SIZE = 1 << 18
WORD_SIZE = 4
VALUE_LIMIT = 1 << (WORD_SIZE * 8)


class Memory:
    """Байтовая память: команды и данные лежат в одном пространстве.

    Зачем нужна: УВМ фон Неймана — команды и числа адресуются одинаково,
    отдельная память данных не нужна.

    Состоит из: size — граница адресов, data — bytearray этого размера,
    изначально нулевой. Команда занимает пять байт, слово — четыре.

    Используют: vm.py для read_word и write_word, main.py для load и dump.
    """

    def __init__(self, size=MEMORY_SIZE):
        """Выделить память заданного размера, заполненную нулями.

        Зачем нужна: размер — параметр, чтобы тесты могли взять
        маленькую память и быстро упереться в границу.

        Как работает: сохраняет size и создаёт bytearray(size) — сразу
        нули.

        Границы: size по умолчанию MEMORY_SIZE; отрицательный размер
        bytearray не примет.
        """
        self.size = size
        self.data = bytearray(size)

    def check(self, address, length=1):
        """Проверить, что диапазон адресов попадает в память.

        Зачем нужна: любое чтение и запись идут через одну проверку,
        чтобы не ловить IndexError и не портить память за границей.

        Как работает: адрес не отрицателен и address + length не больше
        size.

        Бросает: VMError с адресом и допустимым диапазоном.

        Границы: проверка рассчитана на неотрицательный length; так его
        и передают вызывающие.
        """
        if address < 0 or address + length > self.size:
            raise VMError(f"адрес {address} вне памяти (0..{self.size - 1})")

    def load(self, data, address=0):
        """Загрузить блок байтов по заданному адресу.

        Зачем нужна: main.py кладёт двоичный файл в память до первого
        шага машины.

        Как работает: check(address, len(data)), затем байты ложатся в
        срез подряд.

        Возвращает: адрес сразу за блоком — удобно для границы end.

        Бросает: VMError, если блок не помещается в память.
        """
        self.check(address, len(data))
        self.data[address:address + len(data)] = data
        return address + len(data)

    def read_block(self, address, length):
        """Прочитать блок байтов заданной длины.

        Зачем нужна: vm.step выбирает пять байт команды именно так.

        Как работает: check, затем копия среза в bytes.

        Возвращает: bytes длиной length.

        Бросает: VMError, если диапазон выходит за память.

        Границы: наружу отдаётся копия, менять память через неё нельзя.
        """
        self.check(address, length)
        return bytes(self.data[address:address + length])

    def read_word(self, address):
        """Прочитать значение: четыре байта little-endian.

        Зачем нужна: vm.py работает со словами, а память байтовая.

        Как работает: read_block на WORD_SIZE и int.from_bytes.

        Возвращает: беззнаковое целое от 0 до VALUE_LIMIT - 1.

        Бросает: VMError из read_block на адресе вне памяти.

        Границы: выравнивание адреса не проверяется.
        """
        block = self.read_block(address, WORD_SIZE)
        return int.from_bytes(block, "little")

    def write_word(self, address, value):
        """Записать значение: четыре байта little-endian.

        Зачем нужна: единственная точка записи данных; порядок проверок
        здесь важен для сообщений.

        Как работает: сначала величина — 0 <= value < VALUE_LIMIT,
        потом check(address, WORD_SIZE), затем to_bytes и запись среза.

        Бросает: VMError на значении вне слова или адресе вне памяти;
        сообщение о значении приходит раньше, чем об адресе.

        Границы: отрицательные числа не поддерживаются — слово
        беззнаковое.
        """
        if value < 0 or value >= VALUE_LIMIT:
            raise VMError(f"значение {value} не помещается в слово")
        self.check(address, WORD_SIZE)
        block = value.to_bytes(WORD_SIZE, "little")
        self.data[address:address + WORD_SIZE] = block

    def dump(self, start, end):
        """Вернуть дамп диапазона [start, end] по словам в формате CSV.

        Зачем нужна: main.py сохраняет срез памяти после прогона, чтобы
        результат можно было проверить таблицей.

        Как работает: проверки start/end и кратности start размеру
        слова, затем csv.writer с шапкой address,value и шаг по
        WORD_SIZE.

        Возвращает: текст CSV; строки разделены переводом строки без
        CR.

        Бросает: VMError на отрицательном start, end < start, start не
        кратном WORD_SIZE и на диапазоне вне памяти.

        Границы: слово попадает в дамп, только если целиком лежит между
        start и end; иначе остаётся одна шапка.
        """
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
