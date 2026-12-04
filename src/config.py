"""Разбор аргументов командной строки."""  # докстринг

import argparse  # импорт argparse
import os  # импорт os


class Config:  # класс Config
    """Проверенные параметры запуска."""  # докстринг

    def __init__(self, args):  # метод __init__
        """Проверить параметры и сохранить их."""  # докстринг
        self.mode = args.mode  # поле mode
        self.input = args.input  # поле input
        self.output = getattr(args, "output", None)  # поле output
        self.dump = getattr(args, "dump", None)  # поле dump
        self.start = getattr(args, "start", 0)  # поле start
        self.end = getattr(args, "end", 0)  # поле end
        self.test = getattr(args, "test", False)  # поле test
        self._validate()  # вызов validate

    def _validate(self):  # метод _validate
        # докстринг
        """Проверить существование файлов и границы диапазона."""
        if not os.path.isfile(self.input):  # если not os.path.isfile(self.inpu…
            # ошибка ValueError
            raise ValueError(f"файл не найден: {self.input}")
        # если self.mode == "asm" and not _parent_exists(self.…
        if self.mode == "asm" and not _parent_exists(self.output):
            # ошибка ValueError
            raise ValueError(f"каталог не найден: {self.output}")
        if self.mode == "run":  # если self.mode == "run"
            self._validate_run()  # вызов validate_run

    def _validate_run(self):  # метод _validate_run
        # докстринг
        """Проверить параметры запуска интерпретатора."""
        if self.start < 0:  # если self.start < 0
            # ошибка ValueError
            raise ValueError("начало диапазона не может быть отрицательным")
        if self.end < self.start:  # если self.end < self.start
            # ошибка ValueError
            raise ValueError("конец диапазона меньше его начала")
        if not _parent_exists(self.dump):  # если not _parent_exists(self.dump)
            # ошибка ValueError
            raise ValueError(f"каталог не найден: {self.dump}")


def _parent_exists(path):  # функция _parent_exists
    # докстринг
    """Проверить, что каталог для выходного файла существует."""
    parent = os.path.dirname(os.path.abspath(path))  # присваивание parent
    return os.path.isdir(parent)  # вернуть os.path.isdir(parent)


def build_parser():  # функция build_parser
    # докстринг
    """Собрать парсер аргументов с подкомандами asm и run."""
    # Коды выхода: 0 — успех, 2 — ошибка параметров, 3 — ошибка
    # программы (разбор, кодирование, исполнение, ввод-вывод).
    parser = argparse.ArgumentParser(  # присваивание parser
        prog="uvm",  # присваивание prog
        # присваивание description
        description="Ассемблер и интерпретатор учебной УВМ",
    )  # конец
    # присваивание subparsers
    subparsers = parser.add_subparsers(dest="mode", required=True)
    _add_asm_parser(subparsers)  # вызов _add_asm_parser
    _add_run_parser(subparsers)  # вызов _add_run_parser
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
        help="печатать поля команд и байты",  # присваивание help
    )  # конец


def _add_run_parser(subparsers):  # функция _add_run_parser
    """Добавить подкоманду исполнения программы."""  # докстринг
    # присваивание run
    run = subparsers.add_parser("run", help="исполнить двоичный файл")
    # вызов run
    run.add_argument("--input", required=True, help="двоичный файл")
    # вызов run
    run.add_argument("--dump", required=True, help="файл дампа CSV")
    # вызов run
    run.add_argument("--start", type=int, default=0, help="начало дампа")
    # вызов run
    run.add_argument("--end", type=int, default=63, help="конец дампа")


def parse_args(argv=None):  # функция parse_args
    """Разобрать аргументы и вернуть объект Config."""  # докстринг
    return Config(build_parser().parse_args(argv))  # вернуть Config(build_pars…
