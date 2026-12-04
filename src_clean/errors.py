"""Ошибки учебной виртуальной машины."""


class AsmError(Exception):
    """Синтаксическая ошибка в тексте программы на ассемблере."""

    def __init__(self, message, line=0, column=0):
        """Собрать сообщение с указанием места ошибки."""
        self.line = line
        self.column = column
        self.message = message
        super().__init__(self._format())

    def _format(self):
        """Вернуть сообщение вида «строка 3, столбец 5: текст»."""
        if not self.line:
            return self.message
        return f"строка {self.line}, столбец {self.column}: {self.message}"


class VMError(Exception):
    """Ошибка времени исполнения виртуальной машины."""
