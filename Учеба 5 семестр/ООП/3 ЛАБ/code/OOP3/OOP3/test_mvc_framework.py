
import pytest

from mvc_framework import MVCBuilder, MVCConfigurationError


class FakeModel:
    pass


class FakeView:
    def __init__(self):
        self.rendered = []

    def render(self, model, state):
        self.rendered.append((model, state))


class FakeController:
    def __init__(self):
        self.should_quit = False
        self.events = []

    def get_view_state(self):
        return {"message": "Demo"}

    def handle_key(self, key):
        self.events.append(key)

        if key == "q":
            self.should_quit = True


class FakeInputAdapter:
    def __init__(self):
        self.keys = ["a", "q"]
        self.cursor_visible = False

    def get_key(self):
        return self.keys.pop(0)

    def set_cursor_visible(self, visible):
        self.cursor_visible = visible


def create_builder(model, view, controller, adapter):
    return (
        MVCBuilder()
        .register_model(model)
        .register_view(view)
        .register_controller(controller)
        .register_input_adapter(adapter)
    )


def test_builder_creates_application():
    model = FakeModel()
    view = FakeView()
    controller = FakeController()
    adapter = FakeInputAdapter()

    app = create_builder(
        model, view, controller, adapter
    ).build()

    assert app.model is model
    assert app.view is view
    assert app.controller is controller
    assert app.input_adapter is adapter


def test_builder_rejects_missing_components():
    builder = MVCBuilder()

    with pytest.raises(MVCConfigurationError):
        builder.build()


def test_application_runs_event_loop():
    model = FakeModel()
    view = FakeView()
    controller = FakeController()
    adapter = FakeInputAdapter()

    app = create_builder(
        model, view, controller, adapter
    ).build()

    app.run()

    assert controller.events == ["a", "q"]
    assert len(view.rendered) == 2


def test_application_restores_cursor_visibility():
    model = FakeModel()
    view = FakeView()
    controller = FakeController()
    adapter = FakeInputAdapter()

    app = create_builder(
        model, view, controller, adapter
    ).build()

    app.run()

    assert adapter.cursor_visible is True
