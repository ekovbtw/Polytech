
from controller import Controller
from model import TextModel
from view import TextView
from mvc_framework import MVCBuilder


class FakeTerminal:
    def __init__(self):
        self.keys = [":", "q", "!", "ENTER"]
        self.cursor_visible = False
        self.render_count = 0

    def get_key(self):
        return self.keys.pop(0)

    def get_size(self):
        return 10, 40

    def clear(self):
        pass

    def write(self, row, col, text):
        pass

    def move_cursor(self, row, col):
        pass

    def set_cursor_visible(self, visible):
        self.cursor_visible = visible

    def refresh(self):
        self.render_count += 1


def test_controller_provides_view_state():
    model = TextModel("Hello")
    controller = Controller(model, None)

    state = controller.get_view_state()

    assert state["mode"] == "NORMAL"
    assert state["input_buffer"] == ""
    assert state["message"] == ""
    assert state["line_numbers"] is False


def test_myvim_runs_through_mvc_framework():
    terminal = FakeTerminal()

    model = TextModel("Hello")
    view = TextView(terminal)
    controller = Controller(model, view)

    app = (
        MVCBuilder()
        .register_model(model)
        .register_view(view)
        .register_controller(controller)
        .register_input_adapter(terminal)
        .build()
    )

    app.run()

    assert controller.should_quit is True
    assert terminal.render_count == 4
    assert terminal.cursor_visible is True
