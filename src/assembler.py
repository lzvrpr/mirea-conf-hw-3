# докстринг
"""Кодирование команд в машинное представление и обратно."""

from .errors import AsmError, VMError  # импорт AsmError, VMError из .errors
from .ir import (  # импорт из .ir
    COMMAND_SIZE,  # импорт
    OPCODE_BY_CODE,  # импорт
    OPCODE_MASK,  # импорт
    OPERAND_BITS,  # импорт
    Command,  # импорт
)  # конец


def encode(command):  # функция encode
    # докстринг
    """Закодировать команду в пять байт по спецификации УВМ."""
    bits = OPERAND_BITS[command.op]  # присваивание bits
    # если command.operand < 0 or command.operand >= 1 <<…
    if command.operand < 0 or command.operand >= 1 << bits:
        raise AsmError(  # ошибка AsmError
            # сообщение
            f"поле B команды {command.op} не помещается в {bits} бит: "
            f"{command.operand}"  # сообщение
        )  # конец
    # Склеиваем A и B в одно 37-битное число и пишем младшими
    # байтами вперёд — так выглядят тесты из спецификации.
    value = command.code | (command.operand << 6)  # присваивание value
    return value.to_bytes(COMMAND_SIZE, "little")  # вернуть value.to_bytes(COM…


def decode(data):  # функция decode
    # докстринг
    """Декодировать пять байт в команду промежуточного представления."""
    if len(data) != COMMAND_SIZE:  # если len(data) != COMMAND_SIZE
        # ошибка VMError
        raise VMError(f"команда должна занимать {COMMAND_SIZE} байт")
    value = int.from_bytes(data, "little")  # присваивание value
    code = value & OPCODE_MASK  # присваивание code
    if code not in OPCODE_BY_CODE:  # если code not in OPCODE_BY_CODE
        # ошибка VMError
        raise VMError(f"неизвестный код операции {code}")
    return Command(OPCODE_BY_CODE[code], value >> 6)  # вернуть Command(OPCODE_…


def encode_program(commands):  # функция encode_program
    # докстринг
    """Закодировать список команд в единый блок байтов."""
    # вернуть b"".join(encode(command) for command in command…
    return b"".join(encode(command) for command in commands)


def decode_program(data):  # функция decode_program
    """Разбить блок байтов на список команд."""  # докстринг
    if len(data) % COMMAND_SIZE:  # если len(data) % COMMAND_SIZE
        raise VMError(  # ошибка VMError
            # сообщение
            f"размер файла не кратен размеру команды: {len(data)} байт"
        )  # конец
    return [  # вернуть [
        decode(data[start:start + COMMAND_SIZE])  # вызов decode
        for start in range(0, len(data), COMMAND_SIZE)  # цикл: start in range(…
    ]  # конец


def format_bytes(data):  # функция format_bytes
    """Вывести байты строками по одной команде."""  # докстринг
    lines = []  # присваивание lines
    for start in range(0, len(data), COMMAND_SIZE):  # цикл: start in range(0,…
        chunk = data[start:start + COMMAND_SIZE]  # присваивание chunk
        # добавление в lines
        lines.append(", ".join(f"0x{byte:02X}" for byte in chunk))
    return "\n".join(lines)  # вернуть "\n".join(lines)
