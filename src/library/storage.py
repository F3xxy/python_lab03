import json

from dataclasses import asdict
from pathlib import Path

from .catalog import Catalog
from .errors import (
    CorruptedFileError,
    DuplicateIDError,
    InvalidBookError,
    UnsupportedVersionError
)
from .models import Book

VERSION = 1


def save(catalog: Catalog, path: str | Path) -> None:
    data = {
        "format_version": VERSION,
        "books": [asdict(book) for book in catalog],}

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

def load(catalog: Catalog, path: str | Path) -> None:
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)

    except (ValueError, RecursionError) as error:
        raise CorruptedFileError("Не удалось прочитать JSON") from error

    if not isinstance(data, dict) or type(data.get("format_version")) is not int:
        raise CorruptedFileError("Ожидается целочисленная версия")

    if data["format_version"] != VERSION:
        raise UnsupportedVersionError(
            f"Неизвестная версия {data['format_version']}")
    
    if not isinstance(data.get("books"), list):
        raise CorruptedFileError("Ожидается список books")
    try:
        catalog.replace_all(Book(**row) for row in data["books"])

    except (TypeError, InvalidBookError, DuplicateIDError) as error:
        raise CorruptedFileError(f"Ошибка в списке книг. {error}") from error