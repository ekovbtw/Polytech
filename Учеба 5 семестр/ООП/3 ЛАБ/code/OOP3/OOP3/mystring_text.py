
from mystring import MyString


class MyStringTextDecorator:
    """Декоратор MyString с поддержкой Windows-1251."""

    def __init__(self, value: MyString, encoding="cp1251"):
        self._value = value
        self._encoding = encoding

    @classmethod
    def from_text(cls, text, encoding="cp1251"):
        value = MyString(text.encode(encoding))
        return cls(value, encoding)

    @classmethod
    def from_bytes(cls, data, encoding="cp1251"):
        return cls(MyString(data), encoding)

    @property
    def text(self):
        return self._value.to_bytes().decode(self._encoding)

    @property
    def size(self):
        return self._value.size()

    def to_bytes(self):
        return self._value.to_bytes()

    def insert_text(self, index, text):
        raw = text.encode(self._encoding)
        if raw:
            self._value.insert_bytes(index, raw)

    def append_bytes(self, data):
        if data:
            self._value.append_bytes(data)

    def erase(self, index, count):
        self._value.erase(index, count)

    def replace_text(self, index, count, text):
        raw = text.encode(self._encoding)
        self._value.replace_bytes(index, count, raw)
