"""Печать промежуточного представления программы."""  # докстринг

OPERAND_OPS = ("load_const", "load_mem", "store_mem")  # константа OPERAND_OPS


def format_fields(commands):  # функция format_fields
    # докстринг
    """Вывести команды строками «номер: A=..., B=...»."""
    lines = []  # присваивание lines
    for number, command in enumerate(commands, start=1):  # цикл: number, comma…
        line = f"{number:02d}: A={command.code}"  # присваивание line
        if command.op in OPERAND_OPS:  # если command.op in OPERAND_OPS
            line += f", B={command.operand}"  # накопление line
        lines.append(line)  # добавление в lines
    return "\n".join(lines)  # вернуть "\n".join(lines)
