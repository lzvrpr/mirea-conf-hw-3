"""Тесты кодирования команд по спецификации УВМ."""  # докстринг

import unittest  # импорт unittest

# импорт decode, encode, encode_program, format_bytes из src.assembler
from src.assembler import decode, encode, encode_program, format_bytes
from src.report import format_fields  # импорт format_fields из src.report
from src.errors import AsmError, VMError  # импорт AsmError, VMError из src.err…
from src.ir import Command  # импорт Command из src.ir


class EncodeTest(unittest.TestCase):  # класс EncodeTest
    # докстринг
    """Проверка тестовых последовательностей из задания."""

    def test_load_const(self):  # метод test_load_const
        # докстринг
        """Загрузка константы 886 кодируется как в спецификации."""
        data = encode(Command("load_const", 886))  # присваивание data
        # вызов assertEqual
        self.assertEqual(data, bytes([0xA8, 0xDD, 0x00, 0x00, 0x00]))

    def test_load_mem(self):  # метод test_load_mem
        # докстринг
        """Чтение памяти по адресу 676 совпадает с тестом."""
        data = encode(Command("load_mem", 676))  # присваивание data
        # вызов assertEqual
        self.assertEqual(data, bytes([0x06, 0xA9, 0x00, 0x00, 0x00]))

    def test_store_mem(self):  # метод test_store_mem
        # докстринг
        """Запись со смещением 104 совпадает с тестом."""
        data = encode(Command("store_mem", 104))  # присваивание data
        # вызов assertEqual
        self.assertEqual(data, bytes([0x09, 0x1A, 0x00, 0x00, 0x00]))

    def test_pow(self):  # метод test_pow
        """Операция pow кодируется одним кодом A=62."""  # докстринг
        data = encode(Command("pow"))  # присваивание data
        # вызов assertEqual
        self.assertEqual(data, bytes([0x3E, 0x00, 0x00, 0x00, 0x00]))

    def test_operand_overflow(self):  # метод test_operand_overflow
        """Слишком большое поле B отвергается."""  # докстринг
        with self.assertRaises(AsmError):  # контекст: self.assertRaises(AsmErr…
            encode(Command("store_mem", 128))  # вызов encode

    def test_decode_roundtrip(self):  # метод test_decode_roundtrip
        """Декодирование возвращает исходную команду."""  # докстринг
        command = Command("load_const", 12345)  # присваивание command
        # вызов assertEqual
        self.assertEqual(decode(encode(command)), command)

    def test_decode_bad_code(self):  # метод test_decode_bad_code
        # докстринг
        """Неизвестный код операции — ошибка исполнения."""
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            decode(bytes([0x01, 0, 0, 0, 0]))  # вызов decode

    def test_decode_bad_length(self):  # метод test_decode_bad_length
        """Команда неверной длины отвергается."""  # докстринг
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            decode(b"\x00\x00")  # вызов decode


class FormatTest(unittest.TestCase):  # класс FormatTest
    """Проверка печати байтов."""  # докстринг

    def test_format_bytes(self):  # метод test_format_bytes
        # докстринг
        """Байты печатаются по одной команде в строке."""
        # присваивание data
        data = encode_program([Command("pow"), Command("load_mem", 1)])
        lines = format_bytes(data).splitlines()  # присваивание lines
        # вызов assertEqual
        self.assertEqual(lines[0], "0x3E, 0x00, 0x00, 0x00, 0x00")
        # вызов assertEqual
        self.assertEqual(lines[1], "0x46, 0x00, 0x00, 0x00, 0x00")

    def test_format_fields(self):  # метод test_format_fields
        """Поля печатаются в виде A=..., B=..."""  # докстринг
        # присваивание commands
        commands = [Command("load_const", 886), Command("pow")]
        lines = format_fields(commands).splitlines()  # присваивание lines
        self.assertEqual(lines[0], "01: A=40, B=886")  # вызов assertEqual
        self.assertEqual(lines[1], "02: A=62")  # вызов assertEqual


if __name__ == "__main__":  # если __name__ == "__main__"
    unittest.main()  # вызов unittest
