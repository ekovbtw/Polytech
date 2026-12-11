
class MVCApplication:
    """Управляет взаимодействием компонентов MVC."""

    def __init__(self, model, view, controller, input_adapter):
        self.model = model
        self.view = view
        self.controller = controller
        self.input_adapter = input_adapter

    def run(self):
        """Запускает главный цикл приложения."""

        try:
            while not self.controller.should_quit:
                state = self.controller.get_view_state()

                self.view.render(self.model, state)

                key = self.input_adapter.get_key()

                self.controller.handle_key(key)

        finally:
            set_cursor_visible = getattr(
                self.input_adapter,
                "set_cursor_visible",
                None
            )

            if callable(set_cursor_visible):
                set_cursor_visible(True)
