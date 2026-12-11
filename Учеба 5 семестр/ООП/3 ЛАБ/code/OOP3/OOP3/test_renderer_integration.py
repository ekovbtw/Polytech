
from model import TextModel
from view import TextView
from controller import Controller


class FakeStyledTerminal:
    def __init__(self, height=10, width=60):
        self.height = height
        self.width = width
        self.buffer = []
        self.styles = []
        self.cursor = (0, 0)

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

    def write_styled(self, row, col, text, style):
        self.styles.append((row, col, text, style))
        self.write(row, col, text)

    def move_cursor(self, row, col):
        self.cursor = (row, col)

    def set_cursor_visible(self, visible):
        pass

    def refresh(self):
        pass


class FakePlainTerminal(FakeStyledTerminal):
    def write_styled(self, row, col, text, style):
        raise AssertionError("Styled output should not be used")
    @property
    def supports_styled_output(self):
        return False


class DummyTerminal:
    def get_key(self):
        return "ESC"

    def set_cursor_visible(self, visible):
        pass


class DummyView:
    def __init__(self):
        self.enabled = False

    def render(self, *args, **kwargs):
        pass

    def set_syntax_highlighting(self, enabled=True):
        self.enabled = enabled

    @property
    def syntax_highlighting_enabled(self):
        return self.enabled


def test_view_uses_plain_renderer_by_default():
    terminal = FakePlainTerminal()
    view = TextView(terminal)
    model = TextModel("def hello():\n    return 42")

    view.render(model)

    assert view.syntax_highlighting_enabled is False


def test_view_uses_decorator_when_enabled():
    terminal = FakeStyledTerminal()
    view = TextView(terminal)
    model = TextModel("def hello():\n    return 42")

    view.set_syntax_highlighting(True)
    view.render(model)

    assert view.syntax_highlighting_enabled is True

    assert any(
        text == "def" and style == "keyword"
        for _, _, text, style in terminal.styles
    )

    assert any(
        text == "42" and style == "number"
        for _, _, text, style in terminal.styles
    )


def test_view_fallback_without_styled_terminal():
    terminal = FakePlainTerminal()
    view = TextView(terminal)
    model = TextModel("def hello():\n    return 42")

    view.set_syntax_highlighting(True)
    view.render(model)

    output = "".join(
        "".join(line) for line in terminal.buffer
    )

    assert "def hello():" in output
    assert "return 42" in output


def test_view_updates_highlighting_after_edit():
    terminal = FakeStyledTerminal()
    view = TextView(terminal)
    model = TextModel("x = 10")

    view.set_syntax_highlighting(True)
    view.render(model)

    model.set_cursor(0, 0)
    model.insert_text("def ")

    terminal.styles.clear()
    view.render(model)

    assert any(
        text == "def" and style == "keyword"
        for _, _, text, style in terminal.styles
    )


def test_controller_sy_enables_highlighting():
    model = TextModel("print('hello')")

    view = DummyView()

    controller = Controller(
        model,
        view,
        DummyTerminal()
    )

    controller._execute_command("sy")

    assert view.enabled is True
    assert "enabled" in controller.message.lower()


def test_controller_sy_rejects_unsupported_extension(tmp_path):
    path = tmp_path / "document.txt"
    path.write_text("hello", encoding="cp1251")

    model = TextModel()
    model.load_file(path)

    view = DummyView()

    controller = Controller(
        model,
        view,
        DummyTerminal()
    )

    controller._execute_command("sy")

    assert view.enabled is False
    assert ".py" in controller.message


def test_controller_sy_accepts_python_file(tmp_path):
    path = tmp_path / "document.py"
    path.write_text("print('hello')", encoding="cp1251")

    model = TextModel()
    model.load_file(path)

    view = DummyView()

    controller = Controller(
        model,
        view,
        DummyTerminal()
    )

    controller._execute_command("sy")

    assert view.enabled is True


def test_syntax_highlighting_can_be_disabled_programmatically():
    terminal = FakeStyledTerminal()
    view = TextView(terminal)
    model = TextModel("def hello(): pass")

    view.set_syntax_highlighting(True)
    assert view.syntax_highlighting_enabled is True

    view.set_syntax_highlighting(False)
    assert view.syntax_highlighting_enabled is False

    terminal.styles.clear()
    view.render(model)

    assert terminal.styles == []
