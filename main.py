"""Точка входа ассемблера УВМ.

Конвейер этапа 1: прочитать текст, разобрать его в Command, очистить файл
результата и напечатать счётчик команд.
"""

import sys

from src import config, errors, parser, report

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_PROGRAM = 3


def assemble(options):
    """Перевести программу в промежуточное представление.

    Зачем нужна: main.py отделяет работу от кодов выхода; assemble делает
    один проход конвейера и не решает, что печатать в stderr.

    Как работает: читает options.input целиком, зовёт parser.parse, очищает
    options.output (открывает и сразу закрывает), при --test печатает поля
    команд через report.format_fields.

    Возвращает: список Command.

    Бросает: OSError на чтении и записи, AsmError из parser.parse; их ловит
    main.
    """
    with open(options.input, encoding="utf-8") as source:
        text = source.read()
    commands = parser.parse(text)
    open(options.output, "wb").close()
    if options.test:
        print(report.format_fields(commands))
    print(f"разобрано команд: {len(commands)}")
    return commands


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
