
import os

from mystring_text import MyStringTextDecorator


class TextModel:
    """Модель текстового документа редактора."""

    def __init__(self, text="", encoding="cp1251"):
        if not isinstance(text, str):
            raise TypeError("Document must be a string")

        self._encoding = encoding
        self._lines = self._create_lines(text)

        self._cursor_row = 0
        self._cursor_col = 0
        self._preferred_col = 0

        self._modified = False
        self._file_path = None

        self._clipboard = None
        self._clipboard_linewise = False

        self._last_search_query = None
        self._last_search_forward = True

    # ---------- Initialization ----------

    @staticmethod
    def _normalize_newlines(text):
        return text.replace("\r\n", "\n").replace("\r", "\n")

    def _create_lines(self, text):
        text = self._normalize_newlines(text)

        return [
            MyStringTextDecorator.from_text(line, self._encoding)
            for line in text.split("\n")
        ]

    # ---------- Document properties ----------

    @property
    def line_count(self):
        return len(self._lines)

    @property
    def cursor_row(self):
        return self._cursor_row

    @property
    def cursor_col(self):
        return self._cursor_col

    @property
    def modified(self):
        return self._modified

    @property
    def file_path(self):
        return self._file_path

    @property
    def filename(self):
        if self._file_path is None:
            return "[No Name]"
        return os.path.basename(self._file_path)

    def mark_saved(self):
        self._modified = False

    def get_line(self, row):
        if not 0 <= row < self.line_count:
            raise IndexError("Line index out of range")

        return self._lines[row].text

    def get_lines(self):
        return [line.text for line in self._lines]

    def get_text(self):
        return "\n".join(self.get_lines())


    
    def create_snapshot(self):
        """Создаёт независимый снимок состояния документа."""

        return {
            "lines": self.get_lines(),
            "cursor_row": self._cursor_row,
            "cursor_col": self._cursor_col,
            "preferred_col": self._preferred_col,
            "modified": self._modified,
        }

    def restore_snapshot(self, snapshot):
        """Восстанавливает состояние документа из снимка."""

        if not isinstance(snapshot, dict):
            raise TypeError("Snapshot must be a dictionary")

        required_keys = {
            "lines",
            "cursor_row",
            "cursor_col",
            "preferred_col",
            "modified",
        }

        if not required_keys.issubset(snapshot):
            raise ValueError("Invalid snapshot")

        lines = snapshot["lines"]

        if (
            not isinstance(lines, list)
            or not lines
            or not all(isinstance(line, str) for line in lines)
        ):
            raise ValueError("Invalid snapshot lines")

        if not all(
            isinstance(snapshot[key], int)
            and not isinstance(snapshot[key], bool)
            for key in ("cursor_row", "cursor_col", "preferred_col")
        ):
            raise ValueError("Invalid cursor position in snapshot")

        if snapshot["preferred_col"] < 0:
            raise ValueError("Invalid preferred column")

        if not isinstance(snapshot["modified"], bool):
            raise ValueError("Invalid modified flag")

        # Восстанавливаем строки как новые объекты декоратора.
        self._lines = self._create_lines("\n".join(lines))

        # Восстанавливаем курсор с учётом границ документа.
        self._cursor_row = max(
            0,
            min(snapshot["cursor_row"], self.line_count - 1)
        )

        self._cursor_col = max(
            0,
            min(
                snapshot["cursor_col"],
                self._lines[self._cursor_row].size
            )
        )

        self._preferred_col = snapshot["preferred_col"]
        self._modified = snapshot["modified"]


    # ---------- File operations ----------

    def load_file(self, path):
        path = os.fspath(path)

        with open(path, "r", encoding=self._encoding, newline="") as file:
            text = file.read()

        self._lines = self._create_lines(text)

        self._cursor_row = 0
        self._cursor_col = 0
        self._preferred_col = 0

        self._file_path = path
        self._modified = False

    def save_file(self, path=None):
        if path is None:
            path = self._file_path

        if path is None:
            raise ValueError("File path is not specified")

        path = os.fspath(path)

        with open(path, "w", encoding=self._encoding, newline="") as file:
            file.write(self.get_text())

        self._file_path = path
        self._modified = False

    # ---------- Cursor movement ----------

    def set_cursor(self, row, col):
        row = max(0, min(row, self.line_count - 1))
        col = max(0, min(col, self._lines[row].size))

        self._cursor_row = row
        self._cursor_col = col
        self._preferred_col = col

    def move_left(self):
        if self._cursor_col > 0:
            self._cursor_col -= 1

        elif self._cursor_row > 0:
            self._cursor_row -= 1
            self._cursor_col = self._lines[self._cursor_row].size

        else:
            return False

        self._preferred_col = self._cursor_col
        return True

    def move_right(self):
        line = self._lines[self._cursor_row]

        if self._cursor_col < line.size:
            self._cursor_col += 1

        elif self._cursor_row < self.line_count - 1:
            self._cursor_row += 1
            self._cursor_col = 0

        else:
            return False

        self._preferred_col = self._cursor_col
        return True

    def move_up(self):
        if self._cursor_row == 0:
            return False

        self._cursor_row -= 1
        self._cursor_col = min(
            self._preferred_col,
            self._lines[self._cursor_row].size
        )

        return True

    def move_down(self):
        if self._cursor_row >= self.line_count - 1:
            return False

        self._cursor_row += 1
        self._cursor_col = min(
            self._preferred_col,
            self._lines[self._cursor_row].size
        )

        return True

    def move_home(self):
        self._cursor_col = 0
        self._preferred_col = 0

    def move_end(self):
        self._cursor_col = self._lines[self._cursor_row].size
        self._preferred_col = self._cursor_col

    def goto_file_start(self):
        self.set_cursor(0, 0)

    def goto_file_end(self):
        self.set_cursor(
            self.line_count - 1,
            self._lines[-1].size
        )

    def goto_line(self, number):
        """Переход на строку с нумерацией от единицы."""

        if number < 1:
            raise ValueError("Line number must be positive")

        self.set_cursor(min(number - 1, self.line_count - 1), 0)

    def page_up(self, page_size=20):
        if page_size < 1:
            raise ValueError("Page size must be positive")

        old_row = self._cursor_row

        self._cursor_row = max(0, self._cursor_row - page_size)
        self._cursor_col = min(
            self._preferred_col,
            self._lines[self._cursor_row].size
        )

        return old_row != self._cursor_row

    def page_down(self, page_size=20):
        if page_size < 1:
            raise ValueError("Page size must be positive")

        old_row = self._cursor_row

        self._cursor_row = min(
            self.line_count - 1,
            self._cursor_row + page_size
        )

        self._cursor_col = min(
            self._preferred_col,
            self._lines[self._cursor_row].size
        )

        return old_row != self._cursor_row

    # ---------- Word navigation ----------

    def _flat_text(self):
        return "\n".join(self.get_lines())

    def _cursor_offset(self):
        return (
            sum(self._lines[i].size + 1 for i in range(self._cursor_row))
            + self._cursor_col
        )

    def _set_cursor_offset(self, offset):
        text = self._flat_text()
        offset = max(0, min(offset, len(text)))

        for row, line in enumerate(self._lines):
            if offset <= line.size:
                self.set_cursor(row, offset)
                return

            offset -= line.size

            if row < self.line_count - 1:
                offset -= 1

        self.goto_file_end()

    def move_word_forward(self):
        text = self._flat_text()
        pos = self._cursor_offset()

        if pos >= len(text):
            return False

        i = pos

        if not text[i].isspace():
            while i + 1 < len(text) and not text[i + 1].isspace():
                i += 1

            if i == pos:
                i += 1
                while i < len(text) and text[i].isspace():
                    i += 1

                if i >= len(text):
                    return False

                while i + 1 < len(text) and not text[i + 1].isspace():
                    i += 1

        else:
            while i < len(text) and text[i].isspace():
                i += 1

            if i >= len(text):
                return False

            while i + 1 < len(text) and not text[i + 1].isspace():
                i += 1

        self._set_cursor_offset(i)
        return True

    def move_word_backward(self):
        text = self._flat_text()
        pos = self._cursor_offset()

        i = pos

        if i < len(text) and not text[i].isspace():
            start = i

            while start > 0 and not text[start - 1].isspace():
                start -= 1

            if start < pos:
                self._set_cursor_offset(start)
                return True

            i = start - 1

        else:
            i -= 1

        while i >= 0 and text[i].isspace():
            i -= 1

        if i < 0:
            return False

        while i > 0 and not text[i - 1].isspace():
            i -= 1

        self._set_cursor_offset(i)
        return True

    # ---------- Text insertion ----------

    def insert_char(self, char):
        if not isinstance(char, str) or len(char) != 1:
            raise ValueError("Expected exactly one character")

        if char in "\r\n":
            raise ValueError("Use insert_newline instead")

        self.insert_text(char)

    def insert_newline(self):
        self.insert_text("\n")

    def insert_text(self, text):
        if not isinstance(text, str):
            raise TypeError("Text must be a string")

        text = self._normalize_newlines(text)

        if not text:
            return

        row = self._cursor_row
        col = self._cursor_col

        current = self._lines[row].text

        prefix = current[:col]
        suffix = current[col:]

        parts = text.split("\n")

        if len(parts) == 1:
            self._lines[row].insert_text(col, text)
            self._cursor_col += len(text)

        else:
            new_lines = [
                MyStringTextDecorator.from_text(
                    prefix + parts[0], self._encoding
                )
            ]

            for part in parts[1:-1]:
                new_lines.append(
                    MyStringTextDecorator.from_text(part, self._encoding)
                )

            new_lines.append(
                MyStringTextDecorator.from_text(
                    parts[-1] + suffix, self._encoding
                )
            )

            self._lines[row:row + 1] = new_lines

            self._cursor_row += len(parts) - 1
            self._cursor_col = len(parts[-1])

        self._preferred_col = self._cursor_col
        self._modified = True

    # ---------- Text deletion ----------

    def backspace(self):
        line = self._lines[self._cursor_row]

        if self._cursor_col > 0:
            line.erase(self._cursor_col - 1, 1)
            self._cursor_col -= 1

        elif self._cursor_row > 0:
            previous = self._lines[self._cursor_row - 1]

            self._cursor_col = previous.size
            previous.append_bytes(line.to_bytes())

            del self._lines[self._cursor_row]
            self._cursor_row -= 1

        else:
            return False

        self._preferred_col = self._cursor_col
        self._modified = True
        return True

    def delete_char(self):
        line = self._lines[self._cursor_row]

        if self._cursor_col < line.size:
            line.erase(self._cursor_col, 1)

        elif self._cursor_row < self.line_count - 1:
            next_line = self._lines[self._cursor_row + 1]
            line.append_bytes(next_line.to_bytes())

            del self._lines[self._cursor_row + 1]

        else:
            return False

        self._modified = True
        return True

    def delete_word(self):
        line = self._lines[self._cursor_row]
        text = line.text

        start = self._cursor_col

        if start >= len(text):
            return False

        end = start

        if text[end].isspace():
            while end < len(text) and text[end].isspace():
                end += 1

        while end < len(text) and not text[end].isspace():
            end += 1

        while end < len(text) and text[end].isspace():
            end += 1

        if end == start:
            return False

        line.erase(start, end - start)

        self._preferred_col = self._cursor_col
        self._modified = True
        return True

    def delete_line(self):
        if self.line_count == 1:
            if self._lines[0].size == 0:
                return False

            self._lines[0] = MyStringTextDecorator.from_text(
                "", self._encoding
            )

            self._cursor_row = 0
            self._cursor_col = 0

        else:
            del self._lines[self._cursor_row]

            self._cursor_row = min(
                self._cursor_row,
                self.line_count - 1
            )

            self._cursor_col = min(
                self._cursor_col,
                self._lines[self._cursor_row].size
            )

        self._preferred_col = self._cursor_col
        self._modified = True
        return True

    def clear_current_line(self):
        if self._lines[self._cursor_row].size == 0:
            return False

        self._lines[self._cursor_row] = MyStringTextDecorator.from_text(
            "", self._encoding
        )

        self._cursor_col = 0
        self._preferred_col = 0
        self._modified = True
        return True

    def replace_char(self, char):
        if not isinstance(char, str) or len(char) != 1:
            raise ValueError("Expected exactly one character")

        if char in "\r\n":
            raise ValueError("Newline cannot replace a character")

        line = self._lines[self._cursor_row]

        if self._cursor_col >= line.size:
            return False

        line.replace_text(self._cursor_col, 1, char)
        self._modified = True
        return True

    # ---------- Copy and paste ----------

    def copy_line(self):
        self._clipboard = self.get_line(self._cursor_row)
        self._clipboard_linewise = True
        return True

    def copy_word(self):
        text = self.get_line(self._cursor_row)
        i = self._cursor_col

        while i < len(text) and text[i].isspace():
            i += 1

        if i >= len(text):
            return False

        start = i

        while i < len(text) and not text[i].isspace():
            i += 1

        self._clipboard = text[start:i]
        self._clipboard_linewise = False
        return True

    def paste_after(self):
        if self._clipboard is None:
            return False

        if self._clipboard_linewise:
            row = self._cursor_row

            self._lines.insert(
                row + 1,
                MyStringTextDecorator.from_text(
                    self._clipboard, self._encoding
                )
            )

            self.set_cursor(row + 1, 0)

        else:
            row = self._cursor_row
            line = self._lines[row]

            insert_at = min(self._cursor_col + 1, line.size)

            self.set_cursor(row, insert_at)
            self.insert_text(self._clipboard)

        self._modified = True
        return True

    # ---------- Search ----------

    
    def search_forward(self, query):
        if not isinstance(query, str):
            raise TypeError("Search query must be a string")

        if not query:
            return False

        self._last_search_query = query
        self._last_search_forward = True

        start_row = self._cursor_row
        start_col = self._cursor_col

        # Сначала ищем от курсора до конца документа
        for row in range(start_row, self.line_count):
            text = self.get_line(row)
            start = start_col if row == start_row else 0

            position = text.find(query, start)

            if position != -1:
                self.set_cursor(row, position)
                return True

        # Если не нашли — возвращаемся к началу документа
        for row in range(start_row + 1):
            text = self.get_line(row)
            end = start_col if row == start_row else len(text)

            position = text.find(query, 0, end)

            if position != -1:
                self.set_cursor(row, position)
                return True

        return False


    
    def search_backward(self, query):
        if not isinstance(query, str):
            raise TypeError("Search query must be a string")

        if not query:
            return False

        self._last_search_query = query
        self._last_search_forward = False

        start_row = self._cursor_row
        start_col = self._cursor_col

        # Сначала ищем от курсора к началу документа
        for row in range(start_row, -1, -1):
            text = self.get_line(row)

            end = (
                min(len(text), start_col + len(query))
                if row == start_row
                else len(text)
            )

            position = text.rfind(query, 0, end)

            if position != -1:
                self.set_cursor(row, position)
                return True

        # Если не нашли — продолжаем с конца документа
        for row in range(self.line_count - 1, start_row - 1, -1):
            text = self.get_line(row)
            start = start_col + 1 if row == start_row else 0

            position = text.rfind(query, start)

            if position != -1:
                self.set_cursor(row, position)
                return True

        return False


    def repeat_search(self, reverse=False):
        if self._last_search_query is None:
            return False

        forward = self._last_search_forward

        if reverse:
            forward = not forward

        query = self._last_search_query

        if forward:
            rows = range(self._cursor_row + 1, self.line_count)
        else:
            rows = range(self._cursor_row - 1, -1, -1)

        for row in rows:
            if query in self.get_line(row):
                self.set_cursor(row, 0)
                return True

        return False
