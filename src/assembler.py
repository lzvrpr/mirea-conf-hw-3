"""Кодирование команд в машинное представление и обратно.

Связующее звено конвейера: encode_program даёт байты для файла, decode и
decode_program читают их в vm.py.
"""

from .errors import AsmError, VMError
from .ir import (
    COMMAND_SIZE,
    OPCODE_BY_CODE,
    OPCODE_MASK,
    OPERAND_BITS,
    Command,
)


def encode(command):
    """Закодировать команду в пять байт по спецификации УВМ.

    Зачем нужна: Command превращается в двоичный формат, который читает
    машина.

    Как работает: шесть младших бит — код операции, выше — operand; число
    собирается как code | operand << 6 и пишется пятью байтами
    little-endian, младший байт первым.

    Возвращает: bytes длиной COMMAND_SIZE.

    Бросает: AsmError, если operand отрицателен или не влезает в
    OPERAND_BITS[op] бит; сообщение называет операцию, ширину и значение.

    Границы: ширина берётся по имени операции, поэтому op должен быть из
    OPCODES.
    """
    bits = OPERAND_BITS[command.op]
    if command.operand < 0 or command.operand >= 1 << bits:
        raise AsmError(
            f"поле B команды {command.op} не помещается в {bits} бит: "
            f"{command.operand}"
        )
    value = command.code | (command.operand << 6)
    return value.to_bytes(COMMAND_SIZE, "little")


def decode(data):
    """Декодировать пять байт в команду промежуточного представления.

    Зачем нужна: vm.py получает из памяти только байты; команду нужно
    восстановить.

    Как работает: int.from_bytes little-endian, шесть младших бит — код,
    остаток — operand; имя операции ищется в OPCODE_BY_CODE.

    Возвращает: Command с именем операции и operand.

    Бросает: VMError, если длина не COMMAND_SIZE или код неизвестен.

    Границы: лишние биты operand не проверяются — их отсекает encode.
    """
    if len(data) != COMMAND_SIZE:
        raise VMError(f"команда должна занимать {COMMAND_SIZE} байт")
    value = int.from_bytes(data, "little")
    code = value & OPCODE_MASK
    if code not in OPCODE_BY_CODE:
        raise VMError(f"неизвестный код операции {code}")
    return Command(OPCODE_BY_CODE[code], value >> 6)


def encode_program(commands):
    """Закодировать список команд в единый блок байтов.

    Зачем нужна: файл результата — сплошные команды без разделителей.

    Как работает: b"".join от encode для каждой команды.

    Возвращает: bytes длиной len(commands) * COMMAND_SIZE.

    Бросает: AsmError из encode на недопустимом операнде.

    Границы: пустой список даёт b"".
    """
    return b"".join(encode(command) for command in commands)


def decode_program(data):
    """Разбить блок байтов на список команд.

    Зачем нужна: main.py и vm.py читают файл целиком и режут его на команды
    по пять байт.

    Как работает: проверка кратности размеру команды, затем срезы по
    COMMAND_SIZE.

    Возвращает: список Command в порядке файла.

    Бросает: VMError, если размер не кратен COMMAND_SIZE.

    Границы: пустой блок даёт пустой список.
    """
    if len(data) % COMMAND_SIZE:
        raise VMError(
            f"размер файла не кратен размеру команды: {len(data)} байт"
        )
    return [
        decode(data[start:start + COMMAND_SIZE])
        for start in range(0, len(data), COMMAND_SIZE)
    ]


def format_bytes(data):
    """Вывести байты строками по одной команде.

    Зачем нужна: флаг --test показывает, что именно попало в файл, чтобы
    сверить с полями команд.

    Как работает: шаг COMMAND_SIZE, каждый байт в виде 0xNN через запятую.

    Возвращает: строку с переводами строк между командами.

    Границы: хвост короче команды печатается как есть, без ошибки.
    """
    lines = []
    for start in range(0, len(data), COMMAND_SIZE):
        chunk = data[start:start + COMMAND_SIZE]
        lines.append(", ".join(f"0x{byte:02X}" for byte in chunk))
    return "\n".join(lines)
