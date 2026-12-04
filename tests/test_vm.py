"""Тесты памяти и интерпретатора."""  # докстринг

import unittest  # импорт unittest

from src.assembler import encode_program  # импорт encode_program из src.assemb…
from src.errors import VMError  # импорт VMError из src.errors
from src.ir import Command  # импорт Command из src.ir
from src.memory import Memory  # импорт Memory из src.memory
from src.vm import VirtualMachine  # импорт VirtualMachine из src.vm


def build_memory(commands):  # функция build_memory
    """Загрузить команды в память и вернуть её же."""  # докстринг
    memory = Memory(1024)  # присваивание memory
    end = memory.load(encode_program(commands))  # присваивание end
    return memory, end  # вернуть memory, end


class MemoryTest(unittest.TestCase):  # класс MemoryTest
    """Проверка модели памяти."""  # докстринг

    def test_word_roundtrip(self):  # метод test_word_roundtrip
        """Значение читается обратно тем же числом."""  # докстринг
        memory = Memory(64)  # присваивание memory
        memory.write_word(10, 123456)  # вызов memory
        self.assertEqual(memory.read_word(10), 123456)  # вызов assertEqual

    def test_little_endian(self):  # метод test_little_endian
        """Слово хранится в порядке little-endian."""  # докстринг
        memory = Memory(64)  # присваивание memory
        memory.write_word(0, 0x01020304)  # вызов memory
        # вызов assertEqual
        self.assertEqual(memory.read_block(0, 4), b"\x04\x03\x02\x01")

    def test_out_of_bounds(self):  # метод test_out_of_bounds
        """Выход за границу памяти — ошибка."""  # докстринг
        memory = Memory(16)  # присваивание memory
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            memory.read_word(14)  # вызов memory

    def test_negative_address(self):  # метод test_negative_address
        """Отрицательный адрес отвергается."""  # докстринг
        memory = Memory(16)  # присваивание memory
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            memory.write_word(-4, 1)  # вызов memory

    def test_value_too_big(self):  # метод test_value_too_big
        """Значение сверх слова не пишется."""  # докстринг
        memory = Memory(16)  # присваивание memory
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            memory.write_word(0, 1 << 32)  # вызов memory

    def test_dump_csv(self):  # метод test_dump_csv
        """Дамп содержит заголовок и строки слов."""  # докстринг
        memory = Memory(16)  # присваивание memory
        memory.write_word(0, 1)  # вызов memory
        lines = memory.dump(0, 7).splitlines()  # присваивание lines
        self.assertEqual(lines[0], "address,value")  # вызов assertEqual
        self.assertEqual(lines[1], "0,1")  # вызов assertEqual
        self.assertEqual(len(lines), 3)  # вызов assertEqual

    def test_dump_bad_range(self):  # метод test_dump_bad_range
        """Некорректный диапазон дампа отвергается."""  # докстринг
        memory = Memory(16)  # присваивание memory
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            memory.dump(8, 2)  # вызов memory

    def test_dump_misaligned(self):  # метод test_dump_misaligned
        """Невыровненное начало дампа отвергается."""  # докстринг
        memory = Memory(16)  # присваивание memory
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            memory.dump(2, 7)  # вызов memory


class VirtualMachineTest(unittest.TestCase):  # класс VirtualMachineTest
    """Проверка исполнения команд."""  # докстринг

    def run_commands(self, commands):  # метод run_commands
        """Исполнить команды и вернуть память."""  # докстринг
        memory, end = build_memory(commands)  # аргумент
        VirtualMachine(memory, end=end).run()  # вызов VirtualMachine
        return memory  # вернуть memory

    def test_load_const(self):  # метод test_load_const
        """Константа попадает на стек."""  # докстринг
        # выражение
        memory, end = build_memory([Command("load_const", 42)])
        machine = VirtualMachine(memory, end=end)  # присваивание machine
        machine.run()  # вызов machine
        self.assertEqual(machine.stack, [42])  # вызов assertEqual

    def test_load_mem(self):  # метод test_load_mem
        """Чтение памяти даёт значение из ячейки."""  # докстринг
        # выражение
        memory, end = build_memory([Command("load_mem", 100)])
        memory.write_word(100, 77)  # вызов memory
        machine = VirtualMachine(memory, end=end)  # присваивание machine
        machine.run()  # вызов machine
        self.assertEqual(machine.stack, [77])  # вызов assertEqual

    def test_store(self):  # метод test_store
        """Запись кладёт значение по адресу со стека."""  # докстринг
        commands = [  # присваивание commands
            Command("load_const", 8),  # вызов Command
            Command("load_const", 555),  # вызов Command
            Command("store_mem", 0),  # вызов Command
        ]  # конец
        memory = self.run_commands(commands)  # присваивание memory
        self.assertEqual(memory.read_word(8), 555)  # вызов assertEqual

    def test_store_with_offset(self):  # метод test_store_with_offset
        """Смещение прибавляется к адресу со стека."""  # докстринг
        commands = [  # присваивание commands
            Command("load_const", 8),  # вызов Command
            Command("load_const", 5),  # вызов Command
            Command("store_mem", 4),  # вызов Command
        ]  # конец
        memory = self.run_commands(commands)  # присваивание memory
        self.assertEqual(memory.read_word(12), 5)  # вызов assertEqual

    def test_pow(self):  # метод test_pow
        # докстринг
        """pow возводит основание в степень по адресу со стека."""
        commands = [  # присваивание commands
            Command("load_const", 20),  # вызов Command
            Command("load_const", 3),  # вызов Command
            Command("load_const", 2),  # вызов Command
            Command("pow"),  # вызов Command
        ]  # конец
        memory = self.run_commands(commands)  # присваивание memory
        self.assertEqual(memory.read_word(20), 8)  # вызов assertEqual

    def test_empty_stack(self):  # метод test_empty_stack
        """Снятие с пустого стека — ошибка."""  # докстринг
        # выражение
        memory, end = build_memory([Command("store_mem", 0)])
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            VirtualMachine(memory, end=end).run()  # вызов VirtualMachine

    def test_pow_overflow(self):  # метод test_pow_overflow
        # докстринг
        """Слишком большая степень не помещается в слово."""
        machine = VirtualMachine(Memory(16), end=0)  # присваивание machine
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            machine.power(10, 40)  # вызов machine

    def test_step_limit(self):  # метод test_step_limit
        # докстринг
        """Лимит шагов останавливает зацикленную программу."""
        # выражение
        memory, end = build_memory([Command("load_const", 1)] * 4)
        # присваивание machine
        machine = VirtualMachine(memory, end=end, max_steps=2)
        with self.assertRaises(VMError):  # контекст: self.assertRaises(VMError)
            machine.run()  # вызов machine


if __name__ == "__main__":  # если __name__ == "__main__"
    unittest.main()  # вызов unittest
