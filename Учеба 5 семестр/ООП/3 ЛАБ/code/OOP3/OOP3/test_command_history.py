
import pytest

from model import TextModel
from editor_commands import (
    CommandHistory,
    CommandInvoker,
    ModelMethodCommand
)


@pytest.fixture(autouse=True)
def clear_history():
    CommandHistory().clear()


def test_singleton_instance():
    first = CommandHistory()
    second = CommandHistory()

    assert first is second


def test_undo_last_command():
    model = TextModel("Hello")
    model.set_cursor(0, 5)

    invoker = CommandInvoker()

    invoker.execute(
        ModelMethodCommand(model, "insert_text", "!")
    )

    assert model.get_text() == "Hello!"

    assert invoker.undo(model) is True
    assert model.get_text() == "Hello"


def test_undo_multiple_commands():
    model = TextModel("Hello")
    model.set_cursor(0, 5)

    invoker = CommandInvoker()

    invoker.execute(
        ModelMethodCommand(model, "insert_text", "!")
    )

    invoker.execute(
        ModelMethodCommand(model, "insert_text", "?")
    )

    assert model.get_text() == "Hello!?"

    invoker.undo(model)
    assert model.get_text() == "Hello!"

    invoker.undo(model)
    assert model.get_text() == "Hello"


def test_undo_ignores_cursor_movement():
    model = TextModel("Hello")
    history = CommandHistory()
    invoker = CommandInvoker()

    invoker.execute(
        ModelMethodCommand(model, "move_right")
    )

    assert history.size == 0
    assert invoker.undo(model) is False


def test_grouped_commands_undo():
    model = TextModel("Hello")
    model.set_cursor(0, 5)

    invoker = CommandInvoker()

    invoker.begin_group(model)

    invoker.execute(
        ModelMethodCommand(model, "insert_char", "A")
    )

    invoker.execute(
        ModelMethodCommand(model, "insert_char", "B")
    )

    invoker.execute(
        ModelMethodCommand(model, "insert_char", "C")
    )

    invoker.end_group()

    assert model.get_text() == "HelloABC"
    assert invoker.history.size == 1

    invoker.undo(model)

    assert model.get_text() == "Hello"


def test_undo_current_line():
    model = TextModel("Hello\nWorld")
    model.set_cursor(0, 5)

    invoker = CommandInvoker()

    invoker.execute(
        ModelMethodCommand(model, "insert_text", "!")
    )

    invoker.execute(
        ModelMethodCommand(model, "insert_text", "?")
    )

    assert model.get_text() == "Hello!?\nWorld"

    assert invoker.undo_line(model, 0) is True

    assert model.get_text() == "Hello\nWorld"


def test_undo_empty_history():
    model = TextModel("Hello")
    invoker = CommandInvoker()

    assert invoker.undo(model) is False


def test_undo_preserves_cp1251():
    model = TextModel("Привет", encoding="cp1251")
    model.set_cursor(0, 6)

    invoker = CommandInvoker()

    invoker.execute(
        ModelMethodCommand(model, "insert_text", " мир")
    )

    invoker.undo(model)

    assert model.get_text() == "Привет"
    assert model._lines[0].text == "Привет"


def test_history_clear():
    model = TextModel("Hello")
    model.set_cursor(0, 5)

    invoker = CommandInvoker()

    invoker.execute(
        ModelMethodCommand(model, "insert_text", "!")
    )

    assert invoker.history.size == 1

    invoker.clear_history(model)

    assert invoker.history.size == 0
    assert invoker.undo(model) is False
