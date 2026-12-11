
class CounterModel:
    """Модель консольного счётчика."""

    def __init__(self, initial_value=0):
        if not isinstance(initial_value, int) or isinstance(initial_value, bool):
            raise TypeError("Initial value must be an integer")

        self._value = initial_value

    @property
    def value(self):
        return self._value

    def increment(self):
        self._value += 1
        return self._value

    def decrement(self):
        self._value -= 1
        return self._value

    def reset(self):
        self._value = 0
        return self._value
