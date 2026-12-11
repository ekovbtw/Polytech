
from model import TextModel
from view import TextView


class FakeTerminal:
    def __init__(self, height=10, width=40):
        self.height = height
        self.width = width
        self.buffer = []
        self.cursor = (0, 0)
        self.cursor_visible = False

    def clear(self):
        self.buffer = [
            [" "] * self.width
            for _ in range(self.height)
        ]

    def get_size(self):
        return self.height, self.width

    def write(self, row, col, text):
        for i, char in enumerate(text):
            if col + i < self.width:
                self.buffer[row][col + i] = char

    def move_cursor(self, row, col):
        self.cursor = (row, col)

    def set_cursor_visible(self, visible):
        self.cursor_visible = visible

    def refresh(self):
        pass

    def get_line(self, row):
        return "".join(self.buffer[row]).rstrip()


def test_view_renders_document():
    terminal = FakeTerminal()
    view = TextView(terminal)
    model = TextModel("Hello\nWorld")

    view.render(model)

    assert terminal.get_line(0).startswith("Hello")
    assert terminal.get_line(1).startswith("World")


def test_view_status_bar():
    terminal = FakeTerminal()
    view = TextView(terminal)
    model = TextModel("Hello\nWorld")

    view.render(model, mode="NORMAL")

    status = terminal.get_line(9)

    assert "NORMAL" in status
    assert "[No Name]" in status
    assert "1/2" in status


def test_view_cursor_position():
    terminal = FakeTerminal()
    view = TextView(terminal)
    model = TextModel("Hello\nWorld")

    model.set_cursor(1, 3)
    view.render(model)

    assert terminal.cursor == (1, 3)
    assert terminal.cursor_visible is True


def test_view_line_numbers():
    terminal = FakeTerminal()
    view = TextView(terminal)
    model = TextModel("First\nSecond")

    view.render(model, line_numbers=True)

    assert terminal.get_line(0).startswith("1")
    assert terminal.get_line(1).startswith("2")


def test_view_vertical_scrolling():
    terminal = FakeTerminal(height=5, width=30)
    view = TextView(terminal)

    model = TextModel(
        "\n".join(f"Line {i}" for i in range(10))
    )

    model.set_cursor(8, 2)
    view.render(model)

    assert terminal.get_line(3).startswith("Line 8")
    assert terminal.cursor[0] == 3


def test_view_command_mode():
    terminal = FakeTerminal()
    view = TextView(terminal)
    model = TextModel("Hello")

    view.render(
        model,
        mode="COMMAND",
        input_buffer="w"
    )

    status = terminal.get_line(9)

    assert ":w" in status
    assert terminal.cursor[0] == 9
