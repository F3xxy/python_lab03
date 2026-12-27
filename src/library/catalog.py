from collections.abc import Iterator

from .errors import AbsenceIDError, DuplicateIDError, InvalidBookError
from .models import Book


class Catalog:
    """Каталог библиотечных книг."""
    #Каждый экземпляр каталога независим
    def __init__(self) -> None:
        #_books - Основное хранилище(внутр. атрибут по соглашению)
        self._books: dict[str, Book] = {}
        # _categoties - Доп. индекс
        self._categories: dict[str,dict[str,Book]] = {}
        # _previoius - Предыдущее состояние
        self._previous: tuple[Book, ...] | None = None

#проверка при добавлении  
    def _check(self, item: Book) -> None:
        if not isinstance(item, Book):
            raise InvalidBookError("Ожидается объект Book")
        if item.id in self:
            raise DuplicateIDError(f"ID {item.id} уже существует")

#Синхронное добавление книги в оба словаря(books и categories)
    def _insert(self, item: Book) -> None:
        self._books[item.id] = item
        group = self._categories.setdefault(item.category, {})
        group[item.id] = item

#Добавление книги в словари 
    def add(self, item: Book) -> None:
        self._check(item)
        self._previous = tuple(self)
        self._insert(item)

#
    def get(self, item_id: str) -> Book:
        if item_id not in self:
            raise AbsenceIDError(f"Нет книги с ID {item_id}")
        return self._books[item_id]

    def remove(self, item_id: str) -> None:
        book = self.get(item_id)
        self._previous = tuple(self)
        del self._books[item_id]
        group = self._categories[book.category]
        del group[item_id]
        if not group:
            del self._categories[book.category]

#Вывод списка книг по категории            
    def find_by_category(self, category: str) -> list[Book]:
        return list(self._categories.get(category, {}).values())

#Поиск по названию
    def find_by_name(self, query: str) -> list[Book]:
        query = query.casefold()
        return [book for book in self if query in book.title.casefold()]

    def replace_all(self, books: Iterable[Book]) -> None:
        """Сначала проверить все книги во временном каталоге."""
        candidate = Catalog()
        for book in books:
            candidate._check(book)
            candidate._insert(book)

        self._previous = tuple(self)
        self._books = candidate._books
        self._categories = candidate._categories

    def undo(self) -> bool:
        """Отменить одно изменение."""
        if self._previous is None:
            return False
        self.replace_all(self._previous)
        self._previous = None
        return True

    def __len__(self) -> int:
        return len(self._books)

    def __iter__(self) -> Iterator[Book]:
        return iter(self._books.values())

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._books