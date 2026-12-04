"""Тесты разбора текста программы."""  # докстринг

import unittest  # импорт unittest

from src.errors import AsmError  # импорт AsmError из src.errors
from src.ir import Command  # импорт Command из src.ir
from src.parser import parse, tokenize  # импорт parse, tokenize из src.parser


class TokenizeTest(unittest.TestCase):  # класс TokenizeTest
    """Проверка лексического разбора."""  # докстринг

    def test_numbers_and_punctuation(self):  # метод test_numbers_and_punctuati…
        """Числа и символы превращаются в лексемы."""  # докстринг
        tokens = tokenize("mem[12] = 3;")  # присваивание tokens
        kinds = [token.kind for token in tokens]  # присваивание kinds
        self.assertEqual(  # вызов assertEqual
            # выражение
            kinds, ["mem", "[", "number", "]", "=", "number", ";", "eof"]
        )  # конец

    def test_comments_ignored(self):  # метод test_comments_ignored
        """Комментарии не попадают в поток лексем."""  # докстринг
        tokens = tokenize("# строка\n7;")  # присваивание tokens
        self.assertEqual(len(tokens), 3)  # вызов assertEqual

    def test_unknown_word(self):  # метод test_unknown_word
        """Незнакомое слово — синтаксическая ошибка."""  # докстринг
        with self.assertRaises(AsmError):  # контекст: self.assertRaises(AsmErr…
            tokenize("load 5;")  # вызов tokenize

    def test_unknown_symbol(self):  # метод test_unknown_symbol
        """Неизвестный символ не пропускается молча."""  # докстринг
        with self.assertRaises(AsmError) as context:  # контекст: self.assertRa…
            tokenize("mem[1] = -2;")  # вызов tokenize
        # вызов assertIn
        self.assertIn("неизвестный символ", str(context.exception))

    def test_unknown_trailing_symbol(self):  # метод test_unknown_trailing_symb…
        # докстринг
        """Неизвестный символ в конце файла тоже ошибка."""
        with self.assertRaises(AsmError) as context:  # контекст: self.assertRa…
            tokenize("5; @")  # вызов tokenize
        # вызов assertIn
        self.assertIn("неизвестный символ", str(context.exception))


class ParseTest(unittest.TestCase):  # класс ParseTest
    """Проверка синтаксического разбора."""  # докстринг

    def test_constant(self):  # метод test_constant
        """Число превращается в загрузку константы."""  # докстринг
        # вызов assertEqual
        self.assertEqual(parse("886;"), [Command("load_const", 886)])

    def test_memory_read(self):  # метод test_memory_read
        # докстринг
        """Чтение памяти даёт одну команду с адресом в поле B."""
        # вызов assertEqual
        self.assertEqual(parse("mem[676];"), [Command("load_mem", 676)])

    def test_store(self):  # метод test_store
        # докстринг
        """Запись разворачивается в адрес, значение и store."""
        commands = parse("mem[100] = 5;")  # присваивание commands
        self.assertEqual(  # вызов assertEqual
            commands,  # аргумент
            [  # начало
                Command("load_const", 100),  # вызов Command
                Command("load_const", 5),  # вызов Command
                Command("store_mem", 0),  # вызов Command
            ],  # аргумент
        )  # конец

    def test_store_offset(self):  # метод test_store_offset
        # докстринг
        """Смещение из левой части уходит в поле B команды записи."""
        commands = parse("mem[100 + 104] = 5;")  # присваивание commands
        # вызов assertEqual
        self.assertEqual(commands[-1], Command("store_mem", 104))

    def test_pow_order(self):  # метод test_pow_order
        # докстринг
        """pow кладёт показатель и основание перед командой."""
        commands = parse("mem[0] = pow(2, 10);")  # присваивание commands
        self.assertEqual(  # вызов assertEqual
            commands,  # аргумент
            [  # начало
                Command("load_const", 0),  # вызов Command
                Command("load_const", 10),  # вызов Command
                Command("load_const", 2),  # вызов Command
                Command("pow"),  # вызов Command
            ],  # аргумент
        )  # конец

    def test_pow_with_offset(self):  # метод test_pow_with_offset
        """Смещение вместе с pow отвергается."""  # докстринг
        with self.assertRaises(AsmError):  # контекст: self.assertRaises(AsmErr…
            parse("mem[0 + 4] = pow(2, 10);")  # вызов parse

    def test_pow_without_store(self):  # метод test_pow_without_store
        """pow недопустим в чистом выражении."""  # докстринг
        with self.assertRaises(AsmError):  # контекст: self.assertRaises(AsmErr…
            parse("pow(2, 10);")  # вызов parse

    def test_missing_semicolon(self):  # метод test_missing_semicolon
        """Пропущенная точка с запятой — ошибка."""  # докстринг
        with self.assertRaises(AsmError):  # контекст: self.assertRaises(AsmErr…
            parse("5")  # вызов parse

    def test_bad_character(self):  # метод test_bad_character
        # докстринг
        """Неизвестный символ отмечается с номером строки."""
        with self.assertRaises(AsmError) as context:  # контекст: self.assertRa…
            parse("5;\n$x;")  # вызов parse
        # вызов assertIn
        self.assertIn("строка 2", str(context.exception))

    def test_empty_program(self):  # метод test_empty_program
        # докстринг
        """Пустая программа даёт пустой список команд."""
        # вызов assertEqual
        self.assertEqual(parse("  # только комментарий\n"), [])

    def test_nested_read(self):  # метод test_nested_read
        """Адрес записи может браться из памяти."""  # докстринг
        commands = parse("mem[mem[0] + 4] = 7;")  # присваивание commands
        # вызов assertEqual
        self.assertEqual(commands[0], Command("load_mem", 0))
        # вызов assertEqual
        self.assertEqual(commands[-1], Command("store_mem", 4))


if __name__ == "__main__":  # если __name__ == "__main__"
    unittest.main()  # вызов unittest
