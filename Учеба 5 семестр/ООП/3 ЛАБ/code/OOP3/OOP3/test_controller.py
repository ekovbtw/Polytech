
from controller import Controller
from model import TextModel


class DummyTerminal:
    def get_key(self):
        return "ESC"

    def set_cursor_visible(self, visible):
        pass


class DummyView:
    def render(self, *args, **kwargs):
        pass


def create_controller(text=""):
    model = TextModel(text)

    controller = Controller(
        model,
        DummyView(),
        DummyTerminal()
    )

    return controller, model


def enter_command(controller, command):
    controller.handle_key(":")

    for char in command:
        controller.handle_key(char)

    controller.handle_key("ENTER")


def test_normal_navigation():
    controller, model = create_controller("abc\ndef")

    controller.handle_key("RIGHT")
    assert model.cursor_col == 1

    controller.handle_key("DOWN")
    assert model.cursor_row == 1


def test_insert_mode():
    controller, model = create_controller("abc")

    controller.handle_key("i")

    assert controller.mode == "INSERT"

    controller.handle_key("X")
    controller.handle_key("ESC")

    assert controller.mode == "NORMAL"
    assert model.get_text() == "Xabc"


def test_open_line_below():
    controller, model = create_controller("abc")

    controller.handle_key("o")

    assert model.get_text() == "abc\n"
    assert controller.mode == "INSERT"

    controller.handle_key("X")
    controller.handle_key("ESC")

    assert model.get_text() == "abc\nX"


def test_delete_line():
    controller, model = create_controller("one\ntwo")

    controller.handle_key("d")
    controller.handle_key("d")

    assert model.get_text() == "two"


def test_delete_word():
    controller, model = create_controller("one two")

    controller.handle_key("d")
    controller.handle_key("i")
    controller.handle_key("w")

    assert model.get_text() == "two"


def test_copy_line_and_paste():
    controller, model = create_controller("one\ntwo")

    controller.handle_key("y")
    controller.handle_key("y")
    controller.handle_key("p")

    assert model.get_text() == "one\none\ntwo"


def test_search_forward():
    controller, model = create_controller(
        "first\nneedle\nlast"
    )

    controller.handle_key("/")

    for char in "needle":
        controller.handle_key(char)

    controller.handle_key("ENTER")

    assert model.cursor_row == 1
    assert controller.mode == "NORMAL"


def test_search_backward():
    controller, model = create_controller(
        "first\nneedle\nlast"
    )

    model.goto_file_end()

    controller.handle_key("?")

    for char in "needle":
        controller.handle_key(char)

    controller.handle_key("ENTER")

    assert model.cursor_row == 1


def test_repeat_search():
    controller, model = create_controller(
        "needle one\nother\nneedle two"
    )

    controller.handle_key("/")

    for char in "needle":
        controller.handle_key(char)

    controller.handle_key("ENTER")

    assert model.cursor_row == 0

    controller.handle_key("n")

    assert model.cursor_row == 2


def test_numbered_goto():
    controller, model = create_controller(
        "one\ntwo\nthree"
    )

    controller.handle_key("1")
    controller.handle_key("0")
    controller.handle_key("G")

    assert model.cursor_row == 2


def test_toggle_line_numbers():
    controller, model = create_controller("one")

    enter_command(controller, "set num")

    assert controller.line_numbers is True

    enter_command(controller, "set num")

    assert controller.line_numbers is False


def test_modified_quit_guard():
    controller, model = create_controller("text")

    model.insert_char("!")

    enter_command(controller, "q")

    assert controller.should_quit is False
    assert "No write" in controller.message


def test_force_quit():
    controller, model = create_controller("text")

    model.insert_char("!")

    enter_command(controller, "q!")

    assert controller.should_quit is True


def test_save_file(tmp_path):
    controller, model = create_controller("Привет")

    path = tmp_path / "test.txt"

    enter_command(controller, f"w {path}")

    assert path.exists()
    assert path.read_text(encoding="cp1251") == "Привет"
    assert model.modified is False


def test_open_file(tmp_path):
    path = tmp_path / "test.txt"
    path.write_text("Привет", encoding="cp1251")

    controller, model = create_controller("")

    enter_command(controller, f"o {path}")

    assert model.get_text() == "Привет"
    assert model.filename == "test.txt"


def test_replace_mode():
    controller, model = create_controller("abc")

    controller.handle_key("r")
    controller.handle_key("X")

    assert model.get_text() == "Xbc"
    assert controller.mode == "NORMAL"
