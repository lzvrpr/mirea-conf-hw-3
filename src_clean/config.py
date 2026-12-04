"""Разбор аргументов командной строки."""

import argparse
import os


class Config:
    """Проверенные параметры запуска."""

    def __init__(self, args):
        """Проверить параметры и сохранить их."""
        self.mode = args.mode
        self.input = args.input
        self.output = getattr(args, "output", None)
        self.dump = getattr(args, "dump", None)
        self.start = getattr(args, "start", 0)
        self.end = getattr(args, "end", 0)
        self.test = getattr(args, "test", False)
        self._validate()

    def _validate(self):
        """Проверить существование файлов и границы диапазона."""
        if not os.path.isfile(self.input):
            raise ValueError(f"файл не найден: {self.input}")
        if self.mode == "asm" and not _parent_exists(self.output):
            raise ValueError(f"каталог не найден: {self.output}")
        if self.mode == "run":
            self._validate_run()

    def _validate_run(self):
        """Проверить параметры запуска интерпретатора."""
        if self.start < 0:
            raise ValueError("начало диапазона не может быть отрицательным")
        if self.end < self.start:
            raise ValueError("конец диапазона меньше его начала")
        if not _parent_exists(self.dump):
            raise ValueError(f"каталог не найден: {self.dump}")


def _parent_exists(path):
    """Проверить, что каталог для выходного файла существует."""
    parent = os.path.dirname(os.path.abspath(path))
    return os.path.isdir(parent)


def build_parser():
    """Собрать парсер аргументов с подкомандами asm и run."""
    parser = argparse.ArgumentParser(
        prog="uvm",
        description="Ассемблер и интерпретатор учебной УВМ",
    )
    subparsers = parser.add_subparsers(dest="mode", required=True)
    _add_asm_parser(subparsers)
    _add_run_parser(subparsers)
    return parser


def _add_asm_parser(subparsers):
    """Добавить подкоманду трансляции программы."""
    asm = subparsers.add_parser("asm", help="собрать .asm в двоичный файл")
    asm.add_argument("--input", required=True, help="файл программы")
    asm.add_argument("--output", required=True, help="файл результата")
    asm.add_argument(
        "--test",
        action="store_true",
        help="печатать поля команд и байты",
    )


def _add_run_parser(subparsers):
    """Добавить подкоманду исполнения программы."""
    run = subparsers.add_parser("run", help="исполнить двоичный файл")
    run.add_argument("--input", required=True, help="двоичный файл")
    run.add_argument("--dump", required=True, help="файл дампа CSV")
    run.add_argument("--start", type=int, default=0, help="начало дампа")
    run.add_argument("--end", type=int, default=63, help="конец дампа")


def parse_args(argv=None):
    """Разобрать аргументы и вернуть объект Config."""
    return Config(build_parser().parse_args(argv))
