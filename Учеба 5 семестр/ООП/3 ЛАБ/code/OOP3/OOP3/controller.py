from editor_commands import (
    CommandInvoker,
    ModelCommandGateway,
    ToggleLineNumbersCommand
)
from pathlib import Path

class Controller:
    """Контроллер текстового редактора MyVim."""

    def __init__(self, model, view, terminal=None):
        self._document_model = model

        self.command_invoker = CommandInvoker()

        self.model = ModelCommandGateway(
            model,
            self.command_invoker
        )
        self.view = view
        

        self.mode = "NORMAL"
        self.input_buffer = ""
        self.message = ""

        self.line_numbers = False

        self._pending = ""
        self._count_buffer = ""
        self._should_quit = False

    @property
    def should_quit(self):
        return self._should_quit


    def get_view_state(self):
        """Возвращает состояние интерфейса для View."""

        return {
            "mode": self.mode,
            "input_buffer": self.input_buffer,
            "message": self.message,
            "line_numbers": self.line_numbers,
        }

    # ---------- Main loop ----------

    

    # ---------- Key dispatching ----------

    def handle_key(self, key):
        if self._should_quit:
            return

        self.message = ""

        if self.mode == "NORMAL":
            self._handle_normal(key)

        elif self.mode == "INSERT":
            self._handle_insert(key)

        elif self.mode == "COMMAND":
            self._handle_input(key, command=True)

        elif self.mode in ("SEARCH_FORWARD", "SEARCH_BACKWARD"):
            self._handle_input(key, command=False)

        elif self.mode == "REPLACE":
            self._handle_replace(key)

    # ---------- Normal mode ----------

    def _handle_normal(self, key):

        if key == "ESC":
            self._pending = ""
            self._count_buffer = ""
            return

        if self._pending:
            self._handle_pending(key)
            return

        # Обработка числового префикса, например 10G
        if key.isdigit() and len(key) == 1:
            if key == "0" and not self._count_buffer:
                self.model.move_home()
            else:
                self._count_buffer += key
            return

        if key == "G":
            if self._count_buffer:
                self.model.goto_line(int(self._count_buffer))
            else:
                self.model.goto_file_end()

            self._count_buffer = ""
            return

        self._count_buffer = ""

        # Навигация
        movement = {
            "UP": self.model.move_up,
            "DOWN": self.model.move_down,
            "LEFT": self.model.move_left,
            "RIGHT": self.model.move_right,
            "PAGE_UP": self.model.page_up,
            "PAGE_DOWN": self.model.page_down,
            "ENTER": self.model.move_down,
        }

        if key in movement:
            movement[key]()
            return

        if key in ("^",):
            self.model.move_home()

        elif key == "$":
            self.model.move_end()

        elif key == "w":
            self.model.move_word_forward()

        elif key == "b":
            self.model.move_word_backward()

        elif key == "g":
            self._pending = "g"

        # Удаление
        elif key == "x":
            if not self.model.delete_char():
                self.message = "Nothing to delete"

        elif key == "d":
            self._pending = "d"

        # Копирование
        elif key == "y":
            self._pending = "y"

        elif key == "p":
            if not self.model.paste_after():
                self.message = "Clipboard is empty"

        # Повтор поиска
        elif key == "n":
            if not self.model.repeat_search():
                self.message = "Pattern not found"

        elif key == "N":
            if not self.model.repeat_search(reverse=True):
                self.message = "Pattern not found"

        # Режимы
        
        elif key == "i":
            self._begin_insert_group()
            self.mode = "INSERT"

        elif key == "I":
            self.model.move_home()
            self._begin_insert_group()
            self.mode = "INSERT"

        elif key == "A":
            self.model.move_end()
            self._begin_insert_group()
            self.mode = "INSERT"

        elif key == "o":
            self.model.move_end()
            self._begin_insert_group()
            self.model.insert_newline()
            self.mode = "INSERT"

        elif key == "S":
            self._begin_insert_group()
            self.model.clear_current_line()
            self.mode = "INSERT"


        elif key == "r":
            self.mode = "REPLACE"

        elif key == ":":
            self.input_buffer = ""
            self.mode = "COMMAND"

        elif key == "/":
            self.input_buffer = ""
            self.mode = "SEARCH_FORWARD"

        elif key == "?":
            self.input_buffer = ""
            self.mode = "SEARCH_BACKWARD"

        # Дополнительные команды истории

        elif key == "u":
            if self.command_invoker.undo(self._document_model):
                self.message = "Undo completed"
            else:
                self.message = "Nothing to undo"

        elif key == "U":
            if self.command_invoker.undo_line(
                self._document_model,
                self._document_model.cursor_row
            ):
                self.message = "Current line restored"
            else:
                self.message = "No changes to undo on this line"



        
    def _begin_insert_group(self):
        """Начинает одну пользовательскую операцию ввода."""
        self.command_invoker.begin_group(self._document_model)

    def _end_insert_group(self):
        """Завершает пользовательскую операцию ввода."""
        self.command_invoker.end_group()


    # ---------- Multi-key commands ----------

    def _handle_pending(self, key):
        pending = self._pending
        self._pending = ""

        if pending == "g":
            if key == "g":
                self.model.goto_file_start()
            else:
                self.message = "Unknown command"

        elif pending == "d":
            if key == "d":
                self.model.delete_line()

            elif key == "i":
                self._pending = "di"

            else:
                self.message = "Unknown delete command"

        elif pending == "di":
            if key == "w":
                self.model.delete_word()
            else:
                self.message = "Unknown delete command"

        elif pending == "y":
            if key == "y":
                self.model.copy_line()

            elif key == "w":
                if not self.model.copy_word():
                    self.message = "No word under cursor"

            else:
                self.message = "Unknown copy command"

    # ---------- Insert mode ----------

    def _handle_insert(self, key):

        if key == "ESC":
            self._end_insert_group()
            self.mode = "NORMAL"
            return

        if key == "BACKSPACE":
            self.model.backspace()
            return

        if key == "DELETE":
            self.model.delete_char()
            return

        if key == "ENTER":
            self.model.insert_newline()
            return

        movement = {
            "UP": self.model.move_up,
            "DOWN": self.model.move_down,
            "LEFT": self.model.move_left,
            "RIGHT": self.model.move_right,
            "PAGE_UP": self.model.page_up,
            "PAGE_DOWN": self.model.page_down,
        }

        if key in movement:
            movement[key]()
            return

        if len(key) == 1 and key.isprintable():
            self.model.insert_char(key)

    # ---------- Replace mode ----------

    def _handle_replace(self, key):

        if key == "ESC":
            self.mode = "NORMAL"
            return

        if len(key) == 1 and key.isprintable():
            if not self.model.replace_char(key):
                self.message = "Nothing to replace"

            self.mode = "NORMAL"

    # ---------- Command and search input ----------

    
    def _handle_input(self, key, command):

        if key == "ESC":
            self.mode = "NORMAL"
            self.input_buffer = ""
            return

        if key == "BACKSPACE":
            self.input_buffer = self.input_buffer[:-1]
            return

        if key == "ENTER":
            value = self.input_buffer.strip()

            # Сохраняем исходный режим до переключения.
            input_mode = self.mode

            self.input_buffer = ""
            self.mode = "NORMAL"

            if command:
                self._execute_command(value)
            else:
                self._execute_search(
                    value,
                    forward=(input_mode == "SEARCH_FORWARD")
                )

            return

        if len(key) == 1 and key.isprintable():
            self.input_buffer += key


    # ---------- Search ----------

   
    def _execute_search(self, query, forward=True):

        if not query:
            return

        if forward:
            found = self.model.search_forward(query)
        else:
            found = self.model.search_backward(query)

        if found:
            self.message = f"Found: {query}"
        else:
            self.message = f"Pattern not found: {query}"


    # ---------- File operations ----------

    def _save_file(self, path=None):

        try:
            self.model.save_file(path)
            self.message = f"Written: {self.model.filename}"
            return True

        except (OSError, ValueError, UnicodeError) as error:
            self.message = f"Save error: {error}"
            return False

    def _open_file(self, path):

        if self.model.modified:
            self.message = "Unsaved changes! Save before opening another file"
            return

        try:
            self.model.load_file(path)
            self.message = f"Opened: {self.model.filename}"
            self.command_invoker.clear_history(self._document_model)

        except (OSError, ValueError, UnicodeError) as error:
            self.message = f"Open error: {error}"

    # ---------- Command mode ----------

    def _execute_command(self, command):

        if not command:
            return

        if command == "q":
            if self.model.modified:
                self.message = "No write since last change (use q!)"
            else:
                self._should_quit = True

            return

        if command == "q!":
            self._should_quit = True
            return

        if command in ("wq", "wq!", "x"):
            if self._save_file():
                self._should_quit = True
            return

        if command == "w":
            self._save_file()
            return

        if command.startswith("w "):
            self._save_file(command[2:].strip())
            return

        if command.startswith("o "):
            self._open_file(command[2:].strip())
            return

        if command == "e!":
            if self.model.file_path is None:
                self.message = "No file to reload"
            else:
                try:
                    self.model.load_file(self.model.file_path)

                    self.command_invoker.clear_history(
                        self._document_model
                    )

                    self.message = "Changes discarded"

                except (OSError, ValueError, UnicodeError) as error:
                    self.message = f"Reload error: {error}"

            return

        if command == "set num":
            enabled = self.command_invoker.execute(
                ToggleLineNumbersCommand(self)
            )

            self.message = (
                "Line numbers enabled"
                if enabled
                else "Line numbers disabled"
            )
            return

        if command == "sy":
            file_path = self._document_model.file_path

            # Для сохранённых файлов поддерживаем Python.
            if (
                file_path is not None
                and Path(file_path).suffix.lower() not in (".py", ".pyw")
            ):
                self.message = "Python highlighting supports .py and .pyw files"
                return

            self.view.set_syntax_highlighting(True)
            self.message = "Python syntax highlighting enabled"
            return

        if command == "h":
            self.message = "Commands: i, o, dd, diw, yy, yw, p, /, ?, :w, :q, :q!"
            return

        if command.isdigit():
            self.model.goto_line(int(command))
            return

        self.message = f"Unknown command: {command}"
