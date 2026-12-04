"""Разбор текста программы на учебном ассемблере."""  # докстринг

import re  # импорт re

from .errors import AsmError  # импорт AsmError из .errors
from .ir import Command  # импорт Command из .ir

TOKEN_RE = re.compile(  # константа TOKEN_RE
    r"""
    (?P<space>\s+)
  | (?P<comment>\#[^\n]*)
  | (?P<number>\d+)
  | (?P<word>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<punct>[][()+,;=])
    """,
    re.VERBOSE,  # вызов re
)  # конец

KEYWORDS = {"mem", "pow"}  # константа KEYWORDS


class Token:  # класс Token
    """Лексема: вид, значение, строка и столбец."""  # докстринг

    def __init__(self, kind, value, line, column):  # метод __init__
        """Сохранить атрибуты лексемы."""  # докстринг
        self.kind = kind  # поле kind
        self.value = value  # поле value
        self.line = line  # поле line
        self.column = column  # поле column

    def __repr__(self):  # метод __repr__
        """Вернуть отладочное представление лексемы."""  # докстринг
        return f"Token({self.kind!r}, {self.value!r})"  # вернуть f"Token({self…


def _unknown_symbol(text, position, line, line_start):  # ошибка символа
    """Сообщить о неизвестном символе с позицией."""  # докстринг
    column = position - line_start + 1  # столбец символа
    raise AsmError(  # ошибка разбора
        f"неизвестный символ {text[position]!r}", line, column
    )  # конец ошибки


def _token_from_match(match, line, line_start):  # лексема из совпадения
    """Превратить совпадение регулярки в лексему."""  # докстринг
    kind = match.lastgroup  # вид лексемы
    value = match.group()  # текст лексемы
    column = match.start() - line_start + 1  # столбец лексемы
    if kind == "punct":  # пунктуация
        return Token(value, value, line, column)  # лексема пунктуации
    if kind == "number":  # число
        return Token("number", int(value), line, column)  # лексема числа
    if value in KEYWORDS:  # ключевое слово
        return Token(value, value, line, column)  # лексема слова
    raise AsmError(  # неизвестное слово
        f"неизвестное слово {value!r}", line, column
    )  # конец ошибки


def tokenize(text):  # функция tokenize
    """Разбить текст программы на список лексем."""  # докстринг
    tokens = []  # список лексем
    line = 1  # текущая строка
    line_start = 0  # начало строки
    position = 0  # позиция в тексте
    for match in TOKEN_RE.finditer(text):  # обход совпадений
        if match.start() != position:  # пропуск в тексте
            _unknown_symbol(text, position, line, line_start)  # ошибка
        position = match.end()  # конец совпадения
        kind = match.lastgroup  # вид лексемы
        value = match.group()  # текст лексемы
        if kind == "space":  # пробелы
            if "\n" in value:  # перевод строки
                line += value.count("\n")  # счётчик строк
                line_start = match.start() + value.rindex("\n") + 1  # начало
            continue  # пробел пропускаем
        if kind == "comment":  # комментарий
            continue  # комментарий пропускаем
        tokens.append(_token_from_match(match, line, line_start))  # лексема
    if position != len(text):  # хвост текста
        _unknown_symbol(text, position, line, line_start)  # ошибка
    tokens.append(Token("eof", None, line, 1))  # конец файла
    return tokens  # список лексем


