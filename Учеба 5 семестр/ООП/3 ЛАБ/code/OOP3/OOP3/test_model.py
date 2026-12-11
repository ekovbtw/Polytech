
import pytest

from model import TextModel


def test_empty_document():
    model = TextModel()

    assert model.get_text() == ""
    assert model.line_count == 1
    assert model.cursor_row == 0
    assert model.cursor_col == 0


def test_multiline_document():
    model = TextModel("Привет\nМир!\n")

    assert model.line_count == 3
    assert model.get_line(0) == "Привет"
    assert model.get_line(1) == "Мир!"
    assert model.get_text() == "Привет\nМир!\n"


def test_set_cursor():
    model = TextModel("Hello\nHi")

    model.set_cursor(1, 100)

    assert model.cursor_row == 1
    assert model.cursor_col == 2


def test_horizontal_movement():
    model = TextModel("abc\ndef")

    model.set_cursor(0, 0)

    assert model.move_left() is False

    assert model.move_right() is True
    assert model.cursor_col == 1

    model.set_cursor(1, 0)
    model.move_left()

    assert model.cursor_row == 0
    assert model.cursor_col == 3


def test_vertical_movement():
    model = TextModel("abcdef\nxy\nabcdef")

    model.set_cursor(0, 5)

    model.move_down()
    assert model.cursor_row == 1
    assert model.cursor_col == 2

    model.move_down()
    assert model.cursor_row == 2
    assert model.cursor_col == 5


def test_insert_char():
    model = TextModel("Привет")

    model.set_cursor(0, 3)
    model.insert_char("!")

    assert model.get_text() == "При!вет"
    assert model.cursor_col == 4
    assert model.modified is True


def test_insert_multiline():
    model = TextModel("abcd")

    model.set_cursor(0, 2)
    model.insert_text("X\nY\nZ")

    assert model.get_text() == "abX\nY\nZcd"
    assert model.line_count == 3
    assert model.cursor_row == 2
    assert model.cursor_col == 1


def test_backspace():
    model = TextModel("abc")

    model.set_cursor(0, 2)
    model.backspace()

    assert model.get_text() == "ac"
    assert model.cursor_col == 1


def test_backspace_join_lines():
    model = TextModel("abc\ndef")

    model.set_cursor(1, 0)
    model.backspace()

    assert model.get_text() == "abcdef"
    assert model.line_count == 1
    assert model.cursor_row == 0
    assert model.cursor_col == 3


def test_delete_char():
    model = TextModel("abc")

    model.set_cursor(0, 1)
    model.delete_char()

    assert model.get_text() == "ac"


def test_delete_join_lines():
    model = TextModel("abc\ndef")

    model.set_cursor(0, 3)
    model.delete_char()

    assert model.get_text() == "abcdef"
    assert model.line_count == 1


def test_delete_line():
    model = TextModel("one\ntwo\nthree")

    model.set_cursor(1, 0)
    model.delete_line()

    assert model.get_text() == "one\nthree"
    assert model.line_count == 2
    assert model.cursor_row == 1


def test_replace_char():
    model = TextModel("Привет")

    model.set_cursor(0, 0)
    model.replace_char("М")

    assert model.get_text() == "Мривет"


def test_cp1251_byte_positions():
    model = TextModel("Привет")

    assert model._lines[0].size == 6

    model.set_cursor(0, 3)
    model.insert_char("!")

    assert model.get_text() == "При!вет"


def test_mark_saved():
    model = TextModel("Hello")

    model.insert_char("!")
    assert model.modified is True

    model.mark_saved()
    assert model.modified is False


def test_invalid_line():
    model = TextModel("Hello")

    with pytest.raises(IndexError):
        model.get_line(10)


def test_invalid_character():
    model = TextModel("Hello")

    with pytest.raises(ValueError):
        model.insert_char("AB")


def test_home_end_and_goto_line():
    model = TextModel("first\nsecond\nthird")

    model.set_cursor(0, 3)
    model.move_home()
    assert model.cursor_col == 0

    model.move_end()
    assert model.cursor_col == 5

    model.goto_line(3)
    assert model.cursor_row == 2
    assert model.cursor_col == 0


def test_goto_document_bounds():
    model = TextModel("first\nsecond")

    model.goto_file_end()
    assert model.cursor_row == 1
    assert model.cursor_col == 6

    model.goto_file_start()
    assert model.cursor_row == 0
    assert model.cursor_col == 0


