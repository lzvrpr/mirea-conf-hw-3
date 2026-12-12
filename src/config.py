"""Разбор аргументов командной строки.

Единственное место, где main.py получает параметры запуска: argparse, проверка
путей и флаги собраны в Config.
"""

import argparse
import os


class Config:
    """Проверенные параметры запуска.

    Зачем нужна: main.py не должен сам проверять пути и флаги; Config
    собирает mode, input, output и test и падает ValueError до начала
    работы.

    Использует: config.parse_args создаёт его поверх результата argparse.
    """

    def __init__(self, args):
        """Проверить параметры и сохранить их.

        Зачем нужна: все поля объекта должны быть уже проверены, чтобы
        main.py работал с готовыми путями.

        Как работает: копирует поля из args и вызывает _validate;
        проверка вынесена, чтобы её можно было прочитать одной
        функцией.

        Бросает: ValueError из _validate, если входной файл или каталог
        выхода не существует.
        """
        self.mode = args.mode
        self.input = args.input
        self.output = args.output
        self.test = args.test
        self._validate()

    def _validate(self):
        """Проверить входной файл и каталог результата.

        Зачем нужна: ошибку лучше показать до чтения и записи, а не
        ловить OSError посреди сборки.

        Бросает: ValueError с путём, если input не файл или каталог для
        output отсутствует.

        Границы: сам файл output может не существовать — он создаётся
        при записи.
        """
        if not os.path.isfile(self.input):
            raise ValueError(f"файл не найден: {self.input}")
        if not _parent_exists(self.output):
            raise ValueError(f"каталог не найден: {self.output}")


def _parent_exists(path):
    """Проверить, что каталог для выходного файла существует.

    Зачем нужна: запись в несуществующий каталог упала бы OSError уже после
    разбора; проверка переносит отказ в аргументы.

    Как работает: берёт dirname от abspath, поэтому относительный путь
    проверяется от текущего каталога.

    Возвращает: True, если родительский каталог есть.
    """
    parent = os.path.dirname(os.path.abspath(path))
    return os.path.isdir(parent)


def build_parser():
    """Собрать парсер аргументов с подкомандой asm.

    Зачем нужна: отдельная функция позволяет тестам получить парсер и
    проверить --help без запуска сборки.

    Как работает: argparse с prog="uvm", обязательная подкоманда
    (required=True), флаги asm добавляет _add_asm_parser.

    Возвращает: готовый argparse.ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        prog="uvm",
        description="Ассемблер учебной УВМ",
    )
    subparsers = parser.add_subparsers(dest="mode", required=True)
    _add_asm_parser(subparsers)
    return parser


def _add_asm_parser(subparsers):
    """Добавить подкоманду asm с её флагами.

    Зачем нужна: описание интерфейса сборки отделено от сборки парсера,
    чтобы build_parser читался коротко.

    Как работает: --input и --output обязательны, --test — флаг store_true.

    Границы: ничего не возвращает, подкоманда остаётся в subparsers.
    """
    asm = subparsers.add_parser("asm", help="собрать .asm в двоичный файл")
    asm.add_argument("--input", required=True, help="файл программы")
    asm.add_argument("--output", required=True, help="файл результата")
    asm.add_argument(
        "--test",
        action="store_true",
        help="печатать поля команд",
    )


def parse_args(argv=None):
    """Разобрать аргументы и вернуть проверенный Config.

    Зачем нужна: единая точка входа для main.py и тестов; argparse и
    проверка путей спрятаны за одним вызовом.

    Бросает: SystemExit от argparse на неизвестных флагах и ValueError из
    Config._validate на плохих путях.

    Границы: argv=None значит взять sys.argv[1:].
    """
    return Config(build_parser().parse_args(argv))
