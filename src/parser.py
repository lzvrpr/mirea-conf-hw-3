"""Разбор текста программы на учебном ассемблере.

Первый шаг конвейера: текст превращается в список Command, который дальше
кодирует assembler.py. Лексер и разборщик живут вместе — грамматика маленькая.
"""

import re

from .errors import AsmError
from .ir import Command

TOKEN_RE = re.compile(
    r"""
    (?P<space>\s+)
  | (?P<comment>\#[^\n]*)
  | (?P<number>\d+)
  | (?P<word>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<punct>[][()+,;=])
    """,
    re.VERBOSE,
)

KEYWORDS = {"mem", "pow"}


class Token:
    """Лексема: вид, значение, строка и столбец.

    Зачем нужна: разборщику нужны не только текст и число, но и место,
    чтобы AsmError указывал на конкретный символ.

    Виды: space и comment в поток не попадают; остаются number, mem, pow,
    пунктуация (вид равен самому символу) и eof.

    Создаёт: tokenize через _token_from_match и добавляет eof в конце.
    """

    def __init__(self, kind, value, line, column):
        """Сохранить вид, значение и координаты лексемы.

        Зачем нужна: позиция нужна для сообщений об ошибках, а значение
        — уже приведённое (int для числа, текст иначе).

        Границы: проверок нет; корректность обеспечивает
        _token_from_match.
        """
        self.kind = kind
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        """Вернуть отладочное представление лексемы.

        Зачем нужна: в тестах и при отладке видно вид и значение,
        позиция только шумит.

        Возвращает: строку вида Token('number', 5).

        Границы: line и column в repr не попадают.
        """
        return f"Token({self.kind!r}, {self.value!r})"


def _unknown_symbol(text, position, line, line_start):
    """Сообщить о символе вне грамматики с его позицией.

    Зачем нужна: регулярка не покрывает часть символов; разрыв между
    совпадениями или хвост текста значит символ, которого нет в языке.

    Как работает: считает столбец от начала строки и сразу бросает AsmError
    — продолжить разбор нельзя.

    Бросает: AsmError с символом text[position], строкой и столбцом.

    Границы: position должен указывать внутрь text.
    """
    column = position - line_start + 1
    raise AsmError(
        f"неизвестный символ {text[position]!r}", line, column
    )


def _token_from_match(match, line, line_start):
    """Превратить совпадение регулярки в лексему.

    Зачем нужна: tokenize решает, что делать с пробелом и комментарием, а
    преобразование остальных групп собрано здесь.

    Как работает: вид берётся из lastgroup; пунктуация хранит символ, число
    приводится к int, слово допускается только из KEYWORDS.

    Возвращает: Token с координатами от начала строки.

    Бросает: AsmError на слове вне KEYWORDS.

    Границы: группы space и comment сюда не передаются.
    """
    kind = match.lastgroup
    value = match.group()
    column = match.start() - line_start + 1
    if kind == "punct":
        return Token(value, value, line, column)
    if kind == "number":
        return Token("number", int(value), line, column)
    if value in KEYWORDS:
        return Token(value, value, line, column)
    raise AsmError(
        f"неизвестное слово {value!r}", line, column
    )


def tokenize(text):
    """Разбить текст программы на список лексем.

    Зачем нужна: разбор идёт в два шага; лексер отделяет текст от
    грамматики, и дальше Parser работает только с Token.

    Как работает: один проход TOKEN_RE.finditer. Пробелы пропускаются,
    перевод строки увеличивает line и сдвигает line_start, комментарий до
    конца строки тоже пропускается, остальное становится лексемой. Разрыв
    между совпадениями значит символ вне языка.

    Возвращает: список Token в порядке текста; последний — eof с номером
    текущей строки и столбцом 1.

    Бросает: AsmError с номером строки и столбцом на неизвестном символе
    или слове и на неразобранном хвосте текста.

    Границы: пустой текст даёт список из одного eof.
    """
    tokens = []
    line = 1
    line_start = 0
    position = 0
    for match in TOKEN_RE.finditer(text):
        if match.start() != position:
            _unknown_symbol(text, position, line, line_start)
        position = match.end()
        kind = match.lastgroup
        value = match.group()
        if kind == "space":
            if "\n" in value:
                line += value.count("\n")
                line_start = match.start() + value.rindex("\n") + 1
            continue
        if kind == "comment":
            continue
        tokens.append(_token_from_match(match, line, line_start))
    if position != len(text):
        _unknown_symbol(text, position, line, line_start)
    tokens.append(Token("eof", None, line, 1))
    return tokens