class Parser:  # класс Parser
    """Рекурсивный спуск по грамматике учебного ассемблера.

    Грамматика::

        программа := оператор*
        оператор  := запись | выражение ";"
        запись    := "mem" "[" адрес ("+" число)? "]" "=" значение ";"
        адрес     := число | "mem" "[" число "]"
        значение  := число | "mem" "[" число "]"
                   | "pow" "(" значение "," значение ")"
    """

    def __init__(self, text):  # метод __init__
        # докстринг
        """Принять текст программы и подготовить лексемы."""
        self.tokens = tokenize(text)  # поле tokens
        self.pos = 0  # поле pos

    def parse(self):  # метод parse
        """Разобрать программу в список команд."""  # докстринг
        commands = []  # присваивание commands
        while self.peek().kind != "eof":  # пока self.peek().kind != "eof"
            commands.extend(self.statement())  # добавление в commands
        return commands  # вернуть commands

    def peek(self):  # метод peek
        """Вернуть текущую лексему без сдвига."""  # докстринг
        return self.tokens[self.pos]  # вернуть self.tokens[self.pos]

    def advance(self):  # метод advance
        # докстринг
        """Сдвинуть позицию и вернуть текущую лексему."""
        token = self.tokens[self.pos]  # присваивание token
        self.pos += 1  # увеличить pos
        return token  # вернуть token

    def accept(self, kind):  # метод accept
        # докстринг
        """Сдвинуть позицию, если лексема совпала с ожидаемой."""
        if self.peek().kind == kind:  # если self.peek().kind == kind
            return self.advance()  # вернуть self.advance()
        return None  # вернуть None

    def expect(self, kind):  # метод expect
        """Потребовать лексему заданного вида."""  # докстринг
        token = self.peek()  # присваивание token
        if token.kind != kind:  # если token.kind != kind
            # присваивание wanted
            wanted = "конец файла" if kind == "eof" else kind
            raise AsmError(  # ошибка AsmError
                # сообщение
                f"ожидалось {wanted}, а найдено {token.kind}",
                token.line,  # вызов token
                token.column,  # вызов token
            )  # конец
        return self.advance()  # вернуть self.advance()

    def statement(self):  # метод statement
        """Разобрать один оператор программы."""  # докстринг
        # Оператор может начинаться с mem и быть либо записью, либо
        # чтением. Форма определяется по наличию "=" до ";".
        # если self.peek().kind == "mem" and self.is_assignmen…
        if self.peek().kind == "mem" and self.is_assignment():
            return self.assignment()  # вернуть self.assignment()
        commands = self.expression()  # присваивание commands
        self.expect(";")  # вызов expect
        # если any(command.op == "pow" for command in commands)
        if any(command.op == "pow" for command in commands):
            token = self.peek()  # присваивание token
            raise AsmError(  # ошибка AsmError
                # сообщение
                "pow записывает результат в память и допустим "
                "только справа от знака =",  # элемент
                token.line,  # вызов token
                token.column,  # вызов token
            )  # конец
        return commands  # вернуть commands

    def is_assignment(self):  # метод is_assignment
        """Проверить, что оператор — запись в память."""  # докстринг
        depth = 0  # присваивание depth
        for token in self.tokens[self.pos:]:  # цикл: token in self.tokens[self…
            if token.kind in ("[", "("):  # если token.kind in ("[", "(")
                depth += 1  # накопление depth
            elif token.kind in ("]", ")"):  # иначе если token.kind in ("]", ")…
                depth -= 1  # выражение
            elif depth == 0 and token.kind == "=":  # иначе если depth == 0 and…
                return True  # вернуть True
            # иначе если depth == 0 and token.kind in (";", "eof")
            elif depth == 0 and token.kind in (";", "eof"):
                return False  # вернуть False
        return False  # вернуть False

    def assignment(self):  # метод assignment
        # докстринг
        """Разобрать запись в память: адрес, значение, команда записи."""
        # выражение
        line, column = self.peek().line, self.peek().column
        self.expect("mem")  # вызов expect
        self.expect("[")  # вызов expect
        address = self.address()  # присваивание address
        offset = 0  # присваивание offset
        if self.accept("+"):  # если self.accept("+")
            offset = self.expect("number").value  # присваивание offset
        self.expect("]")  # вызов expect
        self.expect("=")  # вызов expect
        value = self.expression()  # присваивание value
        self.expect(";")  # вызов expect
        if value and value[-1].op == "pow":  # если value and value[-1].op == "…
            if offset:  # если offset
                raise AsmError(  # ошибка AsmError
                    # элемент
                    "у pow нет поля B: смещение в левой части недопустимо",
                    line,  # аргумент
                    column,  # аргумент
                )  # конец
            return address + value  # вернуть address + value
        # вернуть address + value + [Command("store_mem", offset)]
        return address + value + [Command("store_mem", offset)]

    def address(self):  # метод address
        # докстринг
        """Разобрать адрес записи: число или чтение памяти."""
        if self.peek().kind == "number":  # если self.peek().kind == "number"
            value = self.advance().value  # присваивание value
            return [Command("load_const", value)]  # вернуть [Command("load_con…
        return self.memory_read()  # вернуть self.memory_read()

    def expression(self):  # метод expression
        # докстринг
        """Разобрать значение: число, чтение памяти или pow."""
        token = self.peek()  # присваивание token
        if token.kind == "number":  # если token.kind == "number"
            self.advance()  # вызов advance
            return [Command("load_const", token.value)]  # вернуть [Command("lo…
        if token.kind == "mem":  # если token.kind == "mem"
            return self.memory_read()  # вернуть self.memory_read()
        if token.kind == "pow":  # если token.kind == "pow"
            return self.power()  # вернуть self.power()
        raise AsmError(  # ошибка AsmError
            # сообщение
            f"ожидалось выражение, а найдено {token.kind!r}",
            token.line,  # вызов token
            token.column,  # вызов token
        )  # конец

    def memory_read(self):  # метод memory_read
        # докстринг
        """Разобрать чтение памяти: mem[адрес-константа]."""
        self.expect("mem")  # вызов expect
        self.expect("[")  # вызов expect
        address = self.expect("number")  # присваивание address
        self.expect("]")  # вызов expect
        return [Command("load_mem", address.value)]  # вернуть [Command("load_m…

    def power(self):  # метод power
        """Разобрать pow(основание, показатель).

        На стек кладутся адрес результата (из левой части записи),
        показатель и основание: так снимаемый первым элемент является
        основанием, как требует спецификация УВМ.
        """
        self.expect("pow")  # вызов expect
        self.expect("(")  # вызов expect
        base = self.expression()  # присваивание base
        self.expect(",")  # вызов expect
        exponent = self.expression()  # присваивание exponent
        self.expect(")")  # вызов expect
        return exponent + base + [Command("pow")]  # вернуть exponent + base +…


def parse(text):  # функция parse
    # докстринг
    """Разобрать текст программы и вернуть список команд."""
    return Parser(text).parse()  # вернуть Parser(text).parse()
