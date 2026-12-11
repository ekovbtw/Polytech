
from abc import ABC, abstractmethod


class TextRenderer(ABC):
    """Базовый интерфейс отображения текста."""

    def prepare_document(self, lines):
        """Подготавливает документ к отображению."""
        pass

    @abstractmethod
    def render_line(
        self,
        terminal,
        screen_row,
        screen_col,
        text,
        document_row,
        document_col
    ):
        """Отображает фрагмент строки."""
        pass
