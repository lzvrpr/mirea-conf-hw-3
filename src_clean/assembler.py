"""Кодирование команд в машинное представление и обратно."""

from .errors import AsmError, VMError
from .ir import (
    COMMAND_SIZE,
    OPCODE_BY_CODE,
    OPCODE_MASK,
    OPERAND_BITS,
    Command,
)


def encode(command):
    """Закодировать команду в пять байт по спецификации УВМ."""
    bits = OPERAND_BITS[command.op]
    if command.operand < 0 or command.operand >= 1 << bits:
        raise AsmError(
            f"поле B команды {command.op} не помещается в {bits} бит: "
            f"{command.operand}"
        )
    value = command.code | (command.operand << 6)
    return value.to_bytes(COMMAND_SIZE, "little")


def decode(data):
    """Декодировать пять байт в команду промежуточного представления."""
    if len(data) != COMMAND_SIZE:
        raise VMError(f"команда должна занимать {COMMAND_SIZE} байт")
    value = int.from_bytes(data, "little")
    code = value & OPCODE_MASK
    if code not in OPCODE_BY_CODE:
        raise VMError(f"неизвестный код операции {code}")
    return Command(OPCODE_BY_CODE[code], value >> 6)


def encode_program(commands):
    """Закодировать список команд в единый блок байтов."""
    return b"".join(encode(command) for command in commands)


def decode_program(data):
    """Разбить блок байтов на список команд."""
    if len(data) % COMMAND_SIZE:
        raise VMError(
            f"размер файла не кратен размеру команды: {len(data)} байт"
        )
    return [
        decode(data[start:start + COMMAND_SIZE])
        for start in range(0, len(data), COMMAND_SIZE)
    ]


def format_bytes(data):
    """Вывести байты строками по одной команде."""
    lines = []
    for start in range(0, len(data), COMMAND_SIZE):
        chunk = data[start:start + COMMAND_SIZE]
        lines.append(", ".join(f"0x{byte:02X}" for byte in chunk))
    return "\n".join(lines)
