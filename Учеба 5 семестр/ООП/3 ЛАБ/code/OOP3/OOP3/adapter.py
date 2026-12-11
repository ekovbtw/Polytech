import curses


class CursesAdapter:
    def __init__(self, screen):
        self._screen = screen

        
        self._screen.keypad(True)

       
        self._key_map = {
            curses.KEY_UP: "UP",
            curses.KEY_DOWN: "DOWN",
            curses.KEY_LEFT: "LEFT",
            curses.KEY_RIGHT: "RIGHT",
            curses.KEY_HOME: "HOME",
            curses.KEY_END: "END",
            curses.KEY_DC: "DELETE",
            curses.KEY_BACKSPACE: "BACKSPACE",
            curses.KEY_ENTER: "ENTER",
            curses.KEY_PPAGE: "PAGE_UP",
            curses.KEY_NPAGE: "PAGE_DOWN",
        }
        self._style_attributes = {}
        self._init_colors()


    @property
    def supports_styled_output(self):
        return bool(self._style_attributes)

    
    def get_key(self):
        """Получает клавишу с поддержкой Unicode."""

        key = self._screen.get_wch()

        # Специальные клавиши возвращаются как числа
        if isinstance(key, int):
            if key in self._key_map:
                return self._key_map[key]

            if key in (10, 13):
                return "ENTER"

            if key in (8, 127):
                return "BACKSPACE"

            return "UNKNOWN"

        # Управляющие символы
        if key == "\x1b":
            return "ESC"

        if key in ("\n", "\r"):
            return "ENTER"

        if key in ("\x08", "\x7f"):
            return "BACKSPACE"

        # Обычные символы, включая кириллицу
        if len(key) == 1 and key.isprintable():
            return key

        return "UNKNOWN"


    def write(self, row, col, text):
        """Выводит текст в указанной позиции."""

        height, width = self.get_size()

        if not (0 <= row < height and 0 <= col < width):
            raise ValueError("Координаты находятся за пределами экрана")

        text = str(text)[:width - col]

        if not text:
            return

        try:
            self._screen.addstr(row, col, text)
        except curses.error:
            # curses может сообщить об ошибке при записи
            # в последнюю ячейку терминала.
            if row == height - 1 and col + len(text) == width:
                return
            raise

    def clear(self):
        """Очищает экран."""

        self._screen.erase()

    def refresh(self):
        """Обновляет отображение терминала."""

        self._screen.refresh()

    def move_cursor(self, row, col):
        """Перемещает курсор."""

        height, width = self.get_size()

        if not (0 <= row < height and 0 <= col < width):
            raise ValueError("Координаты курсора вне экрана")

        self._screen.move(row, col)

    def get_size(self):
        """Возвращает размеры терминала: высоту и ширину."""

        return self._screen.getmaxyx()

    def set_cursor_visible(self, visible):
        """Управляет видимостью курсора."""

        try:
            curses.curs_set(1 if visible else 0)
        except curses.error:
            pass


    
    def _init_colors(self):
        """Инициализирует цветовые пары curses."""

        try:
            if not curses.has_colors():
                return

            curses.start_color()

            try:
                curses.use_default_colors()
                background = -1
            except curses.error:
                background = curses.COLOR_BLACK

            palette = {
                "keyword": (1, curses.COLOR_CYAN, curses.A_BOLD),
                "string": (2, curses.COLOR_GREEN, 0),
                "comment": (3, curses.COLOR_YELLOW, curses.A_DIM),
                "number": (4, curses.COLOR_MAGENTA, 0),
                "operator": (5, curses.COLOR_WHITE, 0),
                "builtin": (6, curses.COLOR_BLUE, curses.A_BOLD),
            }

            for style, (pair, foreground, extra) in palette.items():
                curses.init_pair(pair, foreground, background)

                self._style_attributes[style] = (
                    curses.color_pair(pair) | extra
                )

        except (curses.error, AttributeError):
            self._style_attributes.clear()


    def _write_text(self, row, col, text, attribute=0):
        """Общий механизм вывода обычного и стилизованного текста."""

        height, width = self.get_size()

        if not (0 <= row < height and 0 <= col < width):
            raise ValueError("Координаты находятся за пределами экрана")

        text = str(text)[:width - col]

        if not text:
            return

        try:
            if attribute:
                self._screen.addstr(row, col, text, attribute)
            else:
                self._screen.addstr(row, col, text)

        except curses.error:
            if row == height - 1 and col + len(text) == width:
                return
            raise


    def write(self, row, col, text):
        """Обычный вывод текста."""

        self._write_text(row, col, text)


    def write_styled(self, row, col, text, style):
        """Вывод текста с цветовым стилем."""

        attribute = self._style_attributes.get(style, 0)

        self._write_text(
            row,
            col,
            text,
            attribute
        )