class Parser:
    """Рекурсивный спуск по грамматике учебного ассемблера.

    Состоит из: tokens — поток Token от tokenize, pos — индекс текущей
    лексемы. Каждая функция грамматики снимает лексемы через expect/accept
    и возвращает список Command.

    Использует: parse() из этого модуля; грамматика записана ниже.

    Грамматика::

        программа := оператор*
        оператор  := запись | выражение ";"
        запись    := "mem" "[" адрес ("+" число)? "]" "=" значение ";"
        адрес     := число | "mem" "[" число "]"
        значение  := число | "mem" "[" число "]"
                   | "pow" "(" значение "," значение ")"
    """

    def __init__(self, text):
        """Принять текст программы и подготовить лексемы.

        Зачем нужна: разборщик работает по готовому списку Token, а не
        по тексту.

        Как работает: сразу зовёт tokenize(text) и ставит pos = 0.

        Бросает: AsmError из tokenize на неизвестном символе или слове.
        """
        self.tokens = tokenize(text)
        self.pos = 0

    def parse(self):
        """Разобрать программу в список команд.

        Зачем нужна: главный вход разборщика; модульная функция parse
        создаёт Parser и зовёт этот метод.

        Как работает: пока текущая лексема не eof, statement добавляет
        свои команды в общий список.

        Возвращает: список Command в порядке программы.

        Бросает: AsmError из statement на любом нарушении грамматики.

        Границы: пустая программа даёт пустой список.
        """
        commands = []
        while self.peek().kind != "eof":
            commands.extend(self.statement())
        return commands

    def peek(self):
        """Вернуть текущую лексему без сдвига.

        Зачем нужна: разборщику часто нужно посмотреть вперёд, не
        забирая лексему.

        Возвращает: tokens[pos]; за eof индекс не уходит, потому что
        поток закрыт маркером eof.

        Границы: собственной проверки границ нет.
        """
        return self.tokens[self.pos]

    def advance(self):
        """Сдвинуть позицию и вернуть снятую лексему.

        Зачем нужна: забрать лексему и перейти к следующей одним
        действием.

        Возвращает: Token, который стоял на pos до сдвига.

        Границы: на eof сдвиг уводит pos за маркер; разборщик туда не
        ходит.
        """
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def accept(self, kind):
        """Сдвинуть позицию, если лексема совпала с ожидаемой.

        Зачем нужна: необязательные части грамматики, например смещение
        после "+", разбираются без исключения.

        Возвращает: снятый Token при совпадении, иначе None.

        Границы: несовпадение — не ошибка, pos не меняется.
        """
        if self.peek().kind == kind:
            return self.advance()
        return None

    def expect(self, kind):
        """Потребовать лексему заданного вида.

        Зачем нужна: обязательные части грамматики должны падать с
        понятным сообщением, а не с IndexError.

        Как работает: сравнивает peek().kind с kind; для eof в
        сообщение подставляется «конец файла» вместо имени вида.

        Возвращает: снятый Token нужного вида.

        Бросает: AsmError с местом лексемы, если вид другой.
        """
        token = self.peek()
        if token.kind != kind:
            wanted = "конец файла" if kind == "eof" else kind
            raise AsmError(
                f"ожидалось {wanted}, а найдено {token.kind}",
                token.line,
                token.column,
            )
        return self.advance()

    def statement(self):
        """Разобрать один оператор программы.

        Зачем нужна: запись в память и выражение начинаются одинаково,
        развилка собрана здесь.

        Как работает: mem в начале и is_assignment() дают assignment();
        иначе expression() и обязательная ";", а pow без записи
        запрещён.

        Возвращает: список Command оператора.

        Бросает: AsmError на пропущенной ";" и на pow вне правой части
        записи.

        Границы: наличие pow проверяется по готовым командам выражения.
        """
        if self.peek().kind == "mem" and self.is_assignment():
            return self.assignment()
        commands = self.expression()
        self.expect(";")
        if any(command.op == "pow" for command in commands):
            token = self.peek()
            raise AsmError(
                "pow записывает результат в память и допустим "
                "только справа от знака =",
                token.line,
                token.column,
            )
        return commands

    def is_assignment(self):
        """Проверить, что оператор — запись в память.

        Зачем нужна: и запись, и чтение начинаются с mem; "=" на
        верхнем уровне скобок отличает запись.

        Как работает: идёт по tokens[pos:] и считает глубину [ и (; "="
        при depth 0 значит запись, ";" или eof при depth 0 — чтение.

        Возвращает: True для записи, False иначе.

        Границы: дойдя до конца списка без решения, возвращает False.
        """
        depth = 0
        for token in self.tokens[self.pos:]:
            if token.kind in ("[", "("):
                depth += 1
            elif token.kind in ("]", ")"):
                depth -= 1
            elif depth == 0 and token.kind == "=":
                return True
            elif depth == 0 and token.kind in (";", "eof"):
                return False
        return False

    def assignment(self):
        """Разобрать запись в память: адрес, значение, команда записи.

        Зачем нужна: запись — единственная конструкция с "=", и порядок
        команд на стеке важен для vm.py.

        Как работает: форма mem [ адрес (+ смещение)? ] = выражение ;.
        Адрес грузится load_const или чтением памяти, правая часть —
        expression. Если последняя команда pow, она сама пишет по
        адресу, и смещение недопустимо; иначе дописывается store_mem со
        смещением.

        Возвращает: команды адреса, команды значения и store_mem (при
        pow — без него).

        Бросает: AsmError на нарушении формы и на смещении при pow;
        координаты берутся у mem в начале записи.

        Границы: пустое значение после "=" не проходит expression.
        """
        line, column = self.peek().line, self.peek().column
        self.expect("mem")
        self.expect("[")
        address = self.address()
        offset = 0
        if self.accept("+"):
            offset = self.expect("number").value
        self.expect("]")
        self.expect("=")
        value = self.expression()
        self.expect(";")
        if value and value[-1].op == "pow":
            if offset:
                raise AsmError(
                    "у pow нет поля B: смещение в левой части недопустимо",
                    line,
                    column,
                )
            return address + value
        return address + value + [Command("store_mem", offset)]

    def address(self):
        """Разобрать адрес записи: число или чтение памяти.

        Зачем нужна: адрес в левой части может быть константой или
        словом из памяти.

        Как работает: number превращается в load_const, всё остальное
        уходит в memory_read.

        Возвращает: список Command, кладущих адрес на стек.

        Бросает: AsmError из memory_read, если форма не mem[число].
        """
        if self.peek().kind == "number":
            value = self.advance().value
            return [Command("load_const", value)]
        return self.memory_read()

    def expression(self):
        """Разобрать значение: число, чтение памяти или pow.

        Зачем нужна: правая часть записи и аргументы pow — одно и то же
        выражение, рекурсия идёт через power.

        Возвращает: список Command, вычисляющих значение.

        Бросает: AsmError, если лексема не начинает выражение.

        Границы: вложенность ограничена только рекурсией Python.
        """
        token = self.peek()
        if token.kind == "number":
            self.advance()
            return [Command("load_const", token.value)]
        if token.kind == "mem":
            return self.memory_read()
        if token.kind == "pow":
            return self.power()
        raise AsmError(
            f"ожидалось выражение, а найдено {token.kind!r}",
            token.line,
            token.column,
        )

    def memory_read(self):
        """Разобрать чтение памяти: mem[адрес-константа].

        Зачем нужна: чтение встречается и в адресе, и в значении, форма
        у него одна.

        Как работает: expect для mem, "[", number и "]"; адрес только
        числом.

        Возвращает: список из одной команды load_mem.

        Бросает: AsmError на любом отклонении от формы.

        Границы: mem[mem[...]] грамматикой не допускается.
        """
        self.expect("mem")
        self.expect("[")
        address = self.expect("number")
        self.expect("]")
        return [Command("load_mem", address.value)]

    def power(self):
        """Разобрать pow(основание, показатель).

        Зачем нужна: pow — единственная операция с двумя аргументами и
        своим порядком на стеке.

        Как работает: expression для основания, запятая, expression для
        показателя, ")". На стек кладутся показатель, затем основание:
        снимаемый первым элемент — основание, как требует спецификация
        УВМ.

        Возвращает: команды показателя, основания и Command("pow").

        Бросает: AsmError из expect и expression на нарушении формы.

        Границы: вне записи pow отклоняет statement.
        """
        self.expect("pow")
        self.expect("(")
        base = self.expression()
        self.expect(",")
        exponent = self.expression()
        self.expect(")")
        return exponent + base + [Command("pow")]


def parse(text):
    """Разобрать текст программы и вернуть список команд.

    Зачем нужна: короткий вход для main.py и тестов; Parser живёт один
    вызов.

    Возвращает: список Command.

    Бросает: AsmError из разбора.

    Границы: то же, что у Parser.parse.
    """
    return Parser(text).parse()
