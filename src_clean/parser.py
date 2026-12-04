"""Разбор текста программы на учебном ассемблере."""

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
    """Лексема: вид, значение, строка и столбец."""

    def __init__(self, kind, value, line, column):
        """Сохранить атрибуты лексемы."""
        self.kind = kind
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        """Вернуть отладочное представление лексемы."""
        return f"Token({self.kind!r}, {self.value!r})"


def _unknown_symbol(text, position, line, line_start):
    """Сообщить о неизвестном символе с позицией."""
    column = position - line_start + 1
    raise AsmError(
        f"неизвестный символ {text[position]!r}", line, column
    )


def _token_from_match(match, line, line_start):
    """Превратить совпадение регулярки в лексему."""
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
    """Разбить текст программы на список лексем."""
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

    Грамматика::

        программа := оператор*
        оператор  := запись | выражение ";"
        запись    := "mem" "[" адрес ("+" число)? "]" "=" значение ";"
        адрес     := число | "mem" "[" число "]"
        значение  := число | "mem" "[" число "]"
                   | "pow" "(" значение "," значение ")"
    """

    def __init__(self, text):
        """Принять текст программы и подготовить лексемы."""
        self.tokens = tokenize(text)
        self.pos = 0

    def parse(self):
        """Разобрать программу в список команд."""
        commands = []
        while self.peek().kind != "eof":
            commands.extend(self.statement())
        return commands

    def peek(self):
        """Вернуть текущую лексему без сдвига."""
        return self.tokens[self.pos]

    def advance(self):
        """Сдвинуть позицию и вернуть текущую лексему."""
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def accept(self, kind):
        """Сдвинуть позицию, если лексема совпала с ожидаемой."""
        if self.peek().kind == kind:
            return self.advance()
        return None

    def expect(self, kind):
        """Потребовать лексему заданного вида."""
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
        """Разобрать один оператор программы."""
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
        """Проверить, что оператор — запись в память."""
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
        """Разобрать запись в память: адрес, значение, команда записи."""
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
        """Разобрать адрес записи: число или чтение памяти."""
        if self.peek().kind == "number":
            value = self.advance().value
            return [Command("load_const", value)]
        return self.memory_read()

    def expression(self):
        """Разобрать значение: число, чтение памяти или pow."""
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
        """Разобрать чтение памяти: mem[адрес-константа]."""
        self.expect("mem")
        self.expect("[")
        address = self.expect("number")
        self.expect("]")
        return [Command("load_mem", address.value)]

    def power(self):
        """Разобрать pow(основание, показатель).

        На стек кладутся адрес результата (из левой части записи),
        показатель и основание: так снимаемый первым элемент является
        основанием, как требует спецификация УВМ.
        """
        self.expect("pow")
        self.expect("(")
        base = self.expression()
        self.expect(",")
        exponent = self.expression()
        self.expect(")")
        return exponent + base + [Command("pow")]


def parse(text):
    """Разобрать текст программы и вернуть список команд."""
    return Parser(text).parse()
