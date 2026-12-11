
import pytest

from model import TextModel
from controller import Controller
from editor_commands import CommandHistory


@pytest.fixture(autouse=True)
def reset_history():
    history = CommandHistory()
    history.clear()
    yield
    history.clear()


def create_controller(model):
    return Controller(model, None, None)


def test_u_undoes_last_delete():
    model = TextModel("Hello")
    controller = create_controller(model)

    controller.handle_key("x")
    assert model.get_text() == "ello"

    controller.handle_key("u")
    assert model.get_text() == "Hello"


def test_insert_session_is_one_undo_operation():
    model = TextModel("Hello")
    model.set_cursor(0, 5)

    controller = create_controller(model)

    controller.handle_key("i")
    controller.handle_key("!")
    controller.handle_key("?")
    controller.handle_key("ESC")

    assert model.get_text() == "Hello!?"

    controller.handle_key("u")

    assert model.get_text() == "Hello"


def test_U_restores_current_line():
    model = TextModel("First\nSecond")
    model.set_cursor(1, 6)

    controller = create_controller(model)

    controller.handle_key("i")
    controller.handle_key("!")
    controller.handle_key("?")
    controller.handle_key("ESC")

    assert model.get_text() == "First\nSecond!?"

    controller.handle_key("U")

    assert model.get_text() == "First\nSecond"


def test_U_does_not_change_other_lines():
    model = TextModel("First\nSecond")
    controller = create_controller(model)

    model.set_cursor(0, 5)
    controller.handle_key("i")
    controller.handle_key("!")
    controller.handle_key("ESC")

    model.set_cursor(1, 6)
    controller.handle_key("i")
    controller.handle_key("?")
    controller.handle_key("ESC")

    controller.handle_key("U")

    assert model.get_text() == "First!\nSecond"


def test_e_bang_discards_changes_and_clears_history(tmp_path):
    path = tmp_path / "test.txt"
    path.write_text("Original", encoding="cp1251")

    model = TextModel()
    model.load_file(path)
    model.set_cursor(0, 8)

    controller = create_controller(model)

    controller.handle_key("i")
    controller.handle_key("!")
    controller.handle_key("ESC")

    assert model.get_text() == "Original!"

    controller.handle_key(":")
    controller.handle_key("e")
    controller.handle_key("!")
    controller.handle_key("ENTER")

    assert model.get_text() == "Original"
    assert controller.command_invoker.history.size == 0
