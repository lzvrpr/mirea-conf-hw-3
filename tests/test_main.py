"""Тесты точки входа: сборка и исполнение программ."""

import contextlib
import io
import os
import shutil
import tempfile
import unittest

import main


class MainTest(unittest.TestCase):
    """Проверка сборки и исполнения через main."""

    def setUp(self):
        """Создать временный каталог и программу."""
        self.dir = tempfile.mkdtemp()
        self.asm = os.path.join(self.dir, "prog.asm")
        self.bin = os.path.join(self.dir, "prog.bin")
        self.dump = os.path.join(self.dir, "dump.csv")

    def tearDown(self):
        """Удалить временный каталог."""
        shutil.rmtree(self.dir)

    def write(self, text):
        """Записать текст программы на диск."""
        with open(self.asm, "w", encoding="utf-8") as target:
            target.write(text)

    def call(self, argv):
        """Вызвать main, подавив вывод, и вернуть код и текст."""
        output = io.StringIO()
        with (
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            code = main.main(argv)
        return code, output.getvalue()

    def test_assemble_and_run(self):
        """Программа собирается и записывает значение в память."""
        self.write("mem[100] = 42;\n")
        code, _ = self.call(
            ["asm", "--input", self.asm, "--output", self.bin]
        )
        self.assertEqual(code, 0)
        self.assertTrue(os.path.getsize(self.bin) > 0)
        code, output = self.call(
            [
                "run",
                "--input",
                self.bin,
                "--dump",
                self.dump,
                "--start",
                "100",
                "--end",
                "103",
            ]
        )
        self.assertEqual(code, 0)
        self.assertIn("выполнено команд", output)
        with open(self.dump, encoding="utf-8") as source:
            self.assertIn("100,42", source.read())

    def test_test_mode_prints_bytes(self):
        """Режим тестирования печатает поля и байты."""
        self.write("886;\n")
        code, output = self.call(
            ["asm", "--input", self.asm, "--output", self.bin, "--test"]
        )
        self.assertEqual(code, 0)
        self.assertIn("A=40, B=886", output)
        self.assertIn("0xA8, 0xDD", output)

    def test_broken_file(self):
        """Файл не кратный размеру команды — код 3."""
        with open(self.bin, "wb") as target:
            target.write(b"abcdefg")
        code, _ = self.call(
            [
                "run",
                "--input",
                self.bin,
                "--dump",
                self.dump,
                "--start",
                "0",
                "--end",
                "3",
            ]
        )
        self.assertEqual(code, 3)

    def test_syntax_error(self):
        """Синтаксическая ошибка даёт код 3."""
        self.write("mem[;\n")
        code, _ = self.call(
            ["asm", "--input", self.asm, "--output", self.bin]
        )
        self.assertEqual(code, 3)

    def test_missing_file(self):
        """Несуществующий файл — код 2."""
        code, _ = self.call(
            ["asm", "--input", "nope.asm", "--output", self.bin]
        )
        self.assertEqual(code, 2)

    def test_pow_program(self):
        """Программа с pow записывает степень в память."""
        self.write("mem[200] = pow(3, 4);\n")
        self.call(["asm", "--input", self.asm, "--output", self.bin])
        code, _ = self.call(
            [
                "run",
                "--input",
                self.bin,
                "--dump",
                self.dump,
                "--start",
                "200",
                "--end",
                "203",
            ]
        )
        self.assertEqual(code, 0)
        with open(self.dump, encoding="utf-8") as source:
            values = source.read().splitlines()[1:]
        self.assertEqual(values, ["200,81"])


if __name__ == "__main__":
    unittest.main()
