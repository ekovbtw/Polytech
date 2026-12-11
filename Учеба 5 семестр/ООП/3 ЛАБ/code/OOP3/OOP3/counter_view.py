
class CounterView:
    """Представление консольного счётчика."""

    def __init__(self, terminal):
        self._terminal = terminal

    def render(self, model, state=None):
        state = state or {}

        height, width = self._terminal.get_size()

        self._terminal.clear()

        lines = [
            "COUNTER DEMO",
            "",
            f"Value: {model.value}",
            "",
            "[+] Increment",
            "[-] Decrement",
            "[r] Reset",
            "[q] Quit",
            "",
            state.get("message", "Ready")
        ]

        top = max(0, (height - len(lines)) // 2)

        for index, line in enumerate(lines):
            row = top + index

            if row >= height:
                break

            line = str(line)[:width]
            col = max(0, (width - len(line)) // 2)

            if width > 0:
                self._terminal.write(row, col, line)

        self._terminal.refresh()
