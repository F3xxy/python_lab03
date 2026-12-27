from dataclasses import dataclass
from datetime import date

from .errors import InvalidBookError

@dataclass(frozen = True)
class Book:
    """Библиотечный экземпляр книги"""

    id: str
    title: str
    category: str
    year: int
    author: str
    pages: int

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise InvalidBookError("Пустой или некорректный ID")
        
        if type(self.year) is not int or not(0 < self.year <= date.today().year):
            raise InvalidBookError("Некорректный год издания")
        
        if not isinstance(self.title, str) or not self.title.strip():
            raise InvalidBookError("Некорректное название книги")

        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidBookError("Некорректный жанр")

        if type(self.pages) is not int or self.pages <= 0:
            raise InvalidBookError("Некорректное кол-во страниц")

        if not isinstance(self.author, str) or not self.author.strip():
            raise InvalidBookError("Некорректное поле автора")