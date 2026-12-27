from pathlib import Path
from tempfile import TemporaryDirectory

from library.catalog import Catalog
from library.models import Book
from library.storage import load, save


def main():
    catalog = Catalog()
    catalog.add(Book("B1", "Идиот", "Роман", 1869, "Достоевский", 640))
    catalog.add(Book("B2", "Война и мир", "Роман", 1869, "Толстой", 1300))
    print("Романы", [b.title for b in catalog.find_by_category("Роман")])
    print("Поиск", [b.title for b in catalog.find_by_name("МИР")])
    with TemporaryDirectory() as folder:
        path = Path(folder) / "books.json"
        save(catalog, path)
        catalog.remove("B1")
        print("После удаления", len(catalog))
        catalog.undo()
        print("После отмены", [b.id for b in catalog])
        restored = Catalog()
        load(restored, path)
        print("После загрузки", [b.id for b in restored])


if __name__ == "__main__":
    main()
