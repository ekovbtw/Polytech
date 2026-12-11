
from .application import MVCApplication


class MVCConfigurationError(Exception):
    """Ошибка конфигурации MVC-приложения."""


class MVCBuilder:
    """Строитель MVC-приложений."""

    def __init__(self):
        self._model = None
        self._view = None
        self._controller = None
        self._input_adapter = None

    def register_model(self, model):
        self._model = model
        return self

    def register_view(self, view):
        self._view = view
        return self

    def register_controller(self, controller):
        self._controller = controller
        return self

    def register_input_adapter(self, input_adapter):
        self._input_adapter = input_adapter
        return self

    def build(self):
        """Проверяет конфигурацию и собирает приложение."""

        missing = []

        if self._model is None:
            missing.append("Model")

        if self._view is None:
            missing.append("View")

        if self._controller is None:
            missing.append("Controller")

        if self._input_adapter is None:
            missing.append("InputAdapter")

        if missing:
            raise MVCConfigurationError(
                "Missing components: " + ", ".join(missing)
            )

        if not callable(getattr(self._view, "render", None)):
            raise MVCConfigurationError(
                "View must implement render()"
            )

        if not callable(getattr(self._controller, "handle_key", None)):
            raise MVCConfigurationError(
                "Controller must implement handle_key()"
            )

        if not hasattr(self._controller, "should_quit"):
            raise MVCConfigurationError(
                "Controller must provide should_quit"
            )

        if not callable(
            getattr(self._controller, "get_view_state", None)
        ):
            raise MVCConfigurationError(
                "Controller must implement get_view_state()"
            )

        if not callable(
            getattr(self._input_adapter, "get_key", None)
        ):
            raise MVCConfigurationError(
                "InputAdapter must implement get_key()"
            )

        return MVCApplication(
            model=self._model,
            view=self._view,
            controller=self._controller,
            input_adapter=self._input_adapter
        )
