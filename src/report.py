"""Печать промежуточного представления программы.

Помощник тестового режима: main.py зовёт format_fields, чтобы показать команды
до кодирования в байты.
"""

OPERAND_OPS = ("load_const", "load_mem", "store_mem")


def format_fields(commands):
    """Вывести команды строками «номер: A=..., B=...».

    Зачем нужна: флаг --test показывает, что разборщик понял программу, ещё
    до кодирования.

    Как работает: enumerate с единицы, код берётся из Command.code, B
    дописывается только операциям из OPERAND_OPS.

    Возвращает: строку с переводами строк между командами; для пустого
    списка — пустую строку.

    Границы: номер печатается как минимум двузначный (02d), при сотне
    команд шире.
    """
    lines = []
    for number, command in enumerate(commands, start=1):
        line = f"{number:02d}: A={command.code}"
        if command.op in OPERAND_OPS:
            line += f", B={command.operand}"
        lines.append(line)
    return "\n".join(lines)
