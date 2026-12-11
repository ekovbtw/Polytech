
class CounterController:
    """Контроллер консольного счётчика."""

    def __init__(self, model):
        self._model = model
        self._should_quit = False
        self._message = "Ready"

    @property
    def should_quit(self):
        return self._should_quit

    def get_view_state(self):
        return {
            "message": self._message
        }

    def handle_key(self, key):
        if key in ("+", "="):
            self._model.increment()
            self._message = "Incremented"

        elif key in ("-",):
            self._model.decrement()
            self._message = "Decremented"

        elif key in ("r", "R"):
            self._model.reset()
            self._message = "Counter reset"

        elif key in ("q", "Q"):
            self._should_quit = True
            self._message = "Goodbye"

        else:
            self._message = f"Unknown key: {key}"
