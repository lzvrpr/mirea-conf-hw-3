"""Разбор аргументов командной строки."""

import argparse
import os


class Config:
    """Проверенные параметры запуска."""

    def __init__(self, args):
        """Проверить параметры и сохранить их."""
        self.mode = args.mode
        self.input = args.input
        self.output = args.output
        self.test = args.test
        self._validate()

    def _validate(self):
        """Проверить существование файлов."""
        if not os.path.isfile(self.input):
            raise ValueError(f"файл не найден: {self.input}")
        if not _parent_exists(self.output):
            raise ValueError(f"каталог не найден: {self.output}")


def _parent_exists(path):
    """Проверить, что каталог для выходного файла существует."""
    parent = os.path.dirname(os.path.abspath(path))
    return os.path.isdir(parent)


def build_parser():
    """Собрать парсер аргументов с подкомандой asm."""
    parser = argparse.ArgumentParser(
        prog="uvm",
        description="Ассемблер учебной УВМ",
    )
    subparsers = parser.add_subparsers(dest="mode", required=True)
    _add_asm_parser(subparsers)
    return parser


def _add_asm_parser(subparsers):
    """Добавить подкоманду трансляции программы."""
    asm = subparsers.add_parser("asm", help="собрать .asm в двоичный файл")
    asm.add_argument("--input", required=True, help="файл программы")
    asm.add_argument("--output", required=True, help="файл результата")
    asm.add_argument(
        "--test",
        action="store_true",
        help="печатать поля команд",
    )


def parse_args(argv=None):
    """Разобрать аргументы и вернуть объект Config."""
    return Config(build_parser().parse_args(argv))
