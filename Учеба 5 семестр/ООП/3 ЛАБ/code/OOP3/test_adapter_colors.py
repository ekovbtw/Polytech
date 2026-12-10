
import curses

from adapter import CursesAdapter


class FakeScreen:
    def __init__(self):
        self.calls = []

    def keypad(self, enabled):
        pass

    def getmaxyx(self):
        return 10, 40

    def addstr(self, *args):
        self.calls.append(args)


def test_write_styled_uses_color_attribute():
    screen = FakeScreen()
    adapter = CursesAdapter(screen)

    adapter._style_attributes = {
        "keyword": 123
    }

    adapter.write_styled(0, 0, "def", "keyword")

    assert screen.calls[-1] == (0, 0, "def", 123)


def test_write_styled_falls_back_to_plain_output():
    screen = FakeScreen()
    adapter = CursesAdapter(screen)

    adapter._style_attributes = {}

    adapter.write_styled(0, 0, "def", "keyword")

    assert screen.calls[-1] == (0, 0, "def")


def test_color_initialization(monkeypatch):
    screen = FakeScreen()

    monkeypatch.setattr(curses, "has_colors", lambda: True)
    monkeypatch.setattr(curses, "start_color", lambda: None)
    monkeypatch.setattr(curses, "use_default_colors", lambda: None)
    monkeypatch.setattr(curses, "init_pair", lambda *args: None)
    monkeypatch.setattr(curses, "color_pair", lambda pair: pair * 10)

    adapter = CursesAdapter(screen)

    assert "keyword" in adapter._style_attributes
    assert "string" in adapter._style_attributes
    assert "comment" in adapter._style_attributes
    assert "number" in adapter._style_attributes
    assert "builtin" in adapter._style_attributes
