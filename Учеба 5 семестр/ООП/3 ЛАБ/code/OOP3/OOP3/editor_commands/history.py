
class CommandGroup:
    """Группа команд, отменяемая как одна операция."""

    def __init__(self, commands):
        self._commands = list(commands)

    @property
    def model(self):
        return self._commands[0].model

    def undo(self):
        for command in reversed(self._commands):
            command.undo()

    def affects_line(self, model, row):
        return any(
            command.affects_line(model, row)
            for command in self._commands
        )


class CommandHistory:
    """Singleton для хранения истории выполненных команд."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return

        self._undo_stack = []
        self._active_group = None
        self._active_model = None
        self._initialized = True

    def add(self, command):
        """Добавляет выполненную команду в историю."""

        if self._active_group is not None:
            if command.model is not self._active_model:
                raise RuntimeError("Different models in command group")

            self._active_group.append(command)
        else:
            self._undo_stack.append(command)

    def begin_group(self, model):
        """Начинает составную операцию."""

        if self._active_group is not None:
            raise RuntimeError("Command group already started")

        self._active_group = []
        self._active_model = model

    def end_group(self):
        """Завершает составную операцию."""

        if self._active_group is None:
            return False

        commands = self._active_group

        self._active_group = None
        self._active_model = None

        if not commands:
            return False

        if len(commands) == 1:
            self._undo_stack.append(commands[0])
        else:
            self._undo_stack.append(CommandGroup(commands))

        return True

    def undo(self, model=None):
        """Отменяет последнюю команду."""

        if self._active_group is not None:
            self.end_group()

        if not self._undo_stack:
            return False

        command = self._undo_stack[-1]

        if model is not None and command.model is not model:
            return False

        self._undo_stack.pop()
        command.undo()

        return True

    def undo_line(self, model, row):
        """Отменяет последовательные изменения текущей строки."""

        if self._active_group is not None:
            self.end_group()

        undone = False

        while self._undo_stack:
            command = self._undo_stack[-1]

            if command.model is not model:
                break

            if not command.affects_line(model, row):
                break

            self._undo_stack.pop()
            command.undo()
            undone = True

        return undone

    def undo_all(self, model):
        """Отменяет всю историю указанной модели."""

        if self._active_group is not None:
            self.end_group()

        undone = False

        while self._undo_stack:
            command = self._undo_stack[-1]

            if command.model is not model:
                break

            self._undo_stack.pop()
            command.undo()
            undone = True

        return undone

    def clear(self, model=None):
        """Очищает историю."""

        if model is None:
            self._undo_stack.clear()
            self._active_group = None
            self._active_model = None
            return

        self._undo_stack = [
            command
            for command in self._undo_stack
            if command.model is not model
        ]

        if self._active_model is model:
            self._active_group = None
            self._active_model = None

    @property
    def size(self):
        return len(self._undo_stack)
