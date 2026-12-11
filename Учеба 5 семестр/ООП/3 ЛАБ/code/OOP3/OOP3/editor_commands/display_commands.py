
from .base import Command


class ToggleLineNumbersCommand(Command):
    """Включает или выключает нумерацию строк."""

    def __init__(self, controller):
        self._controller = controller

    def execute(self):
        self._controller.line_numbers = (
            not self._controller.line_numbers
        )

        return self._controller.line_numbers
