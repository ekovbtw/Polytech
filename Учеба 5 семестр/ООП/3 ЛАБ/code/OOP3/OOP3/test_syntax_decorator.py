
from renders import (
    PlainTextRenderer,
    SyntaxHighlightingDecorator
)


class FakeStyledTerminal:
    def __init__(self):
        self.writes = []

    def write(self, row, col, text):
        self.writes.append((row, col, text, None))

    def write_styled(self, row, col, text, style):
        self.writes.append((row, col, text, style))


class FakePlainTerminal:
    def __init__(self):
        self.writes = []

    def write(self, row, col, text):
        self.writes.append((row, col, text))


def render_document(lines):
    terminal = FakeStyledTerminal()

    renderer = SyntaxHighlightingDecorator(
        PlainTextRenderer()
    )

    renderer.prepare_document(lines)

    for row, line in enumerate(lines):
        renderer.render_line(
            terminal,
            row,
            0,
            line,
            row,
            0
        )

    return terminal.writes


def test_keyword_highlighting():
    writes = render_document(["def hello():"])

    assert any(
        text == "def" and style == "keyword"
        for _, _, text, style in writes
    )


def test_string_highlighting():
    writes = render_document(['name = "Hello"'])

    assert any(
        text == '"Hello"' and style == "string"
        for _, _, text, style in writes
    )


def test_comment_highlighting():
    writes = render_document(["# Привет, мир!"])

    assert any(
        text == "# Привет, мир!"
        and style == "comment"
        for _, _, text, style in writes
    )


def test_number_highlighting():
    writes = render_document(["value = 123"])

    assert any(
        text == "123" and style == "number"
        for _, _, text, style in writes
    )


def test_builtin_highlighting():
    writes = render_document(["print(len('Hello'))"])

    assert any(
        text == "print" and style == "builtin"
        for _, _, text, style in writes
    )


def test_unicode_preservation():
    lines = ["message = 'Привет, мир!'"]

    writes = render_document(lines)

    output = "".join(
        text for _, _, text, _ in writes
    )

    assert output == lines[0]


def test_multiline_string():
    lines = [
        'message = """',
        'Привет, мир!',
        'Вторая строка',
        '"""'
    ]

    writes = render_document(lines)

    for row in (0, 1, 2, 3):
        assert any(
            r == row and style == "string"
            for r, _, _, style in writes
        )


def test_horizontal_scrolling():
    lines = ["value = 'Hello'"]

    terminal = FakeStyledTerminal()

    renderer = SyntaxHighlightingDecorator(
        PlainTextRenderer()
    )

    renderer.prepare_document(lines)

    renderer.render_line(
        terminal,
        0,
        0,
        "Hello",
        0,
        9
    )

    assert any(
        text == "Hello" and style == "string"
        for _, _, text, style in terminal.writes
    )


def test_fallback_without_styled_output():
    terminal = FakePlainTerminal()

    renderer = SyntaxHighlightingDecorator(
        PlainTextRenderer()
    )

    lines = ["def hello():"]

    renderer.prepare_document(lines)

    renderer.render_line(
        terminal,
        0,
        0,
        lines[0],
        0,
        0
    )

    output = "".join(
        text for _, _, text in terminal.writes
    )

    assert output == lines[0]
