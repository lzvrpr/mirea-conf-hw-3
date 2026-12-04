"""Коды операций и промежуточное представление команд УВМ."""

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
    """Команда в промежуточном представлении: операция и поле B."""

    op: str
    operand: int = 0

    @property
    def code(self):
        """Вернуть числовой код операции."""
        return OPCODES[self.op]

    def fields(self):
        """Вернуть пары «поле — значение» для вывода в тестовом режиме."""
        if self.op in ("load_const", "load_mem", "store_mem"):
            return [("A", self.code), ("B", self.operand)]
        return [("A", self.code)]
