"""Тесты разбора параметров командной строки."""

import os
import shutil
import tempfile
import unittest

from src.config import build_parser, parse_args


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

    def test_run_defaults(self):
        """Диапазон дампа по умолчанию равен 0..63."""
        dump = os.path.join(self.dir, "dump.csv")
        config = parse_args(["run", "--input", self.source, "--dump", dump])
        self.assertEqual((config.start, config.end), (0, 63))

    def test_run_bad_range(self):
        """Конец диапазона меньше начала — ошибка."""
        dump = os.path.join(self.dir, "dump.csv")
        with self.assertRaises(ValueError):
            parse_args(
                [
                    "run",
                    "--input",
                    self.source,
                    "--dump",
                    dump,
                    "--start",
                    "10",
                    "--end",
                    "5",
                ]
            )

    def test_parser_has_subcommands(self):
        """Парсер знает обе подкоманды."""
        parser = build_parser()
        dump = os.path.join(self.dir, "dump.csv")
        options = parser.parse_args(
            ["run", "--input", self.source, "--dump", dump]
        )
        self.assertEqual(options.mode, "run")
        self.assertEqual(options.dump, dump)


if __name__ == "__main__":
    unittest.main()
