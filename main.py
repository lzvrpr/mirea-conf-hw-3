"""Точка входа ассемблера УВМ."""  # докстринг

import importlib  # импорт importlib
import os  # импорт os
import sys  # импорт sys

PACKAGE = os.environ.get("UVM_SRC", "src")  # константа PACKAGE

# присваивание assembler
assembler = importlib.import_module(f"{PACKAGE}.assembler")
# присваивание config_module
config_module = importlib.import_module(f"{PACKAGE}.config")
errors = importlib.import_module(f"{PACKAGE}.errors")  # присваивание errors
# присваивание parser_module
parser_module = importlib.import_module(f"{PACKAGE}.parser")
report = importlib.import_module(f"{PACKAGE}.report")  # присваивание report

EXIT_OK = 0  # константа EXIT_OK
EXIT_USAGE = 2  # константа EXIT_USAGE
EXIT_PROGRAM = 3  # константа EXIT_PROGRAM


def assemble(config):  # функция assemble
    # докстринг
    """Собрать программу, записать байты и вернуть их."""
    with open(config.input, encoding="utf-8") as source:  # контекст: open(conf…
        text = source.read()  # присваивание text
    commands = parser_module.parse(text)  # присваивание commands
    data = assembler.encode_program(commands)  # присваивание data
    with open(config.output, "wb") as target:  # контекст: open(config.output,…
        target.write(data)  # вызов target
    if config.test:  # если config.test
        print(report.format_fields(commands))  # вывод
        print()  # вывод
        print(assembler.format_bytes(data))  # вывод
    print(f"ассемблировано команд: {len(commands)}")  # вывод
    return data  # вернуть data


def main(argv=None):  # функция main
    """Запустить сборку и вернуть код выхода."""  # докстринг
    try:  # попытка
        config = config_module.parse_args(argv)  # присваивание config
    except (ValueError, SystemExit) as error:  # обработка ошибки
        return _usage_error(error)  # вернуть _usage_error(error)
    try:  # попытка
        assemble(config)  # вызов assemble
    except (errors.AsmError, OSError) as error:  # обработка ошибки
        print(f"ошибка: {error}", file=sys.stderr)  # вывод
        return EXIT_PROGRAM  # вернуть EXIT_PROGRAM
    return EXIT_OK  # вернуть EXIT_OK


def _usage_error(error):  # функция _usage_error
    """Напечатать ошибку параметров и вернуть код 2."""  # докстринг
    if isinstance(error, SystemExit):  # если isinstance(error, SystemExit)
        return EXIT_USAGE  # вернуть EXIT_USAGE
    # вывод
    print(f"ошибка параметров: {error}", file=sys.stderr)
    return EXIT_USAGE  # вернуть EXIT_USAGE


if __name__ == "__main__":  # если __name__ == "__main__"
    sys.exit(main())  # вызов sys
