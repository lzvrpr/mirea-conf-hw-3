"""Тесты разбора параметров командной строки."""  # докстринг

import os  # импорт os
import tempfile  # импорт tempfile
import unittest  # импорт unittest

from src.config import parse_args  # импорт parse_args из src.config


class ConfigTest(unittest.TestCase):  # класс ConfigTest
    """Проверка параметров команд."""  # докстринг

    def setUp(self):  # метод setUp
        """Создать временный файл программы."""  # докстринг
        self.dir = tempfile.TemporaryDirectory()  # поле dir
        # поле source
        self.source = os.path.join(self.dir.name, "prog.asm")
        # контекст: open(self.source, "w", encoding="utf-8") as tar…
        with open(self.source, "w", encoding="utf-8") as target:
            target.write("5;\n")  # вызов target

    def tearDown(self):  # метод tearDown
        """Удалить временный каталог."""  # докстринг
        self.dir.cleanup()  # обращение к self

    def test_asm_arguments(self):  # метод test_asm_arguments
        """Параметры сборки сохраняются в Config."""  # докстринг
        output = os.path.join(self.dir.name, "prog.bin")  # присваивание output
        config = parse_args(  # присваивание config
            # выражение
            ["asm", "--input", self.source, "--output", output, "--test"]
        )  # конец
        self.assertEqual(config.mode, "asm")  # вызов assertEqual
        self.assertTrue(config.test)  # вызов assertTrue
        self.assertEqual(config.output, output)  # вызов assertEqual

    def test_missing_input(self):  # метод test_missing_input
        # докстринг
        """Отсутствующий входной файл — ошибка параметров."""
        output = os.path.join(self.dir.name, "prog.bin")  # присваивание output
        with self.assertRaises(ValueError):  # контекст: self.assertRaises(Valu…
            # выражение
            parse_args(["asm", "--input", "nope.asm", "--output", output])

    def test_missing_output_directory(self):  # метод test_missing_output_direc…
        # докстринг
        """Несуществующий каталог результата — ошибка."""
        with self.assertRaises(ValueError):  # контекст: self.assertRaises(Valu…
            parse_args(  # вызов parse_args
                # выражение
                ["asm", "--input", self.source, "--output", "/no/dir/x.bin"]
            )  # конец


if __name__ == "__main__":  # если __name__ == "__main__"
    unittest.main()  # вызов unittest
