
import builtins
import io
import keyword
import tokenize

from .base_renderer import TextRenderer


class SyntaxHighlightingDecorator(TextRenderer):
    """Декоратор, добавляющий подсветку синтаксиса Python."""

    TOKEN_STYLES = {
        tokenize.STRING: "string",
        tokenize.COMMENT: "comment",
        tokenize.NUMBER: "number",
        tokenize.OP: "operator",
    }

    def __init__(self, renderer):
        self._renderer = renderer
        self._line_styles = []

    def prepare_document(self, lines):
        """Анализирует весь документ и определяет стили токенов."""

        self._renderer.prepare_document(lines)

        self._line_styles = [[] for _ in lines]

        source = "\n".join(lines)

        try:
            tokens = tokenize.generate_tokens(
                io.StringIO(source).readline
            )

            for item in tokens:
                style = self._get_token_style(item)

                if style is None:
                    continue

                start_line, start_col = item.start
                end_line, end_col = item.end

                if start_line < 1 or end_line > len(lines):
                    continue

                # Токен может занимать несколько строк,
                # например многострочная строка Python.
                for line_number in range(
                    start_line, end_line + 1
                ):
                    row = line_number - 1

                    left = (
                        start_col
                        if line_number == start_line
                        else 0
                    )

                    right = (
                        end_col
                        if line_number == end_line
                        else len(lines[row])
                    )

                    if right > left:
                        self._line_styles[row].append(
                            (left, right, style)
                        )

        except (
            tokenize.TokenError,
            IndentationError,
            SyntaxError
        ):
            # Незавершённый или некорректный код
            # не должен останавливать редактор.
            pass

    @staticmethod
    def _get_token_style(item):
        """Определяет стиль конкретного токена."""

        token_type = item.type
        value = item.string

        if token_type in (
            getattr(tokenize, "FSTRING_START", -1),
            getattr(tokenize, "FSTRING_MIDDLE", -1),
            getattr(tokenize, "FSTRING_END", -1),
        ):
            return "string"

        if token_type == tokenize.NAME:
            if keyword.iskeyword(value):
                return "keyword"

            if value in dir(builtins):
                return "builtin"

        return SyntaxHighlightingDecorator.TOKEN_STYLES.get(
            token_type
        )

    def render_line(
        self,
        terminal,
        screen_row,
        screen_col,
        text,
        document_row,
        document_col
    ):
        """Разбивает видимую строку на стилизованные фрагменты."""

        if not text:
            return

        # Если документ ещё не подготовлен,
        # используем обычное отображение.
        if document_row >= len(self._line_styles):
            self._renderer.render_line(
                terminal,
                screen_row,
                screen_col,
                text,
                document_row,
                document_col
            )
            return

        visible_start = document_col
        visible_end = document_col + len(text)

        intervals = self._line_styles[document_row]

        segments = []
        cursor = visible_start

        for start, end, style in intervals:
            if end <= visible_start:
                continue

            if start >= visible_end:
                break

            left = max(start, visible_start)
            right = min(end, visible_end)

            if left > cursor:
                segments.append((cursor, left, None))

            if right > cursor:
                segments.append((max(left, cursor), right, style))
                cursor = right

        if cursor < visible_end:
            segments.append((cursor, visible_end, None))

        for start, end, style in segments:
            fragment = text[
                start - visible_start:
                end - visible_start
            ]

            if not fragment:
                continue

            x = screen_col + start - visible_start

            # Если терминал умеет цветной вывод,
            # используем его.
            if style and getattr(
                terminal,
                "supports_styled_output",
                hasattr(terminal, "write_styled")
            ):
                terminal.write_styled(
                    screen_row,
                    x,
                    fragment,
                    style
                )
            else:
                terminal.write(
                    screen_row,
                    x,
                    fragment
                )
