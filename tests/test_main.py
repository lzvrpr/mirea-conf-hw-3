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


if __name__ == "__main__":  # если __name__ == "__main__"
    unittest.main()  # вызов unittest
