
from editor_commands import (
    Command,
    CommandInvoker,
    ModelMethodCommand,
    ModelCommandGateway,
    ToggleLineNumbersCommand
)


class FakeCommand(Command):
    def __init__(self):
        self.executed = False

    def execute(self):
        self.executed = True
        return "success"


class FakeModel:
    def __init__(self):
        self.value = 10

    def add(self, number):
        self.value += number
        return self.value


class RecordingInvoker(CommandInvoker):
    def __init__(self):
        self.commands = []

    def execute(self, command):
        self.commands.append(command)
        return super().execute(command)


def test_command_invoker():
    command = FakeCommand()
    invoker = CommandInvoker()

    result = invoker.execute(command)

    assert result == "success"
    assert command.executed is True


def test_model_method_command():
    model = FakeModel()

    command = ModelMethodCommand(
        model,
        "add",
        5
    )

    assert command.execute() == 15
    assert model.value == 15


def test_model_command_gateway():
    model = FakeModel()
    invoker = RecordingInvoker()

    gateway = ModelCommandGateway(model, invoker)

    result = gateway.add(7)

    assert result == 17
    assert model.value == 17

    assert len(invoker.commands) == 1
    assert isinstance(
        invoker.commands[0],
        ModelMethodCommand
    )


def test_toggle_line_numbers_command():
    class FakeController:
        line_numbers = False

    controller = FakeController()
    invoker = CommandInvoker()

    command = ToggleLineNumbersCommand(controller)

    assert invoker.execute(command) is True
    assert controller.line_numbers is True

    assert invoker.execute(command) is False
    assert controller.line_numbers is False
