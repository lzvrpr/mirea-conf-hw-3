"""Тесты точки входа: сборка и исполнение программ."""  # докстринг

import contextlib  # импорт contextlib
import io  # импорт io
import os  # импорт os
import tempfile  # импорт tempfile
import unittest  # импорт unittest

import main  # импорт main


class MainTest(unittest.TestCase):  # класс MainTest
    """Проверка сборки и исполнения через main."""  # докстринг

    def setUp(self):  # метод setUp
        """Создать временный каталог и программу."""  # докстринг
        self.dir = tempfile.TemporaryDirectory()  # поле dir
        # поле asm
        self.asm = os.path.join(self.dir.name, "prog.asm")
        # поле bin
        self.bin = os.path.join(self.dir.name, "prog.bin")
        # поле dump
        self.dump = os.path.join(self.dir.name, "dump.csv")

    def tearDown(self):  # метод tearDown
        """Удалить временный каталог."""  # докстринг
        self.dir.cleanup()  # обращение к self

    def write(self, text):  # метод write
        """Записать текст программы на диск."""  # докстринг
        # контекст: open(self.asm, "w", encoding="utf-8") as target
        with open(self.asm, "w", encoding="utf-8") as target:
            target.write(text)  # вызов target

    def call(self, argv):  # метод call
        # докстринг
        """Вызвать main, подавив вывод, и вернуть код и текст."""
        output = io.StringIO()  # присваивание output
        with contextlib.redirect_stdout(output):  # контекст: contextlib.redire…
            # контекст: contextlib.redirect_stderr(io.StringIO())
            with contextlib.redirect_stderr(io.StringIO()):
                code = main.main(argv)  # присваивание code
        return code, output.getvalue()  # вернуть code, output.getvalue()

    def test_assemble_and_run(self):  # метод test_assemble_and_run
        # докстринг
        """Программа собирается и записывает значение в память."""
        self.write("mem[100] = 42;\n")  # вызов write
        code, _ = self.call(  # выражение
            # выражение
            ["asm", "--input", self.asm, "--output", self.bin]
        )  # конец
        self.assertEqual(code, 0)  # вызов assertEqual
        self.assertTrue(os.path.getsize(self.bin) > 0)  # вызов assertTrue
        code, output = self.call(  # выражение
            [  # начало
                "run",  # элемент
                "--input",  # элемент
                self.bin,  # обращение к self
                "--dump",  # элемент
                self.dump,  # дамп памяти
                "--start",  # элемент
                "100",  # элемент
                "--end",  # элемент
                "103",  # элемент
            ]  # конец
        )  # конец
        self.assertEqual(code, 0)  # вызов assertEqual
        self.assertIn("выполнено команд", output)  # вызов assertIn
        # контекст: open(self.dump, encoding="utf-8") as source
        with open(self.dump, encoding="utf-8") as source:
            self.assertIn("100,42", source.read())  # вызов assertIn

    def test_test_mode_prints_bytes(self):  # метод test_test_mode_prints_bytes
        """Режим тестирования печатает поля и байты."""  # докстринг
        self.write("886;\n")  # вызов write
        code, output = self.call(  # выражение
            # выражение
            ["asm", "--input", self.asm, "--output", self.bin, "--test"]
        )  # конец
        self.assertEqual(code, 0)  # вызов assertEqual
        self.assertIn("A=40, B=886", output)  # вызов assertIn
        self.assertIn("0xA8, 0xDD", output)  # вызов assertIn

    def test_broken_file(self):  # метод test_broken_file
        """Файл не кратный размеру команды — код 3."""  # докстринг
        with open(self.bin, "wb") as target:  # контекст: open(self.bin, "wb")…
            target.write(b"abcdefg")  # вызов target
        code, _ = self.call(  # выражение
            [  # начало
                "run",  # элемент
                "--input",  # элемент
                self.bin,  # обращение к self
                "--dump",  # элемент
                self.dump,  # дамп памяти
                "--start",  # элемент
                "0",  # элемент
                "--end",  # элемент
                "3",  # элемент
            ]  # конец
        )  # конец
        self.assertEqual(code, 3)  # вызов assertEqual

    def test_syntax_error(self):  # метод test_syntax_error
        """Синтаксическая ошибка даёт код 3."""  # докстринг
        self.write("mem[;\n")  # вызов write
        code, _ = self.call(  # выражение
            # выражение
            ["asm", "--input", self.asm, "--output", self.bin]
        )  # конец
        self.assertEqual(code, 3)  # вызов assertEqual

    def test_missing_file(self):  # метод test_missing_file
        """Несуществующий файл — код 2."""  # докстринг
        code, _ = self.call(  # выражение
            # выражение
            ["asm", "--input", "nope.asm", "--output", self.bin]
        )  # конец
        self.assertEqual(code, 2)  # вызов assertEqual

    def test_pow_program(self):  # метод test_pow_program
        # докстринг
        """Программа с pow записывает степень в память."""
        self.write("mem[200] = pow(3, 4);\n")  # вызов write
        # вызов call
        self.call(["asm", "--input", self.asm, "--output", self.bin])
        code, _ = self.call(  # выражение
            [  # начало
                "run",  # элемент
                "--input",  # элемент
                self.bin,  # обращение к self
                "--dump",  # элемент
                self.dump,  # дамп памяти
                "--start",  # элемент
                "200",  # элемент
                "--end",  # элемент
                "203",  # элемент
            ]  # конец
        )  # конец
        self.assertEqual(code, 0)  # вызов assertEqual
        # контекст: open(self.dump, encoding="utf-8") as source
        with open(self.dump, encoding="utf-8") as source:
            values = source.read().splitlines()[1:]  # присваивание values
        self.assertEqual(values, ["200,81"])  # вызов assertEqual


if __name__ == "__main__":  # если __name__ == "__main__"
    unittest.main()  # вызов unittest
