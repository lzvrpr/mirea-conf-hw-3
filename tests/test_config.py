"""Тесты разбора параметров командной строки."""

import os
import shutil
import tempfile
import unittest

from src.config import parse_args


class ConfigTest(unittest.TestCase):
    """Проверка параметров команд."""

    def setUp(self):
        """Создать временный файл программы."""
        self.dir = tempfile.mkdtemp()
        self.source = os.path.join(self.dir, "prog.asm")
        with open(self.source, "w", encoding="utf-8") as target:
            target.write("5;\n")

    def tearDown(self):
        """Удалить временный каталог."""
        shutil.rmtree(self.dir)

    def test_asm_arguments(self):
        """Параметры сборки сохраняются в Config."""
        output = os.path.join(self.dir, "prog.bin")
        config = parse_args(
            ["asm", "--input", self.source, "--output", output, "--test"]
        )
        self.assertEqual(config.mode, "asm")
        self.assertTrue(config.test)
        self.assertEqual(config.output, output)

    def test_missing_input(self):
        """Отсутствующий входной файл — ошибка параметров."""
        output = os.path.join(self.dir, "prog.bin")
        with self.assertRaises(ValueError):
            parse_args(["asm", "--input", "nope.asm", "--output", output])

    def test_missing_output_directory(self):
        """Несуществующий каталог результата — ошибка."""
        with self.assertRaises(ValueError):
            parse_args(
                ["asm", "--input", self.source, "--output", "/no/dir/x.bin"]
            )


if __name__ == "__main__":
    unittest.main()
