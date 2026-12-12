"""Коды операций и промежуточное представление команд УВМ.

Общий словарь конвейера: parser.py строит Command, assembler.py кодирует их по
таблицам отсюда, vm.py декодирует байты обратно в Command.
"""

from dataclasses import dataclass

LOAD_CONST = 40
LOAD_MEM = 6
STORE_MEM = 9
POW = 62

COMMAND_SIZE = 5
OPCODE_BITS = 6
OPCODE_MASK = (1 << OPCODE_BITS) - 1

OPCODES = {
    "load_const": LOAD_CONST,
    "load_mem": LOAD_MEM,
    "store_mem": STORE_MEM,
    "pow": POW,
}

OPERAND_BITS = {
    "load_const": 31,
    "load_mem": 18,
    "store_mem": 7,
    "pow": 0,
}

OPCODE_BY_CODE = {code: name for name, code in OPCODES.items()}


@dataclass(frozen=True)
class Command:
    """Команда в промежуточном представлении: операция и поле B.

    Зачем нужна: разборщик, кодировщик и машина обмениваются одним
    неизменяемым типом вместо кортежей и словарей.

    Состоит из: op — имя операции из OPCODES, operand — число поля B (по
    умолчанию 0, у pow поля B нет).

    frozen=True: команду нельзя случайно изменить после разбора.
    """

    op: str
    operand: int = 0

    @property
    def code(self):
        """Вернуть числовой код операции.

        Зачем нужна: кодировщик и отчёт печатают код A, а хранится имя
        операции; свойство переводит имя в число по OPCODES.

        Возвращает: целое из OPCODES.

        Бросает: KeyError, если op не из таблицы; у команд от parser.py
        такого не бывает.
        """
        return OPCODES[self.op]

    def fields(self):
        """Вернуть пары «поле — значение» для тестового вывода.

        Зачем нужна: report.py печатает A и B, но у pow поля B нет;
        правило «кто печатает B» живёт в одном месте.

        Возвращает: список [("A", код)] или [("A", код), ("B",
        operand)] для load_const, load_mem и store_mem.

        Границы: у pow список из одной пары.
        """
        if self.op in ("load_const", "load_mem", "store_mem"):
            return [("A", self.code), ("B", self.operand)]
        return [("A", self.code)]
