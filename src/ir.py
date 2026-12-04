# докстринг
"""Коды операций и промежуточное представление команд УВМ."""

from dataclasses import dataclass  # импорт dataclass из dataclasses

LOAD_CONST = 40  # константа LOAD_CONST
LOAD_MEM = 6  # константа LOAD_MEM
STORE_MEM = 9  # константа STORE_MEM
POW = 62  # константа POW

# Команда занимает пять байт: младшие шесть бит — код операции A,
# остальные биты — поле B. Для pow поле B не используется.
COMMAND_SIZE = 5  # константа COMMAND_SIZE
OPCODE_BITS = 6  # константа OPCODE_BITS
OPCODE_MASK = (1 << OPCODE_BITS) - 1  # константа OPCODE_MASK

OPCODES = {  # константа OPCODES
    "load_const": LOAD_CONST,  # элемент
    "load_mem": LOAD_MEM,  # элемент
    "store_mem": STORE_MEM,  # элемент
    "pow": POW,  # элемент
}  # конец

# Ширина поля B по спецификации: константа 31 бит, адрес 18 бит,
# смещение записи 7 бит. Команда pow поля B не имеет.
OPERAND_BITS = {  # константа OPERAND_BITS
    "load_const": 31,  # элемент
    "load_mem": 18,  # элемент
    "store_mem": 7,  # элемент
    "pow": 0,  # элемент
}  # конец

# константа OPCODE_BY_CODE
OPCODE_BY_CODE = {code: name for name, code in OPCODES.items()}


@dataclass(frozen=True)  # декоратор
class Command:  # класс Command
    # докстринг
    """Команда в промежуточном представлении: операция и поле B."""

    op: str  # поле op
    operand: int = 0  # поле operand

    @property  # декоратор
    def code(self):  # метод code
        """Вернуть числовой код операции."""  # докстринг
        return OPCODES[self.op]  # вернуть OPCODES[self.op]

    def fields(self):  # метод fields
        # докстринг
        """Вернуть пары «поле — значение» для вывода в тестовом режиме."""
        # если self.op in ("load_const", "load_mem", "store_me…
        if self.op in ("load_const", "load_mem", "store_mem"):
            # вернуть [("A", self.code), ("B", self.operand)]
            return [("A", self.code), ("B", self.operand)]
        return [("A", self.code)]  # вернуть [("A", self.code)]
