"""Точка входа ассемблера и интерпретатора УВМ.

Переменная окружения UVM_SRC выбирает пакет с исходниками: по
умолчанию ``src`` (версия с комментариями), значение ``src_clean``
переключает на чистую версию без комментариев.
"""

import importlib  # импорт importlib
import os  # импорт os
import sys  # импорт sys

PACKAGE = os.environ.get("UVM_SRC", "src")  # константа PACKAGE

# присваивание assembler
assembler = importlib.import_module(f"{PACKAGE}.assembler")
# присваивание config_module
config_module = importlib.import_module(f"{PACKAGE}.config")
errors = importlib.import_module(f"{PACKAGE}.errors")  # присваивание errors
# присваивание memory_module
memory_module = importlib.import_module(f"{PACKAGE}.memory")
# присваивание parser_module
parser_module = importlib.import_module(f"{PACKAGE}.parser")
report = importlib.import_module(f"{PACKAGE}.report")  # присваивание report
vm_module = importlib.import_module(f"{PACKAGE}.vm")  # присваивание vm_module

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


def execute(config):  # функция execute
    # докстринг
    """Исполнить двоичный файл и сохранить дамп памяти."""
    with open(config.input, "rb") as source:  # контекст: open(config.input, "r…
        data = source.read()  # присваивание data
    commands = assembler.decode_program(data)  # присваивание commands
    memory = memory_module.Memory()  # присваивание memory
    end = memory.load(data, 0)  # присваивание end
    machine = vm_module.VirtualMachine(memory, end=end)  # присваивание machine
    steps = machine.run()  # присваивание steps
    dump = memory.dump(config.start, config.end)  # присваивание dump
    # контекст: open(config.dump, "w", encoding="utf-8", newlin…
    with open(config.dump, "w", encoding="utf-8", newline="") as target:
        target.write(dump)  # вызов target
    # вывод
    print(f"выполнено команд: {steps} из {len(commands)}")
    # вывод
    print(f"дамп памяти: {config.dump} ({config.start}..{config.end})")
    return dump  # вернуть dump


def main(argv=None):  # функция main
    # докстринг
    """Запустить выбранный режим и вернуть код выхода."""
    try:  # попытка
        config = config_module.parse_args(argv)  # присваивание config
    except (ValueError, SystemExit) as error:  # обработка ошибки
        return _usage_error(error)  # вернуть _usage_error(error)
    try:  # попытка
        if config.mode == "asm":  # если config.mode == "asm"
            assemble(config)  # вызов assemble
        else:  # иначе
            execute(config)  # вызов execute
    # обработка ошибки
    except (errors.AsmError, errors.VMError, OSError) as error:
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
