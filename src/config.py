"""Разбор аргументов командной строки.

Обслуживает обе подкоманды: asm собирает программу, run исполняет её и пишет
дамп; main.py получает готовый Config.
"""

import argparse
import os


class Config:
    """Проверенные параметры запуска.

    Зачем нужна: main.py не разбирает argparse сам; Config держит mode,
    input, output, dump, start, end и test, уже проверенные.

    Границы: output есть только у asm, dump/start/end — только у run,
    поэтому поля берутся через getattr с умолчаниями.
    """

    def __init__(self, args):
        """Проверить параметры и сохранить их.

        Зачем нужна: у asm и run разные наборы флагов, а main.py хочет
        один объект с полями.

        Как работает: общие поля копируются напрямую, необязательные —
        через getattr с умолчаниями (output=None, start=0, end=0,
        test=False), затем _validate.

        Бросает: ValueError из _validate на плохих путях и границах.
        """
        self.mode = args.mode
        self.input = args.input
        self.output = getattr(args, "output", None)
        self.dump = getattr(args, "dump", None)
        self.start = getattr(args, "start", 0)
        self.end = getattr(args, "end", 0)
        self.test = getattr(args, "test", False)
        self._validate()

    def _validate(self):
        """Проверить входной файл и параметры выбранной подкоманды.

        Зачем нужна: asm и run требуют разного, поэтому проверка
        ветвится по mode, а не сваливается в одну кучу.

        Как работает: input обязателен всегда; для asm проверяется
        каталог output, для run вызывается _validate_run.

        Бросает: ValueError с путём или границей, которая не годится.
        """
        if not os.path.isfile(self.input):
            raise ValueError(f"файл не найден: {self.input}")
        if self.mode == "asm" and not _parent_exists(self.output):
            raise ValueError(f"каталог не найден: {self.output}")
        if self.mode == "run":
            self._validate_run()

    def _validate_run(self):
        """Проверить диапазон дампа и каталог для CSV.

        Зачем нужна: run пишет дамп по [start, end]; кривой диапазон
        лучше отклонить до исполнения программы.

        Как работает: start не отрицателен, end не меньше start,
        каталог dump существует.

        Бросает: ValueError на отрицательном start, перевёрнутом
        диапазоне или отсутствующем каталоге dump.

        Границы: end не сверяется с размером памяти — это делает
        Memory.dump.
        """
        if self.start < 0:
            raise ValueError("начало диапазона не может быть отрицательным")
        if self.end < self.start:
            raise ValueError("конец диапазона меньше его начала")
        if not _parent_exists(self.dump):
            raise ValueError(f"каталог не найден: {self.dump}")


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
    """Собрать парсер аргументов с подкомандами asm и run.

    Зачем нужна: отдельная функция позволяет тестам получить парсер и
    проверить --help без запуска сборки.

    Как работает: argparse с prog="uvm", обязательная подкоманда, флаги
    добавляют _add_asm_parser и _add_run_parser.

    Возвращает: готовый argparse.ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        prog="uvm",
        description="Ассемблер и интерпретатор учебной УВМ",
    )
    subparsers = parser.add_subparsers(dest="mode", required=True)
    _add_asm_parser(subparsers)
    _add_run_parser(subparsers)
    return parser


def _add_asm_parser(subparsers):
    """Добавить подкоманду asm с её флагами.

    Зачем нужна: описание интерфейса сборки отделено от сборки парсера,
    чтобы build_parser читался коротко.

    Как работает: --input и --output обязательны, --test — флаг store_true
    и печатает поля команд и байты.

    Границы: ничего не возвращает, подкоманда остаётся в subparsers.
    """
    asm = subparsers.add_parser("asm", help="собрать .asm в двоичный файл")
    asm.add_argument("--input", required=True, help="файл программы")
    asm.add_argument("--output", required=True, help="файл результата")
    asm.add_argument(
        "--test",
        action="store_true",
        help="печатать поля команд и байты",
    )


def _add_run_parser(subparsers):
    """Добавить подкоманду run с флагами исполнения.

    Зачем нужна: интерфейс запуска отделён от сборки парсера.

    Как работает: --input и --dump обязательны, --start и --end — int с
    умолчаниями 0 и 63.

    Границы: значения start и end проверяет Config._validate_run, а не
    argparse.
    """
    run = subparsers.add_parser("run", help="исполнить двоичный файл")
    run.add_argument("--input", required=True, help="двоичный файл")
    run.add_argument("--dump", required=True, help="файл дампа CSV")
    run.add_argument("--start", type=int, default=0, help="начало дампа")
    run.add_argument("--end", type=int, default=63, help="конец дампа")


def parse_args(argv=None):
    """Разобрать аргументы и вернуть проверенный Config.

    Зачем нужна: единая точка входа для main.py и тестов; argparse и
    проверка путей спрятаны за одним вызовом.

    Бросает: SystemExit от argparse на неизвестных флагах и ValueError из
    Config._validate на плохих путях.

    Границы: argv=None значит взять sys.argv[1:].
    """
    return Config(build_parser().parse_args(argv))
