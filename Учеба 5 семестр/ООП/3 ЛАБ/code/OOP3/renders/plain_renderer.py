
from .base_renderer import TextRenderer


class PlainTextRenderer(TextRenderer):
    """Обычное отображение текста без форматирования."""

    def render_line(
        self,
        terminal,
        screen_row,
        screen_col,
        text,
        document_row,
        document_col
    ):
        if text:
            terminal.write(
                screen_row,
                screen_col,
                text
            )
