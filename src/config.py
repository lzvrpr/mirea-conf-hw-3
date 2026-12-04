"""Разбор аргументов командной строки."""  # докстринг

import argparse  # импорт argparse
import os  # импорт os


class Config:  # класс Config
    """Проверенные параметры запуска."""  # докстринг

    def __init__(self, args):  # метод __init__
        """Проверить параметры и сохранить их."""  # докстринг
        self.mode = args.mode  # поле mode
        self.input = args.input  # поле input
        self.output = args.output  # поле output
        self.test = args.test  # поле test
        self._validate()  # вызов validate

    def _validate(self):  # метод _validate
        """Проверить существование файлов."""  # докстринг
        if not os.path.isfile(self.input):  # если not os.path.isfile(self.inpu…
            # ошибка ValueError
            raise ValueError(f"файл не найден: {self.input}")
        if not _parent_exists(self.output):  # если not _parent_exists(self.out…
            # ошибка ValueError
            raise ValueError(f"каталог не найден: {self.output}")


def _parent_exists(path):  # функция _parent_exists
    # докстринг
    """Проверить, что каталог для выходного файла существует."""
    parent = os.path.dirname(os.path.abspath(path))  # присваивание parent
    return os.path.isdir(parent)  # вернуть os.path.isdir(parent)


def build_parser():  # функция build_parser
    """Собрать парсер аргументов с подкомандой asm."""  # докстринг
    parser = argparse.ArgumentParser(  # присваивание parser
        prog="uvm",  # присваивание prog
        description="Ассемблер учебной УВМ",  # присваивание description
    )  # конец
    # присваивание subparsers
    subparsers = parser.add_subparsers(dest="mode", required=True)
    _add_asm_parser(subparsers)  # вызов _add_asm_parser
    return parser  # вернуть parser


def _add_asm_parser(subparsers):  # функция _add_asm_parser
    """Добавить подкоманду трансляции программы."""  # докстринг
    # присваивание asm
    asm = subparsers.add_parser("asm", help="собрать .asm в двоичный файл")
    # вызов asm
    asm.add_argument("--input", required=True, help="файл программы")
    # вызов asm
    asm.add_argument("--output", required=True, help="файл результата")
    asm.add_argument(  # вызов asm
        "--test",  # элемент
        action="store_true",  # присваивание action
        help="печатать поля команд",  # присваивание help
    )  # конец


def parse_args(argv=None):  # функция parse_args
    """Разобрать аргументы и вернуть объект Config."""  # докстринг
    return Config(build_parser().parse_args(argv))  # вернуть Config(build_pars…
