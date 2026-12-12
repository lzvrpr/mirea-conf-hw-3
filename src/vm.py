"""Интерпретатор учебной виртуальной машины.

Последний шаг конвейера: assembler.decode отдаёт Command, VirtualMachine
исполняет их над Memory и возвращает число шагов.
"""

from .assembler import decode
from .errors import VMError
from .ir import COMMAND_SIZE
from .memory import VALUE_LIMIT

DEFAULT_MAX_STEPS = 1_000_000
MAX_EXPONENT = 64


class VirtualMachine:
    """Стековая машина: цикл выборки, декодирования и исполнения.

    Зачем нужна: исполнение отделено от памяти и кодирования; машина держит
    только состояние одного прогона.

    Состоит из: memory — Memory, entry и end — границы программы, pc —
    адрес текущей команды, stack — стек операндов, steps и max_steps —
    счётчик и предохранитель.

    Использует: main.py в режиме run; обработчики _op_* находятся по имени
    операции.
    """

    def __init__(self, memory, entry=0, end=None, max_steps=0):
        """Принять память и границы программы.

        Зачем нужна: одна машина — один запуск; параметры задают, где
        начало и конец кода.

        Как работает: end по умолчанию memory.size, max_steps=0 значит
        DEFAULT_MAX_STEPS, стек пуст, pc = entry, steps = 0.

        Границы: end не проверяется на выход за память — это сделает
        чтение на шаге.
        """
        self.memory = memory
        self.entry = entry
        self.end = memory.size if end is None else end
        self.max_steps = max_steps or DEFAULT_MAX_STEPS
        self.stack = []
        self.pc = entry
        self.steps = 0

    def run(self):
        """Выполнять команды до конца программы, вернуть число шагов.

        Зачем нужна: один вызов на прогон; повторный запуск начинает
        заново, а не продолжает.

        Как работает: сбрасывает stack, pc = entry и steps; пока pc
        меньше end, проверяет лимит и делает step().

        Возвращает: число исполненных команд.

        Бросает: VMError при steps >= max_steps и любую ошибку step —
        наружу она уходит без изменений.

        Границы: end — адрес за последней командой, а не адрес
        последней.
        """
        self.stack = []
        self.pc = self.entry
        self.steps = 0
        while self.pc < self.end:
            if self.steps >= self.max_steps:
                raise VMError("превышен лимит шагов интерпретатора")
            self.step()
        return self.steps

    def step(self):
        """Выполнить одну команду и сдвинуть счётчик команд.

        Зачем нужна: run отделяет предохранитель от исполнения, а step
        — ровно одна итерация цикла.

        Как работает: read_block(pc, COMMAND_SIZE), decode, execute,
        затем pc += COMMAND_SIZE и steps += 1.

        Бросает: VMError из decode на неизвестном коде и из execute на
        нереализованной операции.
        """
        block = self.memory.read_block(self.pc, COMMAND_SIZE)
        command = decode(block)
        self.execute(command)
        self.pc += COMMAND_SIZE
        self.steps += 1

    def execute(self, command):
        """Выполнить команду из промежуточного представления.

        Зачем нужна: диспетчеризация по имени операции без длинного if
        — обработчик ищется по имени.

        Как работает: getattr(self, "_op_" + op); при отсутствии —
        VMError, иначе вызов с operand.

        Бросает: VMError, если обработчика нет (команда не
        реализована).

        Границы: operand передаётся как есть, включая 0 у pow.
        """
        handler = getattr(self, f"_op_{command.op}", None)
        if handler is None:
            raise VMError(f"команда {command.op} не реализована")
        handler(command.operand)

    def pop(self):
        """Снять значение с вершины стека.

        Зачем нужна: все операции с операндами стековые; пустой стек —
        ошибка программы, а не Python.

        Возвращает: верхний элемент и убирает его из stack.

        Бросает: VMError «стек пуст», если операндов не хватает.

        Границы: проверка только на пустоту, глубину никто не
        ограничивает.
        """
        if not self.stack:
            raise VMError("стек пуст")
        return self.stack.pop()

    def _op_load_const(self, operand):
        """Положить константу на стек.

        Зачем нужна: load_const — единственный способ получить число
        без обращения к памяти.

        Как работает: operand сразу становится вершиной стека.

        Границы: значение не проверяется на 32 бита; при записи в
        память его отвергнет write_word.
        """
        self.stack.append(operand)

    def _op_load_mem(self, operand):
        """Прочитать значение памяти по адресу из поля B.

        Зачем нужна: чтение mem[адрес] в выражении.

        Как работает: read_word(operand), результат на стек.

        Бросает: VMError из read_word на адресе вне памяти.
        """
        self.stack.append(self.memory.read_word(operand))

    def _op_store_mem(self, operand):
        """Записать значение по адресу-сумме и смещению.

        Зачем нужна: завершает запись; адрес и значение уже на стеке.

        Как работает: первым снимается значение, затем адрес; к адресу
        прибавляется operand (смещение), запись идёт через write_word.

        Бросает: VMError из pop на нехватке операндов и из write_word
        на переполнении или плохом адресе.

        Границы: порядок снятия важен — значение лежит выше адреса.
        """
        value = self.pop()
        address = self.pop() + operand
        self.memory.write_word(address, value)

    def _op_pow(self, _operand):
        """Возвести основание в степень и записать по адресу со стека.

        Зачем нужна: pow — единственная команда с тремя операндами и
        побочным эффектом записи в память.

        Как работает: первым снимается основание с вершины, затем
        показатель, последним адрес; результат power(base, exponent)
        уходит в write_word.

        Бросает: VMError из pop, power и write_word.

        Границы: operand у pow нулевой и не используется.
        """
        base = self.pop()
        exponent = self.pop()
        address = self.pop()
        self.memory.write_word(address, self.power(base, exponent))

    @staticmethod
    def power(base, exponent):
        """Вернуть base ** exponent с проверкой переполнения слова.

        Зачем нужна: Python считает степени без предела, а слово УВМ —
        32 бита; проверка держит арифметику в формате машины.

        Как работает: exponent не больше MAX_EXPONENT, затем base **
        exponent, затем сравнение с VALUE_LIMIT.

        Возвращает: целое значение меньше VALUE_LIMIT.

        Бросает: VMError на показателе больше MAX_EXPONENT и на
        результате от VALUE_LIMIT и выше.

        Границы: показатель приходит из load_const, поэтому
        отрицательным не бывает.
        """
        if exponent > MAX_EXPONENT:
            raise VMError("слишком большой показатель степени")
        value = base ** exponent
        if value >= VALUE_LIMIT:
            raise VMError("результат pow не помещается в слово")
        return value
