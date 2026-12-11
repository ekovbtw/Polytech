
from .base import Command


class ModelMethodCommand(Command):
    """Команда вызова конкретного метода Model."""

    def __init__(self, model, method_name, *args, **kwargs):
        self._model = model
        self._method_name = method_name
        self._args = args
        self._kwargs = kwargs

        self._before_snapshot = None
        self._affected_rows = set()
        self._undoable = False

    @property
    def model(self):
        return self._model

    @property
    def undoable(self):
        return self._undoable

    def execute(self):
        method = getattr(self._model, self._method_name)

        if not callable(method):
            raise TypeError(
                f"{self._method_name} is not callable"
            )

        self._before_snapshot = None
        self._affected_rows.clear()
        self._undoable = False

        can_snapshot = (
            callable(getattr(self._model, "create_snapshot", None))
            and callable(getattr(self._model, "restore_snapshot", None))
        )

        before = (
            self._model.create_snapshot()
            if can_snapshot
            else None
        )

        result = method(*self._args, **self._kwargs)

        if before is not None:
            after = self._model.create_snapshot()

            if before["lines"] != after["lines"]:
                self._before_snapshot = before

                self._affected_rows = {
                    before["cursor_row"],
                    after["cursor_row"]
                }

                self._undoable = True

        return result

    def undo(self):
        if not self._undoable:
            return False

        self._model.restore_snapshot(self._before_snapshot)
        return True

    def affects_line(self, model, row):
        return (
            self._model is model
            and row in self._affected_rows
            and self._undoable
        )


class ModelCommandGateway:
    """Посредник между Controller и Model."""

    def __init__(self, model, invoker):
        self._model = model
        self._invoker = invoker

    def __getattr__(self, name):
        attribute = getattr(self._model, name)

        if not callable(attribute):
            return attribute

        def execute_method(*args, **kwargs):
            command = ModelMethodCommand(
                self._model,
                name,
                *args,
                **kwargs
            )

            return self._invoker.execute(command)

        return execute_method
