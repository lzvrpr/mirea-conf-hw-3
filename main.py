"""Точка входа ассемблера и интерпретатора УВМ.

Две подкоманды делят конвейер: asm переводит текст в байты, run загружает байты
в память и исполняет программу.
"""

import sys

from src import assembler, config, errors, memory, parser, report, vm

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_PROGRAM = 3


def assemble(options):
    """Собрать программу, записать байты и вернуть их.

    Зачем нужна: режим asm доводит текст до двоичного файла; ошибки наружу
    не печатает — это делает main.

    Как работает: читает options.input, зовёт parser.parse и
    assembler.encode_program, пишет результат в options.output; при --test
    печатает поля команд и hex-дамп.

    Возвращает: bytes собранной программы.

    Бросает: OSError и AsmError, их ловит main.
    """
    with open(options.input, encoding="utf-8") as source:
        text = source.read()
    commands = parser.parse(text)
    data = assembler.encode_program(commands)
    with open(options.output, "wb") as target:
        target.write(data)
    if options.test:
        print(report.format_fields(commands))
        print()
        print(assembler.format_bytes(data))
    print(f"ассемблировано команд: {len(commands)}")
    return data


def execute(options):
    """Исполнить двоичный файл и сохранить дамп памяти.

    Зачем нужна: режим run проходит конвейер дальше сборки: байты в память,
    прогон машины, срез памяти в CSV.

    Как работает: читает options.input как rb, декодирует команды для
    счётчика, грузит байты в Memory с адреса 0, создаёт VirtualMachine с
    границей end и зовёт run; дамп ram.dump(start, end) пишется в
    options.dump с newline="" (без CR).

    Возвращает: текст CSV-дампа.

    Бросает: OSError, VMError из декодирования и прогона, AsmError.

    Границы: дамп пишется всегда, даже если программа ничего не меняла.
    """
    with open(options.input, "rb") as source:
        data = source.read()
    commands = assembler.decode_program(data)
    ram = memory.Memory()
    end = ram.load(data, 0)
    machine = vm.VirtualMachine(ram, end=end)
    steps = machine.run()
    dump = ram.dump(options.start, options.end)
    with open(options.dump, "w", encoding="utf-8", newline="") as target:
        target.write(dump)
    print(f"выполнено команд: {steps} из {len(commands)}")
    print(f"дамп памяти: {options.dump} ({options.start}..{options.end})")
    return dump


def main(argv=None):
    """Запустить выбранный режим и вернуть код выхода.

    Зачем нужна: собрать разбор аргументов, выбранную подкоманду и печать
    ошибок в одном месте.

    Как работает: config.parse_args, затем assemble для mode == "asm" или
    execute иначе; ValueError и SystemExit дают код 2, AsmError, VMError и
    OSError — код 3.

    Возвращает: EXIT_OK, EXIT_USAGE или EXIT_PROGRAM.

    Границы: любое значение mode кроме "asm" уходит в execute, но других
    подкоманд argparse не знает.
    """
    try:
        options = config.parse_args(argv)
    except (ValueError, SystemExit) as error:
        return _usage_error(error)
    try:
        if options.mode == "asm":
            assemble(options)
        else:
            execute(options)
    except (errors.AsmError, errors.VMError, OSError) as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return EXIT_PROGRAM
    return EXIT_OK


def _usage_error(error):
    """Напечатать ошибку параметров и вернуть код 2.

    Зачем нужна: argparse при SystemExit уже напечатал причину, а
    ValueError из Config — ещё нет; функция не дублирует вывод.

    Возвращает: EXIT_USAGE в обоих случаях.

    Границы: для SystemExit сообщение не печатается повторно.
    """
    if isinstance(error, SystemExit):
        return EXIT_USAGE
    print(f"ошибка параметров: {error}", file=sys.stderr)
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
