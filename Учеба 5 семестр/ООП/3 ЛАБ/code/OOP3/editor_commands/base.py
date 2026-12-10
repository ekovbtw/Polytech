
from abc import ABC, abstractmethod


class Command(ABC):
    """Базовый интерфейс паттерна Command."""

    @abstractmethod
    def execute(self):
        pass


class CommandInvoker:
    """Объект, запускающий команды."""

    def execute(self, command: Command):
        if not isinstance(command, Command):
            raise TypeError("Expected Command object")

        return command.execute()
