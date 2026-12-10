
from .base import Command


class ModelMethodCommand(Command):
    """Команда вызова конкретного метода Model."""

    def __init__(self, model, method_name, *args, **kwargs):
        self._model = model
        self._method_name = method_name
        self._args = args
        self._kwargs = kwargs

    def execute(self):
        method = getattr(self._model, self._method_name)

        if not callable(method):
            raise TypeError(
                f"{self._method_name} is not callable"
            )

        return method(*self._args, **self._kwargs)


class ModelCommandGateway:
    """
    Посредник между Controller и Model.
    Каждый вызов метода Model превращается в Command.
    """

    def __init__(self, model, invoker):
        self._model = model
        self._invoker = invoker

    def __getattr__(self, name):
        attribute = getattr(self._model, name)

        # Свойства Model читаем напрямую.
        if not callable(attribute):
            return attribute

        # Вызовы методов оформляем как команды.
        def execute_method(*args, **kwargs):
            command = ModelMethodCommand(
                self._model,
                name,
                *args,
                **kwargs
            )

            return self._invoker.execute(command)

        return execute_method
