
from renders import (
    PlainTextRenderer,
    SyntaxHighlightingDecorator
)


class TextView:
    """Представление текстового редактора."""

    def __init__(self, terminal):
        self._terminal = terminal
        self._top_line = 0
        self._left_col = 0

        self._plain_renderer = PlainTextRenderer()
        self._renderer = self._plain_renderer

        self._syntax_highlighting = False
        self._prepared_lines = None

    @property
    def syntax_highlighting_enabled(self):
        return self._syntax_highlighting

    def set_syntax_highlighting(self, enabled=True):
        """Включает или отключает подсветку синтаксиса."""

        if enabled and not self._syntax_highlighting:
            self._renderer = SyntaxHighlightingDecorator(
                self._plain_renderer
            )

            self._syntax_highlighting = True
            self._prepared_lines = None

        elif not enabled and self._syntax_highlighting:
            self._renderer = self._plain_renderer

            self._syntax_highlighting = False
            self._prepared_lines = None

    def _prepare_renderer(self, model):
        """Обновляет анализатор при изменении документа."""

        if not self._syntax_highlighting:
            return

        lines = model.get_lines()

        if lines != self._prepared_lines:
            self._renderer.prepare_document(lines)
            self._prepared_lines = lines.copy()

    def _get_gutter_width(self, model, width, line_numbers):
        if not line_numbers:
            return 0

        digits = len(str(model.line_count))
        return min(digits + 1, max(0, width - 1))

    def _adjust_viewport(self, model, height, width, gutter_width):
        if model.cursor_row < self._top_line:
            self._top_line = model.cursor_row

        elif model.cursor_row >= self._top_line + height:
            self._top_line = model.cursor_row - height + 1

        text_width = max(1, width - gutter_width)

        if model.cursor_col < self._left_col:
            self._left_col = model.cursor_col

        elif model.cursor_col >= self._left_col + text_width:
            self._left_col = model.cursor_col - text_width + 1

    def _build_status(self, model, mode, input_buffer, message):
        status = (
            f"-- {mode} -- "
            f"{model.filename} | "
            f"{model.cursor_row + 1}/{model.line_count}"
        )

        prompt = ""

        if mode == "COMMAND":
            prompt = ":"
        elif mode == "SEARCH_FORWARD":
            prompt = "/"
        elif mode == "SEARCH_BACKWARD":
            prompt = "?"

        status += f" {prompt}{input_buffer}"

        if message:
            status += f" {message}"

        cursor_col = len(status) - len(message) - (
            1 if message else 0
        )

        return status, cursor_col

    def render(
        self,
        model,
        state=None,
        mode="NORMAL",
        input_buffer="",
        message="",
        line_numbers=False
    ):
        if state is not None:
            mode = state.get("mode", mode)
            input_buffer = state.get("input_buffer", input_buffer)
            message = state.get("message", message)
            line_numbers = state.get("line_numbers", line_numbers)
        height, width = self._terminal.get_size()

        if height < 2 or width < 1:
            return

        content_height = height - 1

        self._prepare_renderer(model)

        gutter_width = self._get_gutter_width(
            model, width, line_numbers
        )

        self._adjust_viewport(
            model,
            content_height,
            width,
            gutter_width
        )

        self._terminal.clear()

        text_width = max(1, width - gutter_width)

        # Отображение документа
        for screen_row in range(content_height):
            document_row = self._top_line + screen_row

            if document_row >= model.line_count:
                break

            line = model.get_line(document_row)

            if line_numbers:
                number = f"{document_row + 1:>{gutter_width - 1}} "

                self._terminal.write(
                    screen_row,
                    0,
                    number[:gutter_width]
                )

            visible_text = line[
                self._left_col:self._left_col + text_width
            ]

            if visible_text:
                self._renderer.render_line(
                    self._terminal,
                    screen_row,
                    gutter_width,
                    visible_text,
                    document_row,
                    self._left_col
                )

        # Строка состояния
        status, status_cursor = self._build_status(
            model, mode, input_buffer, message
        )

        self._terminal.write(
            height - 1,
            0,
            status[:width]
        )

        # Положение курсора
        if mode in (
            "COMMAND",
            "SEARCH_FORWARD",
            "SEARCH_BACKWARD"
        ):
            cursor_row = height - 1
            cursor_col = min(status_cursor, width - 1)

        else:
            cursor_row = model.cursor_row - self._top_line

            cursor_col = (
                gutter_width
                + model.cursor_col
                - self._left_col
            )

            cursor_row = max(
                0,
                min(cursor_row, content_height - 1)
            )

            cursor_col = max(0, min(cursor_col, width - 1))

        self._terminal.move_cursor(cursor_row, cursor_col)
        self._terminal.set_cursor_visible(True)
        self._terminal.refresh()
