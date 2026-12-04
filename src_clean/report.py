"""Печать промежуточного представления программы."""

OPERAND_OPS = ("load_const", "load_mem", "store_mem")


def format_fields(commands):
    """Вывести команды строками «номер: A=..., B=...»."""
    lines = []
    for number, command in enumerate(commands, start=1):
        line = f"{number:02d}: A={command.code}"
        if command.op in OPERAND_OPS:
            line += f", B={command.operand}"
        lines.append(line)
    return "\n".join(lines)
