
import pytest

from counter_model import CounterModel
from counter_controller import CounterController
from counter_view import CounterView

from mvc_framework import MVCBuilder


class FakeTerminal:
    def __init__(self, keys=None, height=15, width=50):
        self.keys = list(keys or [])
        self.height = height
        self.width = width

        self.lines = {}
        self.refresh_count = 0
        self.cursor_visible = False

    def get_key(self):
        return self.keys.pop(0)

    def get_size(self):
        return self.height, self.width

    def clear(self):
        self.lines.clear()

    def write(self, row, col, text):
        self.lines[row] = (col, text)

    def refresh(self):
        self.refresh_count += 1

    def set_cursor_visible(self, visible):
        self.cursor_visible = visible


def test_counter_model():
    model = CounterModel()

    assert model.value == 0

    model.increment()
    assert model.value == 1

    model.decrement()
    assert model.value == 0

    model.reset()
    assert model.value == 0


def test_counter_model_initial_value():
    model = CounterModel(10)

    assert model.value == 10


def test_counter_model_rejects_invalid_value():
    with pytest.raises(TypeError):
        CounterModel("10")


def test_counter_controller():
    model = CounterModel()
    controller = CounterController(model)

    controller.handle_key("+")
    assert model.value == 1

    controller.handle_key("+")
    assert model.value == 2

    controller.handle_key("-")
    assert model.value == 1

    controller.handle_key("r")
    assert model.value == 0


def test_counter_controller_quit():
    controller = CounterController(CounterModel())

    assert controller.should_quit is False

    controller.handle_key("q")

    assert controller.should_quit is True


def test_counter_view():
    model = CounterModel(42)
    terminal = FakeTerminal()

    view = CounterView(terminal)

    view.render(model, {"message": "Ready"})

    rendered_text = " ".join(
        text for _, text in terminal.lines.values()
    )

    assert "COUNTER DEMO" in rendered_text
    assert "Value: 42" in rendered_text
    assert terminal.refresh_count == 1


def test_counter_mvc_integration():
    terminal = FakeTerminal(
        keys=["+", "+", "-", "r", "q"]
    )

    model = CounterModel()
    view = CounterView(terminal)
    controller = CounterController(model)

    app = (
        MVCBuilder()
        .register_model(model)
        .register_view(view)
        .register_controller(controller)
        .register_input_adapter(terminal)
        .build()
    )

    app.run()

    assert model.value == 0
    assert controller.should_quit is True
    assert terminal.refresh_count == 5
    assert terminal.cursor_visible is True
