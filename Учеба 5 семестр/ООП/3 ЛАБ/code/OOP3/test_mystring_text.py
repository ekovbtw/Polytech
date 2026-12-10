
from mystring_text import MyStringTextDecorator


def test_cp1251_roundtrip():
    line = MyStringTextDecorator.from_text("Привет")

    assert line.text == "Привет"
    assert line.size == 6

    line.insert_text(6, " мир")

    assert line.text == "Привет мир"
    assert line.size == 10

    line.erase(6, 1)

    assert line.text == "Приветмир"


def test_replace_text():
    line = MyStringTextDecorator.from_text("Привет")

    line.replace_text(0, 1, "М")

    assert line.text == "Мривет"
    assert line.size == 6


def test_bytes_storage():
    line = MyStringTextDecorator.from_text("Текст")

    assert len(line.to_bytes()) == 5
    assert line.text == "Текст"
