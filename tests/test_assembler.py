"""Тесты кодирования команд по спецификации УВМ."""

import unittest

from src.assembler import decode, encode, encode_program, format_bytes
from src.errors import AsmError, VMError
from src.ir import Command
from src.report import format_fields


class EncodeTest(unittest.TestCase):
    """Проверка тестовых последовательностей из задания."""

    def test_load_const(self):
        """Загрузка константы 886 кодируется как в спецификации."""
        data = encode(Command("load_const", 886))
        self.assertEqual(data, bytes([0xA8, 0xDD, 0x00, 0x00, 0x00]))

    def test_load_mem(self):
        """Чтение памяти по адресу 676 совпадает с тестом."""
        data = encode(Command("load_mem", 676))
        self.assertEqual(data, bytes([0x06, 0xA9, 0x00, 0x00, 0x00]))

    def test_store_mem(self):
        """Запись со смещением 104 совпадает с тестом."""
        data = encode(Command("store_mem", 104))
        self.assertEqual(data, bytes([0x09, 0x1A, 0x00, 0x00, 0x00]))

    def test_pow(self):
        """Операция pow кодируется одним кодом A=62."""
        data = encode(Command("pow"))
        self.assertEqual(data, bytes([0x3E, 0x00, 0x00, 0x00, 0x00]))

    def test_operand_overflow(self):
        """Слишком большое поле B отвергается."""
        with self.assertRaises(AsmError):
            encode(Command("store_mem", 128))

    def test_decode_roundtrip(self):
        """Декодирование возвращает исходную команду."""
        command = Command("load_const", 12345)
        self.assertEqual(decode(encode(command)), command)

    def test_decode_bad_code(self):
        """Неизвестный код операции — ошибка исполнения."""
        with self.assertRaises(VMError):
            decode(bytes([0x01, 0, 0, 0, 0]))

    def test_decode_bad_length(self):
        """Команда неверной длины отвергается."""
        with self.assertRaises(VMError):
            decode(b"\x00\x00")


class FormatTest(unittest.TestCase):
    """Проверка печати байтов."""

    def test_format_bytes(self):
        """Байты печатаются по одной команде в строке."""
        data = encode_program([Command("pow"), Command("load_mem", 1)])
        lines = format_bytes(data).splitlines()
        self.assertEqual(lines[0], "0x3E, 0x00, 0x00, 0x00, 0x00")
        self.assertEqual(lines[1], "0x46, 0x00, 0x00, 0x00, 0x00")

    def test_format_fields(self):
        """Поля печатаются в виде A=..., B=..."""
        commands = [Command("load_const", 886), Command("pow")]
        lines = format_fields(commands).splitlines()
        self.assertEqual(lines[0], "01: A=40, B=886")
        self.assertEqual(lines[1], "02: A=62")


if __name__ == "__main__":
    unittest.main()
