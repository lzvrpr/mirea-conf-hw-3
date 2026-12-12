"""Тесты памяти и интерпретатора."""

import unittest

from src.assembler import encode_program
from src.errors import VMError
from src.ir import Command
from src.memory import Memory
from src.vm import VirtualMachine


def build_memory(commands):
    """Загрузить команды в память и вернуть её же."""
    memory = Memory(1024)
    end = memory.load(encode_program(commands))
    return memory, end


class MemoryTest(unittest.TestCase):
    """Проверка модели памяти."""

    def test_word_roundtrip(self):
        """Значение читается обратно тем же числом."""
        memory = Memory(64)
        memory.write_word(10, 123456)
        self.assertEqual(memory.read_word(10), 123456)

    def test_little_endian(self):
        """Слово хранится в порядке little-endian."""
        memory = Memory(64)
        memory.write_word(0, 0x01020304)
        self.assertEqual(memory.read_block(0, 4), b"\x04\x03\x02\x01")

    def test_out_of_bounds(self):
        """Выход за границу памяти — ошибка."""
        memory = Memory(16)
        with self.assertRaises(VMError):
            memory.read_word(14)

    def test_negative_address(self):
        """Отрицательный адрес отвергается."""
        memory = Memory(16)
        with self.assertRaises(VMError):
            memory.write_word(-4, 1)

    def test_value_too_big(self):
        """Значение сверх слова не пишется."""
        memory = Memory(16)
        with self.assertRaises(VMError):
            memory.write_word(0, 1 << 32)

    def test_dump_csv(self):
        """Дамп содержит заголовок и строки слов."""
        memory = Memory(16)
        memory.write_word(0, 1)
        lines = memory.dump(0, 7).splitlines()
        self.assertEqual(lines[0], "address,value")
        self.assertEqual(lines[1], "0,1")
        self.assertEqual(len(lines), 3)

    def test_dump_bad_range(self):
        """Некорректный диапазон дампа отвергается."""
        memory = Memory(16)
        with self.assertRaises(VMError):
            memory.dump(8, 2)

    def test_dump_misaligned(self):
        """Невыровненное начало дампа отвергается."""
        memory = Memory(16)
        with self.assertRaises(VMError):
            memory.dump(2, 7)


class VirtualMachineTest(unittest.TestCase):
    """Проверка исполнения команд."""

    def run_commands(self, commands):
        """Исполнить команды и вернуть память."""
        memory, end = build_memory(commands)
        VirtualMachine(memory, end=end).run()
        return memory

    def test_load_const(self):
        """Константа попадает на стек."""
        memory, end = build_memory([Command("load_const", 42)])
        machine = VirtualMachine(memory, end=end)
        machine.run()
        self.assertEqual(machine.stack, [42])

    def test_load_mem(self):
        """Чтение памяти даёт значение из ячейки."""
        memory, end = build_memory([Command("load_mem", 100)])
        memory.write_word(100, 77)
        machine = VirtualMachine(memory, end=end)
        machine.run()
        self.assertEqual(machine.stack, [77])

    def test_store(self):
        """Запись кладёт значение по адресу со стека."""
        commands = [
            Command("load_const", 8),
            Command("load_const", 555),
            Command("store_mem", 0),
        ]
        memory = self.run_commands(commands)
        self.assertEqual(memory.read_word(8), 555)

    def test_store_with_offset(self):
        """Смещение прибавляется к адресу со стека."""
        commands = [
            Command("load_const", 8),
            Command("load_const", 5),
            Command("store_mem", 4),
        ]
        memory = self.run_commands(commands)
        self.assertEqual(memory.read_word(12), 5)

    def test_pow(self):
        """Операция pow возводит основание в степень по адресу со стека."""
        commands = [
            Command("load_const", 20),
            Command("load_const", 3),
            Command("load_const", 2),
            Command("pow"),
        ]
        memory = self.run_commands(commands)
        self.assertEqual(memory.read_word(20), 8)

    def test_empty_stack(self):
        """Снятие с пустого стека — ошибка."""
        memory, end = build_memory([Command("store_mem", 0)])
        with self.assertRaises(VMError):
            VirtualMachine(memory, end=end).run()

    def test_pow_overflow(self):
        """Слишком большая степень не помещается в слово."""
        machine = VirtualMachine(Memory(16), end=0)
        with self.assertRaises(VMError):
            machine.power(10, 40)

    def test_step_limit(self):
        """Лимит шагов останавливает зацикленную программу."""
        memory, end = build_memory([Command("load_const", 1)] * 4)
        machine = VirtualMachine(memory, end=end, max_steps=2)
        with self.assertRaises(VMError):
            machine.run()


if __name__ == "__main__":
    unittest.main()
