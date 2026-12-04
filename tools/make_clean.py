#!/usr/bin/env python3
"""Собрать чистую версию исходников: без комментариев, с докстрингами.

Скрипт читает файлы из src/ и пишет их копии в src_clean/, удаляя
только строковые комментарии. Строковые литералы, докстринги и
отступы остаются без изменений.
"""

import io  # импорт io
import os  # импорт os
import sys  # импорт sys
import tokenize  # импорт tokenize

# константа ROOT
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "src")  # константа SOURCE
TARGET = os.path.join(ROOT, "src_clean")  # константа TARGET


def strip_comments(source):  # функция strip_comments
    # докстринг
    """Вернуть исходник без комментариев, сохранив всё остальное."""
    lines = source.splitlines(keepends=True)  # присваивание lines
    cuts = {}  # присваивание cuts
    # присваивание tokens
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    for token in tokens:  # цикл: token in tokens
        if token.type == tokenize.COMMENT:  # если token.type == tokenize.COMME…
            start = token.start  # присваивание start
            cuts.setdefault(start[0], start[1])  # получение из cuts
    return _apply_cuts(lines, cuts)  # вернуть _apply_cuts(lines, cuts)


def _apply_cuts(lines, cuts):  # функция _apply_cuts
    # докстринг
    """Обрезать строки по найденным позициям комментариев."""
    result = []  # присваивание result
    for number, line in enumerate(lines, start=1):  # цикл: number, line in enu…
        if number in cuts:  # если number in cuts
            trimmed = line[:cuts[number]].rstrip()  # присваивание trimmed
            if not trimmed:  # если not trimmed
                continue  # дальше
            line = trimmed + "\n"  # присваивание line
        result.append(line)  # добавление в result
    text = "".join(result)  # присваивание text
    while "\n\n\n\n" in text:  # пока "\n\n\n\n" in text
        text = text.replace("\n\n\n\n", "\n\n\n")  # присваивание text
    return text  # вернуть text


def convert_file(name):  # функция convert_file
    """Переписать один модуль в чистую версию."""  # докстринг
    # контекст: open(os.path.join(SOURCE, name), encoding="utf-…
    with open(os.path.join(SOURCE, name), encoding="utf-8") as source:
        text = source.read()  # присваивание text
    cleaned = strip_comments(text)  # присваивание cleaned
    # контекст: open(os.path.join(TARGET, name), "w", encoding=…
    with open(os.path.join(TARGET, name), "w", encoding="utf-8") as target:
        target.write(cleaned)  # вызов target


def main():  # функция main
    """Пересобрать каталог src-clean из каталога src."""  # докстринг
    os.makedirs(TARGET, exist_ok=True)  # вызов os
    names = sorted(  # присваивание names
        # выражение
        name for name in os.listdir(SOURCE) if name.endswith(".py")
    )  # конец
    for name in names:  # цикл: name in names
        convert_file(name)  # вызов convert_file
    # вывод
    print(f"пересобрано модулей: {len(names)} -> {TARGET}")
    return 0  # вернуть 0


if __name__ == "__main__":  # если __name__ == "__main__"
    sys.exit(main())  # вызов sys
