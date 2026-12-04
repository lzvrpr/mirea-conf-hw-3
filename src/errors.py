"""Ошибки учебной виртуальной машины."""  # докстринг


class AsmError(Exception):  # класс AsmError
    # докстринг
    """Синтаксическая ошибка в тексте программы на ассемблере."""

    def __init__(self, message, line=0, column=0):  # метод __init__
        # докстринг
        """Собрать сообщение с указанием места ошибки."""
        self.line = line  # поле line
        self.column = column  # поле column
        self.message = message  # поле message
        super().__init__(self._format())  # инициализация базы

    def _format(self):  # метод _format
        # докстринг
        """Вернуть сообщение вида «строка 3, столбец 5: текст»."""
        if not self.line:  # если not self.line
            return self.message  # вернуть self.message
        # вернуть f"строка {self.line}, столбец {self.column}: {s…
        return f"строка {self.line}, столбец {self.column}: {self.message}"


class VMError(Exception):  # класс VMError
    """Ошибка времени исполнения виртуальной машины."""  # докстринг
