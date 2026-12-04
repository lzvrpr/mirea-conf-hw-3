"""Интерпретатор учебной виртуальной машины."""

from .assembler import decode
from .errors import VMError
from .ir import COMMAND_SIZE
from .memory import VALUE_LIMIT

DEFAULT_MAX_STEPS = 1_000_000
MAX_EXPONENT = 64


class VirtualMachine:
    """Стековая машина: цикл выборки, декодирования и исполнения."""

    def __init__(self, memory, entry=0, end=None, max_steps=0):
        """Принять память и границы программы."""
        self.memory = memory
        self.entry = entry
        self.end = memory.size if end is None else end
        self.max_steps = max_steps or DEFAULT_MAX_STEPS
        self.stack = []
        self.pc = entry
        self.steps = 0

    def run(self):
        """Выполнять команды до конца программы, вернуть число шагов."""
        self.stack = []
        self.pc = self.entry
        self.steps = 0
        while self.pc < self.end:
            if self.steps >= self.max_steps:
                raise VMError("превышен лимит шагов интерпретатора")
            self.step()
        return self.steps

    def step(self):
        """Выполнить одну команду и сдвинуть счётчик команд."""
        block = self.memory.read_block(self.pc, COMMAND_SIZE)
        command = decode(block)
        self.execute(command)
        self.pc += COMMAND_SIZE
        self.steps += 1

    def execute(self, command):
        """Выполнить команду из промежуточного представления."""
        handler = getattr(self, f"_op_{command.op}", None)
        if handler is None:
            raise VMError(f"команда {command.op} не реализована")
        handler(command.operand)

    def pop(self):
        """Снять значение с вершины стека."""
        if not self.stack:
            raise VMError("стек пуст")
        return self.stack.pop()

    def _op_load_const(self, operand):
        """Положить константу на стек."""
        self.stack.append(operand)

    def _op_load_mem(self, operand):
        """Прочитать значение памяти по адресу из поля B."""
        self.stack.append(self.memory.read_word(operand))

    def _op_store_mem(self, operand):
        """Записать значение по адресу-сумме и смещению."""
        value = self.pop()
        address = self.pop() + operand
        self.memory.write_word(address, value)

    def _op_pow(self, operand):
        """Возвести основание в степень и записать по адресу со стека."""
        base = self.pop()
        exponent = self.pop()
        address = self.pop()
        self.memory.write_word(address, self.power(base, exponent))

    @staticmethod
    def power(base, exponent):
        """Вернуть base ** exponent с проверкой переполнения слова."""
        if exponent > MAX_EXPONENT:
            raise VMError("слишком большой показатель степени")
        value = base ** exponent
        if value >= VALUE_LIMIT:
            raise VMError("результат pow не помещается в слово")
        return value
