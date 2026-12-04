"""Интерпретатор учебной виртуальной машины."""  # докстринг

from .assembler import decode  # импорт decode из .assembler
from .errors import VMError  # импорт VMError из .errors
from .ir import COMMAND_SIZE  # импорт COMMAND_SIZE из .ir
from .memory import VALUE_LIMIT  # импорт VALUE_LIMIT из .memory

DEFAULT_MAX_STEPS = 1_000_000  # константа DEFAULT_MAX_STEPS
MAX_EXPONENT = 64  # константа MAX_EXPONENT


class VirtualMachine:  # класс VirtualMachine
    # докстринг
    """Стековая машина: цикл выборки, декодирования и исполнения."""

    # метод __init__
    def __init__(self, memory, entry=0, end=None, max_steps=0):
        """Принять память и границы программы."""  # докстринг
        self.memory = memory  # поле memory
        self.entry = entry  # поле entry
        self.end = memory.size if end is None else end  # поле end
        self.max_steps = max_steps or DEFAULT_MAX_STEPS  # поле max_steps
        self.stack = []  # поле stack
        self.pc = entry  # поле pc
        self.steps = 0  # поле steps

    def run(self):  # метод run
        # докстринг
        """Выполнять команды до конца программы, вернуть число шагов."""
        self.stack = []  # поле stack
        self.pc = self.entry  # поле pc
        self.steps = 0  # поле steps
        # Классический цикл выборки: читаем команду по pc, исполняем,
        # сдвигаем pc на размер команды, пока не кончится программа.
        while self.pc < self.end:  # пока self.pc < self.end
            if self.steps >= self.max_steps:  # если self.steps >= self.max_ste…
                # ошибка VMError
                raise VMError("превышен лимит шагов интерпретатора")
            self.step()  # вызов step
        return self.steps  # вернуть self.steps

    def step(self):  # метод step
        # докстринг
        """Выполнить одну команду и сдвинуть счётчик команд."""
        # присваивание block
        block = self.memory.read_block(self.pc, COMMAND_SIZE)
        command = decode(block)  # присваивание command
        self.execute(command)  # вызов execute
        self.pc += COMMAND_SIZE  # увеличить pc
        self.steps += 1  # увеличить steps

    def execute(self, command):  # метод execute
        # докстринг
        """Выполнить команду из промежуточного представления."""
        # присваивание handler
        handler = getattr(self, f"_op_{command.op}", None)
        if handler is None:  # если handler is None
            # ошибка VMError
            raise VMError(f"команда {command.op} не реализована")
        handler(command.operand)  # вызов handler

    def pop(self):  # метод pop
        """Снять значение с вершины стека."""  # докстринг
        if not self.stack:  # если not self.stack
            raise VMError("стек пуст")  # ошибка VMError
        return self.stack.pop()  # вернуть self.stack.pop()

    def _op_load_const(self, operand):  # метод _op_load_const
        """Положить константу на стек."""  # докстринг
        self.stack.append(operand)  # добавить элемент

    def _op_load_mem(self, operand):  # метод _op_load_mem
        # докстринг
        """Прочитать значение памяти по адресу из поля B."""
        # добавить элемент
        self.stack.append(self.memory.read_word(operand))

    def _op_store_mem(self, operand):  # метод _op_store_mem
        # докстринг
        """Записать значение по адресу-сумме и смещению."""
        value = self.pop()  # присваивание value
        address = self.pop() + operand  # присваивание address
        self.memory.write_word(address, value)  # запись в память

    def _op_pow(self, operand):  # метод _op_pow
        # докстринг
        """Возвести основание в степень и записать по адресу со стека."""
        base = self.pop()  # присваивание base
        exponent = self.pop()  # присваивание exponent
        address = self.pop()  # присваивание address
        # запись в память
        self.memory.write_word(address, self.power(base, exponent))

    @staticmethod  # декоратор
    def power(base, exponent):  # метод power
        # докстринг
        """Вернуть base ** exponent с проверкой переполнения слова."""
        if exponent > MAX_EXPONENT:  # если exponent > MAX_EXPONENT
            # ошибка VMError
            raise VMError("слишком большой показатель степени")
        value = base ** exponent  # присваивание value
        if value >= VALUE_LIMIT:  # если value >= VALUE_LIMIT
            # ошибка VMError
            raise VMError("результат pow не помещается в слово")
        return value  # вернуть value
