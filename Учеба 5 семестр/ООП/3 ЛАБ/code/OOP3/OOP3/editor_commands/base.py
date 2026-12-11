
from abc import ABC, abstractmethod

from .history import CommandHistory


class Command(ABC):
    """Базовый интерфейс паттерна Command."""

    @abstractmethod
    def execute(self):
        pass


class CommandInvoker:
    """Исполнитель команд с поддержкой истории."""

    def __init__(self):
        self._history = CommandHistory()

    @property
    def history(self):
        return self._history

    def execute(self, command: Command):
        if not isinstance(command, Command):
            raise TypeError("Expected Command object")

        result = command.execute()

        if getattr(command, "undoable", False):
            self._history.add(command)

        return result

    def begin_group(self, model):
        self._history.begin_group(model)

    def end_group(self):
        return self._history.end_group()

    def undo(self, model=None):
        return self._history.undo(model)

    def undo_line(self, model, row):
        return self._history.undo_line(model, row)

    def undo_all(self, model):
        return self._history.undo_all(model)

    def clear_history(self, model=None):
        self._history.clear(model)
