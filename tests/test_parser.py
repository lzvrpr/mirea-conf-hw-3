"""Тесты разбора текста программы."""

import unittest

from src.errors import AsmError
from src.ir import Command
from src.parser import parse, tokenize


class TokenizeTest(unittest.TestCase):
    """Проверка лексического разбора."""

    def test_numbers_and_punctuation(self):
        """Числа и символы превращаются в лексемы."""
        tokens = tokenize("mem[12] = 3;")
        kinds = [token.kind for token in tokens]
        self.assertEqual(
            kinds, ["mem", "[", "number", "]", "=", "number", ";", "eof"]
        )

    def test_comments_ignored(self):
        """Комментарии не попадают в поток лексем."""
        tokens = tokenize("# строка\n7;")
        self.assertEqual(len(tokens), 3)

    def test_unknown_word(self):
        """Незнакомое слово — синтаксическая ошибка."""
        with self.assertRaises(AsmError):
            tokenize("load 5;")

    def test_unknown_symbol(self):
        """Неизвестный символ не пропускается молча."""
        with self.assertRaises(AsmError) as context:
            tokenize("mem[1] = -2;")
        self.assertIn("неизвестный символ", str(context.exception))

    def test_unknown_trailing_symbol(self):
        """Неизвестный символ в конце файла тоже ошибка."""
        with self.assertRaises(AsmError) as context:
            tokenize("5; @")
        self.assertIn("неизвестный символ", str(context.exception))


class ParseTest(unittest.TestCase):
    """Проверка синтаксического разбора."""

    def test_constant(self):
        """Число превращается в загрузку константы."""
        self.assertEqual(parse("886;"), [Command("load_const", 886)])

    def test_memory_read(self):
        """Чтение памяти даёт одну команду с адресом в поле B."""
        self.assertEqual(parse("mem[676];"), [Command("load_mem", 676)])

    def test_store(self):
        """Запись разворачивается в адрес, значение и store."""
        commands = parse("mem[100] = 5;")
        self.assertEqual(
            commands,
            [
                Command("load_const", 100),
                Command("load_const", 5),
                Command("store_mem", 0),
            ],
        )

    def test_store_offset(self):
        """Смещение из левой части уходит в поле B команды записи."""
        commands = parse("mem[100 + 104] = 5;")
        self.assertEqual(commands[-1], Command("store_mem", 104))

    def test_pow_order(self):
        """Операция pow кладёт показатель и основание перед командой."""
        commands = parse("mem[0] = pow(2, 10);")
        self.assertEqual(
            commands,
            [
                Command("load_const", 0),
                Command("load_const", 10),
                Command("load_const", 2),
                Command("pow"),
            ],
        )

    def test_pow_with_offset(self):
        """Смещение вместе с pow отвергается."""
        with self.assertRaises(AsmError):
            parse("mem[0 + 4] = pow(2, 10);")

    def test_pow_without_store(self):
        """Операция pow недопустима в чистом выражении."""
        with self.assertRaises(AsmError):
            parse("pow(2, 10);")

    def test_missing_semicolon(self):
        """Пропущенная точка с запятой — ошибка."""
        with self.assertRaises(AsmError):
            parse("5")

    def test_bad_character(self):
        """Неизвестный символ отмечается с номером строки."""
        with self.assertRaises(AsmError) as context:
            parse("5;\n$x;")
        self.assertIn("строка 2", str(context.exception))

    def test_empty_program(self):
        """Пустая программа даёт пустой список команд."""
        self.assertEqual(parse("  # только комментарий\n"), [])

    def test_nested_read(self):
        """Адрес записи может браться из памяти."""
        commands = parse("mem[mem[0] + 4] = 7;")
        self.assertEqual(commands[0], Command("load_mem", 0))
        self.assertEqual(commands[-1], Command("store_mem", 4))


if __name__ == "__main__":
    unittest.main()
