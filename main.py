"""Точка входа ассемблера УВМ.

Конвейер этапа 2: текст разбирается в Command, кодируется в байты
assembler.encode_program и записывается в двоичный файл.
"""

import sys

from src import assembler, config, errors, parser, report

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_PROGRAM = 3


def assemble(options):
    """Собрать программу, записать байты и вернуть их.

    Зачем нужна: один проход конвейера этапа 2 — от текста до двоичного
    файла, без выбора кодов выхода.

    Как работает: читает options.input, зовёт parser.parse и
    assembler.encode_program, пишет data в options.output как wb; при
    --test печатает поля команд и hex-дамп байтов.

    Возвращает: bytes записанного файла.

    Бросает: OSError при чтении и записи, AsmError из разбора и
    кодирования.

    Границы: файл результата перезаписывается целиком.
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


def main(argv=None):
    """Запустить сборку и вернуть код выхода.

    Зачем нужна: собрать разбор аргументов, работу и печать ошибок в одном
    месте, не роняя процесс исключением.

    Как работает: config.parse_args, затем assemble; ValueError и
    SystemExit дают код 2, AsmError и OSError — код 3 с сообщением в
    stderr.

    Возвращает: EXIT_OK, EXIT_USAGE или EXIT_PROGRAM.

    Границы: argv=None передаётся в argparse и значит sys.argv[1:].
    """
    try:
        options = config.parse_args(argv)
    except (ValueError, SystemExit) as error:
        return _usage_error(error)
    try:
        assemble(options)
    except (errors.AsmError, OSError) as error:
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