def test_word_movement():
    model = TextModel("one two three")

    model.set_cursor(0, 0)
    model.move_word_forward()
    assert model.cursor_col == 2

    model.move_word_forward()
    assert model.cursor_col == 6

    model.move_word_backward()
    assert model.cursor_col == 4

    model.move_word_backward()
    assert model.cursor_col == 0


def test_delete_word():
    model = TextModel("one two three")

    model.set_cursor(0, 0)
    model.delete_word()

    assert model.get_text() == "two three"
    assert model.cursor_col == 0


def test_copy_line_and_paste():
    model = TextModel("one\ntwo")

    model.set_cursor(0, 0)
    model.copy_line()
    model.paste_after()

    assert model.get_text() == "one\none\ntwo"
    assert model.cursor_row == 1


def test_copy_word_and_paste():
    model = TextModel("one two")

    model.set_cursor(0, 4)
    model.copy_word()

    model.move_end()
    model.paste_after()

    assert model.get_text() == "one twotwo"


def test_search_forward_and_backward():
    model = TextModel("first\nneedle here\nlast needle")

    assert model.search_forward("needle") is True
    assert model.cursor_row == 1
    assert model.cursor_col == 0

    model.goto_file_end()

    assert model.search_backward("needle") is True
    assert model.cursor_row == 2
    assert model.cursor_col == 5


def test_repeat_search():
    model = TextModel("needle one\nother\nneedle two\nneedle three")

    assert model.search_forward("needle") is True
    assert model.cursor_row == 0

    assert model.repeat_search() is True
    assert model.cursor_row == 2

    assert model.repeat_search(reverse=True) is True
    assert model.cursor_row == 0


def test_load_and_save_file(tmp_path):
    path = tmp_path / "test.txt"

    model = TextModel("Привет\nМир")

    model.save_file(path)

    assert model.modified is False
    assert model.filename == "test.txt"

    loaded = TextModel()
    loaded.load_file(path)

    assert loaded.get_text() == "Привет\nМир"
    assert loaded.line_count == 2
    assert loaded.modified is False


def test_newline_normalization():
    model = TextModel("first\r\nsecond\rthird")

    assert model.get_text() == "first\nsecond\nthird"
    assert model.line_count == 3


def test_page_movement():
    model = TextModel("\n".join(f"line {i}" for i in range(30)))

    model.set_cursor(10, 3)

    assert model.page_down(5) is True
    assert model.cursor_row == 15
    assert model.cursor_col == 3

    assert model.page_up(5) is True
    assert model.cursor_row == 10
    assert model.cursor_col == 3


def test_clear_current_line():
    model = TextModel("hello\nworld")

    model.set_cursor(0, 2)
    model.clear_current_line()

    assert model.get_line(0) == ""
    assert model.cursor_col == 0
    assert model.modified is True


def test_search_forward_wraps():
    model = TextModel("привет\nсередина\nконец")

    model.goto_file_end()

    assert model.search_forward("привет") is True
    assert model.cursor_row == 0
    assert model.cursor_col == 0


def test_search_backward_wraps():
    model = TextModel("начало\nсередина\nпривет")

    model.goto_file_start()

    assert model.search_backward("привет") is True
    assert model.cursor_row == 2
    assert model.cursor_col == 0



def test_snapshot_independence():
    model = TextModel("Привет\nМир")

    snapshot = model.create_snapshot()

    model.set_cursor(1, 3)
    model.insert_text("!")

    assert snapshot["lines"] == ["Привет", "Мир"]


def test_restore_snapshot():
    model = TextModel("Привет\nМир")
    model.set_cursor(1, 2)

    snapshot = model.create_snapshot()

    model.insert_text("!!!")
    assert model.get_text() == "Привет\nМи!!!р"

    model.restore_snapshot(snapshot)

    assert model.get_text() == "Привет\nМир"
    assert model.cursor_row == 1
    assert model.cursor_col == 2
    assert model.modified is False



def test_restore_snapshot_preserves_modified():
    model = TextModel("Hello")

    model.move_end()  # Перемещаем курсор в конец
    model.insert_text("!")

    snapshot = model.create_snapshot()

    assert model.get_text() == "Hello!"
    assert snapshot["modified"] is True

    model.mark_saved()
    assert model.modified is False

    model.restore_snapshot(snapshot)

    assert model.modified is True
    assert model.get_text() == "Hello!"



def test_snapshot_with_cp1251():
    model = TextModel("Привет", encoding="cp1251")

    snapshot = model.create_snapshot()

    model.insert_text(" мир")
    model.restore_snapshot(snapshot)

    assert model.get_text() == "Привет"
    assert model._lines[0].text == "Привет"
